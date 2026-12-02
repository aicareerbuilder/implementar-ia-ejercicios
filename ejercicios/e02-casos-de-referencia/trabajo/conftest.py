# Deja que tus pruebas importen scoring.py cuando las corres en tu máquina con:
#     python -m pytest -c pytest.ini ejercicios/e02-casos-de-referencia/trabajo
# No hace falta cambiarlo.
import sys
from pathlib import Path

WORK_DIR = Path(__file__).resolve().parent
if str(WORK_DIR) not in sys.path:
    sys.path.insert(0, str(WORK_DIR))
