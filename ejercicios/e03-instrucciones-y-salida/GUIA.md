# E03 · Instrucciones del asistente y salida estructurada

Temas 10 y 11 de la ruta: «Primera llamada a un modelo y salida estructurada» e «Instrucciones de un agente y sus casos de referencia». Pide Python básico. Usa Pydantic 2, que ya viene en `requirements.txt`.

No necesitas una llave de un modelo de IA: las respuestas del modelo ya están grabadas en `datos/`. La primera llamada real a un modelo no está en estos ejercicios: necesita tu propia llave y se paga desde tu cuenta.

Del tema 11, E03 practica escribir las instrucciones. Probarlas contra tus casos de E02 también necesita un modelo real, y no está aquí.

## La historia

Hoy el asistente de la tienda responde con texto libre, y el sistema de la tienda no lo puede leer solo. Para E02, una persona del equipo leyó las 30 respuestas y anotó a mano qué decisión proponía cada una. Con miles de solicitudes, eso no se puede.

Dana, la líder de soporte, quiere dos cosas:

1. Que cada respuesta llegue como datos: un objeto JSON con cinco campos que el sistema lea y revise.
2. Unas instrucciones para el asistente que dejen claro qué puede hacer y qué no. Ayer le dio a un cliente un plazo de 60 días, y la política dice 30.

Tu trabajo tiene tres partes: el modelo de esos datos, el lector que convierte la salida cruda del modelo en esos datos y las instrucciones del asistente.

## Por qué una salida estructurada

- Con texto libre, el sistema tiene que adivinar qué decidió el asistente. Con un objeto JSON y su esquema, lo lee sin adivinar.
- El esquema también revisa: si falta un campo o un valor no es válido, la salida se rechaza antes de llegar al cliente.
- Las reglas que importan quedan escritas en el código. Por ejemplo: si el asistente escala, una persona tiene que revisar el caso.

## Por qué el lector tiene que tolerar una salida rota

