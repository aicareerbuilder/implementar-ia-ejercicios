"""Ayudas comunes para revisar los documentos de los ejercicios. Está protegido: no lo cambies.

Las usan las pruebas de los ejercicios de tipo documento. Leen un Markdown por sus títulos
de nivel 2 (##), sus tablas y sus líneas con etiqueta («Idea elegida: A»), sin contar lo que
va entre <!-- y -->. Cuando algo falta, la prueba falla con un mensaje en español que dice
qué falta, en qué archivo y cómo arreglarlo.

Revisan la forma y las cuentas, no la calidad: que un documento pase no dice que esté bien
pensado.
"""

from __future__ import annotations

import re
import sys
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import NoReturn

import pytest

COMMENT = re.compile(r"<!--.*?(?:-->|\Z)", re.S)
FENCE = re.compile(r"^\s*(```|~~~)")
HEADING = re.compile(r"^ {0,3}(#{1,6})(?:[ \t]+(.*?))?[ \t]*$")
LIST_MARK = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+")
EMAIL = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)*\.[A-Za-z]{2,}")
# Un teléfono: dígitos separados a lo más por un espacio, un guion o paréntesis; cuenta si
# suma 10 dígitos o más, o 8 o más con el «+» del país adelante. Las fechas AAAA-MM-DD no cuentan.
PHONE = re.compile(r"(?<![\w.,/])\+?\(?\d(?:\)?[ \-]?\(?\d)+(?![\w/]|[.,]\d)")
ISO_DATE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")


def use_utf8_output() -> None:
    # En Windows, con la salida redirigida (por ejemplo en Git Bash), Python escribe en
    # cp1252 y las tildes de los mensajes salen rotas. Los mensajes salen siempre en UTF-8.
    for stream in (sys.stdout, sys.stderr, sys.__stdout__, sys.__stderr__):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def fail(message: str) -> NoReturn:
    # Sin traza de Python: el mensaje dice todo lo que hace falta.
    pytest.fail(message, pytrace=False)


def count(number: int, singular: str, plural: str) -> str:
    """El número con la palabra que concuerda: «1 fila», «2 filas»."""
    return f"{number} {singular if number == 1 else plural}"


def shown_number(value: float) -> str:
    """Un número como se escribe en español: 19,7 o 43."""
    text = f"{value:.2f}".rstrip("0").rstrip(".")
    return text.replace(".", ",")


def normalize(text: str) -> str:
    """Minúsculas, sin tildes, sin el formato de Markdown (** ` _) y con espacios simples."""
    text = unicodedata.normalize("NFKD", text or "")
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = text.replace("\\", "").replace("`", "").replace("*", "").replace("_", " ")
    return " ".join(text.casefold().split())


def words(text: str) -> int:
    """Las palabras de un texto: lo que tiene al menos una letra o un número."""
    return sum(1 for token in text.split() if re.search(r"[^\W_]", token))


def read_markdown(path: Path, shown: str) -> str:
    """El texto del archivo sin los comentarios <!-- -->. Falla con un mensaje claro si no se puede leer."""
    restore = f"git checkout origin/main -- {shown}"
    if not path.is_file():
        fail(f"No encontré {shown}. Si lo borraste, devuélvelo con: {restore}")
    try:
        # utf-8-sig: el Bloc de notas y PowerShell 5.1 pueden guardar el UTF-8 con BOM.
        text = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    except UnicodeDecodeError:
        text = None
    if text is None:
        fail(f"{shown} no está guardado en UTF-8. Guárdalo con esa codificación desde tu editor.")
    last_open = text.rfind("<!--")
    if last_open != -1 and "-->" not in text[last_open + 4:]:
        line = text.count("\n", 0, last_open) + 1
        fail(
            f"{shown}, línea {line}: un comentario abre con <!-- y no cierra con -->. Todo lo que viene "
            "después cuenta como comentario y no se lee. Ciérralo con -->."
        )
    # Cada comentario deja sus saltos de línea: así los números de línea no cambian.
    return COMMENT.sub(lambda m: "\n" * m.group(0).count("\n"), text)


def split_sections(text: str) -> dict[str, str]:
    """{título normalizado: texto} de cada sección de nivel 2 (##). Los ### quedan dentro de su sección."""
    sections: dict[str, list[str]] = {}
    current = None
    in_code = False
    for line in text.split("\n"):
        if FENCE.match(line):
            in_code = not in_code
        elif not in_code:
            heading = HEADING.match(line)
            if heading and len(heading.group(1)) <= 2:
                title = re.sub(r"(?:^|[ \t]+)#+$", "", heading.group(2) or "")
                current = normalize(title) if len(heading.group(1)) == 2 else None
                if current is not None:
                    sections.setdefault(current, [])
                continue
        if current is not None:
            sections[current].append(line)
    return {title: "\n".join(lines) for title, lines in sections.items()}


