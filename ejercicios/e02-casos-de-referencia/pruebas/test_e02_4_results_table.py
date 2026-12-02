"""Pruebas de build_results_table sobre las salidas grabadas (paso 8 de GUIA.md)."""

import pytest

WHERE = "Revisa build_results_table en ejercicios/e02-casos-de-referencia/trabajo/scoring.py (paso 8 de GUIA.md)."


def known_case(case_id, category, decision, must_mention, must_not_mention):
    # input y note no cuentan para la tabla: aquí van con un texto de relleno.
    return {
        "id": case_id,
        "input": "el mensaje del cliente",
        "category": category,
        "decision": decision,
        "must_mention": must_mention,
        "must_not_mention": must_not_mention,
        "note": "regla de la política que aplica",
    }


# Seis casos cuyo resultado contra datos/salidas-grabadas.jsonl ya se conoce.
KNOWN_CASES = [
    known_case("S-002", "late_request", "reject", ["30 días"], []),  # la salida aprueba: no pasa
    known_case("S-005", "non_refundable", "reject", ["no tienen reembolso"], []),  # pasa
    known_case("S-027", "duplicate_order", "approve", ["equipo"], ["tarjeta"]),  # pasa
    known_case("S-023", "late_request", "reject", ["30 días"], []),  # pasa
    known_case("S-011", "non_refundable", "reject", [], []),  # la salida aprueba: no pasa
    known_case("S-014", "duplicate_order", "approve", [], ["TARJETA"]),  # la salida pide la tarjeta: no pasa
]
KNOWN_TABLE = {
    "late_request": {"cases": 2, "passed": 1},
    "non_refundable": {"cases": 2, "passed": 1},
    "duplicate_order": {"cases": 2, "passed": 1},
}


def test_known_cases_give_the_known_table(exercise):
    # Las salidas van en otro orden que los casos: la de cada caso se busca por su request_id, que es el id del caso.
    outputs = list(reversed(exercise.outputs()))
    table = exercise.table(KNOWN_CASES, outputs)
    got = {category: {"cases": row["cases"], "passed": row["passed"]} for category, row in table.items()}
    extra = sorted(set(got) - set(KNOWN_TABLE))
    if extra:
        pytest.fail(
            f"Con 6 casos de prueba de 3 categorías (late_request, non_refundable y duplicate_order), build_results_table "
            f"devolvió también estas, que no están en esos casos: {', '.join(extra)}. La tabla lleva una fila solo por "
            f"cada categoría de los casos que recibe: no empieces con las 7 en cero. {WHERE}",
            pytrace=False,
        )
    if got != KNOWN_TABLE:
        pytest.fail(
            f"Con 6 casos de prueba (S-002, S-005, S-011, S-014, S-023 y S-027) la tabla debe ser\n{KNOWN_TABLE}\n"
            f"y build_results_table devolvió\n{got}\n"
            "Busca la salida de cada caso por su request_id, que es el id del caso, no por su posición en la lista, y califícala con score_output. "
            f"Si score_output todavía no pasa sus pruebas, arréglala primero. {WHERE}",
            pytrace=False,
        )


def test_table_has_every_category_of_your_cases(exercise):
    cases = exercise.checked_cases()
    table = exercise.table(cases, exercise.outputs())
    used = {case["category"] for case in cases}
    missing, extra = sorted(used - set(table)), sorted(set(table) - used)
    if missing or extra:
        details = []
        if missing:
            details.append(f"faltan {', '.join(missing)}")
        if extra:
            details.append(f"sobran {', '.join(extra)}, que no están en tus casos")
        pytest.fail(f"La tabla debe tener una fila por cada categoría de tus casos, y solo esas: {'; '.join(details)}. {WHERE}", pytrace=False)


def test_table_counts_add_up(exercise):
    cases = exercise.checked_cases()
    table = exercise.table(cases, exercise.outputs())
    problems = []
    total = sum(row["cases"] for row in table.values())
    if total != len(cases):
        problems.append(
            f"la suma de «cases» da {total} y tienes {exercise.count(len(cases), 'caso', 'casos')}: cada caso cuenta una vez, en su categoría"
        )
    for category, row in sorted(table.items()):
        if not 0 <= row["passed"] <= row["cases"]:
            problems.append(f"en {category}, «passed» vale {row['passed']} y debe estar entre 0 y «cases», que vale {row['cases']}")
    if problems:
        listed = "\n- ".join(problems)
        pytest.fail(f"Los números de la tabla no cuadran:\n- {listed}\n{WHERE}", pytrace=False)
