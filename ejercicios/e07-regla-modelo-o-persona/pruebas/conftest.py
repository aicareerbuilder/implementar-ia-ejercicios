"""Ayudas de las pruebas de E07. Este archivo está protegido: no lo cambies.

Agrega a sys.path la carpeta trabajo/ de E07, para importar tu rules.py, y comun/, con las
revisiones que comparten los ejercicios.
"""

import sys
from pathlib import Path

EXERCISE_DIR = Path(__file__).resolve().parent.parent
for folder in (EXERCISE_DIR / "trabajo", EXERCISE_DIR.parents[1] / "comun"):
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))


def pytest_configure(config):
    # En Windows, con la salida redirigida (por ejemplo en Git Bash), Python escribe en
    # cp1252 y las tildes de los mensajes salen rotas. Los mensajes salen siempre en UTF-8.
    for stream in (sys.stdout, sys.stderr, sys.__stdout__, sys.__stderr__):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
