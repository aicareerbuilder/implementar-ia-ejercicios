"""Corre tus propias pruebas, las de trabajo/test_my_scoring.py (paso 7 de GUIA.md).

Van en otro proceso de Python, con la misma configuración (pytest.ini), para que tus
pruebas no se mezclen con estas. Tienen que ser 3 o más, y todas en verde.

Después corren otra vez contra un score_output roto, que siempre dice que la salida
pasa: ahí al menos una tiene que fallar. Si ninguna falla, tus pruebas no revisan nada.
"""

import os
import subprocess
import sys
import xml.etree.ElementTree as ET

import pytest

MIN_OWN_TESTS = 3
TIMEOUT_SECONDS = 120
OWN_TESTS_FILE = "ejercicios/e02-casos-de-referencia/trabajo/test_my_scoring.py"
STEP = "paso 7 de ejercicios/e02-casos-de-referencia/GUIA.md"

# Un módulo «scoring» que carga trabajo/scoring.py y cambia su score_output por uno roto.
# build_results_table y lo demás quedan como los escribiste.
BROKEN_SCORING = '''\
import importlib.util
import sys

_spec = importlib.util.spec_from_file_location("scoring", {path!r})
_module = importlib.util.module_from_spec(_spec)
sys.modules["scoring"] = _module
_spec.loader.exec_module(_module)


def _always_passes(case, output):
    return {{"passed": True, "failures": []}}


_module.score_output = _always_passes
'''


def tail(text: str, size: int = 2000) -> str:
    text = text.strip()
    return text if len(text) <= size else "…" + text[-size:]


def run_own_tests(exercise, report, extra_args, python_path):
    """Corre trabajo/test_my_scoring.py en otro proceso. Devuelve su salida, o None si tardó demasiado."""
    env = {
        **os.environ,
        "PYTHONPATH": str(python_path),
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHONIOENCODING": "utf-8",
    }
    command = [
        sys.executable, "-m", "pytest", "-c", str(exercise.repo_root / "pytest.ini"), "-q",
        *extra_args, f"--junit-xml={report}", str(exercise.work_dir / "test_my_scoring.py"),
    ]
    try:
        result = subprocess.run(command, cwd=exercise.repo_root, env=env, capture_output=True, timeout=TIMEOUT_SECONDS)
    except subprocess.TimeoutExpired:
        return None
    return tail((result.stdout + result.stderr).decode("utf-8", errors="replace"))


def read_report(report):
    """(pruebas, rotas, omitidas) del informe JUnit."""
    suite = ET.parse(report).getroot()
    suite = suite if suite.tag == "testsuite" else suite.find("testsuite")
    broken = int(suite.get("failures", 0)) + int(suite.get("errors", 0))
    return int(suite.get("tests", 0)), broken, int(suite.get("skipped", 0))


def fail_if_too_slow(output):
    if output is None:
        pytest.fail(
            f"Tus pruebas tardaron más de {TIMEOUT_SECONDS} segundos y las detuve. Revisa que ninguna se quede en un ciclo sin fin.",
            pytrace=False,
        )


def test_own_tests_pass(exercise, tmp_path):
    test_file = exercise.work_dir / "test_my_scoring.py"
    if not test_file.is_file():
        pytest.fail(f"No encontré {OWN_TESTS_FILE}. Crea ese archivo con tus pruebas de score_output ({STEP}).", pytrace=False)

    report = tmp_path / "propias.xml"
    output = run_own_tests(exercise, report, [], exercise.work_dir)
    fail_if_too_slow(output)
    if not report.is_file():
        pytest.fail(f"No pude correr {OWN_TESTS_FILE}. Esto respondió pytest:\n{output}", pytrace=False)
    tests, broken, skipped = read_report(report)
    passed = tests - broken - skipped

    if broken:
        count = "Una de tus pruebas falla o no se puede correr" if broken == 1 else f"{broken} de tus pruebas fallan o no se pueden correr"
        pytest.fail(
            f"{count}. Arréglalo: las tuyas también tienen que quedar en verde. Esto respondió pytest:\n{output}",
            pytrace=False,
        )
    if tests == 0:
        pytest.fail(
            f"{OWN_TESTS_FILE} todavía no tiene pruebas. Escribe al menos {MIN_OWN_TESTS}: funciones cuyo nombre empieza "
            f"por test_ y que revisan score_output con assert ({STEP}).",
            pytrace=False,
        )
    if passed < MIN_OWN_TESTS:
        pytest.fail(
            f"{OWN_TESTS_FILE} tiene {exercise.count(passed, 'prueba', 'pruebas')} en verde y se piden {MIN_OWN_TESTS} o más. "
            f"Agrega las que faltan ({STEP}). Las pruebas omitidas no cuentan.",
            pytrace=False,
        )

    # Otra vez, contra un score_output roto. Sin conftest.py: así no carga trabajo/ antes que el módulo roto.
    broken_dir = tmp_path / "score_output_roto"
    broken_dir.mkdir()
    scoring_path = str(exercise.work_dir / "scoring.py")
    (broken_dir / "scoring.py").write_text(BROKEN_SCORING.format(path=scoring_path), encoding="utf-8")
    broken_report = tmp_path / "propias-contra-roto.xml"
    output = run_own_tests(exercise, broken_report, ["--noconftest"], broken_dir)
    fail_if_too_slow(output)
    if not broken_report.is_file():
        pytest.fail(f"No pude correr {OWN_TESTS_FILE} contra un score_output roto. Esto respondió pytest:\n{output}", pytrace=False)
    _, broken, _ = read_report(broken_report)
    if not broken:
        pytest.fail(
            f"Tus pruebas de {OWN_TESTS_FILE} pasan también con un score_output roto, que siempre devuelve "
            '{"passed": True, "failures": []}: no revisan lo que importa. Agrega al menos una prueba con una salida '
            f"que tiene un problema y que espere passed=False ({STEP}).",
            pytrace=False,
        )
