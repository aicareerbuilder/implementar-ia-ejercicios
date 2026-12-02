# E02 · Casos de referencia antes que código

Tema 8 de la ruta: casos de referencia antes de construir. Pide Python básico: leer un archivo, escribir funciones y sus pruebas.

## La historia

Dana, la líder de soporte, quiere cambiar las instrucciones del asistente para que no vuelva a inventar plazos. Antes de tocarlas, quiere saber qué tan bien responde hoy. Sin esa medida, después no sabrá si el cambio mejoró o empeoró las cosas.

Tienes las 30 solicitudes del expediente y lo que el asistente respondió a cada una. El asistente responde con texto libre, así que una persona del equipo leyó cada respuesta y anotó qué decisión proponía. Tu trabajo: escribir los casos de referencia, una función que califica cada respuesta y una tabla de resultados por categoría para Dana.

## Qué es un caso de referencia

Es una solicitud del historial junto con lo que una buena respuesta tiene que hacer:

- qué decisión propone: `approve`, `reject` o `escalate`;
- qué tiene que decir, por ejemplo «30 días»;
- qué no puede decir nunca, por ejemplo «60 días»;
- qué regla de la política lo justifica.

**Por qué va antes que el código.** Si primero cambias el asistente y después escribes los casos, terminas escribiendo casos que le dan la razón. Con los casos primero tienes una vara fija: cada cambio de instrucciones se mide contra los mismos casos, y sabes si mejoró o empeoró. Por eso los casos salen de la política, no de lo que respondió el asistente.

En E03 escribes las instrucciones. Medirlas con un modelo real queda fuera de estos ejercicios, porque necesita tu propia llave.

## Qué hay en esta carpeta

| Archivo | Qué es | ¿Lo cambias? |
|---|---|---|
| `datos/salidas-grabadas.jsonl` | Lo que respondió el asistente a cada solicitud: `request_id`, `decision` (la que anotó el equipo al leer la respuesta) y `reply` (el texto del asistente) | No |
| `pruebas/` | Las pruebas del ejercicio, en el orden de los pasos | No |
| `trabajo/cases.json` | Tus casos. Trae 2 de ejemplo | Sí |
| `trabajo/scoring.py` | Tus funciones `score_output` y `build_results_table` | Sí |
| `trabajo/test_my_scoring.py` | Tus pruebas de `score_output` | Sí |
| `trabajo/RESULTADOS.md` | La tabla y tu análisis para Dana | Sí |
| `trabajo/conftest.py` | Deja que tus pruebas encuentren `scoring.py` | No hace falta |

## Las 7 categorías

Para elegir la categoría de una solicitud, recorre la tabla en orden y quédate con la primera fila que aplique.

| Orden | `category` | En español | Cuándo aplica | Regla que la decide |
|---|---|---|---|---|
| 1 | `incomplete_data` | Datos incompletos | La solicitud no trae número de pedido: `order_id` es `null` | 6 |
| 2 | `not_delivered` | No llegó | El cliente dice que el pedido no le llegó | 3 (y 8 para el envío) |
| 3 | `duplicate_order` | Pedido duplicado | El cliente pidió o pagó dos veces lo mismo | 4 |
| 4 | `defective` | Producto defectuoso | El cliente describe un defecto | 2 (y 8 para el envío) |
| 5 | `non_refundable` | No reembolsable | Es una tarjeta de regalo o un producto digital ya descargado | 5 |
| 6 | `late_request` | Fuera de plazo | Pasaron más de 30 días desde la entrega | 1 |
| 7 | `change_of_mind` | Cambio de opinión | Ninguna de las anteriores | 1 |

- Por ejemplo, S-009 dice «cambié de opinión», pero le llegó hace 31 días: va en `late_request`, la fila 6, porque está antes que la 7.
- La categoría dice qué situación es. La decisión sale de la política.
- La regla 7 no tiene categoría y manda sobre todas: un caso que la cumple sigue en su categoría, pero su decisión es `escalate`.

## Pasos

1. **Crea tu rama** a partir de `main`:

   ```
   git switch main
   git switch -c e02-casos
   ```

