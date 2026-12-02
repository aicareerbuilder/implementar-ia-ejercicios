"""Hace que las pruebas de E01 encuentren el código de trabajo/. Está protegido: no lo cambies."""

import sys
from pathlib import Path

WORK_DIR = Path(__file__).resolve().parent.parent / "trabajo"
if str(WORK_DIR) not in sys.path:
    sys.path.insert(0, str(WORK_DIR))


def pytest_configure(config):
    # En Windows, con la salida redirigida (por ejemplo en Git Bash), Python escribe en
    # cp1252 y las tildes de los mensajes salen rotas. Los mensajes salen siempre en UTF-8.
    for stream in (sys.stdout, sys.stderr, sys.__stdout__, sys.__stderr__):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
