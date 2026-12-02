# E07 · Regla, modelo o persona

Practicas el tema 5 de la ruta, «Qué puede y qué no puede un modelo». Pide Python básico: escribir cuatro funciones de una o dos líneas. No necesitas una llave de un modelo de IA.

## La historia

Dana, la líder de soporte, quiere saber qué puede hacer el asistente antes de seguir. Te pasa una lista de 10 tareas del proceso de reembolsos y te pregunta, para cada una, quién debería hacerla: una regla en el código, un modelo o una persona.

No todo necesita IA. Lo que es una cuenta exacta lo hace mejor una regla de dos líneas: no se equivoca y no cuesta nada. Lo que pide leer lenguaje libre lo hace un modelo. Y lo que tiene consecuencias graves o es ambiguo lo decide una persona.

Tu trabajo tiene tres partes: el reparto de las 10 tareas, las 4 tareas de regla escritas en código y una nota para Dana sobre los límites del modelo: cuánto texto acepta, si un ticket completo cabe y qué pasa cuando inventa.

## Qué hay en esta carpeta

| Archivo | Qué es | ¿Lo cambias? |
|---|---|---|
| [`datos/tareas.json`](datos/tareas.json) | Las 10 tareas, de T01 a T10, cada una con un ejemplo | No |
| [`datos/ticket.txt`](datos/ticket.txt) | Un ticket completo: las instrucciones con la política, la solicitud con el mensaje del cliente y el borrador del asistente | No |
| [`trabajo/reparto.json`](trabajo/reparto.json) | Tu reparto de las 10 tareas | Sí |
| [`trabajo/rules.py`](trabajo/rules.py) | Tus 4 funciones | Sí |
| [`trabajo/CONTEXTO.md`](trabajo/CONTEXTO.md) | Tu nota sobre los límites del modelo | Sí |
| `pruebas/` | Las pruebas que corren en GitHub Actions | No |

## Regla, modelo o persona

- **Regla en el código** cuando la lógica es exacta y no cambia: contar días o ver si un campo llegó vacío.
- **Modelo** cuando hay que leer lenguaje libre: entender si el mensaje describe un defecto o solo un cambio de opinión.
- **Persona** cuando un error tiene consecuencias graves o la política se lo da al equipo: en la tienda, una persona aprueba cada respuesta antes de enviarla (regla 9).

En 8 de las 10 tareas, la [política](../../expediente/politica-de-reembolsos.md) deja claro quién la hace. En las otras 2 se puede defender más de una respuesta: ahí las pruebas solo piden tu motivo.

## El reparto

En `trabajo/reparto.json`, un objeto por tarea. El archivo ya trae las 10 con su id:

```json
{"tarea": "T99", "quien": "regla", "regla": 5, "por_que": "Ver si el tipo de producto es gift_card es comparar un campo con un valor fijo, siempre igual y sin costo."}
```

- `tarea`: el id de la tarea en `datos/tareas.json`. No lo cambies.
- `quien`: `"regla"`, `"modelo"` o `"persona"`, en minúsculas.
- `regla`: el número de la regla de la política que lo decide, del 1 al 9, sin comillas.
- `por_que`: tu motivo, con 12 palabras o más.

El ejemplo es solo de forma, con una tarea que no está en la lista. El motivo de cada tarea lo escribes tú.

## Las 4 reglas

En `trabajo/rules.py`, cada función cabe en una o dos líneas. Borra su `raise NotImplementedError` cuando la escribas.

| Función | Qué devuelve |
|---|---|
| `days_since_delivery(delivery_date, request_date)` | Los días desde la entrega hasta la solicitud, como número entero. Las fechas llegan como texto `AAAA-MM-DD` y el día de la entrega es el día 0. Pista: `date.fromisoformat`. |
| `within_defect_window(days)` | `True` si un producto defectuoso pedido `days` días después de la entrega sigue dentro del plazo de la regla 2, con el último día incluido. |
| `amount_over_limit(amount_cop)` | `True` si el monto pasa del tope de la regla 7. «Pasa de» quiere decir mayor que: justo en el tope no pasa. |
| `missing_order_number(order_id)` | `True` si la solicitud no trae número de pedido (regla 6): `None` o un texto vacío. |

Las pruebas corren cada función con las 30 solicitudes de [`expediente/solicitudes.jsonl`](../../expediente/solicitudes.jsonl) y con los bordes de la política: el día 90, el monto justo en el tope y un número de pedido vacío.

## CONTEXTO.md

Tres secciones. Completa cada línea después de sus dos puntos.

### Límite de contexto

La ventana de contexto es lo máximo que el modelo puede tener en cuenta en una llamada, en tokens: lo que recibe y lo que escribe.

- **Modelo:** un modelo actual de un proveedor.
- **Campo o fila:** el nombre exacto del campo o de la fila de la documentación donde aparece el límite.
- **Límite (tokens):** el número completo, sin «K» ni «M»: `200.000`, no `200K`.
- **Fuente:** la dirección de la página, completa. Tiene que ser la documentación oficial del proveedor, en uno de estos dominios: `anthropic.com`, `claude.com`, `openai.com`, `ai.google.dev`, `cloud.google.com`, `docs.mistral.ai`, `learn.microsoft.com`, `docs.aws.amazon.com`, `docs.cohere.com`, `llama.com`, `api-docs.deepseek.com` o `docs.x.ai`. Un blog o un resumen puede estar viejo.

