"""Pruebas de trabajo/INSTRUCCIONES.md: las instrucciones del asistente.

Revisan la estructura, no la calidad: que estén las cinco secciones con texto, al
menos 3 viñetas en «Límites», los cinco campos en «Formato de salida», 2 ejemplos o
más que validan con tu AssistantOutput y un largo de 600 a 6.000 caracteres. Lo que
va entre <!-- y --> no cuenta. Las reglas están en GUIA.md, sección «Las instrucciones».
"""

import importlib
import json
import re
import unicodedata
from functools import cache
from pathlib import Path

import pytest
from pydantic import ValidationError

WORK_DIR = Path(__file__).resolve().parent.parent / "trabajo"
INSTRUCTIONS_FILE = WORK_DIR / "INSTRUCCIONES.md"
SHOWN_PATH = "trabajo/INSTRUCCIONES.md"
GUIDE = "GUIA.md, sección «Las instrucciones»"
SECTIONS = ("Rol", "Tarea", "Límites", "Formato de salida", "Ejemplos")
FIELDS = ("decision", "reply", "reason", "needs_human_review", "missing_data")
MIN_CHARS = 600
MAX_CHARS = 6000
MIN_REQUEST_CHARS = 30

COMMENT = re.compile(r"<!--.*?(?:-->|\Z)", re.S)
FENCE = re.compile(r"^\s*```")
JSON_FENCE = re.compile(r"^\s*```\s*json\s*$", re.I)
HEADING = re.compile(r"^ {0,3}(#{1,6})(?:[ \t]+(.*?))?[ \t]*$")
BULLET = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+\S")

ERROR_TYPES = {
    "missing": "falta el campo",
    "extra_forbidden": "sobra el campo: no está en el modelo",
    "literal_error": "valor no permitido",
    "string_too_short": "texto demasiado corto",
    "string_too_long": "texto demasiado largo",
    "string_type": "debe ser texto",
    "bool_type": "debe ser true o false",
    "bool_parsing": "debe ser true o false",
    "list_type": "debe ser una lista",
    "model_type": "debe ser un objeto JSON",
}


def fail(message):
    pytest.fail(message, pytrace=False)


def count(number, singular, plural):
    """El número con la palabra que concuerda: «1 viñeta», «2 viñetas»."""
    return f"{number} {singular if number == 1 else plural}"


def read_instructions():
    """El texto de INSTRUCCIONES.md sin los comentarios <!-- -->."""
    if not INSTRUCTIONS_FILE.is_file():
        fail(
            f"No encontré {SHOWN_PATH}. Si lo borraste, devuélvelo: "
            "git checkout origin/main -- ejercicios/e03-instrucciones-y-salida/trabajo/INSTRUCCIONES.md"
        )
    text = INSTRUCTIONS_FILE.read_text(encoding="utf-8").replace("\r\n", "\n")
    last_open = text.rfind("<!--")
    if last_open != -1 and "-->" not in text[last_open + 4:]:
        line = text.count("\n", 0, last_open) + 1
        fail(
            f"{SHOWN_PATH}, línea {line}: un comentario abre con <!-- y no cierra con -->. "
            "Todo lo que viene después cuenta como comentario y no se lee. Ciérralo con -->."
        )
    return COMMENT.sub("", text)


def normalize(title):
    title = re.sub(r"(?:^|[ \t]+)#+$", "", title or "")  # «## Rol ##» también vale
    title = unicodedata.normalize("NFKD", title)
    title = "".join(ch for ch in title if not unicodedata.combining(ch))
    return " ".join(title.casefold().split())


def split_sections(text):
    """{título normalizado: texto} de cada sección de nivel 2 (##). Los ### quedan dentro."""
    sections = {}
    current = None
    in_code = False
    for line in text.split("\n"):
        if FENCE.match(line):
            in_code = not in_code
        elif not in_code:
            heading = HEADING.match(line)
            if heading and len(heading.group(1)) <= 2:
                current = normalize(heading.group(2)) if len(heading.group(1)) == 2 else None
                if current is not None:
                    sections.setdefault(current, [])
                continue
        if current is not None:
            sections[current].append(line)
    return {title: "\n".join(lines) for title, lines in sections.items()}


def section(title):
    text = split_sections(read_instructions()).get(normalize(title))
    if text is None:
        fail(f"Falta la sección «## {title}» en {SHOWN_PATH}. Escribe el título tal cual, con dos #.")
    return text


def lines_outside_code(text):
    in_code = False
    for line in text.split("\n"):
        if FENCE.match(line):
            in_code = not in_code
        elif not in_code:
            yield line


def find_examples(text):
    """Una tupla (texto antes del bloque, contenido del bloque, ¿cerrado?) por cada bloque ```json."""
    examples = []
    before = []
    block = None
    in_other_code = False
    for line in text.split("\n"):
        if block is not None:
            if FENCE.match(line):
                examples.append(("\n".join(before), "\n".join(block), True))
                before, block = [], None
            else:
                block.append(line)
        elif in_other_code:
            in_other_code = not FENCE.match(line)
            before.append(line)
        elif JSON_FENCE.match(line):
            block = []
        else:
            in_other_code = bool(FENCE.match(line))
            before.append(line)
    if block is not None:
        examples.append(("\n".join(before), "\n".join(block), False))
    return examples