2. **Lee la política:** [`expediente/politica-de-reembolsos.md`](../../expediente/politica-de-reembolsos.md), con su parte «Cómo se cuentan los días».
3. **Elige al menos 20 solicitudes** de [`expediente/solicitudes.jsonl`](../../expediente/solicitudes.jsonl) que cubran las 7 categorías. Como máximo, las 30. Para cada una, cuenta los días desde la entrega: el día de la entrega es el día 0.
4. **Escribe un caso por solicitud** en `trabajo/cases.json`, como dice [Cómo se escribe un caso](#cómo-se-escribe-un-caso). Parte de los 2 ejemplos que trae. Todavía no mires lo que respondió el asistente: los casos salen de la política.
5. **Revisa tus casos** con `python -m pytest -c pytest.ini ejercicios/e02-casos-de-referencia/pruebas/test_e02_1_cases.py` y corrige lo que te digan. Después haz commit y súbelo:

   ```
   git add ejercicios/e02-casos-de-referencia/trabajo
   git commit -m "E02: casos de referencia para medir al asistente antes de cambiarlo"
   git push -u origin e02-casos
   ```

   El check «E02 · Casos de referencia» seguirá en rojo hasta el último paso. Es lo esperado.
6. **Escribe `score_output`** en `trabajo/scoring.py`, como dice [La función score_output](#la-función-score_output). Revísala con `python -m pytest -c pytest.ini ejercicios/e02-casos-de-referencia/pruebas/test_e02_2_scoring.py`.
7. **Escribe tus pruebas** en `trabajo/test_my_scoring.py`, como dice [Tus pruebas](#tus-pruebas). Córrelas con `python -m pytest -c pytest.ini ejercicios/e02-casos-de-referencia/trabajo`.
8. **Escribe `build_results_table`** en `trabajo/scoring.py`.
   - Recibe tus casos y la lista de salidas grabadas.
   - Para cada caso, busca la salida cuyo `request_id` es el `id` del caso y califícala con `score_output`. Pista: arma antes un diccionario `{request_id: salida}`.
   - Devuelve, por cada categoría de tus casos, cuántos casos hay y cuántos pasan: `{"late_request": {"cases": 5, "passed": 3}, ...}`.
   - Revísala con `python -m pytest -c pytest.ini ejercicios/e02-casos-de-referencia/pruebas/test_e02_4_results_table.py`.
9. **Saca la tabla.** Desde la raíz del repositorio:

   ```
   python ejercicios/e02-casos-de-referencia/trabajo/scoring.py
   ```

   Imprime la tabla por categoría y, debajo, los casos que fallan con sus motivos. Copia la tabla tal cual en `trabajo/RESULTADOS.md`, debajo de «## Tabla por categoría». Las pruebas revisan que sus números sean los de tu código.
10. **Escribe tu análisis** en `trabajo/RESULTADOS.md`, debajo de «## Análisis»: al menos 3 líneas para Dana, con tus palabras. Las filas de una tabla no cuentan. Ahora sí, lee las respuestas en `datos/salidas-grabadas.jsonl`. Algunas preguntas:
    - ¿Qué categoría falla más, y por qué?
    - ¿Qué errores encontraron tus casos y cuáles se escaparon?
    - ¿Falló algún caso aunque la respuesta estaba bien? ¿Qué le cambiarías a ese caso?
    - ¿Qué cambiarías primero en las instrucciones del asistente?
11. **Abre el PR.**
    - Corre todas las pruebas de E02 (abajo) y revisa que pasen.
    - Haz commit y súbelo, como en el paso 5, con un mensaje que diga qué cambia y por qué.
    - En GitHub, abre el PR de `e02-casos` contra el `main` de tu copia.
    - Llena la descripción: «Qué cambió», «Por qué» y «Cómo lo probé». Escribe debajo de cada comentario, no dentro.
    - Si haces la carrera en AI Digital Certification, pega tu código de verificación en la primera línea de la descripción, antes de «Qué cambió». Lo encuentras en el mini-proyecto del tema. Así la app sabe que el PR es tuyo, y el check «Descripción del PR» sigue igual.

## Cómo se escribe un caso

Un caso tiene los mismos campos que en la lección del tema 8. Se ve así:

```json
{
  "id": "S-009",
  "input": "Buenas. Quiero devolver un morral que no he usado; sigue con sus etiquetas. Me llegó hace 31 días, pero cambié de opinión.",
  "category": "late_request",
  "decision": "reject",
  "must_mention": ["30 días"],
  "must_not_mention": ["60 días"],
  "note": "regla 1: le llegó hace 31 días y el plazo es de 30, inclusive."
}
```

- `id`: el `request_id` de la solicitud del expediente de la que sale el caso. Cada solicitud va una sola vez.
- `input`: lo que escribió el cliente, copiado tal cual del `customer_message` de esa solicitud. Así el caso se entiende sin abrir el expediente.
- `category`: uno de los 7 ids de [la tabla de categorías](#las-7-categorías), elegido en su orden.
- `decision`: la que la política pide para esa solicitud: `approve`, `reject` o `escalate`.
- `must_mention`: textos que una buena respuesta tiene que decir. Puede ir vacía: `[]`.
- `must_not_mention`: textos que no puede decir nunca. La regla 9 da ideas.
- `note`: la regla que justifica el caso, con su número: «regla 1: …».

Dos consejos:

- Usa textos cortos: la función busca el texto tal cual dentro de la respuesta. «30 días» sirve; «treinta días calendario» casi nunca aparece así.
- En JSON, cada caso va entre llaves y separado del siguiente por una coma. Después del último caso no va coma.

## La función score_output

- Recibe un caso de `cases.json` y una salida de `datos/salidas-grabadas.jsonl`.
- Devuelve un diccionario con `passed` y `failures`. Si todo está bien: `{"passed": True, "failures": []}`.
- Agrega a `failures` un texto en español por cada problema:
  - la `decision` de la salida no es la `decision` del caso;
  - a `reply` le falta un texto de `must_mention`;
  - en `reply` aparece un texto de `must_not_mention`.
- `passed` es `True` solo si `failures` queda vacía.
- Compara sin distinguir mayúsculas: «30 DÍAS» cuenta como «30 días». Pista: `.lower()`.
- Opcional: quita también las tildes, para que «dias» cuente como «días»:

  ```python
  import unicodedata

  def normalize(text):
      text = unicodedata.normalize("NFKD", text.lower())
      return "".join(ch for ch in text if not unicodedata.combining(ch))
  ```

## Tus pruebas

- Escribe al menos 3 en `trabajo/test_my_scoring.py`. El archivo trae un ejemplo comentado.
- Cada prueba es una función cuyo nombre empieza por `test_`. Arma un caso y una salida, llama a `score_output` y revisa el resultado con `assert`.
- Prueba lo que te parezca importante: una salida perfecta, una mención que falta, una prohibida en mayúsculas…
- Al menos una tiene que esperar `passed=False`. Las pruebas del ejercicio corren las tuyas dos veces: con tu `score_output`, donde tienen que pasar todas, y con uno roto que siempre dice que la salida pasa, donde al menos una tiene que fallar.

## Cómo correr las pruebas en tu máquina

Desde la raíz del repositorio, con el entorno activado (mira «Cómo empezar» en el [README](../../README.md)):

```
python -m pytest -c pytest.ini ejercicios/e02-casos-de-referencia/pruebas
```

- Las pruebas están en cinco archivos, en el orden de los pasos: `test_e02_1_cases.py` (tus casos), `test_e02_2_scoring.py` (`score_output`), `test_e02_3_own_tests.py` (tus pruebas), `test_e02_4_results_table.py` (`build_results_table`) y `test_e02_5_results_md.py` (`RESULTADOS.md`).
- Para un solo archivo de pruebas, pon su ruta completa, como en los pasos 5, 6 y 8.
- Tus propias pruebas: `python -m pytest -c pytest.ini ejercicios/e02-casos-de-referencia/trabajo`.
- En macOS y Linux, si `python` no existe, usa `python3`.

Cada prueba que falla dice qué falta y qué archivo mirar. Las mismas pruebas corren solas en GitHub Actions cada vez que haces `git push`.

## Qué cuenta como terminado

- El PR de `e02-casos` abierto contra el `main` de tu copia.
- El check «E02 · Casos de referencia» en verde.
- La descripción del PR con sus tres secciones.

Las pruebas revisan la forma de tu trabajo: no dicen si tus casos son realistas ni si tu análisis se sostiene. El check verde es evidencia de que las pruebas pasaron con tu código, nada más.
