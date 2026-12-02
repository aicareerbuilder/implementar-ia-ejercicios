"""Ayudas de las pruebas de E06. Este archivo está protegido: no lo cambies.

Agrega comun/ a sys.path: ahí están las revisiones que comparten los ejercicios de tipo documento.
"""

import sys
from pathlib import Path

COMMON_DIR = Path(__file__).resolve().parents[3] / "comun"
if str(COMMON_DIR) not in sys.path:
    sys.path.insert(0, str(COMMON_DIR))


def pytest_configure(config):
    # En Windows, con la salida redirigida (por ejemplo en Git Bash), Python escribe en
    # cp1252 y las tildes de los mensajes salen rotas. Los mensajes salen siempre en UTF-8.
    for stream in (sys.stdout, sys.stderr, sys.__stdout__, sys.__stderr__):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
