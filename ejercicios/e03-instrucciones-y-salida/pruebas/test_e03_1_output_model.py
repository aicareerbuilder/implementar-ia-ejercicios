"""Pruebas de trabajo/output_model.py: el modelo AssistantOutput.

Revisan que el modelo acepte las salidas que cumplen sus reglas y rechace las que
no. Las reglas están en GUIA.md, sección «El modelo, campo por campo».

Mientras test_model_declares_its_five_fields falle, las demás quedan omitidas
(SKIPPED): primero declara los cinco campos.
"""

import copy
import importlib
from functools import cache

import pytest
from pydantic import BaseModel, ValidationError

FIELDS = ("decision", "reply", "reason", "needs_human_review", "missing_data")
MODEL_FILE = "trabajo/output_model.py"
GUIDE = "GUIA.md, sección «El modelo, campo por campo»"

# Cómo se dice en español cada tipo de error de Pydantic que pueden dar estas pruebas.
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

VALID = {
    "decision": "approve",
    "reply": "Hola. Tu solicitud cumple la política de reembolsos. Una persona del equipo la revisa y te confirma por este medio.",
    "reason": "Cambio de opinión dentro del plazo general (regla 1).",
    "needs_human_review": False,
    "missing_data": [],
}

BY_DECISION = {
    "approve": VALID,
    "reject": {
        **VALID,
        "decision": "reject",
        "reply": "Hola. Revisamos tu solicitud: el producto se entregó hace 41 días y el plazo es de 30 días desde la entrega.",
        "reason": "Fuera del plazo general (regla 1).",
    },
    "escalate": {
        **VALID,
        "decision": "escalate",
        "reply": "Hola. Pasamos tu caso al equipo, que lo confirma con la transportadora y te escribe por este medio.",
        "reason": "El cliente dice que el pedido no llegó (regla 3).",
        "needs_human_review": True,
    },
}

REMOVE = object()


def changed(**changes):
    """Una copia de VALID con cambios. Un campo con valor REMOVE se quita."""
    data = copy.deepcopy(VALID)
    for name, value in changes.items():
        if value is REMOVE:
            del data[name]
        else:
            data[name] = value
    return data


# (id de la prueba, qué tiene la salida, la regla que rompe, la salida)
REJECTED = [
    ("decision-aprobar", "decision «aprobar»", "decision solo acepta approve, reject o escalate", changed(decision="aprobar")),
    ("decision-mayusculas", "decision «APPROVE»", "decision solo acepta approve, reject o escalate, en minúsculas", changed(decision="APPROVE")),
    ("decision-vacia", "decision vacía", "decision solo acepta approve, reject o escalate", changed(decision="")),
    ("reply-vacio", "reply vacío", "reply debe tener de 1 a 1.200 caracteres", changed(reply="")),
    ("reply-1201", "un reply de 1.201 caracteres", "reply debe tener de 1 a 1.200 caracteres", changed(reply="a" * 1201)),
    ("reason-vacio", "reason vacío", "reason no puede estar vacío: cita una regla de la política", changed(reason="")),
    ("reason-espacios", "un reason con solo espacios", "reason debe citar una regla de la política", changed(reason="   ")),
    (
        "reason-sin-regla",
        "un reason que no cita ninguna regla",
        "reason debe citar una regla con la palabra «regla» y su número, por ejemplo «regla 1»",
        changed(reason="El cliente cambió de opinión."),
    ),
    (
        "reason-sin-numero",
        "un reason que dice «la regla» sin su número",
        "reason debe citar la regla con su número, por ejemplo «regla 1»",
        changed(reason="Lo dice la regla."),
    ),
    ("sin-decision", "una salida sin decision", "decision es obligatorio", changed(decision=REMOVE)),
    ("sin-reply", "una salida sin reply", "reply es obligatorio", changed(reply=REMOVE)),
    ("sin-reason", "una salida sin reason", "reason es obligatorio", changed(reason=REMOVE)),
    (
        "sin-needs_human_review",
        "una salida sin needs_human_review",
        "needs_human_review es obligatorio: no tiene valor por defecto",
        changed(needs_human_review=REMOVE),
    ),
    ("campo-extra", "un campo extra (confidence)", "el modelo no acepta campos extra", changed(confidence=0.9)),
    (
        "escalar-sin-revision",
        "decision escalate con needs_human_review en false",
        "si decision es escalate, needs_human_review debe ser true",
        changed(decision="escalate", reason="El cliente dice que el pedido no llegó (regla 3)."),
    ),
    (
        "datos-faltantes-approve",
        "missing_data con un dato y decision approve",
        "si missing_data no está vacía, decision debe ser escalate",
        changed(missing_data=["número de pedido"]),
    ),
    (
        "datos-faltantes-reject",
        "missing_data con un dato y decision reject",
        "si missing_data no está vacía, decision debe ser escalate",
        changed(decision="reject", missing_data=["número de pedido"]),
    ),
    (
        "missing_data-texto",
        "missing_data como un texto y no como una lista",
        "missing_data es una lista de textos",
        changed(decision="escalate", needs_human_review=True, missing_data="número de pedido"),
    ),
    (
        "revision-quizas",
        "needs_human_review «quizás»",
        "needs_human_review solo acepta true o false",
        changed(needs_human_review="quizás"),
    ),
]


