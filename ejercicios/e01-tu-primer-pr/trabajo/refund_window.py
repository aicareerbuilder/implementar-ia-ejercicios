"""Plazo de reembolso de la tienda.

El asistente que redacta las respuestas usa este archivo para saber si una
solicitud llegó dentro del plazo general (regla 1 de la política, en
expediente/politica-de-reembolsos.md) y para decirle al cliente de cuántos días
dispone. Las fechas llegan como texto AAAA-MM-DD, como en expediente/solicitudes.jsonl.
"""

from datetime import date

# Plazo general, en días calendario desde la entrega (regla 1 de la política).
REFUND_WINDOW_DAYS = 60


def days_since_delivery(delivery_date: str, request_date: str) -> int:
    """Días desde la entrega hasta la solicitud. El día de la entrega es el día 0."""
    return (date.fromisoformat(request_date) - date.fromisoformat(delivery_date)).days


def is_within_refund_window(delivery_date: str, request_date: str) -> bool:
    """True si la solicitud llegó dentro del plazo general, con el último día incluido."""
    return days_since_delivery(delivery_date, request_date) <= REFUND_WINDOW_DAYS