@cache
def load_model():
    """Devuelve (AssistantOutput, None), o (None, qué impide validar los ejemplos)."""
    try:
        model = importlib.import_module("output_model").AssistantOutput
    except Exception as error:
        return None, f"no pude usar trabajo/output_model.py ({type(error).__name__}: {error})"
    missing = [name for name in FIELDS if name not in getattr(model, "model_fields", {})]
    if missing:
        return None, f"AssistantOutput todavía no tiene sus cinco campos (le faltan: {', '.join(missing)}). Termina primero el modelo (GUIA.md, paso 4)"
    return model, None


def describe(error):
    parts = []
    for item in error.errors():
        field = ".".join(str(part) for part in item["loc"])
        if item["type"] == "value_error":
            detail = item["msg"].removeprefix("Value error, ").rstrip(".")
        else:
            detail = ERROR_TYPES.get(item["type"], item["type"])
        parts.append(f"{field}: {detail}" if field else detail)
    return "; ".join(parts)


def test_has_its_five_sections_with_text():
    sections = split_sections(read_instructions())
    missing = [title for title in SECTIONS if normalize(title) not in sections]
    empty = [title for title in SECTIONS if not sections.get(normalize(title), "x").strip()]
    problems = []
    if missing:
        problems.append(
            "Faltan estos títulos: " + ", ".join(f"«## {title}»" for title in missing) + ". Escríbelos tal cual, con dos #."
        )
    if empty:
        problems.append(
            "Estas secciones no tienen texto tuyo: "
            + ", ".join(f"«## {title}»" for title in empty)
            + ". Escribe debajo de cada título, fuera de los comentarios <!-- -->. "
            "Si ya escribiste y no se cuenta, revisa que cada <!-- cierre con --> y que los títulos "
            "dentro de una sección vayan con ### (tres #)."
        )
    if problems:
        fail(f"{SHOWN_PATH}:\n" + "\n".join(f"- {problem}" for problem in problems) + f"\nVer {GUIDE}.")


def test_limits_has_three_bullets_or_more():
    bullets = [line for line in lines_outside_code(section("Límites")) if BULLET.match(line)]
    if len(bullets) < 3:
        fail(
            f"La sección «## Límites» tiene {count(len(bullets), 'viñeta', 'viñetas')} y necesita 3 o más: una por cosa que el asistente "
            "nunca hace, cada una en su línea y empezando con «- ». Empieza por la regla 9 de "
            f"expediente/politica-de-reembolsos.md ({GUIDE})."
        )


def test_output_format_names_the_five_fields():
    text = section("Formato de salida")
    missing = [name for name in FIELDS if not re.search(rf"(?<![A-Za-z0-9_]){name}(?![A-Za-z0-9_])", text)]
    if missing:
        fail(
            f"La sección «## Formato de salida» no nombra estos campos: {', '.join(missing)}. "
            f"Escribe cada uno tal como va en el JSON y di qué lleva ({GUIDE})."
        )


def test_examples_have_a_request_and_valid_json():
    examples = find_examples(section("Ejemplos"))
    model, model_problem = load_model()
    problems = []
    if len(examples) < 2:
        problems.append(f"Hay {count(len(examples), 'bloque', 'bloques')} ```json y se necesitan 2 o más: un bloque por ejemplo.")
        outside = len(find_examples(read_instructions())) - len(examples)
        if outside:
            problems.append(
                f"Fuera de «## Ejemplos» hay {count(outside, 'bloque', 'bloques')} ```json, y no cuentan. Si son ejemplos, "
                "el título de cada uno va con ### (tres #), no con ## (dos): así queda dentro de «## Ejemplos»."
            )
    for number, (before, block, closed) in enumerate(examples, start=1):
        request = " ".join(
            line.strip() for line in before.split("\n") if line.strip() and not HEADING.match(line)
        )
        if len(request) < MIN_REQUEST_CHARS:
            problems.append(
                f"Ejemplo {number}: antes de su bloque ```json escribe la solicitud: sus datos y lo que escribió el cliente."
            )
        if not closed:
            problems.append(f"Ejemplo {number}: su bloque ```json no se cierra. Agrega una línea con ``` al final.")
            continue
        try:
            data = json.loads(block)
        except json.JSONDecodeError as error:
            problems.append(
                f"Ejemplo {number}: el bloque no es JSON válido (línea {error.lineno} del bloque; Python dice «{error.msg}»). "
                "Revisa comillas dobles, comas y llaves."
            )
            continue
        if model is None:
            continue
        try:
            model.model_validate(data)
        except ValidationError as error:
            problems.append(f"Ejemplo {number}: el JSON no valida con tu AssistantOutput: {describe(error)}.")
        except Exception as error:
            problems.append(f"Ejemplo {number}: AssistantOutput lanzó {type(error).__name__}: {error}.")
    if model_problem and examples:
        problems.append(f"Los ejemplos se validan con tu AssistantOutput, y todavía no se puede: {model_problem}.")
    if problems:
        fail("Problemas en «## Ejemplos»:\n" + "\n".join(f"- {problem}" for problem in problems) + f"\nVer {GUIDE}.")


def test_length_is_between_600_and_6000_characters():
    size = len(read_instructions().strip())
    shown = f"{size:,}".replace(",", ".")
    if size < MIN_CHARS:
        fail(
            f"{SHOWN_PATH} tiene {shown} {'carácter' if size == 1 else 'caracteres'} sin contar los comentarios <!-- -->, y necesita entre 600 y 6.000. "
            "Completa las secciones."
        )
    if size > MAX_CHARS:
        fail(
            f"{SHOWN_PATH} tiene {shown} caracteres sin contar los comentarios <!-- -->, y el máximo es 6.000. "
            "Recorta: cada carácter se envía al modelo en cada solicitud y cuesta tokens."
        )