Para los modelos de Anthropic, el límite está en [Descripción general de los modelos](https://platform.claude.com/docs/es/models/overview), en español.

### ¿Cabe el ticket?

`datos/ticket.txt` es todo lo que recibe el modelo en una sola llamada: las instrucciones con la política, la solicitud con un mensaje de unas 400 palabras y el borrador.

- **Caracteres:** cuéntalos con los espacios. Desde la raíz del repositorio:

  ```
  python -c "from pathlib import Path; print(len(Path('ejercicios/e07-regla-modelo-o-persona/datos/ticket.txt').read_text(encoding='utf-8')))"
  ```

- **Tokens estimados:** en español, un token son unos 3 o 4 caracteres. Divide tus caracteres entre la proporción que elijas, entre 2 y 5, y redondea.
- **Conclusión:** empieza por `cabe` o por `no cabe`, según tus tokens y tu límite. Después, una oración que lo explique.

Las pruebas aceptan una diferencia de 5 % en los caracteres.

### Alucinación

Una alucinación es cuando el modelo escribe algo que suena bien pero es falso. Escribe un ejemplo corto de lo que inventaría sobre la política si no la tuviera en el contexto:

- **Regla:** el número de la regla, del 1 al 9.
- **El modelo diría:** lo que respondería mal.
- **La política dice:** lo que dice de verdad.
- **Por qué es un problema para la tienda:** qué le cuesta ese error.

## Pasos

1. **Crea tu rama** a partir de `main`:

   ```
   git switch main
   git switch -c e07-reparto
   ```

2. **Lee las 10 tareas** en `datos/tareas.json` y la [política](../../expediente/politica-de-reembolsos.md).
3. **Escribe tu reparto** en `trabajo/reparto.json`, como dice [El reparto](#el-reparto). Revísalo:

   ```
   python -m pytest -c pytest.ini ejercicios/e07-regla-modelo-o-persona/pruebas/test_e07_1_split.py
   ```

4. **Escribe las 4 funciones** en `trabajo/rules.py`, como dice [Las 4 reglas](#las-4-reglas). Revísalas con `pruebas/test_e07_2_rules.py`, como en el paso 3.
5. **Busca el límite de contexto** de un modelo en su documentación oficial y complétalo en `trabajo/CONTEXTO.md`.
6. **Cuenta el ticket** y escribe si cabe.
7. **Escribe tu ejemplo de alucinación.** Revisa los pasos 5 a 7 con `pruebas/test_e07_3_context.py`.
8. **Haz commit y súbelo:**

   ```
   git add ejercicios/e07-regla-modelo-o-persona/trabajo
   git commit -m "E07: quién hace cada tarea, las reglas en código y los límites del modelo"
   git push -u origin e07-reparto
   ```

9. **Abre el PR** de `e07-reparto` contra el `main` de tu copia. En la descripción, escribe debajo de cada comentario de la plantilla: qué cambió, por qué y cómo lo probaste. Si haces la carrera en AI Digital Certification, pega tu código de verificación en la primera línea de la descripción, antes de «Qué cambió». Lo encuentras en el mini-proyecto del tema. Así la app sabe que el PR es tuyo, y el check «Descripción del PR» sigue igual.
10. **Revisa los checks del PR:** «E07 · Regla, modelo o persona» y «Descripción del PR» deben quedar en verde.

## Cómo correr las pruebas en tu máquina

Desde la raíz del repositorio, con el entorno activado (mira «Cómo empezar» en el [README](../../README.md)):

```
python -m pytest -c pytest.ini ejercicios/e07-regla-modelo-o-persona/pruebas
```

Al empezar fallan las 6: es lo esperado. Cada prueba que falla dice qué falta y qué archivo mirar. Las mismas pruebas corren solas en GitHub Actions cada vez que haces `git push`.

## Qué cuenta como terminado

- El PR de `e07-reparto` abierto contra el `main` de tu copia.
- El check «E07 · Regla, modelo o persona» en verde.
- La descripción del PR con «Qué cambió», «Por qué» y «Cómo lo probé», con tu texto debajo de cada una.

Las pruebas no pueden revisar que el límite que copiaste sea el vigente, que tus motivos convenzan ni que tu ejemplo de alucinación sea creíble. El check verde es evidencia de que las pruebas pasaron con tu trabajo, nada más.

## Si algo sale mal

| Qué ves | Qué hacer |
|---|---|
| `reparto.json no es JSON válido` | El mensaje dice la línea. Revisa las comillas dobles y que no sobre una coma después del último objeto. |
| `Todavía falta escribir …` | Borra la línea `raise NotImplementedError` de esa función y escribe la tuya. |
| `«Fuente:» apunta a …` | Busca el límite en la documentación del proveedor, no en un blog. |
| **Revisión de la plantilla** sale en rojo | Cambiaste un archivo fuera de `trabajo/` o subiste algo que parece una llave. Su mensaje dice qué archivo es y qué hacer. |

## Para saber más

- [Introducción a los modelos de lenguaje grandes](https://developers.google.com/machine-learning/crash-course/llm?hl=es-419): curso de Google, en español.
- [Descripción general de los modelos](https://platform.claude.com/docs/es/models/overview): la ficha de cada modelo de Anthropic, con su contexto, en español.
- [Reducir las alucinaciones](https://platform.claude.com/docs/es/test-and-evaluate/strengthen-guardrails/reduce-hallucinations): documentación de Claude, en español.
- [People + AI Guidebook: User Needs + Defining Success](https://pair.withgoogle.com/chapter/user-needs/): cuándo la IA aporta algo que una regla o una persona no; Google, en inglés.
