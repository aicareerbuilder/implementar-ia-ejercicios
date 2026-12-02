"""Las tareas que resuelve una regla en el código, sin modelo y sin una persona.

Cada función cabe en 1 o 2 líneas. Las fechas llegan como texto AAAA-MM-DD, como en
expediente/solicitudes.jsonl. GUIA.md, sección «Las 4 reglas», dice qué devuelve cada una.
Cuando escribas una, borra su línea raise NotImplementedError.
"""

from datetime import date


def days_since_delivery(delivery_date: str, request_date: str) -> int:
    """Días desde la entrega hasta la solicitud. El día de la entrega es el día 0."""
    raise NotImplementedError("Falta escribir days_since_delivery.")


def within_defect_window(days: int) -> bool:
    """True si un producto defectuoso pedido `days` días después de la entrega sigue dentro de su plazo."""
    raise NotImplementedError("Falta escribir within_defect_window.")


def amount_over_limit(amount_cop: int) -> bool:
    """True si el monto pasa del tope de la regla 7."""
    raise NotImplementedError("Falta escribir amount_over_limit.")


def missing_order_number(order_id: str | None) -> bool:
    """True si la solicitud no trae el número de pedido."""
    raise NotImplementedError("Falta escribir missing_order_number.")
