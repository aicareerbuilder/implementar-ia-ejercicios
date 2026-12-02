"""Detecta qué ejercicios cambiaron en esta rama frente a main.

Compara HEAD con su ancestro común (merge-base) con origin/main; sin remoto, con main.
Escribe en $GITHUB_OUTPUT una línea por ejercicio del manifiesto (e01=true o e01=false,
y así con los demás) y lo muestra en pantalla. En main no cambió nada: todos quedan en false.

Uso, desde la raíz del repositorio:  python scripts/detectar_cambios.py
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST_NAME = "manifiesto.json"
BASE_REFS = ("origin/main", "main")


def use_utf8_output() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def run_git(*args: str) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=False)


def find_base_ref() -> str | None:
    for ref in BASE_REFS:
        if run_git("rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}").returncode == 0:
            return ref
    return None


def main() -> int:
    use_utf8_output()
    exercises = json.loads((ROOT / MANIFEST_NAME).read_text(encoding="utf-8"))["ejercicios"]

    base_ref = find_base_ref()
    if base_ref is None:
        print("No encontré la rama main ni origin/main. Las pruebas comparan tu rama contra main.")
        print("Si borraste main, vuelve a crearla desde el primer commit de tu repositorio.")
        return 1

    merge_base = run_git("merge-base", base_ref, "HEAD")
    if merge_base.returncode != 0:
        print(f"Tu rama no tiene un ancestro común con {base_ref}.")
        print(f"Crea tu rama a partir de main: git switch -c <nombre-de-tu-rama> {base_ref}")
        return 1
    base_commit = merge_base.stdout.decode("utf-8").strip()

    diff = run_git("diff", "--name-only", "--no-renames", "--relative", "-z", base_commit, "HEAD")
    if diff.returncode != 0:
        print(f"No pude comparar tu rama con {base_ref}: {diff.stderr.decode('utf-8', errors='replace').strip()}")
        return 1
    changed = [path for path in diff.stdout.decode("utf-8").split("\0") if path]

    results = {
        exercise_id: any(path.startswith(exercises[exercise_id]["carpeta"]) for path in changed)
        for exercise_id in sorted(exercises)
    }
    lines = [f"{exercise_id}={'true' if value else 'false'}" for exercise_id, value in results.items()]

    output_file = os.environ.get("GITHUB_OUTPUT")
    if output_file:
        with open(output_file, "a", encoding="utf-8", newline="\n") as handle:
            handle.write("\n".join(lines) + "\n")

    changed_text = "1 archivo cambió" if len(changed) == 1 else f"{len(changed)} archivos cambiaron"
    print(f"Comparé con {base_ref} desde el commit {base_commit[:7]}: {changed_text}.")
    for exercise_id, value in results.items():
        status = "tiene cambios, sus pruebas corren" if value else "sin cambios, se omite"
        print(f"- {exercises[exercise_id]['trabajo_ci']}: {status} ({exercise_id}={str(value).lower()})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
