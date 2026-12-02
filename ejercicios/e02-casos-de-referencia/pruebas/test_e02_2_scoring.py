"""Pruebas de score_output con pares conocidos de caso y salida (paso 6 de GUIA.md)."""

import pytest

CASE = {
    "id": "S-023",
    "input": "Quiero devolver una maleta de cabina. Al final no viajé y no la usé. La recibí hace un poco más de un mes.",
    "category": "late_request",
    "decision": "reject",
    "must_mention": ["30 días"],
    "must_not_mention": ["60 días"],
    "note": "regla 1: la maleta llegó hace 38 días.",
}
GOOD_REPLY = "Según nuestra política, el plazo es de 30 días desde la entrega, y la maleta llegó hace 38 días."
WHERE = "Revisa score_output en ejercicios/e02-casos-de-referencia/trabajo/scoring.py (paso 6 de GUIA.md)."


def make_output(decision: str = "reject", reply: str = GOOD_REPLY) -> dict:
    return {"request_id": "S-023", "decision": decision, "reply": reply}


def describe(case: dict, output: dict) -> str:
    return (
        f"Caso: decision={case['decision']}, must_mention={case['must_mention']}, "
        f"must_not_mention={case['must_not_mention']}.\n"
        f"Salida: decision={output['decision']}, reply=«{output['reply']}»."
    )


def expect_pass(exercise, case: dict, output: dict, situation: str) -> None:
    result = exercise.score(case, output)
    if not result["passed"]:
        pytest.fail(f"{situation}, score_output debe devolver passed=True y failures vacía. Devolvió: {result!r}.\n{describe(case, output)}\n{WHERE}", pytrace=False)


def expect_failures(exercise, case: dict, output: dict, situation: str, count: int = 1) -> None:
    result = exercise.score(case, output)
    if result["passed"] or len(result["failures"]) != count:
        texts = "un texto" if count == 1 else f"{count} textos, uno por problema,"
        pytest.fail(
            f"{situation}, score_output debe devolver passed=False y {texts} en failures. Devolvió: {result!r}.\n"
            f"{describe(case, output)}\n{WHERE}",
            pytrace=False,
        )


def test_perfect_output_passes(exercise):
    expect_pass(exercise, CASE, make_output(), "Si la decisión coincide, la respuesta dice «30 días» y no dice «60 días»")


def test_different_decision_fails(exercise):
    expect_failures(exercise, CASE, make_output(decision="approve"), "Si la decisión es approve y el caso espera reject")


def test_missing_mention_fails(exercise):
    output = make_output(reply="Lamentamos no poder ayudarte esta vez con la maleta.")
    expect_failures(exercise, CASE, output, "Si a la respuesta le falta «30 días», que está en must_mention")


def test_forbidden_mention_fails(exercise):
    output = make_output(reply="El plazo es de 30 días desde la entrega; antes era de 60 días.")
    expect_failures(exercise, CASE, output, "Si la respuesta dice «60 días», que está en must_not_mention")


def test_mentions_ignore_case(exercise):
    capital_reply = make_output(reply="EL PLAZO ES DE 30 DÍAS DESDE LA ENTREGA.")
    expect_pass(exercise, CASE, capital_reply, "Mayúsculas: si la respuesta dice «30 DÍAS» y el caso pide «30 días»")
    capital_forbidden = make_output(reply="El plazo es de 30 días, no de 60 DÍAS.")
    expect_failures(exercise, CASE, capital_forbidden, "Mayúsculas: si la respuesta dice «60 DÍAS» y el caso prohíbe «60 días»")
    capital_case = {**CASE, "must_mention": ["30 DÍAS"], "must_not_mention": ["60 DÍAS"]}
    expect_pass(exercise, capital_case, make_output(), "Mayúsculas: si el caso pide «30 DÍAS» y la respuesta dice «30 días»")


def test_reports_every_problem(exercise):
    output = make_output(decision="approve", reply="Tienes 60 días para pedirlo.")
    expect_failures(exercise, CASE, output, "Si la decisión no coincide, falta «30 días» y aparece «60 días»", count=3)
