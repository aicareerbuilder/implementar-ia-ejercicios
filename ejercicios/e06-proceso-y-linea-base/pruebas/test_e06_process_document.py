"""Pruebas de trabajo/PROCESO.md: el proceso de reembolsos y su línea base. Están protegidas: no las cambies.

Revisan la forma y las cuentas, no la calidad: las cinco secciones, cada paso del registro en la
tabla con su rol y su promedio, la línea base y el paso con más minutos, que se recalculan con
datos/registro-de-tiempos.csv, y las 3 preguntas con lo que buscan destapar. Lo que va entre
<!-- y --> no cuenta. Las reglas están en GUIA.md.
"""

import csv
import re
from dataclasses import dataclass
from functools import cache
from pathlib import Path

import revision as rv

EXERCISE_DIR = Path(__file__).resolve().parent.parent
FOLDER = "ejercicios/e06-proceso-y-linea-base"
DOC = EXERCISE_DIR / "trabajo" / "PROCESO.md"
SHOWN = f"{FOLDER}/trabajo/PROCESO.md"
LOG = EXERCISE_DIR / "datos" / "registro-de-tiempos.csv"
LOG_SHOWN = f"{FOLDER}/datos/registro-de-tiempos.csv"
GUIDE = f"{FOLDER}/GUIA.md"

SECTIONS = ["Proceso actual", "Línea base", "Dónde se pierde el tiempo", "Preguntas de entrevista", "Supuestos"]
PROCESS_HEADERS = ["Paso", "Quién", "Qué hace", "Minutos"]
BASELINE_HEADERS = ["Indicador", "Valor", "Cómo lo calculé"]
INDICATORS = ("Volumen semanal", "Minutos por caso", "Tasa de error")
BOTTLENECK_LABEL = "Paso con más minutos en total"
REASON_LABEL = "Qué busca destapar"
WEEKS = 2
STEP_TOLERANCE = 0.5
QUESTIONS = 3
MIN_REASON_WORDS = 5
MIN_BOTTLENECK_WORDS = 12
# El nombre que sale en el caso. En un documento para el cliente va el rol, no la persona.
PEOPLE = ("dana",)

PROCESS_EXAMPLE = (
    "| Paso | Quién | Qué hace | Minutos |\n"
    "|---|---|---|---|\n"
    "| Registrar la llamada | agente de soporte | Anota quién llamó y por qué | 2,4 |"
)
BASELINE_EXAMPLE = (
    "| Indicador | Valor | Cómo lo calculé |\n"
    "|---|---|---|\n"
    "| Volumen semanal | 51 | 102 casos distintos ÷ 2 semanas |"
)


@dataclass
class Step:
    name: str
    role: str
    minutes: list[int]

    @property
    def average(self) -> float:
        return sum(self.minutes) / len(self.minutes)

    @property
    def total(self) -> int:
        return sum(self.minutes)


@dataclass
class Log:
    rows: int
    cases: int
    total_minutes: int
    error_cases: int
    error_rows: int
    steps: dict[str, Step]


@cache
def read_log() -> Log | str:
    """El registro con sus cuentas, o un texto con el problema si no se puede leer."""
    try:
        with LOG.open(encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))
        steps: dict[str, Step] = {}
        for row in rows:
            step = steps.setdefault(row["paso"], Step(row["paso"], row["rol"], []))
            step.minutes.append(int(row["minutos"]))
        cases = {row["caso"] for row in rows}
        with_error = [row for row in rows if row["error"] == "sí"]
        return Log(
            rows=len(rows),
            cases=len(cases),
            total_minutes=sum(int(row["minutos"]) for row in rows),
            error_cases=len({row["caso"] for row in with_error}),
            error_rows=len(with_error),
            steps=steps,
        )
    except (OSError, ValueError, KeyError) as error:
        return f"No pude leer {LOG_SHOWN} ({type(error).__name__}: {error})."


def log() -> Log:
    found = read_log()
    if isinstance(found, str):
        rv.fail(f"{found} Ese archivo está protegido. Devuélvelo con: git checkout origin/main -- {LOG_SHOWN}")
    return found


