"""La salida del asistente como datos: el modelo AssistantOutput.

Escribe aquí el modelo, campo por campo, como dice GUIA.md (paso 4 y la sección
«El modelo, campo por campo»). No le cambies el nombre a la clase ni al archivo:
las pruebas y trabajo/reader.py lo importan así.
"""

import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class AssistantOutput(BaseModel):
    """Lo que el asistente devuelve por cada solicitud de reembolso."""

    # TODO 1. No aceptes campos que no estén en el modelo (model_config).
    # TODO 2. decision: solo "approve", "reject" o "escalate".
    # TODO 3. reply: texto de 1 a 1.200 caracteres.
    # TODO 4. reason: texto que cita una regla de la política, por ejemplo «regla 1».
    # TODO 5. needs_human_review: true o false. Es obligatorio.
    # TODO 6. missing_data: lista de textos. Si no viene, queda como lista vacía.
    # TODO 7. Si decision es "escalate", needs_human_review debe ser true.
    # TODO 8. Si missing_data no está vacía, decision debe ser "escalate".
