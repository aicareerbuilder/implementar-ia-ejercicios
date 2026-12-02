"""Ayudas de las pruebas de E02. Este archivo está protegido: no lo cambies.

Agrega la carpeta trabajo/ de E02 a sys.path y da a las pruebas el fixture `exercise`,
que lee los datos y llama tus funciones. Si algo falta o falla, la prueba sale en rojo
con un mensaje que dice qué hacer, en vez de un error largo.
"""

import copy
import importlib
import json
import re
import sys
import traceback
from pathlib import Path

import pytest

EXERCISE_DIR = Path(__file__).resolve().parent.parent
WORK_DIR = EXERCISE_DIR / "trabajo"
DATA_DIR = EXERCISE_DIR / "datos"
REPO_ROOT = EXERCISE_DIR.parent.parent
EXPEDIENTE_DIR = REPO_ROOT / "expediente"

if str(WORK_DIR) not in sys.path:
    sys.path.insert(0, str(WORK_DIR))

FOLDER = "ejercicios/e02-casos-de-referencia"
GUIDE = f"{FOLDER}/GUIA.md"
CASES_FILE = f"{FOLDER}/trabajo/cases.json"
SCORING_FILE = f"{FOLDER}/trabajo/scoring.py"
CASES_TESTS = f"{FOLDER}/pruebas/test_e02_1_cases.py"

# Paso de GUIA.md donde se escribe cada función.
GUIDE_STEP = {"score_output": 6, "build_results_table": 8}

CATEGORY_NAMES = {
    "change_of_mind": "Cambio de opinión",
    "late_request": "Fuera de plazo",
    "defective": "Producto defectuoso",
    "not_delivered": "No llegó",
    "duplicate_order": "Pedido duplicado",
    "non_refundable": "No reembolsable",
    "incomplete_data": "Datos incompletos",
}
DECISIONS = ("approve", "reject", "escalate")
# Los mismos campos de la lección del tema 8, en su orden.
CASE_FIELDS = ("id", "input", "category", "decision", "must_mention", "must_not_mention", "note")
TEXT_FIELDS = ("id", "input", "category", "decision", "note")
LIST_FIELDS = ("must_mention", "must_not_mention")
RULE_CITATION = re.compile(r"\breglas?\s+[1-9]\b", re.IGNORECASE)
# Los errores de JSON más comunes, en español. Python los da en inglés.
JSON_ERRORS = {
    "Expecting ',' delimiter": "falta una coma",
    "Expecting ':' delimiter": "faltan los dos puntos después del nombre de un campo",
    "Expecting property name enclosed in double quotes": "el nombre de un campo debe ir entre comillas dobles, o sobra una coma antes de }",
    "Expecting value": "falta un valor, o sobra una coma",
    "Illegal trailing comma before end of array": "sobra una coma antes de ]",
    "Illegal trailing comma before end of object": "sobra una coma antes de }",
    "Unterminated string starting at": "un texto no cierra sus comillas",
    "Invalid control character at": "hay un salto de línea dentro de un texto",
    "Extra data": "hay algo de más después del ] final",
}


def pytest_configure(config):
    # En Windows, con la salida redirigida (por ejemplo en Git Bash), Python escribe en
    # cp1252 y las tildes de los mensajes salen rotas. Los mensajes salen siempre en UTF-8.
    for stream in (sys.stdout, sys.stderr, sys.__stdout__, sys.__stderr__):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def count(number: int, singular: str, plural: str) -> str:
    """El número con la palabra que concuerda: «1 caso», «2 casos»."""
    return f"{number} {singular if number == 1 else plural}"


def read_jsonl(path: Path) -> list[dict]:
    lines = path.read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]


def is_text_list(value) -> bool:
    return isinstance(value, list) and all(isinstance(item, str) and item.strip() for item in value)


def case_label(case, position: int) -> str:
    case_id = case.get("id") if isinstance(case, dict) else None
    if isinstance(case_id, str) and case_id.strip():
        return case_id
    return f"El caso en la posición {position}"


