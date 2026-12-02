# Tus pruebas de score_output (paso 7 de GUIA.md).
#
# Escribe al menos 3. Cada prueba es una función cuyo nombre empieza por test_: arma un
# caso y una salida, llama a score_output y revisa el resultado con assert. Al menos una
# debe esperar passed=False, como el ejemplo de abajo.
# Córrelas desde la raíz del repositorio:
#
#     python -m pytest -c pytest.ini ejercicios/e02-casos-de-referencia/trabajo

from scoring import score_output

# Un ejemplo para empezar. Para usarlo, borra el «# » del comienzo de cada línea.
#
# def test_wrong_decision_fails():
#     case = {
#         "id": "S-009",
#         "input": "Buenas. Quiero devolver un morral que no he usado; sigue con sus etiquetas. Me llegó hace 31 días, pero cambié de opinión.",
#         "category": "late_request",
#         "decision": "reject",
#         "must_mention": ["30 días"],
#         "must_not_mention": ["60 días"],
#         "note": "regla 1: le llegó hace 31 días.",
#     }
#     output = {"request_id": "S-009", "decision": "approve", "reply": "El plazo es de 30 días."}
#     result = score_output(case, output)
#     assert result["passed"] is False
#     assert len(result["failures"]) == 1
