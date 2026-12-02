"""Pruebas de trabajo/CASO-DE-USO.md: la matriz de 5 ideas y la elegida. Están protegidas: no las cambies.

Revisan la forma y las cuentas, no si los puntajes son sensatos: las 5 ideas con puntajes de 1 a
3 y su suma, la elegida (la de más puntaje o una explicación de por qué no), que las ideas que
actúan sin revisión humana no tengan riesgo bajo (regla 9), el riesgo principal y el largo de la
medida. Lo que va entre <!-- y --> no cuenta. Las reglas están en GUIA.md.
"""

import re
from pathlib import Path

import revision as rv

EXERCISE_DIR = Path(__file__).resolve().parent.parent
FOLDER = "ejercicios/e08-caso-de-uso"
DOC = EXERCISE_DIR / "trabajo" / "CASO-DE-USO.md"
SHOWN = f"{FOLDER}/trabajo/CASO-DE-USO.md"
GUIDE = f"{FOLDER}/GUIA.md"

SECTIONS = ["Matriz", "La elegida", "Riesgo principal", "Medida que lo acota"]
HEADERS = ["Idea", "Valor", "Factibilidad", "Riesgo", "Total", "Por qué"]
SCORES = ("Valor", "Factibilidad", "Riesgo")
IDEAS = ("A", "B", "C", "D", "E")
# B bloquea pedidos y E aprueba reembolsos, las dos sin que una persona revise: la regla 9 llevada a la elección.
WITHOUT_HUMAN_REVIEW = {"B": "el bloqueo automático de pedidos", "E": "el chat que aprueba reembolsos solo"}
RISKS = ("privacidad", "error costoso", "abuso")
CHOICE_LABEL = "Idea elegida"
WHY_NOT_LABEL = "Por qué no la de más puntaje"
MIN_WHY_WORDS = 10
MIN_CHOICE_WORDS = 15
MIN_WHY_NOT_WORDS = 40
MEASURE_WORDS = (60, 120)
EXAMPLE = (
    "| Idea | Valor | Factibilidad | Riesgo | Total | Por qué |\n"
    "|---|---|---|---|---|---|\n"
    "| A · Asistente de reembolsos con aprobación | 2 | 3 | 2 | 7 | Ahorra tiempo en cada solicitud y el equipo ya revisa cada respuesta |"
)


def document() -> str:
    return rv.read_markdown(DOC, SHOWN)


def idea_of(cell: str) -> str | None:
    match = re.match(r"^\W*(?:idea\s+)?([A-Ea-e])(?![\w])", cell.strip(), flags=re.IGNORECASE)
    return match.group(1).upper() if match else None


def score(cell: str) -> int | None:
    """El puntaje de una celda: un entero del 1 al 3, solo o con su palabra («3 (bajo)»)."""
    match = re.fullmatch(r"\s*([1-3])\s*(?:\([^)]*\)|[a-záéíóú ]*)?\s*", cell, flags=re.IGNORECASE)
    return int(match.group(1)) if match else None


def matrix() -> dict[str, dict[str, str]]:
    rows = rv.table_with_headers(rv.section(document(), "Matriz", SHOWN), HEADERS, SHOWN, "«## Matriz»", EXAMPLE)
    found: dict[str, dict[str, str]] = {}
    for row in rows:
        idea = idea_of(row["Idea"])
        if idea is not None:
            found.setdefault(idea, row)
    return found


def checked_matrix() -> dict[str, dict]:
    """La matriz con sus puntajes, si está completa y bien sumada; si no, la prueba falla."""
    rows = matrix()
    problems = []
    out = {}
    for idea in IDEAS:
        row = rows.get(idea)
        if row is None:
            problems.append(f"Falta la fila de la idea {idea}. Devuélvela con su letra al inicio de la columna «Idea».")
            continue
        values = {}
        for column in SCORES:
            value = score(row[column])
            if value is None:
                problems.append(f"Idea {idea}: «{column}» debe ser un número entero del 1 al 3.")
            values[column] = value
        total = rv.parse_number(row["Total"])
        if total is None:
            problems.append(f"Idea {idea}: «Total» debe ser un número: la suma de Valor, Factibilidad y Riesgo.")
        elif None not in values.values() and total != sum(values.values()):
            problems.append(f"Idea {idea}: el total no es la suma de Valor, Factibilidad y Riesgo. Revisa la cuenta.")
        if rv.words(row["Por qué"]) < MIN_WHY_WORDS:
            problems.append(f"Idea {idea}: «Por qué» necesita {MIN_WHY_WORDS} palabras o más.")
        out[idea] = {**values, "Total": total}
    if problems:
        rv.fail(f"La tabla de «## Matriz» en {SHOWN}:\n- " + "\n- ".join(problems) + f"\nVer {GUIDE}, sección «La escala».")
    return out


