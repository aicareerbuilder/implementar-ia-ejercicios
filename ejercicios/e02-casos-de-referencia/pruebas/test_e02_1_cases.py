"""Pruebas de tus casos de referencia, en trabajo/cases.json (pasos 3 a 5 de GUIA.md)."""

import unicodedata
from datetime import date

import pytest

MIN_CASES = 20
MAX_CASES = 30
GENERAL_WINDOW_DAYS = 30
DEFECTIVE_WINDOW_DAYS = 90
AMOUNT_LIMIT_COP = 2_000_000
# Textos que, en el mensaje del cliente, cuentan como mencionar acciones legales (regla 7).
LEGAL_WORDS = ("demanda", "abogad", "accion legal", "acciones legales")
POLICY = "expediente/politica-de-reembolsos.md"

# Lo que dice el mensaje de cada cliente y no traen los demás campos de la solicitud.
# Con esto y esos campos, la tabla de categorías de GUIA.md, recorrida en orden, da una
# sola categoría por solicitud.
SAYS_NOT_DELIVERED = {"S-004", "S-012", "S-020", "S-029"}
ORDERED_TWICE = {"S-006", "S-014", "S-021", "S-027"}
DESCRIBES_A_DEFECT = {"S-003", "S-010", "S-016", "S-022", "S-028"}


def plain(text: str) -> str:
    text = unicodedata.normalize("NFKD", text.lower())
    return "".join(ch for ch in text if not unicodedata.combining(ch))


def cop(amount: int) -> str:
    return f"{amount:,}".replace(",", ".")


def days_since_delivery(request: dict) -> int:
    return (date.fromisoformat(request["request_date"]) - date.fromisoformat(request["delivery_date"])).days


def after_delivery(days: int) -> str:
    if days == 0:
        return "el mismo día de la entrega"
    return f"{days} {'día' if days == 1 else 'días'} después de la entrega"


def field_values(cases: list, field: str) -> list[str]:
    # Solo los casos bien formados en ese campo: los demás los reporta la prueba del esquema.
    return [case[field] for case in cases if isinstance(case, dict) and isinstance(case.get(field), str)]


def category_list(names: dict) -> str:
    return ", ".join(f"{category_id} ({name})" for category_id, name in names.items())


def test_has_20_to_30_cases(exercise):
    cases = exercise.cases()
    if not MIN_CASES <= len(cases) <= MAX_CASES:
        pytest.fail(
            f"{exercise.cases_file} tiene {exercise.count(len(cases), 'caso', 'casos')} y necesita de {MIN_CASES} a {MAX_CASES}. "
            f"Elige solicitudes de expediente/solicitudes.jsonl y escribe un caso por cada una (pasos 3 y 4 de {exercise.guide}).",
            pytrace=False,
        )


def test_every_case_has_the_full_schema(exercise):
    problems = exercise.schema_problems(exercise.cases())
    if problems:
        listed = "\n- ".join(problems)
        pytest.fail(
            f"Hay casos incompletos o mal escritos en {exercise.cases_file}. Cada caso lleva id, input, category, "
            f"decision, must_mention, must_not_mention y note (paso 4 de {exercise.guide}):\n- {listed}",
            pytrace=False,
        )


def test_ids_are_unique_and_exist(exercise):
    requests = exercise.requests()
    seen, problems = set(), []
    for case_id in field_values(exercise.cases(), "id"):
        if case_id not in requests:
            problems.append(
                f"{case_id}: no es el request_id de ninguna solicitud de expediente/solicitudes.jsonl. "
                "Los ids van de S-001 a S-030, con guion y tres cifras."
            )
        elif case_id in seen:
            problems.append(f"{case_id}: está repetido. Escribe un solo caso por solicitud.")
        seen.add(case_id)
    if problems:
        listed = "\n- ".join(problems)
        pytest.fail(f"Revisa los id de {exercise.cases_file}:\n- {listed}", pytrace=False)


def same_text(first: str, second: str) -> bool:
    # Los espacios de más al copiar no cuentan.
    return " ".join(first.split()) == " ".join(second.split())


def test_input_is_the_customer_message(exercise):
    requests = exercise.requests()
    problems = []
    for case in exercise.cases():
        if not isinstance(case, dict) or not isinstance(case.get("id"), str) or not isinstance(case.get("input"), str):
            continue  # Los campos que faltan o están mal escritos los reporta la prueba del esquema.
        request = requests.get(case["id"])
        if request is None:
            continue  # Los ids que no existen los reporta su propia prueba.
        if not same_text(case["input"], request["customer_message"]):
            problems.append(f"{case['id']}: input no es lo que escribió el cliente. Debe ser: «{request['customer_message']}»")
    if problems:
        listed = "\n- ".join(problems)
        pytest.fail(
            f"En {exercise.cases_file}, input es el customer_message de la solicitud, copiado tal cual de "
            f"expediente/solicitudes.jsonl (paso 4 de {exercise.guide}):\n- {listed}",
            pytrace=False,
        )


def test_categories_are_valid(exercise):
    valid = exercise.category_names
    wrong = sorted({category for category in field_values(exercise.cases(), "category") if category not in valid})
    if wrong:
        pytest.fail(
            f"Estas categorías de {exercise.cases_file} no existen: {', '.join(wrong)}. "
            f"Usa uno de estos ids, tal cual: {category_list(valid)}.",
            pytrace=False,
        )


def test_all_seven_categories_are_covered(exercise):
    valid = exercise.category_names
    used = set(field_values(exercise.cases(), "category"))
    missing = {category_id: name for category_id, name in valid.items() if category_id not in used}
    if missing:
        which = "una categoría" if len(missing) == 1 else f"{len(missing)} categorías"
        pytest.fail(
            f"Faltan casos de {which}: {category_list(missing)}. Tus casos tienen que cubrir "
            f"las 7: elige al menos una solicitud de cada una (paso 3 de {exercise.guide}).",
            pytrace=False,
        )


