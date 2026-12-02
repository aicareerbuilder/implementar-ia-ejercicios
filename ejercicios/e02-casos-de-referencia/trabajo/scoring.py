"""Califica las respuestas del asistente contra tus casos de referencia (E02).

Escribe aquí las dos funciones del ejercicio: score_output (paso 6 de GUIA.md) y
build_results_table (paso 8). Lo demás ya está hecho. Cuando tengas las dos, corre
desde la raíz del repositorio:

    python ejercicios/e02-casos-de-referencia/trabajo/scoring.py

e imprime la tabla por categoría y los casos que fallan (paso 9).
"""

import json
import sys
from pathlib import Path

WORK_DIR = Path(__file__).resolve().parent
CASES_FILE = WORK_DIR / "cases.json"
OUTPUTS_FILE = WORK_DIR.parent / "datos" / "salidas-grabadas.jsonl"

CATEGORY_NAMES = {
    "change_of_mind": "Cambio de opinión",
    "late_request": "Fuera de plazo",
    "defective": "Producto defectuoso",
    "not_delivered": "No llegó",
    "duplicate_order": "Pedido duplicado",
    "non_refundable": "No reembolsable",
    "incomplete_data": "Datos incompletos",
}


def score_output(case: dict, output: dict) -> dict:
    """Compara una salida del asistente con su caso de referencia.

    case: un caso de cases.json, con id, input, category, decision, must_mention,
    must_not_mention y note. output: una línea de salidas-grabadas.jsonl, con
    request_id (el id del caso), decision y reply.
    Devuelve {"passed": True, "failures": []} si todo está bien, o passed=False y
    un texto en español por cada problema.
    """
    raise NotImplementedError("Todavía falta escribir score_output: ver GUIA.md, paso 6.")


def build_results_table(cases: list[dict], outputs: list[dict]) -> dict[str, dict]:
    """Cuenta, por categoría de tus casos, cuántos casos hay y cuántos pasan.

    Devuelve algo como {"late_request": {"cases": 5, "passed": 3}, ...}.
    """
    raise NotImplementedError("Todavía falta escribir build_results_table: ver GUIA.md, paso 8.")


def load_cases(path: Path = CASES_FILE) -> list[dict]:
    # utf-8-sig: el Bloc de notas y PowerShell 5.1 pueden guardar el UTF-8 con BOM.
    return json.loads(path.read_text(encoding="utf-8-sig"))


def load_outputs(path: Path = OUTPUTS_FILE) -> list[dict]:
    lines = path.read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]


def to_markdown(table: dict[str, dict]) -> str:
    """La tabla en Markdown, lista para pegar en RESULTADOS.md."""
    order = [category for category in CATEGORY_NAMES if category in table]
    order += sorted(category for category in table if category not in CATEGORY_NAMES)
    lines = ["| Categoría | Id | Casos | Pasan |", "|---|---|---:|---:|"]
    for category in order:
        row = table[category]
        lines.append(f"| {CATEGORY_NAMES.get(category, category)} | `{category}` | {row['cases']} | {row['passed']} |")
    total_cases = sum(row["cases"] for row in table.values())
    total_passed = sum(row["passed"] for row in table.values())
    lines.append(f"| **Total** |  | {total_cases} | {total_passed} |")
    return "\n".join(lines)


def main() -> None:
    # En Windows, con la salida redirigida (por ejemplo en Git Bash), Python escribe en
    # cp1252 y las tildes de la tabla salen rotas. Aquí la tabla sale en UTF-8.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    cases = load_cases()
    outputs = load_outputs()
    print(to_markdown(build_results_table(cases, outputs)))

    outputs_by_id = {output["request_id"]: output for output in outputs}
    failing = []
    for case in cases:
        result = score_output(case, outputs_by_id[case["id"]])
        if not result["passed"]:
            failing.append((case, result["failures"]))
    print()
    print(f"Casos que fallan: {len(failing)} de {len(cases)}.")
    for case, failures in failing:
        print(f"- {case['id']} ({case['category']}):")
        for failure in failures:
            print(f"    {failure}")


if __name__ == "__main__":
    main()
