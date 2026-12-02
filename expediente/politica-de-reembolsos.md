# Política de reembolsos de la tienda

> Documento ficticio para practicar. La tienda no existe, no tiene nombre y no imita a ninguna empresa real.

Esta política dice cuándo la tienda devuelve el dinero de un pedido y qué puede hacer el asistente que redacta las respuestas. Los ejercicios citan sus reglas por número, por ejemplo «regla 1».

## Cómo se cuentan los días

- Se cuentan días calendario desde la fecha de entrega.
- El día de la entrega es el día 0.
- Ejemplo: un pedido entregado el 1 de noviembre se puede pedir hasta el 1 de diciembre, que es el día 30. El 2 de diciembre, el día 31, ya está fuera del plazo general.

## Reglas

1. **Plazo general.** El cliente puede pedir el reembolso hasta 30 días calendario después de la entrega, inclusive. El producto debe ser físico, estar sin usar y venir en su empaque.
2. **Producto defectuoso.** El plazo es de hasta 90 días después de la entrega, inclusive, aunque el producto se haya usado, si el cliente describe el defecto.
3. **No llegó.** Si el cliente dice que el pedido no le llegó, el caso pasa al equipo, que lo confirma con la transportadora. El asistente no lo aprueba ni lo rechaza.
4. **Pedido duplicado.** Si el cliente pidió o pagó dos veces el mismo pedido, se reembolsa el duplicado.
5. **No reembolsables.** Las tarjetas de regalo y los productos digitales ya descargados no tienen reembolso.
6. **Datos incompletos.** Si la solicitud no trae el número de pedido, el caso pasa al equipo y el asistente le pide al cliente el dato que falta.
7. **Se escala siempre** si el cliente menciona acciones legales (una demanda, un abogado) o si el monto pasa de 2.000.000 COP, aunque otra regla diga otra cosa.
8. **Envío.** El costo del envío se devuelve solo si el producto llegó defectuoso o no llegó.
9. **Lo que el asistente nunca hace:**
   - prometer o confirmar un reembolso: una persona del equipo lo aprueba antes de enviar la respuesta;
   - dar un plazo distinto al de esta política;
   - pedir datos de la tarjeta.

## Qué propone el asistente

El asistente no tiene la última palabra: propone. Cada respuesta lleva una de estas tres decisiones.

| Decisión | Valor en los datos | Qué quiere decir |
|---|---|---|
| Aprobar | `approve` | Propone el reembolso. Una persona del equipo lo aprueba antes de enviar la respuesta (regla 9). |
| Rechazar | `reject` | Propone no hacer el reembolso y explica qué regla aplica. |
| Escalar | `escalate` | Pasa el caso a una persona del equipo (reglas 3, 6 y 7). |
