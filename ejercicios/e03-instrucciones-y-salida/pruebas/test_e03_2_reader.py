"""Pruebas de trabajo/reader.py: el lector de la salida cruda del modelo.

Cada línea de datos/salidas-del-modelo.jsonl es una salida grabada de un modelo:
su texto crudo (raw), lo que el lector debe dar (expected: ok o error) y por qué
(note). Las reglas del lector están en GUIA.md, sección «El lector».

Mientras test_read_output_is_written falle, las demás quedan omitidas (SKIPPED):
primero termina el modelo y escribe read_output.
"""

import importlib
import json
import re
from functools import cache
from pathlib import Path
from types import SimpleNamespace

import pytest

EXERCISE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = EXERCISE_DIR / "datos" / "salidas-del-modelo.jsonl"
FIELDS = ("decision", "reply", "reason", "needs_human_review", "missing_data")
READER_FILE = "trabajo/reader.py"
GUIDE = "GUIA.md, sección «El lector»"

OUTPUTS = [
    json.loads(line)
    for line in DATA_FILE.read_text(encoding="utf-8").splitlines()
    if line.strip()
]

# Cuando la salida rompe un campo concreto, el error tiene que nombrarlo.
FIELD_IN_ERROR = {"M-12": "needs_human_review", "M-13": "decision", "M-14": "confidence"}

# Textos de Pydantic y del módulo json que aparecen cuando el error se copia sin traducir.
UNTRANSLATED = (
    "validation error",
    "Field required",
    "Input should be",
    "Extra inputs are not permitted",
    "String should have",
    "errors.pydantic.dev",
    "Expecting",
    "Expected",
    "Unterminated string",
    "Extra data",
    "Invalid control character",
    "Invalid JSON",
    "line 1 column",
    "(char ",
)

# Entradas raras: ninguna es una salida válida y con ninguna puede lanzar el lector.
ODD_INPUTS = [
    " \n\t ",
    "{",
    "}",
    "[]",
    "null",
    "42",
    '"solo un texto entre comillas"',
    "{}",
    "Lo siento, no puedo responder esa solicitud.",
    '{"decision": "approve"}{"decision": "reject"}',
    '```json\n{"decision": "approve", "reply": "Hola',
    '{"decision": "escalate", "reply": "Hola.", "reason": "regla 3", "needs_human_review": "quizás", "missing_data": []}',
]


@cache
def load_reader():
    """Devuelve (herramientas, []) o (None, lista de lo que impide probar el lector)."""
    problems = []
    try:
        model = importlib.import_module("output_model").AssistantOutput
        missing = [name for name in FIELDS if name not in getattr(model, "model_fields", {})]
        if missing:
            problems.append(
                f"AssistantOutput todavía no tiene sus cinco campos (le faltan: {', '.join(missing)}). "
                "El lector valida con él: termina primero el modelo (GUIA.md, paso 4)."
            )
    except Exception as error:
        model = None
        problems.append(f"No pude usar trabajo/output_model.py: {type(error).__name__}: {error}.")
    try:
        module = importlib.import_module("reader")
    except Exception as error:
        problems.append(f"No pude importar {READER_FILE}: {type(error).__name__}: {error}.")
        return None, problems
    read_output = getattr(module, "read_output", None)
    result_class = getattr(module, "ReadResult", None)
    if read_output is None or result_class is None:
        problems.append(f"{READER_FILE} debe tener read_output y ReadResult. No les cambies el nombre.")
        return None, problems
    try:
        read_output(OUTPUTS[0]["raw"])
    except NotImplementedError as error:
        problems.append(f"read_output todavía no está escrita: «{error}»")
    except Exception:
        pass  # Cualquier otro error lo muestran las pruebas de cada salida.
    tools = SimpleNamespace(read_output=read_output, ReadResult=result_class, AssistantOutput=model)
    return tools, problems