def document() -> str:
    return rv.read_markdown(DOC, SHOWN)


def step_key(text: str) -> str:
    """El nombre de un paso para compararlo: sin numeración, sin punto final y normalizado."""
    text = re.sub(r"^\s*\d+[.)-]?\s+", "", text or "")
    return rv.normalize(text).rstrip(".:;")


def process_rows() -> dict[str, dict[str, str]]:
    """Las filas de «Proceso actual» por paso del registro. Las filas de pasos que no están en el registro no cuentan."""
    rows = rv.table_with_headers(rv.section(document(), "Proceso actual", SHOWN), PROCESS_HEADERS, SHOWN, "«## Proceso actual»", PROCESS_EXAMPLE)
    by_key = {step_key(name): name for name in log().steps}
    found: dict[str, dict[str, str]] = {}
    for row in rows:
        name = by_key.get(step_key(row["Paso"]))
        if name is not None and name not in found:
            found[name] = row
    return found


def test_has_its_sections_with_text():
    rv.check_sections_have_text(document(), SECTIONS, SHOWN, GUIDE)


def test_process_table_lists_every_step_of_the_log():
    steps = log().steps
    found = process_rows()
    problems = []
    missing = [name for name in steps if name not in found]
    if not found:
        problems.append(
            f"La tabla todavía no tiene los pasos del registro. La columna «paso» trae {len(steps)} pasos distintos: "
            "cada uno va en su fila, con el nombre tal cual."
        )
    elif missing:
        problems.append(
            f"Faltan {rv.count(len(missing), 'paso', 'pasos')} del registro: " + ", ".join(f"«{name}»" for name in missing)
            + ". Cada paso de la columna «paso» va en su fila, con el nombre tal cual. Hay pasos que no pasan en "
            "todos los casos: búscalos también."
        )
    for name, row in found.items():
        who = rv.normalize(row["Quién"])
        if any(re.search(rf"\b{person}\b", who) for person in PEOPLE):
            problems.append(
                f"«{name}»: en «Quién» va el rol, no el nombre de una persona. Un documento para el cliente nombra roles: "
                "así sigue sirviendo cuando el equipo cambia."
            )
        elif rv.normalize(steps[name].role) not in who:
            problems.append(f"«{name}»: en «Quién» va el rol que dice el registro en la columna «rol» para ese paso.")
        if rv.words(row["Qué hace"]) < 3:
            problems.append(f"«{name}»: en «Qué hace» escribe con tus palabras, en una línea, qué se hace en ese paso.")
    if problems:
        rv.fail(f"La tabla de «## Proceso actual» en {SHOWN}:\n" + "\n".join(f"- {p}" for p in problems) + f"\nVer {GUIDE}, sección «El documento».")


def test_step_minutes_match_the_log():
    data = log()
    found = process_rows()
    if not found:
        rv.fail(f"La tabla de «## Proceso actual» en {SHOWN} todavía no tiene los pasos del registro. Empieza por ahí (ver {GUIDE}).")
    problems = []
    for name, row in found.items():
        step = data.steps[name]
        value = rv.parse_number(row["Minutos"])
        if value is None:
            problems.append(f"«{name}»: la columna «Minutos» no tiene un número. Escribe el promedio de ese paso, por ejemplo 3,5.")
            continue
        if abs(value - step.average) <= STEP_TOLERANCE:
            continue
        hint = "El promedio de un paso es la suma de los minutos de sus filas ÷ cuántas filas tiene ese paso."
        if rv.close_to(value, step.total, absolute=0.5):
            hint = "Ese número parece la suma de sus minutos. En esta tabla va el promedio: la suma ÷ cuántas filas tiene ese paso."
        elif len(step.minutes) != data.cases and abs(value - step.total / data.cases) <= STEP_TOLERANCE:
            hint = (
                "Parece que dividiste entre todos los casos. Ese paso no pasa en todos: divide la suma de sus minutos "
                "entre las filas de ese paso."
            )
        problems.append(f"«{name}»: {rv.shown_number(value)} minutos no es el promedio del registro (se acepta una diferencia de 0,5). {hint}")
    if problems:
        rv.fail(f"La columna «Minutos» de «## Proceso actual» en {SHOWN}:\n" + "\n".join(f"- {p}" for p in problems))