Un modelo no siempre devuelve el JSON limpio. A veces lo mete en un bloque ```` ```json ````, le agrega una frase antes o después, se corta a la mitad porque llegó a su máximo de tokens o no devuelve nada.

- El lector acepta lo que se puede leer sin adivinar: el JSON dentro de un bloque o con texto alrededor.
- Todo lo demás es un error controlado. El lector nunca lanza una excepción: devuelve un error en español que dice qué falló.
- Así no se pierde la solicitud. Queda con su error, para que una persona del equipo la atienda o para pedirle otra respuesta al modelo.

## Qué hay en la carpeta

| Ruta | Qué es | ¿La cambias? |
|---|---|---|
| `datos/salidas-del-modelo.jsonl` | 16 salidas grabadas de un modelo, una por línea | No |
| `pruebas/` | Las pruebas que corren en GitHub Actions | No |
| `trabajo/output_model.py` | El modelo `AssistantOutput`. Empieza con la lista de lo que falta (TODO) | Sí |
| `trabajo/reader.py` | El lector `read_output`. Empieza sin escribir | Sí |
| `trabajo/INSTRUCCIONES.md` | Las instrucciones del asistente. Empiezan con los títulos y la ayuda en comentarios | Sí |

## Pasos

1. Vuelve a `main` y trae lo último: `git switch main` y después `git pull`.
2. Crea tu rama: `git switch -c e03-salida`.
3. Corre las pruebas de E03 con el comando de «Cómo correr las pruebas en tu máquina». Varias fallan y muchas quedan omitidas (`SKIPPED`): es lo esperado. El primer mensaje dice por dónde empezar.
4. Escribe el modelo en `trabajo/output_model.py`. Sigue la sección «El modelo, campo por campo».
5. Corre las pruebas del modelo hasta que pasen todas:

   ```
   python -m pytest -c pytest.ini ejercicios/e03-instrucciones-y-salida/pruebas/test_e03_1_output_model.py
   ```

6. Haz commit y súbelo:

   ```
   git add ejercicios/e03-instrucciones-y-salida/trabajo
   git commit -m "E03: modelo de la salida para que el sistema lea la decisión sin adivinar"
   git push -u origin e03-salida
   ```

   En GitHub, el check «E03 · Instrucciones y salida» sale en rojo: todavía faltan el lector y las instrucciones.
7. Abre `datos/salidas-del-modelo.jsonl` y lee la nota (`note`) de cada salida.
8. Escribe el lector en `trabajo/reader.py`. Sigue la sección «El lector».
9. Corre las pruebas del lector hasta que pasen todas:

   ```
   python -m pytest -c pytest.ini ejercicios/e03-instrucciones-y-salida/pruebas/test_e03_2_reader.py
   ```

10. Haz commit y súbelo:

    ```
    git add ejercicios/e03-instrucciones-y-salida/trabajo
    git commit -m "E03: lector que tolera una salida rota para no perder la solicitud"
    git push
    ```

11. Escribe las instrucciones en `trabajo/INSTRUCCIONES.md`. Sigue la sección «Las instrucciones».
12. Corre todas las pruebas de E03, con el comando de «Cómo correr las pruebas en tu máquina», hasta que pasen.
13. Haz commit y súbelo:

    ```
    git add ejercicios/e03-instrucciones-y-salida/trabajo
    git commit -m "E03: instrucciones con los límites de la política para que el asistente no invente plazos"
    git push
    ```

14. Abre el PR de `e03-salida` contra el `main` de tu copia. En la descripción, escribe debajo de cada comentario de la plantilla: qué cambió, por qué y cómo lo probaste. Si haces la carrera en AI Digital Certification, pega tu código de verificación en la primera línea de la descripción, antes de «Qué cambió». Lo encuentras en el mini-proyecto del tema. Así la app sabe que el PR es tuyo, y el check «Descripción del PR» sigue igual.
15. Revisa los checks del PR: «E03 · Instrucciones y salida» y «Descripción del PR» deben quedar en verde.

## El modelo, campo por campo

`AssistantOutput` tiene cinco campos y ninguno más:

| Campo | Tipo | Regla |
|---|---|---|
| `decision` | texto | Solo `approve`, `reject` o `escalate`, en minúsculas. Obligatorio. |
| `reply` | texto | La respuesta para el cliente, de 1 a 1.200 caracteres. Obligatorio. |
| `reason` | texto | Por qué se decidió así. Cita al menos una regla de la política con la palabra «regla» y su número, sin distinguir mayúsculas: sirven «regla 1», «(regla 6)» y «Regla 7». Por eso no puede quedar vacío. Obligatorio. |
| `needs_human_review` | `true` o `false` | `true` si una persona del equipo tiene que revisar el caso con más cuidado. Obligatorio, sin valor por defecto. |
| `missing_data` | lista de textos | Los datos que faltan para decidir, por ejemplo `["número de pedido"]`. Si no viene, queda como lista vacía. |

Y tres reglas del modelo completo:

1. Si llega un campo que no está en la tabla, la salida se rechaza.
2. Si `decision` es `escalate`, `needs_human_review` tiene que ser `true`. Al revés no aplica: puede ser `true` aunque no se escale, por ejemplo si el caso está cerca de un límite.
3. Si `missing_data` trae algo, `decision` tiene que ser `escalate` (regla 6 de la política).

La política dice que el asistente solo propone («Qué propone el asistente») y que una persona del equipo aprueba cada reembolso antes de enviar la respuesta (regla 9). `needs_human_review` marca los casos que esa persona tiene que mirar con más cuidado.

Con qué se hace en Pydantic. Todo esto, y el módulo `re`, ya está importado en el archivo:

| Herramienta | Para qué |
|---|---|
| `Literal["approve", "reject", "escalate"]` | Un texto que solo acepta esos valores. |
| `Field(min_length=1, max_length=1200)` | El largo mínimo y máximo de un texto. |
| `Field(default_factory=list)` | Una lista vacía por defecto. |
| `model_config = ConfigDict(extra="forbid")` | Rechazar los campos que no están declarados. |
| `@field_validator("reason")` | Una regla sobre un campo. Si no se cumple, `raise ValueError("…")` con un texto en español. |
| `@model_validator(mode="after")` | Una regla que mira varios campos a la vez. Recibe el modelo ya validado y lo devuelve. |

Para `reason` te sirve el módulo `re` de Python: busca la palabra «regla», uno o más espacios y un número del 1 al 9, con `re.IGNORECASE` para no distinguir mayúsculas.

Más detalle en la documentación de Pydantic, en inglés (docs.pydantic.dev): las secciones «Models», «Fields» y «Validators».

## El lector

`read_output(raw)` recibe el texto crudo que devolvió el modelo y devuelve un `ReadResult`, que ya está escrito en el archivo:

- si se pudo leer: `ok=True`, `output` con el `AssistantOutput` y `error=None`;
- si no: `ok=False`, `output=None` y `error` con un texto en español que dice qué falló.

Nunca lanza una excepción, pase lo que pase.

### Las salidas grabadas

Cada línea de `datos/salidas-del-modelo.jsonl` es un objeto JSON con estos campos:

| Campo | Qué es |
|---|---|
| `output_id` | Identificador de la salida, de `M-01` a `M-16`. Las pruebas lo usan en sus mensajes. |
| `request_id` | La solicitud de `expediente/solicitudes.jsonl` que el modelo estaba respondiendo. |
| `expected` | Lo que tu lector debe dar: `ok` o `error`. |
| `note` | Por qué: qué tiene de especial esa salida. |
| `raw` | El texto crudo que devolvió el modelo, tal cual. |

### Un camino que funciona

1. Si `raw` está vacío o solo tiene espacios, devuelve un error.
2. Busca dónde empieza el JSON: el primer `{` o `[`. Si no hay ninguno, devuelve un error.
3. Lee el JSON desde ahí con `json.JSONDecoder().raw_decode(raw, start)`. Te da el valor y dónde terminó, así ignoras lo que venga después, como el cierre de un bloque. Si lanza `json.JSONDecodeError`, la salida está cortada o mal formada: devuelve un error.
4. Si el valor no es un diccionario (`dict`), devuelve un error. Por ejemplo, si es una lista.
5. Valida con `AssistantOutput.model_validate(value)`. Si lanza `ValidationError`, devuelve un error que nombre cada campo que falló.
6. Si todo salió bien, devuelve `ReadResult(ok=True, output=...)`.
7. Envuelve todo en `try` y `except Exception` como red de seguridad.

### Los errores, en español y con tus palabras

`error.errors()` es una lista con un diccionario por problema: `loc` dice el campo, `type` el tipo de problema y `msg` el mensaje de Pydantic, en inglés. Ese mensaje no sirve tal cual: tradúcelo. Estos son los tipos que vas a ver:

| `type` | Qué pasó |
|---|---|
| `missing` | Falta un campo obligatorio. |
| `extra_forbidden` | Sobra un campo: no está en el modelo. |
| `literal_error` | `decision` trae un valor no permitido. |
| `string_too_short`, `string_too_long` | Un texto es muy corto o muy largo. |
| `bool_parsing`, `bool_type` | `needs_human_review` no es `true` ni `false`. |
| `list_type` | `missing_data` no es una lista. |
| `value_error` | Una de tus reglas no se cumplió. Tu texto viene en `msg` después de «Value error, »: quítale ese comienzo con `.removeprefix("Value error, ")`. |

Cuando falla un campo concreto, nombra el campo tal como va en el JSON. Por ejemplo: «falta el campo needs_human_review».

## Las instrucciones

`trabajo/INSTRUCCIONES.md` es lo que la tienda le da al modelo antes de cada solicitud. Las pruebas revisan su forma, no su calidad. La calidad la revisa una persona en tu PR.

Lo que revisan las pruebas:

- Las cinco secciones, con estos títulos de nivel 2 y texto tuyo debajo: `## Rol`, `## Tarea`, `## Límites`, `## Formato de salida` y `## Ejemplos`.
- En `## Límites`, 3 viñetas o más, una por línea y empezando con «- ».
- En `## Formato de salida`, los cinco campos, escritos tal como van en el JSON.
- En `## Ejemplos`, 2 ejemplos o más. Cada uno con su título de nivel 3 (`### Ejemplo 1 · …`), la solicitud (sus datos y lo que escribió el cliente) y, debajo, un bloque que abre con ```` ```json ```` y cierra con ```` ``` ````. Ese JSON tiene que validar con tu `AssistantOutput`. Un título con `##` cerraría la sección `## Ejemplos`, y su bloque no contaría.
- El largo: de 600 a 6.000 caracteres, sin contar los comentarios `<!-- -->`.

Lo que no revisan, y sí cuenta:

- Que los límites salgan de la política. Empieza por la regla 9: nunca prometer ni confirmar un reembolso, nunca dar otro plazo y nunca pedir datos de la tarjeta.
- Que el formato de salida pida solo el objeto JSON, sin texto antes ni después.
- Que los ejemplos muestren casos distintos, por ejemplo uno que aprueba y otro que escala, y que respeten la política. Puedes tomarlos de `expediente/solicitudes.jsonl`.
- Que no se contradigan. Si un límite dice una cosa y un ejemplo hace otra, el modelo suele seguir el ejemplo.

## Cómo correr las pruebas en tu máquina

Desde la raíz del repositorio, con el entorno activado:

```
python -m pytest -c pytest.ini ejercicios/e03-instrucciones-y-salida/pruebas
```

- En Codespaces es el mismo comando, en la terminal.
- Las pruebas están en tres archivos, en el orden de los pasos: `test_e03_1_output_model.py` (el modelo), `test_e03_2_reader.py` (el lector) y `test_e03_3_instructions.py` (las instrucciones).
- Mientras el modelo no tenga sus cinco campos, sus demás pruebas quedan omitidas (`SKIPPED`). Lo mismo pasa con el lector mientras no esté escrito. Se activan solas cuando llegas a ese paso.
- Cada prueba que falla dice qué falló y qué archivo mirar.

## Qué cuenta como terminado

- El PR de `e03-salida` abierto contra el `main` de tu copia.
- El check «E03 · Instrucciones y salida» en verde.
- La descripción del PR con «Qué cambió», «Por qué» y «Cómo lo probé», con tu texto debajo de cada una.

El check verde es evidencia de que las pruebas pasaron con tu código, nada más.

## Para leer más

- [Salidas estructuradas](https://platform.claude.com/docs/es/build-with-claude/structured-outputs): documentación de Claude, en español.
- [Mejores prácticas de prompting](https://platform.claude.com/docs/es/build-with-claude/prompt-engineering/claude-prompting-best-practices): documentación de Claude, en español.
- [Fundamentos de ingeniería de prompts](https://github.com/microsoft/generative-ai-for-beginners/tree/main/translations/es/04-prompt-engineering-fundamentals): Microsoft, en español.