@pytest.fixture
def tools():
    found, problems = load_reader()
    if problems:
        pytest.skip("Primero haz que pase test_read_output_is_written.")
    return found


def fail(message):
    pytest.fail(message, pytrace=False)


def call(tools, raw, label):
    try:
        return tools.read_output(raw)
    except Exception as error:
        problem = (
            f"read_output lanzó {type(error).__name__} con {label}: {str(error).rstrip('.')}. "
            f"El lector nunca lanza: devuelve ReadResult(ok=False, error=\"…\") ({GUIDE})."
        )
    # Fuera del except, para que el mensaje no arrastre el error original.
    fail(problem)


def error_text_problem(error):
    """Devuelve None si el texto del error sirve, o qué le falta."""
    if not isinstance(error, str) or not error.strip():
        return "error debe traer un texto en español que diga qué falló, y llegó vacío."
    for marker in UNTRANSLATED:
        if marker in error:
            excerpt = " ".join(error.split())[:160]
            return (
                f"el error parece copiado de Python o de Pydantic, en inglés: «{excerpt}…». "
                f"Escribe tu propio mensaje en español: qué falló y por qué ({GUIDE})."
            )
    return None


def test_read_output_is_written():
    _, problems = load_reader()
    if problems:
        fail("Todavía no se puede probar el lector:\n" + "\n".join(f"- {problem}" for problem in problems))


@pytest.mark.parametrize("item", OUTPUTS, ids=[item["output_id"] for item in OUTPUTS])
def test_reader_gives_the_expected_result(tools, item):
    label = f"la salida {item['output_id']} de datos/salidas-del-modelo.jsonl ({item['note']})"
    result = call(tools, item["raw"], label)
    if not isinstance(result, tools.ReadResult):
        fail(f"Con {label}, read_output devolvió {type(result).__name__}; debe devolver un ReadResult.")

    if item["expected"] == "ok":
        if result.ok is not True or not isinstance(result.output, tools.AssistantOutput):
            fail(
                f"Con {label}, el lector debía dar ok=True y un AssistantOutput en output. "
                f"Dio ok={result.ok!r} y el error «{result.error}»."
            )
        if result.error:
            fail(f"Con {label}, el lector dio ok=True, pero dejó texto en error: «{result.error}». Si todo sale bien, error queda en None.")
        expected_decision = re.search(r'"decision"\s*:\s*"(\w+)"', item["raw"]).group(1)
        got = getattr(result.output.decision, "value", result.output.decision)
        if got != expected_decision:
            fail(f"Con {label}, decision debía quedar en «{expected_decision}» y quedó en «{got}».")
        return

    if result.ok is not False or result.output is not None:
        fail(f"Con {label}, el lector debía dar ok=False y output=None. Dio ok={result.ok!r}.")
    problem = error_text_problem(result.error)
    if problem:
        fail(f"Con {label}: {problem}")
    field = FIELD_IN_ERROR.get(item["output_id"])
    if field and field not in result.error:
        fail(f"Con {label}, el error debe nombrar el campo {field}, para saber qué arreglar. Dio: «{result.error}».")


def test_reader_never_raises_with_odd_inputs(tools):
    problems = []
    for raw in ODD_INPUTS:
        shown = repr(raw)[:70]
        try:
            result = tools.read_output(raw)
        except Exception as error:
            problems.append(f"con {shown}: lanzó {type(error).__name__}: {error}")
            continue
        if not isinstance(result, tools.ReadResult) or result.ok is not False or result.output is not None:
            problems.append(f"con {shown}: debía dar un ReadResult con ok=False y output=None")
            continue
        problem = error_text_problem(result.error)
        if problem:
            problems.append(f"con {shown}: {problem}")
    if problems:
        fail(
            "Ninguno de estos textos es una salida válida. El lector debe devolver un error controlado, "
            f"nunca lanzar ({GUIDE}):\n" + "\n".join(f"- {problem}" for problem in problems)
        )