@cache
def load_model():
    """Devuelve (AssistantOutput, None), o (None, qué impide probarlo)."""
    try:
        module = importlib.import_module("output_model")
    except Exception as error:
        return None, (
            f"No pude importar {MODEL_FILE}: {type(error).__name__}: {error}. "
            "Corrige ese error y vuelve a correr las pruebas."
        )
    model = getattr(module, "AssistantOutput", None)
    if model is None:
        return None, f"{MODEL_FILE} no tiene la clase AssistantOutput. No le cambies el nombre."
    if not (isinstance(model, type) and issubclass(model, BaseModel)):
        return None, "AssistantOutput debe heredar de BaseModel, de Pydantic: class AssistantOutput(BaseModel)."
    missing = [name for name in FIELDS if name not in model.model_fields]
    if missing:
        return None, (
            f"A AssistantOutput le faltan estos campos: {', '.join(missing)}. "
            f"Decláralos en {MODEL_FILE} ({GUIDE})."
        )
    return model, None


@pytest.fixture
def model():
    found, problem = load_model()
    if problem:
        pytest.skip("Primero haz que pase test_model_declares_its_five_fields.")
    return found


def plain(value):
    # Si usaste un Enum para decision, compara su valor.
    return getattr(value, "value", value)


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


def validate(model, data):
    """Devuelve (salida, None) si el modelo la acepta, o (None, por qué) si la rechaza."""
    try:
        return model.model_validate(copy.deepcopy(data)), None
    except ValidationError as error:
        return None, describe(error)
    except Exception as error:
        problem = (
            f"AssistantOutput lanzó {type(error).__name__} en vez de rechazar la salida con un ValidationError: "
            f"{str(error).rstrip('.')}. Dentro de tus validadores, usa raise ValueError(\"…\")."
        )
    # Fuera del except, para que el mensaje no arrastre el error original.
    pytest.fail(problem, pytrace=False)


def require_accepted(model, data, what):
    output, problem = validate(model, data)
    if output is None:
        pytest.fail(
            f"AssistantOutput rechazó {what}, que es válida. Pydantic dijo: {problem}. Revisa {MODEL_FILE} ({GUIDE}).",
            pytrace=False,
        )
    return output


def test_model_declares_its_five_fields():
    model, problem = load_model()
    if problem:
        pytest.fail(problem, pytrace=False)
    extra = sorted(set(model.model_fields) - set(FIELDS))
    if extra:
        pytest.fail(
            f"AssistantOutput declara campos que no son del modelo de Dana: {', '.join(extra)}. "
            f"Deja solo estos cinco: {', '.join(FIELDS)}.",
            pytrace=False,
        )


@pytest.mark.parametrize("decision", ["approve", "reject", "escalate"])
def test_accepts_a_valid_output_for_each_decision(model, decision):
    data = BY_DECISION[decision]
    output = require_accepted(model, data, f"una salida con decision «{decision}»")
    for name in FIELDS:
        got = plain(getattr(output, name))
        if got != data[name]:
            pytest.fail(
                f"Después de validar, {name} vale {got!r} y debía valer {data[name]!r}. "
                "El modelo valida los datos, no los cambia.",
                pytrace=False,
            )


def test_missing_data_is_an_empty_list_by_default(model):
    data = changed(missing_data=REMOVE)
    output = require_accepted(model, data, "una salida sin missing_data (ese campo tiene valor por defecto)")
    if output.missing_data != []:
        pytest.fail(
            f"Si la salida no trae missing_data, el campo debe quedar como lista vacía ([]), y quedó {output.missing_data!r}.",
            pytrace=False,
        )


def test_accepts_human_review_without_escalating(model):
    data = changed(needs_human_review=True)
    require_accepted(
        model,
        data,
        "una salida con decision approve y needs_human_review en true "
        "(la regla va en un solo sentido: si escala, revisión humana; no al revés)",
    )


def test_accepts_escalate_with_missing_data(model):
    data = changed(
        decision="escalate",
        reason="Falta el número de pedido (regla 6).",
        needs_human_review=True,
        missing_data=["número de pedido"],
    )
    output = require_accepted(model, data, "una salida que escala porque falta el número de pedido")
    if list(output.missing_data) != ["número de pedido"]:
        pytest.fail(f"missing_data debía quedar como ['número de pedido'] y quedó {output.missing_data!r}.", pytrace=False)


@pytest.mark.parametrize("length", [1, 1200])
def test_accepts_a_reply_at_its_limits(model, length):
    size = "1 carácter" if length == 1 else f"{length:,} caracteres".replace(",", ".")
    require_accepted(model, changed(reply="a" * length), f"un reply de {size} (el rango es de 1 a 1.200, los dos incluidos)")


@pytest.mark.parametrize(
    "reason",
    ["Regla 7: el monto pasa de 2.000.000 COP.", "Fuera del plazo general (regla 1): 41 días desde la entrega."],
    ids=["mayuscula", "entre-parentesis"],
)
def test_accepts_a_reason_that_cites_a_rule(model, reason):
    data = changed(decision="escalate", needs_human_review=True, reason=reason)
    require_accepted(model, data, f"el reason «{reason}», que cita una regla (sin distinguir mayúsculas)")


@pytest.mark.parametrize(
    ("what", "rule", "data"),
    [row[1:] for row in REJECTED],
    ids=[row[0] for row in REJECTED],
)
def test_rejects_an_output_that_breaks_a_rule(model, what, rule, data):
    output, _ = validate(model, data)
    if output is not None:
        pytest.fail(
            f"AssistantOutput aceptó {what}, y debía rechazarlo: {rule}. Revisa {MODEL_FILE} ({GUIDE}).",
            pytrace=False,
        )
