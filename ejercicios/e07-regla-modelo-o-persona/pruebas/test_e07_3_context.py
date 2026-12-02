"""Pruebas de trabajo/CONTEXTO.md: el límite de contexto, el ticket y la alucinación (pasos 5 a 7 de GUIA.md).

Revisan la forma y que las cuentas sean coherentes: que el límite venga de la documentación
oficial de un proveedor, que los caracteres del ticket sean los de datos/ticket.txt, que los
tokens estimados guarden una proporción razonable y que «cabe» o «no cabe» siga a tus números.
No pueden revisar que el límite que copiaste sea el vigente.
"""

import re
from pathlib import Path
from urllib.parse import urlsplit

import revision as rv

EXERCISE_DIR = Path(__file__).resolve().parent.parent
FOLDER = "ejercicios/e07-regla-modelo-o-persona"
DOC = EXERCISE_DIR / "trabajo" / "CONTEXTO.md"
SHOWN = f"{FOLDER}/trabajo/CONTEXTO.md"
TICKET = EXERCISE_DIR / "datos" / "ticket.txt"
GUIDE = f"{FOLDER}/GUIA.md, sección «CONTEXTO.md»"
MIN_LIMIT = 1000
CHAR_TOLERANCE = 0.05
MIN_CHARS_PER_TOKEN = 2
MAX_CHARS_PER_TOKEN = 5
MIN_WORDS = 5

# La documentación oficial de los proveedores de modelos más usados. Si el tuyo no está, usa uno que sí.
OFFICIAL_DOMAINS = (
    "anthropic.com",
    "claude.com",
    "openai.com",
    "ai.google.dev",
    "cloud.google.com",
    "docs.mistral.ai",
    "learn.microsoft.com",
    "docs.aws.amazon.com",
    "docs.cohere.com",
    "llama.com",
    "api-docs.deepseek.com",
    "docs.x.ai",
)


def document() -> str:
    return rv.read_markdown(DOC, SHOWN)


def field(section_title: str, label: str) -> str:
    text = rv.section(document(), section_title, SHOWN)
    value = rv.labeled(text, label)
    if not value:
        rv.fail(f"En «## {section_title}» de {SHOWN}, completa la línea «{label}:» después de los dos puntos ({GUIDE}).")
    return value


def whole_number(value: str) -> int | None:
    """Un número entero escrito completo: 200000, 200.000, 200,000 o 200 000."""
    match = re.search(r"(?<![\w.,])\d{1,3}(?:[.,  ]\d{3})+(?![\w.,]\d)|(?<![\w.,])\d+(?![\w.,]\d)", value)
    if match is None or re.search(r"\d\s*[kKmM]\b", value):
        return None
    return int(re.sub(r"\D", "", match.group(0)))


def limit_in_tokens() -> int:
    value = field("Límite de contexto", "Límite (tokens)")
    limit = whole_number(value)
    if limit is None:
        rv.fail(
            f"«Límite (tokens):» en {SHOWN} debe ser el número completo de tokens, sin «K» ni «M»: por ejemplo 128.000 "
            f"y no 128K. Escribiste: «{value}»."
        )
    return limit


def ticket_chars() -> int:
    if not TICKET.is_file():
        rv.fail(f"No encontré {FOLDER}/datos/ticket.txt. Está protegido: devuélvelo con git checkout origin/main -- {FOLDER}/datos/ticket.txt")
    return len(TICKET.read_text(encoding="utf-8").replace("\r\n", "\n"))


