"""Pruebas de trabajo/RESULTADOS.md: la tabla y tu análisis (pasos 9 y 10 de GUIA.md)."""

import re
import unicodedata

import pytest

RESULTS_FILE = "ejercicios/e02-casos-de-referencia/trabajo/RESULTADOS.md"
SCORING_COMMAND = "python ejercicios/e02-casos-de-referencia/trabajo/scoring.py"
MIN_ANALYSIS_LINES = 3
MIN_WORDS_PER_LINE = 3
ANALYSIS_HEADING = re.compile(r"^ {0,3}##\s+an[aá]lisis\b", re.IGNORECASE)
TOP_HEADING = re.compile(r"^ {0,3}#{1,2}(?:\s|$)")
SUB_HEADING = re.compile(r"^ {0,3}#{3,6}(?:\s|$)")


def plain(text: str) -> str:
    text = unicodedata.normalize("NFKD", text.lower())
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    # Ignora el formato de Markdown: `id`, **negrita** y guiones bajos escapados.
    return text.replace("\\", "").replace("`", "").replace("*", "")


def read_results(exercise) -> str:
    path = exercise.work_dir / "RESULTADOS.md"
    if not path.is_file():
        pytest.fail(f"No encontré {RESULTS_FILE}. Si lo borraste, devuélvelo con: git checkout origin/main -- {RESULTS_FILE}", pytrace=False)
    try:
        text = path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        text = None
    if text is None:
        pytest.fail(f"{RESULTS_FILE} no está guardado en UTF-8. Guárdalo con esa codificación desde tu editor.", pytrace=False)
    # Lo que va dentro de <!-- --> es ayuda de la plantilla, no texto tuyo.
    return re.sub(r"<!--.*?(?:-->|\Z)", "", text, flags=re.S)


def is_table_line(line: str) -> bool:
    return line.lstrip().startswith("|")


def is_separator(line: str) -> bool:
    cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
    return is_table_line(line) and any(cells) and all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells if cell)


def table_rows(text: str) -> list[str]:
    """Las filas de datos de las tablas de Markdown: sin encabezados ni separadores."""
    lines = text.splitlines()
    rows = []
    for index, line in enumerate(lines):
        if not is_table_line(line) or is_separator(line):
            continue
        if index + 1 < len(lines) and is_separator(lines[index + 1]):
            continue
        rows.append(line)
    return rows


def numbers_in(row: str) -> list[int]:
    return [int(number) for number in re.findall(r"(?<![\w.,])\d+(?![\w.,])", row)]


def has_pair(numbers: list[int], pair: list[int]) -> bool:
    return any(numbers[index:index + 2] == pair for index in range(len(numbers) - 1))


def analysis_lines(text: str) -> list[str] | None:
    """Las líneas con texto propio bajo «## Análisis», o None si no está la sección.

    Las filas de una tabla no cuentan: el análisis es lo que escribes sobre ella."""
    lines = text.splitlines()
    start = next((index for index, line in enumerate(lines) if ANALYSIS_HEADING.match(line)), None)
    if start is None:
        return None
    own = []
    for line in lines[start + 1:]:
        if TOP_HEADING.match(line):
            break
        if SUB_HEADING.match(line) or is_table_line(line):
            continue
        if len(re.findall(r"\w+", line)) >= MIN_WORDS_PER_LINE:
            own.append(line)
    return own


def test_results_table_is_the_one_scoring_prints(exercise):
    cases = exercise.checked_cases()
    rows = [plain(row) for row in table_rows(read_results(exercise))]
    if not rows:
        pytest.fail(
            f"No encontré una tabla en {RESULTS_FILE}. Corre {SCORING_COMMAND} y pega la tabla que imprime "
            "debajo de «## Tabla por categoría» (paso 9 de GUIA.md).",
            pytrace=False,
        )
    names = exercise.category_names

    def rows_of(category):
        return [row for row in rows if plain(category) in row or plain(names[category]) in row]

    used = sorted({case["category"] for case in cases})
    missing = [category for category in used if not rows_of(category)]
    if missing:
        pytest.fail(
            f"A la tabla de {RESULTS_FILE} le faltan filas de estas categorías de tus casos: {', '.join(missing)}. "
            "Vuelve a correr scoring.py y pega la tabla completa (paso 9 de GUIA.md).",
            pytrace=False,
        )

    table = exercise.table(cases, exercise.outputs())
    wrong = []
    for category in used:
        row = table.get(category)
        if row is None:
            continue  # Lo reporta pruebas/test_e02_4_results_table.py.
        expected = [row["cases"], row["passed"]]
        found = [numbers_in(text) for text in rows_of(category)]
        if not any(has_pair(numbers, expected) for numbers in found):
            said = " y ".join(str(number) for number in found[0]) or "ningún número"
            wrong.append(
                f"la fila de {category} dice {said}, y tu build_results_table da {expected[0]} y {expected[1]} "
                "(casos y cuántos pasan)"
            )
    if wrong:
        listed = "\n- ".join(wrong)
        pytest.fail(
            f"La tabla de {RESULTS_FILE} no es la que da tu código:\n- {listed}\n"
            f"Vuelve a correr {SCORING_COMMAND} y pega la tabla que imprime (paso 9 de GUIA.md).",
            pytrace=False,
        )


def test_results_has_an_analysis(exercise):
    lines = analysis_lines(read_results(exercise))
    if lines is None:
        pytest.fail(f"Falta la sección «## Análisis» en {RESULTS_FILE}. Devuelve ese título y escribe debajo (paso 10 de GUIA.md).", pytrace=False)
    if len(lines) < MIN_ANALYSIS_LINES:
        pytest.fail(
            f"La sección «## Análisis» de {RESULTS_FILE} tiene {exercise.count(len(lines), 'línea tuya', 'líneas tuyas')} "
            f"y necesita {MIN_ANALYSIS_LINES} o más, de al menos {MIN_WORDS_PER_LINE} palabras cada una. Escribe fuera del "
            "comentario lo que ves en la tabla: qué falla más, qué encontraron tus casos y qué cambiarías primero. "
            "Las filas de una tabla no cuentan como análisis (paso 10 de GUIA.md).",
            pytrace=False,
        )
