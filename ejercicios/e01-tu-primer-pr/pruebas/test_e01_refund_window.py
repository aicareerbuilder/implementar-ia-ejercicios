"""Pruebas de E01 · Tu primer PR. Están protegidas: no las cambies.

Revisan el plazo general de reembolso (regla 1 de expediente/politica-de-reembolsos.md)
con cuatro solicitudes del expediente: S-025 (día 0), S-008 (día 30), S-009 (día 31)
y S-030 (día 45). Si una prueba falla, su mensaje dice qué pasó y qué línea revisar.
"""

import functools
import importlib
import json
import re
from pathlib import Path
from typing import NoReturn

import pytest

EXERCISE_DIR = Path(__file__).resolve().parent.parent
WORK_FILE = EXERCISE_DIR / "trabajo" / "refund_window.py"
REQUESTS_FILE = EXERCISE_DIR.parent.parent / "expediente" / "solicitudes.jsonl"

MODULE_NAME = "refund_window"
WORK_FILE_SHOWN = "ejercicios/e01-tu-primer-pr/trabajo/refund_window.py"
POLICY_SHOWN = "expediente/politica-de-reembolsos.md"
POLICY_WINDOW_DAYS = 30

# Los comandos van al final del mensaje, sin comillas ni punto, para copiarlos tal cual.
RESTORE_STEP = (
    "devuelve el archivo a como estaba y cambia solo 60 por 30. "
    f"Para devolverlo, corre: git checkout origin/main -- {WORK_FILE_SHOWN}"
)
RESTORE_HINT = (
    "Devuelve el archivo a como estaba y cambia solo 60 por 30. "
    f"Para devolverlo, corre: git checkout origin/main -- {WORK_FILE_SHOWN}"
)

# Días desde la entrega hasta la solicitud, contados como dice la política (la entrega es el día 0).
EXPECTED_DAYS = {"S-025": 0, "S-008": 30, "S-009": 31, "S-030": 45}

# Problemas de carga que ya se mostraron completos en una prueba anterior de esta corrida.
SHOWN_PROBLEMS: set[str] = set()


def fail(message: str) -> NoReturn:
    # Sin traza de Python: E01 no pide leer código, solo el mensaje.
    pytest.fail(message, pytrace=False)


def window_line() -> str:
    """Dónde está REFUND_WINDOW_DAYS: «la línea N de <archivo>», o solo el archivo si no aparece."""
    try:
        lines = WORK_FILE.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError):
        return WORK_FILE_SHOWN
    for number, line in enumerate(lines, start=1):
        if re.match(r"\s*REFUND_WINDOW_DAYS\b", line):
            return f"la línea {number} de {WORK_FILE_SHOWN}"
    return WORK_FILE_SHOWN


@functools.cache
def import_problem() -> str | None:
    """None si trabajo/refund_window.py se puede importar; si no, qué le pasa, en palabras."""
    try:
        importlib.import_module(MODULE_NAME)
    except SyntaxError as error:  # también cubre IndentationError
        where = f" en la línea {error.lineno}" if error.lineno else ""
        return (
            f"Python no puede leer {WORK_FILE_SHOWN}: hay un error de escritura{where} ({error.msg}). "
            "La línea del plazo debe quedar igual que antes, con 30 en vez de 60 y sin espacios al inicio. "
            f"Si no encuentras el error, {RESTORE_STEP}"
        )
    except ModuleNotFoundError as error:
        if error.name == MODULE_NAME:
            return f"No encontré {WORK_FILE_SHOWN}. {RESTORE_HINT}"
        return f"{WORK_FILE_SHOWN} usa el módulo «{error.name}», que no existe aquí. {RESTORE_HINT}"
    except Exception as error:
        return f"{WORK_FILE_SHOWN} falló al cargarse ({type(error).__name__}: {error}). {RESTORE_HINT}"
    return None


def load_refund_window():
    """El módulo trabajo/refund_window.py; si no carga, la prueba falla con un mensaje claro."""
    problem = import_problem()
    if problem is None:
        return importlib.import_module(MODULE_NAME)
    if problem in SHOWN_PROBLEMS:
        fail(f"No se pudo cargar {WORK_FILE_SHOWN}. El mensaje completo está en la primera prueba que falló.")
    SHOWN_PROBLEMS.add(problem)
    fail(problem)