def schema_problems(cases: list) -> list[str]:
    """Lo que no cumple el esquema de un caso, un texto por problema."""
    problems = []
    for position, case in enumerate(cases, start=1):
        label = case_label(case, position)
        if not isinstance(case, dict):
            problems.append(f"{label}: no es un objeto JSON. Cada caso va entre llaves {{ }}.")
            continue
        missing = [field for field in CASE_FIELDS if field not in case]
        extra = sorted(set(case) - set(CASE_FIELDS))
        if len(missing) == 1:
            problems.append(f"{label}: le falta el campo {missing[0]}.")
        elif missing:
            problems.append(f"{label}: le faltan los campos {', '.join(missing)}.")
        if extra:
            problems.append(
                f"{label}: tiene campos que no van ({', '.join(extra)}). "
                f"Los campos de un caso son {', '.join(CASE_FIELDS)}."
            )
        for field in TEXT_FIELDS:
            if field in case and not (isinstance(case[field], str) and case[field].strip()):
                problems.append(f"{label}: «{field}» debe ser un texto entre comillas, no vacío.")
        for field in LIST_FIELDS:
            if field in case and not is_text_list(case[field]):
                problems.append(
                    f'{label}: «{field}» debe ser una lista de textos no vacíos, por ejemplo ["30 días"], o [] si no hay ninguno.'
                )
        note = case.get("note")
        if isinstance(note, str) and note.strip() and not RULE_CITATION.search(note):
            problems.append(f"{label}: la nota debe citar la regla de la política que justifica el caso, con su número: «regla 1: …».")
        mention, avoid = case.get("must_mention"), case.get("must_not_mention")
        if is_text_list(mention) and is_text_list(avoid):
            both = sorted({text.strip().lower() for text in mention} & {text.strip().lower() for text in avoid})
            if both:
                texts = ", ".join(f"«{text}»" for text in both)
                problems.append(f"{label}: {texts} está en must_mention y en must_not_mention a la vez, así que el caso nunca podría pasar.")
    return problems


