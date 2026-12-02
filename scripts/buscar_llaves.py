"""Busca llaves y secretos conocidos en los archivos versionados y en los commits de la rama.

Falla si encuentra alguno. Nunca muestra la llave: solo el archivo, la línea y el tipo.
Una llave que llegó a un commit hay que rotarla aunque después se borre del archivo. Por
eso también revisa las líneas que agregan los commits de tu rama que no están en main.

Uso, desde la raíz del repositorio:  python scripts/buscar_llaves.py
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE_REFS = ("origin/main", "main")
# Este archivo se salta: sus patrones no son llaves. Además están escritos para no
# coincidir consigo mismos, y verificar_plantilla.py protege el archivo de cambios.
SELF = Path(__file__).resolve().relative_to(ROOT).as_posix()

PATTERNS = [
    ("Anthropic", r"(?<![A-Za-z0-9])sk-ant-[A-Za-z0-9_\-]{20,}"),
    ("OpenAI", r"(?<![A-Za-z0-9])sk-proj-[A-Za-z0-9_\-]{20,}"),
    ("OpenAI", r"(?<![A-Za-z0-9_\-])sk-[A-Za-z0-9_\-]{40,}"),
    ("AWS", r"(?<![A-Z0-9])(?:AKIA|ASIA)[A-Z0-9]{16}(?![A-Z0-9])"),
    ("GitHub", r"(?<![A-Za-z0-9_])gh[pousr]_[A-Za-z0-9]{36,}"),
    ("GitHub", r"(?<![A-Za-z0-9_])github_pat_[A-Za-z0-9_]{22,}"),
    ("Google", r"(?<![A-Za-z0-9_\-])AIza[A-Za-z0-9_\-]{35}"),
    ("Slack", r"(?<![A-Za-z0-9])xox[baprs]-[A-Za-z0-9\-]{10,}"),
    ("Stripe", r"(?<![A-Za-z0-9])[rs]k_live_[A-Za-z0-9]{20,}"),
    ("llave privada (PEM)", r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----"),
]
COMPILED = [(kind, re.compile(pattern)) for kind, pattern in PATTERNS]
# Encabezado de cada bloque de un diff: «@@ -12,3 +12,4 @@». El número tras «+» es la
# línea del archivo nuevo donde empieza el bloque.
HUNK = re.compile(rb"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@")


def use_utf8_output() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def shown(path: str) -> str:
    # Un nombre de archivo no puede colar saltos de línea ni comandos en el registro.
    return "".join(ch if ch.isprintable() else "?" for ch in path)


def run_git(*args: str) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=False)


def git_failed(args: tuple[str, ...], result: subprocess.CompletedProcess[bytes]) -> SystemExit:
    detail = result.stderr.decode("utf-8", errors="replace").strip()
    return SystemExit(
        f"Falló «git {' '.join(args)}»: {detail}\nCorre este script dentro de tu repositorio, con git instalado."
    )


def tracked_files() -> list[str]:
    result = run_git("ls-files", "-z")
    if result.returncode != 0:
        raise git_failed(("ls-files",), result)
    return sorted(path for path in result.stdout.decode("utf-8").split("\0") if path)


def as_text(data: bytes) -> str:
    # Un archivo en UTF-16 con BOM (lo que escribe «>» en Windows PowerShell 5.1) se lee
    # como tal. En los demás se quitan los bytes nulos: así también se lee el texto de un
    # UTF-16 sin BOM o el que haya dentro de un archivo binario.
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return data.decode("utf-16", errors="replace").replace("\0", "")
    return data.replace(b"\0", b"").decode("utf-8", errors="replace")


def scan(text: str) -> list[tuple[int, str]]:
    """Devuelve (línea, tipo) por cada posible llave. Un mismo trozo cuenta una sola vez."""
    findings = []
    for number, line in enumerate(text.split("\n"), start=1):
        taken: list[tuple[int, int]] = []
        for kind, pattern in COMPILED:
            for match in pattern.finditer(line):
                start, end = match.span()
                if any(start < other_end and other_start < end for other_start, other_end in taken):
                    continue
                taken.append((start, end))
                findings.append((number, kind))
    return findings


def find_base() -> tuple[str, str] | None:
    """(rama, commit) del ancestro común de HEAD con origin/main o, sin remoto, con main."""
    for ref in BASE_REFS:
        result = run_git("merge-base", ref, "HEAD")
        if result.returncode == 0:
            return ref, result.stdout.decode("utf-8").strip()
    return None


def new_path(header: bytes) -> str:
    """La ruta de la línea «+++ b/<ruta>» de un diff, o "" si el archivo se borró."""
    name = header[4:].decode("utf-8", errors="replace")
    if name == "/dev/null":
        return ""
    if name.startswith('"') and name.endswith('"'):
        name = name[1:-1]
    return name.removeprefix("b/")


def scan_branch_commits(base_commit: str) -> list[tuple[str, str, int, str]]:
    """(commit, archivo, línea, tipo) por cada posible llave en las líneas que agregan los
    commits de la rama. Una llave borrada en un commit posterior sigue en el historial."""
    args = ("-c", "core.quotePath=false", "log", "-p", "--text", "--no-color", "--no-ext-diff",
            "--no-renames", "--format=@@commit %h", f"{base_commit}..HEAD")
    result = run_git(*args)
    if result.returncode != 0:
        raise git_failed(args, result)
    findings = []
    commit = path = ""
    in_header = False
    line_number = 0
    for raw in result.stdout.split(b"\n"):
        if raw.startswith(b"@@commit "):
            commit, path, in_header = raw[9:].decode("utf-8", errors="replace").strip(), "", False
        elif raw.startswith(b"diff --git "):
            path, in_header = "", True
        elif in_header:
            if raw.startswith(b"+++ "):
                path = new_path(raw)
            elif (hunk := HUNK.match(raw)) is not None:
                in_header, line_number = False, int(hunk.group(1))
        elif (hunk := HUNK.match(raw)) is not None:
            line_number = int(hunk.group(1))
        elif raw.startswith(b"+") and path:
            if path != SELF:
                findings.extend((commit, path, line_number, kind) for _, kind in scan(as_text(raw[1:])))
            line_number += 1
        elif raw.startswith(b" "):
            line_number += 1
    return findings


def main() -> int:
    use_utf8_output()
    paths = [path for path in tracked_files() if path != SELF]
    in_files = []
    for path in paths:
        file = ROOT / path
        if not file.is_file():
            continue
        for number, kind in scan(as_text(file.read_bytes())):
            in_files.append((path, number, kind))
    base = find_base()
    in_commits = scan_branch_commits(base[1]) if base else []

    if not (in_files or in_commits):
        commits = f" ni en los commits de tu rama que no están en {base[0]}" if base else ""
        print(f"No encontré llaves en los {len(paths)} archivos versionados{commits}.")
        return 0

    print("Encontré posibles llaves. No muestro su valor.")
    if in_files:
        print("En los archivos versionados:")
        for path, number, kind in in_files:
            print(f"- {shown(path)}, línea {number}: posible llave de {kind}")
    if in_commits:
        print(f"En los commits de tu rama que no están en {base[0]} (cuentan aunque ya no estén en el archivo):")
        for commit, path, number, kind in in_commits:
            print(f"- {shown(path)}, línea {number} del commit {commit}: posible llave de {kind}")
    print("Qué hacer:")
    print("1. Rota cada llave ya: revócala en el sitio de su proveedor y crea otra. Aunque la borres")
    print("   del archivo, sigue en el historial de git y pudo quedar en registros públicos.")
    print("2. Sácala del archivo. Si la necesitas en tu máquina, guárdala en un archivo .env")
    print("   (está en .gitignore) y léela desde una variable de entorno.")
    print("3. Haz commit y súbelo con git push.")
    if in_commits:
        print("4. Esta revisión sigue en rojo mientras un commit de tu rama traiga la llave, aunque ya")
        print("   no esté en el archivo. Cuando la hayas rotado, crea la rama de nuevo desde main y")
        print("   lleva ahí tus archivos de trabajo/, que ya no la tienen:")
        print("     git switch main")
        print("     git switch -c <rama-nueva>")
        print("     git checkout <rama-anterior> -- <carpeta trabajo/ de tu ejercicio>")
        print("   Haz commit, súbelo con git push -u origin <rama-nueva> y abre un PR nuevo. Cierra el")
        print("   PR anterior y borra la rama anterior en GitHub.")
    print("Si no es una llave real, cambia ese texto para que no parezca una.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
