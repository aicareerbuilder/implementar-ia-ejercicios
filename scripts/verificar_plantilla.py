"""Revisa que los archivos protegidos de la plantilla sigan como estaban.

Falla si un archivo protegido cambió o falta, o si hay un archivo versionado fuera
de las carpetas trabajo/ de los ejercicios que no está en manifiesto.json.

El manifiesto se lee de main (el ancestro común de tu rama con origin/main o, sin
remoto, con main), no de tu rama. Así, cambiar un archivo protegido y regenerar el
manifiesto en la rama también se nota: manifiesto.json cuenta como archivo protegido.

Uso, desde la raíz del repositorio:  python scripts/verificar_plantilla.py
"""

from __future__ import annotations

import json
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


def shown(path: str) -> str:
    # Un nombre de archivo no puede colar saltos de línea ni comandos en el registro.
    return "".join(ch if ch.isprintable() else "?" for ch in path)


def run_git(*args: str, stdin: str | None = None) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(
        ["git", *args],
        cwd=ROOT,
        input=None if stdin is None else stdin.encode("utf-8"),
        capture_output=True,
        check=False,
    )


def git(*args: str, stdin: str | None = None) -> str:
    result = run_git(*args, stdin=stdin)
    if result.returncode != 0:
        detail = result.stderr.decode("utf-8", errors="replace").strip()
        raise SystemExit(
            f"Falló «git {' '.join(args)}»: {detail}\n"
            "Corre este script dentro de tu repositorio, con git instalado."
        )
    return result.stdout.decode("utf-8")


def find_base() -> tuple[str, str] | None:
    """(rama, commit) del ancestro común de HEAD con origin/main o, sin remoto, con main."""
    for ref in BASE_REFS:
        result = run_git("merge-base", ref, "HEAD")
        if result.returncode == 0:
            return ref, result.stdout.decode("utf-8").strip()
    return None


def load_manifest(base: tuple[str, str] | None, restore_ref: str) -> dict | None:
    # Sin main todavía (antes del primer commit), se lee el manifiesto del disco.
    try:
        if base is None:
            text = (ROOT / MANIFEST_NAME).read_text(encoding="utf-8")
        else:
            result = run_git("show", f"{base[1]}:{MANIFEST_NAME}")
            if result.returncode != 0:
                raise ValueError(f"no está en {base[0]}")
            text = result.stdout.decode("utf-8")
        manifest = json.loads(text)
        if not isinstance(manifest.get("protegidos"), dict) or not isinstance(manifest.get("editables"), list):
            raise ValueError("le faltan «protegidos» o «editables»")
    except (OSError, ValueError, AttributeError) as error:
        print(f"No pude leer {MANIFEST_NAME} ({error}).")
        print(f"Devuélvelo a como estaba: git checkout {restore_ref} -- {MANIFEST_NAME}")
        return None
    return manifest


def blob_hashes(paths: list[str]) -> dict[str, str]:
    # El hash de blob de git (el de `git hash-object`), con los saltos de línea de .gitattributes.
    if not paths:
        return {}
    output = git("hash-object", "--stdin-paths", stdin="\n".join(paths) + "\n")
    return dict(zip(paths, output.split(), strict=True))


def main() -> int:
    use_utf8_output()
    base = find_base()
    restore_ref = base[0] if base else BASE_REFS[0]
    manifest = load_manifest(base, restore_ref)
    if manifest is None:
        return 1
    protected: dict[str, str] = manifest["protegidos"]
    editables = tuple(manifest["editables"])

    tracked = {path for path in git("ls-files", "-z").split("\0") if path}
    present = sorted(path for path in protected if path in tracked and (ROOT / path).is_file())
    missing = sorted(set(protected) - set(present))
    current = blob_hashes(present)
    changed = [path for path in present if current[path] != protected[path]]
    if base is not None:
        # El manifiesto no lleva su propio hash: se compara con el de main.
        if MANIFEST_NAME not in tracked or not (ROOT / MANIFEST_NAME).is_file():
            missing.append(MANIFEST_NAME)
        elif blob_hashes([MANIFEST_NAME])[MANIFEST_NAME] != git("rev-parse", f"{base[1]}:{MANIFEST_NAME}").strip():
            changed.append(MANIFEST_NAME)
    outside = sorted(
        path
        for path in tracked
        if path != MANIFEST_NAME and path not in protected and not path.startswith(editables)
    )

    if not (changed or missing or outside):
        print(f"Plantilla en orden: los {len(protected)} archivos protegidos y {MANIFEST_NAME} siguen como estaban.")
        return 0

    print("Hay cambios fuera de las carpetas trabajo/. Solo puedes cambiar archivos dentro de ellas:")
    for folder in editables:
        print(f"  {folder}")
    for path in changed:
        print(f"- Cambió un archivo protegido: {shown(path)}")
        print(f"  Devuelve el archivo a como estaba: git checkout {restore_ref} -- {shown(path)}")
    for path in missing:
        print(f"- Falta un archivo protegido: {shown(path)}")
        print(f"  Devuélvelo: git checkout {restore_ref} -- {shown(path)}")
    for path in outside:
        print(f"- Este archivo está fuera de las carpetas trabajo/: {shown(path)}")
        print("  Muévelo a la carpeta trabajo/ de tu ejercicio (git mv) o sácalo del repositorio (git rm).")
    print("Después haz commit y súbelo con git push.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
