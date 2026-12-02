"""Pruebas de trabajo/reparto.json: quién hace cada tarea (pasos 2 y 3 de GUIA.md). Están protegidas.

Revisan que las 10 tareas de datos/tareas.json tengan quién la hace (regla, modelo o persona),
la regla de la política que lo decide y un motivo. En 8 tareas la política deja claro quién la
hace; en las otras 2 se puede defender más de una respuesta y solo se pide el motivo.
"""

from pathlib import Path

import revision as rv

EXERCISE_DIR = Path(__file__).resolve().parent.parent
FOLDER = "ejercicios/e07-regla-modelo-o-persona"
SPLIT_FILE = f"{FOLDER}/trabajo/reparto.json"
TASKS_FILE = f"{FOLDER}/datos/tareas.json"
GUIDE = f"{FOLDER}/GUIA.md"
FIELDS = ("tarea", "quien", "regla", "por_que")
WHO = ("regla", "modelo", "persona")
MIN_REASON_WORDS = 12

# Las 8 tareas que la política deja claras: quién la hace, las reglas que lo deciden y una pista
# que no da la respuesta. Las otras dos (T05 y T10) se pueden defender de más de una manera.
CLEAR = {
    "T01": ("regla", {1, 2}, "contar días es una cuenta exacta con dos fechas"),
    "T02": ("modelo", {2}, "hay que leer lenguaje libre y entender qué describe el cliente"),
    "T03": ("persona", {9}, "lee la regla 9: quién aprueba antes de enviar"),
    "T04": ("regla", {7}, "comparar un número con un tope es exacto"),
    "T06": ("regla", {6}, "ver si un campo llegó vacío es exacto"),
    "T07": ("modelo", {9}, "es redactar en lenguaje natural, con una persona que aprueba antes de enviar"),
    "T08": ("persona", {3}, "lee la regla 3: quién lo confirma con la transportadora"),
    "T09": ("regla", {2}, "los días ya vienen calculados: solo hay que compararlos con el plazo"),
}


def tasks() -> dict[str, dict]:
    data = rv.read_json(EXERCISE_DIR / "datos" / "tareas.json", TASKS_FILE)
    return {task["id"]: task for task in data}


def split() -> list:
    data = rv.read_json(EXERCISE_DIR / "trabajo" / "reparto.json", SPLIT_FILE)
    if not isinstance(data, list):
        rv.fail(f"{SPLIT_FILE} debe ser una lista: empieza con [ y termina con ], con un objeto por tarea.")
    return data


def label(entry, position: int) -> str:
    task = entry.get("tarea") if isinstance(entry, dict) else None
    return task if isinstance(task, str) and task.strip() else f"El objeto en la posición {position}"


def test_every_task_has_who_and_why():
    known = tasks()
    entries = split()
    problems = []
    seen = []
    for position, entry in enumerate(entries, start=1):
        name = label(entry, position)
        if not isinstance(entry, dict):
            problems.append(f"{name}: no es un objeto JSON. Cada tarea va entre llaves {{ }}.")
            continue
        missing = [field for field in FIELDS if field not in entry]
        extra = sorted(set(entry) - set(FIELDS))
        if missing:
            problems.append(f"{name}: le falta {', '.join(missing)}.")
        if extra:
            problems.append(f"{name}: tiene campos que no van ({', '.join(extra)}). Los campos son {', '.join(FIELDS)}.")
        task = entry.get("tarea")
        if task not in known:
            problems.append(f"{name}: «tarea» debe ser el id de una tarea de {TASKS_FILE}, de T01 a T10.")
        else:
            seen.append(task)
        who = entry.get("quien")
        if who not in WHO:
            problems.append(f"{name}: «quien» debe ser \"regla\", \"modelo\" o \"persona\", en minúsculas y entre comillas.")
        rule = entry.get("regla")
        if type(rule) is not int or not 1 <= rule <= 9:
            problems.append(f"{name}: «regla» debe ser el número de una regla de la política, del 1 al 9, sin comillas.")
        reason = entry.get("por_que")
        if not isinstance(reason, str) or rv.words(reason) < MIN_REASON_WORDS:
            problems.append(f"{name}: «por_que» necesita un motivo de {MIN_REASON_WORDS} palabras o más, entre comillas.")
    repeated = sorted({task for task in seen if seen.count(task) > 1})
    if repeated:
        problems.append(f"Estas tareas están más de una vez: {', '.join(repeated)}. Cada una va una sola vez.")
    absent = [task for task in known if task not in seen]
    if absent:
        problems.append(f"Faltan estas tareas: {', '.join(absent)}.")
    if problems:
        shown = "\n- ".join(problems[:12])
        rv.fail(f"{SPLIT_FILE}:\n- {shown}\nVer {GUIDE}, sección «El reparto».")


def test_clear_tasks_go_where_the_policy_says():
    known = tasks()
    by_task = {entry.get("tarea"): entry for entry in split() if isinstance(entry, dict)}
    problems = []
    empty = [task for task in CLEAR if by_task.get(task, {}).get("quien") not in WHO]
    if empty:
        rv.fail(
            f"Estas tareas todavía no tienen un «quien» válido en {SPLIT_FILE}: {', '.join(empty)}. Complétalas primero "
            f"(ver {GUIDE}, sección «El reparto»)."
        )
    for task, (who, rules, hint) in CLEAR.items():
        entry = by_task[task]
        text = known[task]["tarea"]
        if entry["quien"] != who:
            problems.append(f"{task} («{text}»): pusiste «{entry['quien']}», y la política lo deja claro. Pista: {hint}.")
        elif entry.get("regla") not in rules:
            problems.append(f"{task} («{text}»): «{entry['quien']}» está bien, pero la regla que lo decide es otra. Búscala en la política.")
    if problems:
        rv.fail(
            f"En {SPLIT_FILE}, estas tareas no van donde dice la política:\n- " + "\n- ".join(problems)
            + "\nRelee expediente/politica-de-reembolsos.md y la sección «Regla, modelo o persona» de "
            f"{GUIDE}."
        )
