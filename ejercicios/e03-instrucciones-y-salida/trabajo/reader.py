"""Lector de la salida cruda del modelo.

Escribe read_output como dice GUIA.md (paso 8 y la sección «El lector»). No le
cambies el nombre a la función ni a ReadResult: las pruebas los importan así.
"""

from __future__ import annotations

import json
from dataclasses import dataclass

from pydantic import ValidationError

from output_model import AssistantOutput


@dataclass(frozen=True)
class ReadResult:
    """El resultado de leer una salida.

    Si salió bien: ok=True, output con el AssistantOutput y error=None.
    Si no: ok=False, output=None y error con un texto en español que dice qué falló.
    """

    ok: bool
    output: AssistantOutput | None = None
    error: str | None = None


def read_output(raw: str) -> ReadResult:
    """Lee el texto crudo que devolvió el modelo y lo valida con AssistantOutput.

    Nunca lanza: si algo sale mal, devuelve ReadResult(ok=False, error="...").
    """
    raise NotImplementedError("Escribe read_output en trabajo/reader.py: ver GUIA.md, paso 8.")
