"""Pruebas de trabajo/rules.py: las 4 reglas en el código (paso 4 de GUIA.md). Están protegidas.

Corren cada función con las 30 solicitudes de expediente/solicitudes.jsonl y con los bordes
de la política (el día 90, el monto justo en el tope, un número de pedido vacío). Lo que
esperan sale de expediente/politica-de-reembolsos.md.
"""

import importlib
import json
from datetime import date
from functools import cache
from pathlib import Path

import revision as rv

EXERCISE_DIR = Path(__file__).resolve().parent.parent
REQUESTS_FILE = EXERCISE_DIR.parents[1] / "expediente" / "solicitudes.jsonl"
FOLDER = "ejercicios/e07-regla-modelo-o-persona"
RULES_FILE = f"{FOLDER}/trabajo/rules.py"
GUIDE = f"{FOLDER}/GUIA.md, sección «Las 4 reglas»"
DEFECT_WINDOW_DAYS = 90
AMOUNT_LIMIT_COP = 2_000_000


@cache
def requests() -> list[dict]:
    lines = REQUESTS_FILE.read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]


def policy_days(request: dict) -> int:
    return (date.fromisoformat(request["request_date"]) - date.fromisoformat(request["delivery_date"])).days


def load_rules():
    problem = None
    try:
        module = importlib.import_module("rules")
    except Exception as error:  # el archivo es tuyo: cualquier error al importarlo se explica igual
        problem = f"No pude importar {RULES_FILE}: {type(error).__name__}: {error}\nCorrige ese error y vuelve a correr las pruebas."
    if problem:
        rv.fail(problem)
    return module


def check_function(module, name: str, cases: list[tuple[tuple, object, str]]) -> str | None:
    """Corre la función con cada caso. Devuelve el primer problema en palabras, o None si todo coincide."""
    function = getattr(module, name, None)
    if not callable(function):
        return f"{RULES_FILE} no tiene la función {name}. Las pruebas la buscan con ese nombre: no se lo cambies."
    wrong = []
    for args, expected, shown in cases:
        try:
            got = function(*args)
        except NotImplementedError:
            return f"Todavía falta escribir {name}: borra su línea raise NotImplementedError y escribe la función ({GUIDE})."
        except Exception as error:
            return f"{name} falló con {shown} ({type(error).__name__}: {error})."
        if type(got) is not type(expected):
            return f"{name} debe devolver {'True o False' if isinstance(expected, bool) else 'un número entero'}. Con {shown} devolvió {got!r}."
        if got != expected:
            wrong.append(f"con {shown} devolvió {got!r}")
    if wrong:
        listed = "; ".join(wrong[:4]) + ("…" if len(wrong) > 4 else "")
        return f"{name} no da lo que dice la política: {listed}."
    return None


def test_rules_match_the_policy_on_the_30_requests():
    module = load_rules()
    rows = requests()
    plans = {
        "days_since_delivery": [
            ((r["delivery_date"], r["request_date"]), policy_days(r), f"{r['request_id']} (del {r['delivery_date']} al {r['request_date']})")
            for r in rows
        ],
        "within_defect_window": [((days,), days <= DEFECT_WINDOW_DAYS, f"{days} días") for days in sorted({policy_days(r) for r in rows} | {0, 89, 90, 91, 120})],
        "amount_over_limit": [
            ((amount,), amount > AMOUNT_LIMIT_COP, f"{amount} COP")
            for amount in sorted({r["amount_cop"] for r in rows} | {1_999_999, 2_000_000, 2_000_001})
        ],
        "missing_order_number": [
            ((r["order_id"],), not r["order_id"], f"{r['request_id']} (número de pedido {r['order_id']!r})") for r in rows
        ]
        + [(("",), True, "un número de pedido vacío ('')"), (("P-40217",), False, "el número 'P-40217'")],
    }
    problems = [problem for name, cases in plans.items() if (problem := check_function(module, name, cases))]
    if problems:
        rv.fail(f"{RULES_FILE}:\n- " + "\n- ".join(problems) + f"\nVer {GUIDE} y expediente/politica-de-reembolsos.md.")