def test_baseline_numbers_match_the_log():
    data = log()
    rows = rv.table_with_headers(rv.section(document(), "Línea base", SHOWN), BASELINE_HEADERS, SHOWN, "«## Línea base»", BASELINE_EXAMPLE)
    by_indicator = {rv.normalize(row["Indicador"]): row for row in rows}
    problems = []
    values = {}
    for indicator in INDICATORS:
        row = by_indicator.get(rv.normalize(indicator))
        if row is None:
            problems.append(f"Falta la fila «{indicator}». Devuélvela con ese nombre en la columna «Indicador».")
            continue
        value = rv.parse_number(row["Valor"])
        if value is None:
            problems.append(f"«{indicator}»: la columna «Valor» no tiene un número.")
            continue
        if rv.words(row["Cómo lo calculé"]) < 2:
            problems.append(f"«{indicator}»: en «Cómo lo calculé» escribe la cuenta que hiciste, por ejemplo «102 casos ÷ 2 semanas».")
        values[indicator] = (value, row["Valor"])

    if "Volumen semanal" in values:
        value, _ = values["Volumen semanal"]
        expected = data.cases / WEEKS
        if not rv.close_to(value, expected):
            hint = "El volumen semanal es cuántos casos distintos hay en el registro ÷ 2 semanas."
            if rv.close_to(value, data.cases):
                hint = "Ese número parece el de las dos semanas juntas: divide entre 2."
            elif rv.close_to(value, data.rows / WEEKS) or rv.close_to(value, data.rows):
                hint = "Parece que contaste filas. Cada caso tiene varias filas, una por paso: cuenta los casos distintos de la columna «caso»."
            problems.append(f"«Volumen semanal»: {rv.shown_number(value)} no sale del registro. {hint}")

    if "Minutos por caso" in values:
        value, _ = values["Minutos por caso"]
        expected = data.total_minutes / data.cases
        if not rv.close_to(value, expected):
            hint = "Los minutos por caso son todos los minutos del registro ÷ los casos distintos."
            if rv.close_to(value, data.total_minutes / data.rows):
                hint = "Parece que dividiste entre las filas. Divide la suma de todos los minutos entre los casos distintos."
            elif rv.close_to(value, sum(step.average for step in data.steps.values())):
                hint = (
                    "Parece la suma de los promedios de los pasos. Así cuentan de más los pasos que no pasan en todos los "
                    "casos: divide la suma de todos los minutos entre los casos distintos."
                )
            elif rv.close_to(value, data.total_minutes):
                hint = "Ese número parece la suma de todos los minutos: falta dividirla entre los casos distintos."
            problems.append(f"«Minutos por caso»: {rv.shown_number(value)} no sale del registro. {hint}")

    if "Tasa de error" in values:
        value, raw = values["Tasa de error"]
        percent = value if ("%" in raw or value > 1) else value * 100
        expected = 100 * data.error_cases / data.cases
        if not rv.close_to(percent, expected):
            hint = "La tasa de error es los casos con al menos un «sí» en la columna «error» ÷ los casos distintos × 100."
            if rv.close_to(percent, 100 * data.error_rows / data.cases):
                hint = "Parece que contaste filas con error. Un caso con dos errores cuenta una vez: cuenta los casos distintos con algún «sí»."
            elif rv.close_to(percent, 100 * data.error_rows / data.rows) or rv.close_to(percent, 100 * data.error_cases / data.rows):
                hint = "Parece que dividiste entre las filas. Divide entre los casos distintos."
            problems.append(f"«Tasa de error»: {rv.shown_number(percent)} % no sale del registro. {hint}")

    if problems:
        rv.fail(f"La tabla de «## Línea base» en {SHOWN} (se acepta una diferencia de 1 %):\n" + "\n".join(f"- {p}" for p in problems) + f"\nVer {GUIDE}, sección «Las cuentas».")