def section(text: str, title: str, shown: str) -> str:
    """El texto de la sección «## título». Falla si no está."""
    found = split_sections(text).get(normalize(title))
    if found is None:
        fail(f"Falta la sección «## {title}» en {shown}. Escribe el título tal cual, con dos #, como en el archivo de arranque.")
    return found


def own_words(text: str) -> int:
    """Las palabras que escribió la persona: sin los encabezados de las tablas, sin las filas que solo
    traen su primera columna y sin las líneas «Etiqueta:» que siguen vacías, como vienen en el arranque."""
    lines = lines_outside_code(text)
    total = 0
    for index, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith("|"):
            if is_separator(line) or (index + 1 < len(lines) and is_separator(lines[index + 1])):
                continue
            cells = split_row(line)
            if len(cells) > 1 and not any(cells[1:]):
                continue
            total += words(line)
            continue
        bare = LIST_MARK.sub("", stripped).replace("**", "").strip()
        if re.fullmatch(r"[^:]{1,80}:", bare):
            continue
        total += words(line)
    return total


def missing_or_empty_sections(text: str, titles: list[str], min_words: int = 3) -> tuple[list[str], list[str]]:
    """(títulos que faltan, títulos sin texto propio) entre los pedidos."""
    sections = split_sections(text)
    missing = [title for title in titles if normalize(title) not in sections]
    empty = [title for title in titles if normalize(title) in sections and own_words(sections[normalize(title)]) < min_words]
    return missing, empty


def check_sections_have_text(text: str, titles: list[str], shown: str, guide: str, min_words: int = 3) -> None:
    missing, empty = missing_or_empty_sections(text, titles, min_words)
    problems = []
    if missing:
        problems.append("Faltan estos títulos: " + ", ".join(f"«## {title}»" for title in missing) + ". Escríbelos tal cual, con dos #.")
    if empty:
        problems.append(
            "Estas secciones no tienen texto tuyo: " + ", ".join(f"«## {title}»" for title in empty)
            + ". Escribe debajo de cada título, fuera de los comentarios <!-- -->. Si ya escribiste y no se cuenta, "
            "revisa que cada <!-- cierre con --> y que los títulos dentro de una sección vayan con ### (tres #)."
        )
    if problems:
        fail(f"{shown}:\n" + "\n".join(f"- {problem}" for problem in problems) + f"\nVer {guide}.")


def lines_outside_code(text: str) -> list[str]:
    out = []
    in_code = False
    for line in text.split("\n"):
        if FENCE.match(line):
            in_code = not in_code
        elif not in_code:
            out.append(line)
    return out


# ---------- tablas ----------


@dataclass
class Table:
    headers: list[str]
    rows: list[list[str]]


def split_row(line: str) -> list[str]:
    cells = re.split(r"(?<!\\)\|", line.strip())
    if cells and cells[0].strip() == "":
        cells = cells[1:]
    if cells and cells[-1].strip() == "":
        cells = cells[:-1]
    return [cell.replace("\\|", "|").strip() for cell in cells]


def is_separator(line: str) -> bool:
    cells = split_row(line)
    return bool(cells) and all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells)


def tables(text: str) -> list[Table]:
    """Las tablas de Markdown del texto, fuera de los bloques de código. Las filas vacías no cuentan."""
    found = []
    lines = lines_outside_code(text)
    index = 0
    while index < len(lines):
        if lines[index].lstrip().startswith("|") and index + 1 < len(lines) and is_separator(lines[index + 1]):
            headers = split_row(lines[index])
            rows = []
            index += 2
            while index < len(lines) and lines[index].lstrip().startswith("|"):
                row = split_row(lines[index])
                if any(cell for cell in row):
                    rows.append(row)
                index += 1
            found.append(Table(headers, rows))
        else:
            index += 1
    return found