def test_context_limit_comes_from_official_docs():
    problems = []
    for label in ("Modelo", "Campo o fila"):
        if rv.words(field("Límite de contexto", label)) < 1:
            problems.append(f"«{label}:» está vacío.")
    limit = limit_in_tokens()
    if limit < MIN_LIMIT:
        problems.append(f"«Límite (tokens):» dice {limit}. El límite de contexto de un modelo actual es de miles de tokens: revisa el número.")
    source = field("Límite de contexto", "Fuente")
    url = re.search(r"https?://[^\s)>\]]+", source)
    if url is None:
        problems.append("«Fuente:» debe traer la dirección de la página, completa, empezando por https://.")
    else:
        parts = urlsplit(url.group(0))
        host = (parts.hostname or "").lower()
        if parts.scheme != "https":
            problems.append("La dirección de «Fuente:» debe empezar por https://.")
        elif not any(host == domain or host.endswith("." + domain) for domain in OFFICIAL_DOMAINS):
            problems.append(
                f"«Fuente:» apunta a {host}, que no es la documentación oficial de un proveedor de la lista de la GUIA. "
                "Un blog o un resumen puede estar viejo: busca el dato en la documentación del proveedor."
            )
    if problems:
        rv.fail(f"«## Límite de contexto» en {SHOWN}:\n- " + "\n- ".join(problems) + f"\nVer {GUIDE}.")


def test_ticket_size_estimate_is_consistent():
    limit = limit_in_tokens()
    expected = ticket_chars()
    problems = []
    chars_text = field("¿Cabe el ticket?", "Caracteres")
    chars = whole_number(chars_text)
    if chars is None:
        problems.append("«Caracteres:» debe ser un número entero.")
    elif abs(chars - expected) > expected * CHAR_TOLERANCE:
        problems.append(
            f"«Caracteres:» dice {chars}, y datos/ticket.txt no tiene esa cantidad (se acepta una diferencia de 5 %). "
            "Cuenta los caracteres de todo el archivo, con los espacios: la GUIA trae un comando para hacerlo."
        )
    tokens = whole_number(field("¿Cabe el ticket?", "Tokens estimados"))
    if tokens is None or tokens == 0:
        problems.append("«Tokens estimados:» debe ser un número entero mayor que 0.")
    elif chars is not None:
        ratio = chars / tokens
        if not MIN_CHARS_PER_TOKEN <= ratio <= MAX_CHARS_PER_TOKEN:
            problems.append(
                f"Tus números dan {rv.shown_number(ratio)} caracteres por token. En español, un token son unos 3 o 4 "
                f"caracteres: la proporción debe quedar entre {MIN_CHARS_PER_TOKEN} y {MAX_CHARS_PER_TOKEN}."
            )
    conclusion = rv.normalize(field("¿Cabe el ticket?", "Conclusión"))
    says = "no cabe" if conclusion.startswith("no cabe") else "cabe" if conclusion.startswith("cabe") else None
    if says is None:
        problems.append("«Conclusión:» debe empezar por «cabe» o por «no cabe».")
    elif tokens:
        fits = tokens <= limit
        if (says == "cabe") != fits:
            problems.append(
                f"«Conclusión:» dice «{says}», pero con tus números ({tokens} tokens estimados y un límite de {limit}) "
                f"el ticket {'sí cabe' if fits else 'no cabe'}."
            )
    text = rv.section(document(), "¿Cabe el ticket?", SHOWN)
    rest = "\n".join(line for line in text.split("\n") if rv.labeled(line, "Caracteres") is None and rv.labeled(line, "Tokens estimados") is None)
    if rv.own_words(rest) < MIN_WORDS + 3:
        problems.append("Después de «Conclusión:», o debajo, escribe una oración que explique tu conclusión.")
    if problems:
        rv.fail(f"«## ¿Cabe el ticket?» en {SHOWN}:\n- " + "\n- ".join(problems) + f"\nVer {GUIDE}.")


def test_hallucination_example_cites_a_rule():
    problems = []
    rule = field("Alucinación", "Regla")
    number = re.fullmatch(r"\s*(?:regla\s*)?([1-9])\s*\.?\s*", rule, flags=re.IGNORECASE)
    if number is None:
        problems.append("«Regla:» debe ser el número de una regla de la política, del 1 al 9.")
    for label in ("El modelo diría", "La política dice", "Por qué es un problema para la tienda"):
        if rv.words(field("Alucinación", label)) < MIN_WORDS:
            problems.append(f"«{label}:» necesita {MIN_WORDS} palabras o más.")
    if problems:
        rv.fail(f"«## Alucinación» en {SHOWN}:\n- " + "\n- ".join(problems) + f"\nVer {GUIDE}.")