def test_bottleneck_is_the_slowest_step():
    data = log()
    text = rv.section(document(), "Dónde se pierde el tiempo", SHOWN)
    named = rv.labeled(text, BOTTLENECK_LABEL)
    if not named:
        rv.fail(
            f"En «## Dónde se pierde el tiempo» de {SHOWN}, completa la línea «{BOTTLENECK_LABEL}:» con el nombre del paso "
            "y sus minutos en total en las dos semanas, por ejemplo: «Registrar la llamada (212 minutos)»."
        )
    slowest = max(data.steps.values(), key=lambda step: step.total)
    mentioned = [step for step in data.steps.values() if step_key(step.name) in rv.normalize(named)]
    if len(mentioned) != 1:
        rv.fail(
            f"La línea «{BOTTLENECK_LABEL}:» de {SHOWN} debe nombrar un solo paso del registro, tal como está en la columna "
            f"«paso». Nombra {rv.count(len(mentioned), 'paso', 'pasos')}."
        )
    if mentioned[0].name != slowest.name:
        hint = "Suma los minutos de todas las filas de cada paso y quédate con el de la suma más alta."
        if mentioned[0].name == max(data.steps.values(), key=lambda step: step.average).name:
            hint = (
                "Ese es el paso más lento por caso, pero pasa pocas veces. El que más tiempo se lleva es el de más minutos "
                "sumando todas sus filas: un paso corto que pasa siempre puede sumar más."
            )
        rv.fail(f"«{mentioned[0].name}» no es el paso con más minutos en total en el registro. {hint}")
    if not any(rv.close_to(number, slowest.total) for number in rv.numbers_in(named)):
        rv.fail(
            f"La línea «{BOTTLENECK_LABEL}:» nombra el paso correcto. Agrégale sus minutos en total en las dos semanas "
            "(la suma de todas sus filas), por ejemplo: «… (212 minutos)»."
        )
    rest = "\n".join(line for line in text.split("\n") if rv.normalize(BOTTLENECK_LABEL) not in rv.normalize(line))
    if rv.own_words(rest) < MIN_BOTTLENECK_WORDS:
        rv.fail(
            f"Debajo de «{BOTTLENECK_LABEL}:», en {SHOWN}, escribe dos o tres oraciones ({MIN_BOTTLENECK_WORDS} palabras o más): "
            "por qué ese paso se lleva el tiempo y qué harías con él."
        )


def test_three_interview_questions_with_their_reason():
    text = rv.section(document(), "Preguntas de entrevista", SHOWN)
    lines = [line for line in rv.lines_outside_code(text) if line.strip()]
    reason_key = rv.normalize(REASON_LABEL)
    questions: list[tuple[str, str | None]] = []
    for line in lines:
        bare = rv.LIST_MARK.sub("", line.strip()).replace("**", "").strip()
        if rv.normalize(bare).startswith(reason_key):
            if questions and questions[-1][1] is None:
                questions[-1] = (questions[-1][0], bare.partition(":")[2].strip())
            continue
        if re.search(r"\?[\s»”\"'*_]*$", bare):
            questions.append((bare, None))
    problems = []
    if len(questions) != QUESTIONS:
        problems.append(
            f"Encontré {rv.count(len(questions), 'pregunta', 'preguntas')} y se piden {QUESTIONS}: cada una en su línea "
            "y terminada en «?»."
        )
    for number, (question, reason) in enumerate(questions, start=1):
        if rv.words(question) < 4:
            problems.append(f"La pregunta {number} es muy corta: escríbela completa, como se la harías al equipo.")
        if reason is None:
            problems.append(f"Debajo de la pregunta {number} falta su línea «{REASON_LABEL}: …».")
        elif rv.words(reason) < MIN_REASON_WORDS:
            problems.append(f"La línea «{REASON_LABEL}:» de la pregunta {number} necesita {MIN_REASON_WORDS} palabras o más: qué problema del proceso quiere destapar.")
    if problems:
        rv.fail(f"«## Preguntas de entrevista» en {SHOWN}:\n" + "\n".join(f"- {p}" for p in problems) + f"\nVer {GUIDE}, sección «El documento».")


def test_no_personal_data():
    rv.check_no_personal_data(EXERCISE_DIR / "trabajo", f"{FOLDER}/trabajo")