def load_request(request_id: str) -> dict:
    """La solicitud de expediente/solicitudes.jsonl con ese request_id."""
    try:
        lines = REQUESTS_FILE.read_text(encoding="utf-8").splitlines()
        rows = (json.loads(line) for line in lines if line.strip())
        requests = {row["request_id"]: row for row in rows}
    except (OSError, ValueError, KeyError, TypeError) as error:
        problem = f"No pude leer expediente/solicitudes.jsonl ({type(error).__name__}: {error})."
    else:
        if request_id in requests:
            return requests[request_id]
        problem = f"No encontré la solicitud {request_id} en expediente/solicitudes.jsonl."
    fail(
        f"{problem} Ese archivo está protegido. "
        "Para devolverlo, corre: git checkout origin/main -- expediente/solicitudes.jsonl"
    )


def call(function_name: str, request: dict):
    """Llama a una función de trabajo/refund_window.py con las dos fechas de la solicitud."""
    function = getattr(load_refund_window(), function_name, None)
    if not callable(function):
        fail(f"{WORK_FILE_SHOWN} ya no tiene la función {function_name}. {RESTORE_HINT}")
    try:
        return function(request["delivery_date"], request["request_date"])
    except Exception as error:
        # Un TypeError aquí casi siempre es el plazo escrito entre comillas.
        hint = (
            f"Revisa {window_line()}: el plazo va como número, sin comillas. Si cambiaste algo más, {RESTORE_STEP}"
            if isinstance(error, TypeError)
            else f"Parece que cambió algo más que el plazo. {RESTORE_HINT}"
        )
        problem = (
            f"{function_name} falló con la solicitud {request['request_id']} "
            f"({type(error).__name__}: {error}). {hint}"
        )
    # Falla fuera del except para que pytest no muestre también el error original.
    fail(problem)


def test_days_are_counted_from_delivery():
    wrong = []
    for request_id, expected in EXPECTED_DAYS.items():
        request = load_request(request_id)
        days = call("days_since_delivery", request)
        if days != expected:
            wrong.append(
                f"{request_id} da {days!r} y son {expected} "
                f"(del {request['delivery_date']} al {request['request_date']})"
            )
    if wrong:
        fail(
            "days_since_delivery no cuenta los días como la política: " + "; ".join(wrong) + ". "
            f"El día de la entrega es el día 0 ({POLICY_SHOWN}, «Cómo se cuentan los días»). "
            f"E01 no pide cambiar esa función. {RESTORE_HINT}"
        )


def test_day_0_is_within_the_window():
    if not call("is_within_refund_window", load_request("S-025")):
        fail(
            "S-025 se pidió el mismo día de la entrega (día 0) y is_within_refund_window dice que "
            f"está fuera del plazo. Según la regla 1 de {POLICY_SHOWN}, el día 0 está dentro. "
            f"Revisa que {window_line()} tenga el número 30. Si cambiaste otra línea, {RESTORE_STEP}"
        )


def test_day_30_is_within_the_window():
    if not call("is_within_refund_window", load_request("S-008")):
        fail(
            "S-008 se pidió el día 30 después de la entrega y is_within_refund_window dice que "
            f"está fuera del plazo. La regla 1 de {POLICY_SHOWN} da 30 días, inclusive: el día 30 "
            f"todavía está dentro. Revisa que {window_line()} tenga el número 30. "
            f"Si cambiaste otra línea, {RESTORE_STEP}"
        )


def test_day_31_is_outside_the_window():
    if call("is_within_refund_window", load_request("S-009")):
        fail(
            "S-009 se pidió el día 31 después de la entrega y is_within_refund_window dice que "
            f"está dentro del plazo. La regla 1 de {POLICY_SHOWN} da 30 días, inclusive: el día 31 "
            f"ya está fuera. Revisa el plazo en {window_line()}."
        )


def test_day_45_is_outside_the_window():
    if call("is_within_refund_window", load_request("S-030")):
        fail(
            "S-030 se pidió el día 45 después de la entrega y is_within_refund_window dice que "
            f"está dentro del plazo. La regla 1 de {POLICY_SHOWN} da 30 días, inclusive: el día 45 "
            f"está fuera. Revisa el plazo en {window_line()}."
        )


def test_refund_window_is_30_days():
    module = load_refund_window()
    if not hasattr(module, "REFUND_WINDOW_DAYS"):
        fail(f"{WORK_FILE_SHOWN} ya no tiene REFUND_WINDOW_DAYS. {RESTORE_HINT}")
    value = module.REFUND_WINDOW_DAYS
    if type(value) is not int:
        fail(
            f"REFUND_WINDOW_DAYS vale {value!r} y tiene que ser el número 30, sin comillas ni decimales. "
            f"Deja {window_line()} así: REFUND_WINDOW_DAYS = 30"
        )
    if value != POLICY_WINDOW_DAYS:
        fail(
            f"REFUND_WINDOW_DAYS vale {value}, pero la regla 1 de {POLICY_SHOWN} da 30 días. "
            f"Cambia {value} por 30 en {window_line()}, y nada más."
        )