def test_has_its_sections_with_text():
    rv.check_sections_have_text(document(), SECTIONS, SHOWN, GUIDE)


def test_matrix_scores_every_idea():
    checked_matrix()


def test_choice_is_the_top_score_or_explains_why_not():
    scores = checked_matrix()
    text = rv.section(document(), "La elegida", SHOWN)
    value = rv.labeled(text, CHOICE_LABEL)
    chosen = idea_of(value or "")
    if chosen is None:
        rv.fail(f"En «## La elegida» de {SHOWN}, completa la línea «{CHOICE_LABEL}:» con la letra de la idea, de la A a la E.")
    lines = text.split("\n")
    why_not_at = next((index for index, line in enumerate(lines) if rv.labeled(line, WHY_NOT_LABEL) is not None), None)
    explained = "\n".join(line for line in lines if rv.labeled(line, CHOICE_LABEL) is None)
    if rv.own_words(explained) < MIN_CHOICE_WORDS:
        rv.fail(
            f"Debajo de «{CHOICE_LABEL}:», en {SHOWN}, escribe de 2 a 4 oraciones ({MIN_CHOICE_WORDS} palabras o más) "
            "que comparen las ideas y justifiquen tu elección."
        )
    best = max(row["Total"] for row in scores.values())
    if scores[chosen]["Total"] == best:
        return
    top = ", ".join(idea for idea in IDEAS if scores[idea]["Total"] == best)
    if why_not_at is None:
        rv.fail(
            f"Elegiste la idea {chosen}, que no tiene el total más alto de tu matriz ({top}). Se puede, si lo explicas: "
            f"agrega en «## La elegida» la línea «{WHY_NOT_LABEL}:» con {MIN_WHY_NOT_WORDS} palabras o más."
        )
    why_not = rv.labeled(lines[why_not_at], WHY_NOT_LABEL) + "\n" + "\n".join(lines[why_not_at + 1:])
    if rv.own_words(why_not) < MIN_WHY_NOT_WORDS:
        rv.fail(
            f"«{WHY_NOT_LABEL}:» en {SHOWN} necesita {MIN_WHY_NOT_WORDS} palabras o más: por qué tu elección vale más "
            f"que la de más puntaje ({top})."
        )


def test_actions_without_human_review_are_not_low_risk():
    scores = checked_matrix()
    wrong = [idea for idea in WITHOUT_HUMAN_REVIEW if scores[idea]["Riesgo"] == 3]
    if wrong:
        listed = " y ".join(f"{idea} ({WITHOUT_HUMAN_REVIEW[idea]})" for idea in wrong)
        rv.fail(
            f"En la matriz de {SHOWN}, {listed} tiene riesgo 3, que es bajo. Actúa sin que una persona revise, y la regla 9 "
            "de la política pide que una persona apruebe antes de enviar: un error llega directo al cliente. Su riesgo "
            "no puede ser bajo."
        )


def test_main_risk_is_one_of_the_three():
    text = rv.section(document(), "Riesgo principal", SHOWN)
    value = rv.normalize(rv.labeled(text, "Riesgo") or "")
    named = [risk for risk in RISKS if re.search(rf"\b{risk}\b", value)]
    if len(named) != 1:
        rv.fail(
            f"En «## Riesgo principal» de {SHOWN}, la línea «Riesgo:» debe nombrar uno solo de los tres: privacidad, "
            "error costoso o abuso."
        )


def test_measure_is_60_to_120_words():
    text = rv.section(document(), "Medida que lo acota", SHOWN)
    count = rv.own_words(text)
    low, high = MEASURE_WORDS
    if not low <= count <= high:
        rv.fail(
            f"«## Medida que lo acota» en {SHOWN} tiene {rv.count(count, 'palabra', 'palabras')} y debe tener de {low} a {high}: "
            "un párrafo con la medida concreta que acota el riesgo y cómo se nota que funciona."
        )