class Exercise:
    """Lo que las pruebas necesitan de E02. Cada método falla con un mensaje claro."""

    category_names = CATEGORY_NAMES
    decisions = DECISIONS
    guide = GUIDE
    cases_file = CASES_FILE
    work_dir = WORK_DIR
    repo_root = REPO_ROOT
    count = staticmethod(count)

    def requests(self) -> dict[str, dict]:
        return {row["request_id"]: row for row in read_jsonl(EXPEDIENTE_DIR / "solicitudes.jsonl")}

    def outputs(self) -> list[dict]:
        return read_jsonl(DATA_DIR / "salidas-grabadas.jsonl")

    def cases(self) -> list:
        path = WORK_DIR / "cases.json"
        if not path.is_file():
            pytest.fail(
                f"No encontré {CASES_FILE}. Si lo borraste, devuélvelo con: git checkout origin/main -- {CASES_FILE}",
                pytrace=False,
            )
        # Los pytest.fail van fuera de los except para que el mensaje salga solo, sin el error de Python encadenado.
        problem = None
        try:
            # utf-8-sig: el Bloc de notas y PowerShell 5.1 pueden guardar el UTF-8 con BOM.
            data = json.loads(path.read_text(encoding="utf-8-sig"))
        except UnicodeDecodeError:
            problem = f"{CASES_FILE} no está guardado en UTF-8. Guárdalo con esa codificación desde tu editor."
        except json.JSONDecodeError as error:
            problem = (
                f"{CASES_FILE} no es JSON válido: {JSON_ERRORS.get(error.msg, error.msg)} (línea {error.lineno}, columna {error.colno}). "
                "Revisa las comillas dobles, las comas entre casos y que no sobre una coma después del último."
            )
        if problem:
            pytest.fail(problem, pytrace=False)
        if not isinstance(data, list):
            pytest.fail(f"{CASES_FILE} debe ser una lista de casos: empieza con [ y termina con ].", pytrace=False)
        return data

    def schema_problems(self, cases: list) -> list[str]:
        return schema_problems(cases)

    def checked_cases(self) -> list[dict]:
        """Los casos, si todos están bien formados. Las pruebas de la tabla los necesitan así."""
        cases = self.cases()
        if not cases:
            pytest.fail(f"{CASES_FILE} no tiene casos. Escribe tus casos primero (paso 4 de {GUIDE}).", pytrace=False)
        problems = schema_problems(cases)
        if not problems:
            requests = self.requests()
            for case in cases:
                label = case["id"]
                if label not in requests:
                    problems.append(f"{label}: no existe en expediente/solicitudes.jsonl.")
                if case["category"] not in CATEGORY_NAMES:
                    problems.append(f"{label}: la categoría «{case['category']}» no existe.")
                if case["decision"] not in DECISIONS:
                    problems.append(f"{label}: la decisión «{case['decision']}» no existe.")
        if problems:
            shown = "\n- ".join(problems[:5])
            pytest.fail(
                f"Antes de esta prueba hay que arreglar {CASES_FILE}. Corre las pruebas de "
                f"{CASES_TESTS} y sigue sus mensajes. Lo primero que encontré:\n- {shown}",
                pytrace=False,
            )
        return cases

    def function(self, name: str):
        problem = None
        try:
            module = importlib.import_module("scoring")
        except Exception as error:  # el archivo es tuyo: cualquier error al importarlo se explica igual
            problem = f"No pude importar {SCORING_FILE}: {type(error).__name__}: {error}\nCorrige ese error y vuelve a correr las pruebas."
        if problem:
            pytest.fail(problem, pytrace=False)
        found = getattr(module, name, None)
        if not callable(found):
            pytest.fail(f"{SCORING_FILE} no tiene la función {name}. Las pruebas la buscan con ese nombre: no se lo cambies.", pytrace=False)
        return found

    def call(self, name: str, *args):
        found = self.function(name)
        try:
            return found(*copy.deepcopy(args))
        except NotImplementedError as error:
            # La función que falta es la que lanzó el error, que puede ser otra: build_results_table llama a score_output.
            frames = traceback.extract_tb(error.__traceback__)
            missing = frames[-1].name if frames and frames[-1].name in GUIDE_STEP else name
        problem = f"Todavía falta escribir {missing} en {SCORING_FILE}: sigue el paso {GUIDE_STEP[missing]} de {GUIDE}."
        if missing != name:
            problem = f"{name} llama a {missing}, y esa función todavía falta. {problem}"
        pytest.fail(problem, pytrace=False)

    def score(self, case: dict, output: dict) -> dict:
        """Llama a score_output y revisa la forma de lo que devuelve."""
        result = self.call("score_output", case, output)
        where = f"Revisa score_output en {SCORING_FILE} (paso {GUIDE_STEP['score_output']} de {GUIDE})."
        if not isinstance(result, dict) or "passed" not in result or "failures" not in result:
            pytest.fail(
                f'score_output debe devolver un diccionario con «passed» y «failures», por ejemplo {{"passed": True, "failures": []}}. '
                f"Devolvió: {result!r}. {where}",
                pytrace=False,
            )
        passed, failures = result["passed"], result["failures"]
        if not isinstance(passed, bool):
            pytest.fail(f"«passed» debe ser True o False. score_output devolvió: {passed!r}. {where}", pytrace=False)
        if not is_text_list(failures):
            pytest.fail(f"«failures» debe ser una lista de textos, uno por cada problema. score_output devolvió: {failures!r}. {where}", pytrace=False)
        if passed == bool(failures):
            pytest.fail(
                f"«passed» debe ser True solo cuando «failures» está vacía. score_output devolvió passed={passed} "
                f"y failures={failures!r}. {where}",
                pytrace=False,
            )
        return result

    def table(self, cases: list[dict], outputs: list[dict]) -> dict:
        """Llama a build_results_table y revisa la forma de lo que devuelve."""
        result = self.call("build_results_table", cases, outputs)
        where = f"Revisa build_results_table en {SCORING_FILE} (paso {GUIDE_STEP['build_results_table']} de {GUIDE})."
        if not isinstance(result, dict):
            pytest.fail(
                f'build_results_table debe devolver un diccionario por categoría, por ejemplo {{"late_request": {{"cases": 5, "passed": 3}}}}. '
                f"Devolvió: {result!r}. {where}",
                pytrace=False,
            )
        for category, row in result.items():
            if not isinstance(row, dict) or type(row.get("cases")) is not int or type(row.get("passed")) is not int:
                pytest.fail(
                    f"Cada categoría de la tabla debe tener «cases» y «passed», dos números enteros. En {category!r} hay: {row!r}. {where}",
                    pytrace=False,
                )
        return result


@pytest.fixture
def exercise() -> Exercise:
    return Exercise()
