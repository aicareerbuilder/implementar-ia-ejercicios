"""Genera manifiesto.json: los archivos protegidos de la plantilla y su hash.

Script de mantenimiento. Lo corre quien mantiene la plantilla después de cambiar un
archivo protegido. Para resolver los ejercicios no hace falta: si cambiaste un archivo
protegido por error, lo que toca es devolverlo a como estaba, no regenerar el manifiesto.

Uso:  python scripts/generar_manifiesto.py

Necesita git y que la plantilla esté en un repositorio (basta con `git init -b main`).
Protege todo lo que `git add -A` versionaría, salvo las carpetas trabajo/ de los
ejercicios y el propio manifiesto. El hash es el de blob de git, el mismo de
`git hash-object`, sobre el contenido con saltos de línea LF (.gitattributes).
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST_NAME = "manifiesto.json"
VERSION = "1.1.0"
WORK_FOLDER = "trabajo/"

# Cada ejercicio: su carpeta y el nombre visible de su trabajo en .github/workflows/pruebas.yml.
EXERCISES = {
    "e01": ("ejercicios/e01-tu-primer-pr/", "E01 · Tu primer PR"),
    "e02": ("ejercicios/e02-casos-de-referencia/", "E02 · Casos de referencia"),
    "e03": ("ejercicios/e03-instrucciones-y-salida/", "E03 · Instrucciones y salida"),
    "e06": ("ejercicios/e06-proceso-y-linea-base/", "E06 · Proceso y línea base"),
    "e07": ("ejercicios/e07-regla-modelo-o-persona/", "E07 · Regla, modelo o persona"),
    "e08": ("ejercicios/e08-caso-de-uso/", "E08 · Caso de uso"),
}


def use_utf8_output() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def git(*args: str, stdin: str | None = None) -> str:
    result = subprocess.run(
        ["git", *args],
        cwd=ROOT,
        input=None if stdin is None else stdin.encode("utf-8"),
        capture_output=True,
        check=False,
    )
    if result.returncode != 0:
        detail = result.stderr.decode("utf-8", errors="replace").strip()
        raise SystemExit(
            f"Falló «git {' '.join(args)}»: {detail}\n"
            f"Este script necesita git y un repositorio en {ROOT} (git init -b main)."
        )
    return result.stdout.decode("utf-8")


def files_to_protect(editables: list[str]) -> list[str]:
    # Lo versionado más lo que `git add -A` agregaría (respeta .gitignore).
    listed = git("ls-files", "-z", "--cached", "--others", "--exclude-standard")
    paths = {path for path in listed.split("\0") if path}
    return sorted(
        path
        for path in paths
        if path != MANIFEST_NAME
        and not path.startswith(tuple(editables))
        and (ROOT / path).is_file()
    )


def blob_hashes(paths: list[str]) -> dict[str, str]:
    if not paths:
        return {}
    output = git("hash-object", "--stdin-paths", stdin="\n".join(paths) + "\n")
    return dict(zip(paths, output.split(), strict=True))


def build_manifest() -> dict:
    editables = [folder + WORK_FOLDER for folder, _ in EXERCISES.values()]
    protected = blob_hashes(files_to_protect(editables))
    return {
        "version": VERSION,
        "protegidos": protected,
        "editables": editables,
        "ejercicios": {
            exercise_id: {
                "carpeta": folder,
                "carpeta_trabajo": folder + WORK_FOLDER,
                "trabajo_ci": job_name,
            }
            for exercise_id, (folder, job_name) in EXERCISES.items()
        },
    }


def main() -> int:
    use_utf8_output()
    git("rev-parse", "--is-inside-work-tree")
    for folder, _ in EXERCISES.values():
        if not (ROOT / folder).is_dir():
            print(f"Aviso: no existe {folder}; el manifiesto lo nombra igual.", file=sys.stderr)

    manifest = build_manifest()
    text = json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"
    target = ROOT / MANIFEST_NAME
    previous = target.read_text(encoding="utf-8") if target.is_file() else None
    count = len(manifest["protegidos"])
    if previous == text:
        print(f"{MANIFEST_NAME} ya estaba al día: {count} archivos protegidos.")
        return 0
    with target.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    print(f"{MANIFEST_NAME} actualizado: {count} archivos protegidos.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
