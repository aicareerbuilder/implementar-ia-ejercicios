# Expediente: el caso de los reembolsos

Todo lo que hay en esta carpeta es ficticio: la tienda, sus pedidos, sus clientes y sus mensajes. La tienda no tiene nombre y no imita a ninguna empresa real. Ningún mensaje trae datos de personas reales.

## El caso

Una tienda en línea usa un asistente que redacta las respuestas a las solicitudes de reembolso. Dana, la líder de soporte, encontró un problema: ayer el asistente le dijo a un cliente que tenía 60 días para pedir un reembolso. La política dice 30.

Los tres ejercicios trabajan sobre este caso.

## Qué hay aquí

| Archivo | Qué es |
|---|---|
| [`politica-de-reembolsos.md`](politica-de-reembolsos.md) | La política de la tienda. Sus reglas van numeradas y los ejercicios las citan por número. |
| [`solicitudes.jsonl`](solicitudes.jsonl) | 30 solicitudes de reembolso del historial de la tienda, una por línea. Cada línea es un objeto JSON. |

## Los campos de cada solicitud

Cada línea es una solicitud tal como llegó por el formulario de la tienda.

| Campo | Qué es |
|---|---|
| `request_id` | Identificador de la solicitud, de `S-001` a `S-030`. |
| `order_id` | Número de pedido que escribió el cliente. Es `null` si no lo escribió: entonces la tienda no puede revisar el pedido y los demás datos son los que el cliente puso en el formulario. |
| `product` | Qué compró. |
| `product_type` | `physical` (producto físico), `digital` (producto digital) o `gift_card` (tarjeta de regalo). |
| `amount_cop` | Lo que pagó, en pesos colombianos. Es un número entero, sin puntos. |
| `delivery_date` | Fecha de entrega. En un producto digital o una tarjeta de regalo, la fecha en que se envió. Formato `AAAA-MM-DD`. |
| `request_date` | Fecha en que el cliente pidió el reembolso. Formato `AAAA-MM-DD`. |
| `used` | `true` si el cliente usó el producto. En un producto digital, `true` quiere decir que ya lo descargó. |
| `customer_message` | Lo que escribió el cliente. |

Los días desde la entrega se cuentan como dice la política: el día de la entrega es el día 0.

## Cómo leer las solicitudes en Python

Desde la raíz del repositorio:

```python
import json
from pathlib import Path

lines = Path("expediente/solicitudes.jsonl").read_text(encoding="utf-8").splitlines()
refund_requests = [json.loads(line) for line in lines if line.strip()]
print(len(refund_requests))  # 30
```