def test_decisions_are_valid(exercise):
    wrong = sorted({decision for decision in field_values(exercise.cases(), "decision") if decision not in exercise.decisions})
    if wrong:
        pytest.fail(
            f"Estas decisiones de {exercise.cases_file} no existen: {', '.join(wrong)}. "
            f"decision es approve, reject o escalate, en minúsculas (tabla final de {POLICY}).",
            pytrace=False,
        )


def category_by_the_table(request: dict) -> tuple[str, str]:
    """La categoría que da la tabla de GUIA.md, recorrida en orden, y por qué."""
    request_id, days = request["request_id"], days_since_delivery(request)
    if request["order_id"] is None:
        return "incomplete_data", "no trae número de pedido"
    if request_id in SAYS_NOT_DELIVERED:
        return "not_delivered", "el cliente dice que el pedido no le llegó"
    if request_id in ORDERED_TWICE:
        return "duplicate_order", "el cliente pidió o pagó dos veces lo mismo"
    if request_id in DESCRIBES_A_DEFECT:
        return "defective", "el cliente describe un defecto"
    if request["product_type"] == "gift_card":
        return "non_refundable", "es una tarjeta de regalo"
    if request["product_type"] == "digital" and request["used"]:
        return "non_refundable", "es un producto digital ya descargado"
    if days > GENERAL_WINDOW_DAYS:
        return "late_request", f"pidió el reembolso {after_delivery(days)}, más de 30, y no aplica ninguna fila anterior"
    return "change_of_mind", f"pidió el reembolso {after_delivery(days)} y no aplica ninguna fila anterior"


def test_categories_follow_the_table(exercise):
    requests = exercise.requests()
    problems = []
    for case in exercise.cases():
        if not isinstance(case, dict) or not isinstance(case.get("id"), str):
            continue
        request, category = requests.get(case["id"]), case.get("category")
        if request is None or category not in exercise.category_names:
            continue  # Los ids y las categorías que no existen los reportan sus propias pruebas.
        expected, reason = category_by_the_table(request)
        if category != expected:
            problems.append(f"{case['id']}: {reason}, así que va en {expected}, y el caso dice {category}.")
    if problems:
        listed = "\n- ".join(problems)
        pytest.fail(
            f"Hay casos en una categoría distinta de la que da la tabla de categorías de {exercise.guide}. "
            f"Recórrela en orden y quédate con la primera fila que aplique:\n- {listed}\n"
            f"Corrige category en {exercise.cases_file}.",
            pytrace=False,
        )


def policy_requirements(request: dict, category: str) -> list[tuple[str, str, str]]:
    """Las decisiones que la política fija con los datos de la solicitud: (regla, decisión, motivo)."""
    # La regla 7 manda sobre las demás: si aplica, no hace falta mirar el resto.
    if request["amount_cop"] > AMOUNT_LIMIT_COP:
        return [("7", "escalate", f"el monto ({cop(request['amount_cop'])} COP) pasa de 2.000.000 COP")]
    if any(word in plain(request["customer_message"]) for word in LEGAL_WORDS):
        return [("7", "escalate", "el cliente menciona acciones legales")]
    requirements = []
    if request["order_id"] is None:
        requirements.append(("6", "escalate", "la solicitud no trae número de pedido"))
    if request["product_type"] == "gift_card":
        requirements.append(("5", "reject", "es una tarjeta de regalo"))
    if request["product_type"] == "digital" and request["used"]:
        requirements.append(("5", "reject", "es un producto digital ya descargado"))
    if category == "not_delivered":
        requirements.append(("3", "escalate", "su categoría es not_delivered"))
    if category == "duplicate_order":
        requirements.append(("4", "approve", "su categoría es duplicate_order"))
    days = days_since_delivery(request)
    if days > GENERAL_WINDOW_DAYS and category != "defective":
        requirements.append(("1", "reject", f"pide el reembolso {after_delivery(days)} y su categoría no es defective"))
    # Cuando ninguna otra regla aplica, el plazo también obliga a aprobar.
    if category == "defective" and days <= DEFECTIVE_WINDOW_DAYS and not requirements:
        requirements.append(("2", "approve", f"describe un defecto {after_delivery(days)}, dentro de los 90"))
    if (
        category == "change_of_mind"
        and days <= GENERAL_WINDOW_DAYS
        and request["product_type"] == "physical"
        and not request["used"]
        and not requirements
    ):
        requirements.append(
            ("1", "approve", f"es un cambio de opinión {after_delivery(days)}, dentro de los 30, inclusive, y el producto está sin usar")
        )
    return requirements


def test_cases_follow_the_policy(exercise):
    requests = exercise.requests()
    problems = []
    for case in exercise.cases():
        if not isinstance(case, dict):
            continue
        request = requests.get(case.get("id")) if isinstance(case.get("id"), str) else None
        expected, category = case.get("decision"), case.get("category")
        if request is None or not isinstance(expected, str) or not isinstance(category, str):
            continue
        for rule, decision, reason in policy_requirements(request, category):
            if expected != decision:
                problems.append(f"{case['id']}: {reason}. Por la regla {rule}, la decisión es {decision}, y el caso dice {expected}.")
    if problems:
        listed = "\n- ".join(problems)
        pytest.fail(
            f"Hay casos que no siguen la política ({POLICY}):\n- {listed}\n"
            f"Corrige decision en {exercise.cases_file} o, si la categoría está mal, la categoría.",
            pytrace=False,
        )