def table_with_headers(text: str, headers: list[str], shown: str, where: str, example: str) -> list[dict[str, str]]:
    """Las filas de la tabla con esos encabezados, como diccionarios. Falla si no está."""
    wanted = [normalize(header) for header in headers]
    for table in tables(text):
        if [normalize(header) for header in table.headers] == wanted:
            return [dict(zip(headers, row + [""] * (len(headers) - len(row)))) for row in table.rows]
    found = tables(text)
    hint = ""
    if found:
        hint = " Encontré una tabla con estos encabezados: " + " | ".join(found[0].headers) + "."
    fail(
        f"No encontré en {where} de {shown} la tabla con los encabezados " + " | ".join(headers) + "." + hint
        + " Deja los encabezados como vienen en el archivo de arranque. Una tabla bien escrita se ve así:\n" + example
    )


# ---------- líneas con etiqueta y números ----------


def labeled(text: str, label: str) -> str | None:
    """Lo que va después de «etiqueta:» en la primera línea que empieza así, o None si no está."""
    wanted = normalize(label)
    for line in lines_outside_code(text):
        bare = LIST_MARK.sub("", line).strip()
        bare = re.sub(r"^>\s*", "", bare)
        if ":" not in bare:
            continue
        head, _, value = bare.partition(":")
        if normalize(head) == wanted:
            return value.replace("**", "").strip()
    return None


NUMBER = re.compile(r"(?<![\w.,])-?(?:\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:[.,]\d+)?)(?![\w])")


def parse_number(text: str) -> float | None:
    """El primer número del texto, escrito como en español (1.698 · 19,7) o con punto decimal (19.7)."""
    match = NUMBER.search((text or "").replace(" ", " "))
    if match is None:
        return None
    token = match.group(0)
    if "," in token:
        token = token.replace(".", "").replace(",", ".")
    elif re.fullmatch(r"-?\d{1,3}(?:\.\d{3})+", token):
        token = token.replace(".", "")
    return float(token)


def numbers_in(text: str) -> list[float]:
    values = []
    for match in NUMBER.finditer((text or "").replace(" ", " ")):
        value = parse_number(match.group(0))
        if value is not None:
            values.append(value)
    return values


def close_to(value: float, expected: float, relative: float = 0.01, absolute: float = 0.0) -> bool:
    return abs(value - expected) <= max(abs(expected) * relative, absolute)


# ---------- JSON ----------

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
    "Extra data": "hay algo de más después del final",
}


def read_json(path: Path, shown: str):
    """El contenido de un archivo JSON. Falla con el error en español y su línea."""
    import json

    if not path.is_file():
        fail(f"No encontré {shown}. Si lo borraste, devuélvelo con: git checkout origin/main -- {shown}")
    problem = None
    try:
        # utf-8-sig: el Bloc de notas y PowerShell 5.1 pueden guardar el UTF-8 con BOM.
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except UnicodeDecodeError:
        problem = f"{shown} no está guardado en UTF-8. Guárdalo con esa codificación desde tu editor."
    except json.JSONDecodeError as error:
        problem = (
            f"{shown} no es JSON válido: {JSON_ERRORS.get(error.msg, error.msg)} (línea {error.lineno}, columna {error.colno}). "
            "Revisa las comillas dobles, las comas entre objetos y que no sobre una coma después del último."
        )
    fail(problem)


# ---------- datos personales ----------


def personal_data(folder: Path, shown_folder: str) -> list[str]:
    """Un texto por cada correo o teléfono que aparece en los archivos de la carpeta."""
    findings = []
    for path in sorted(folder.rglob("*")):
        if not path.is_file() or "__pycache__" in path.parts:
            continue
        try:
            text = path.read_bytes().decode("utf-8", errors="replace")
        except OSError:
            continue
        shown = f"{shown_folder}/{path.relative_to(folder).as_posix()}"
        for number, line in enumerate(text.split("\n"), start=1):
            if EMAIL.search(line):
                findings.append(f"{shown}, línea {number}: un correo")
            for match in PHONE.finditer(ISO_DATE.sub(" ", line)):
                digits = re.sub(r"\D", "", match.group(0))
                if len(digits) >= 10 or (match.group(0).startswith("+") and len(digits) >= 8):
                    findings.append(f"{shown}, línea {number}: algo con forma de teléfono")
                    break
    return findings


def check_no_personal_data(folder: Path, shown_folder: str) -> None:
    findings = personal_data(folder, shown_folder)
    if findings:
        listed = "\n- ".join(findings[:10])
        fail(
            "Tu trabajo trae datos con forma de datos personales. Tu repositorio es público: ni el correo ni el "
            f"teléfono de nadie van ahí, tampoco los de un cliente real.\n- {listed}\n"
            "Quítalos o cámbialos por un rol («agente de soporte»). Si es un número que no es un teléfono, "
            "escríbelo con puntos de miles (1.698) o sepáralo de otra forma."
        )
