# E08 · Elegir el caso de uso

Practicas el tema 6 de la ruta, «Elegir el caso de uso: valor, factibilidad y riesgo». No pide programar. Es un documento: las pruebas revisan sus secciones, su tabla y sus cuentas, no si tus puntajes son sensatos.

## La historia

Dana, la líder de soporte, tiene 5 ideas para usar IA en la tienda y presupuesto para una sola. Antes de pedirlo, quiere mostrar que eligió con criterio y que el riesgo está controlado.

Tu trabajo: puntuar las 5 ideas en una matriz, elegir una, nombrar su riesgo principal y escribir la medida que lo acota. Es la página que se presenta en la primera reunión. El error más caro de una implementación es elegir el caso equivocado: muchas veces la idea vistosa no es la que conviene.

## Qué hay en esta carpeta

| Archivo | Qué es | ¿Lo cambias? |
|---|---|---|
| [`datos/ideas.md`](datos/ideas.md) | Las 5 ideas de Dana, de la A a la E, con lo que se sabe de cada una | No |
| [`trabajo/CASO-DE-USO.md`](trabajo/CASO-DE-USO.md) | Tu documento. Ya trae sus títulos y la tabla con la columna «Idea» | Sí |
| `pruebas/` | Las pruebas que corren en GitHub Actions | No |

## La escala

Cada idea recibe de 1 a 3 puntos en tres dimensiones:

| Dimensión | 1 | 2 | 3 |
|---|---|---|---|
| Valor: ¿cuánto trabajo ahorra o cuánto mejora la experiencia del cliente? | Poco | Algo | Mucho |
| Factibilidad: ¿qué tan fácil es construirla con los datos y el equipo de hoy? | Difícil | Posible | Fácil |
| Riesgo: ¿qué pasa si se equivoca? | Alto | Medio | Bajo |

- **Riesgo va al revés:** 1 es riesgo alto y 3 es riesgo bajo. Así, en las tres dimensiones, más puntos es mejor.
- **Total:** la suma de los tres, de 3 a 9.
- **Una idea que actúa sin que una persona revise no tiene riesgo bajo.** La regla 9 de la [política](../../expediente/politica-de-reembolsos.md) pide que una persona apruebe cada reembolso antes de enviar la respuesta: un error llega directo al cliente. Las pruebas lo revisan.

## Los tres riesgos

- **Privacidad:** la idea procesa datos personales que no debería exponer ni mandar a un proveedor.
- **Error costoso:** una respuesta equivocada tiene un costo económico o legal alto.
- **Abuso:** alguien usa la idea para conseguir algo que la política no permite.

## El documento

`trabajo/CASO-DE-USO.md` tiene cuatro secciones. Deja los títulos, los encabezados de la tabla y la columna «Idea» como vienen, y escribe fuera de los comentarios `<!-- -->`.

### Matriz

Una fila por idea, ya con su letra. Escribe los tres puntajes, el total y, en «Por qué», 10 palabras o más que lo justifiquen. Una fila bien escrita se ve así:

```
| Idea | Valor | Factibilidad | Riesgo | Total | Por qué |
|---|---|---|---|---|---|
| A · Asistente de reembolsos con aprobación | 2 | 3 | 2 | 7 | Ahorra tiempo en cada solicitud y el equipo ya revisa cada respuesta |
```

Los números del ejemplo son de forma: los tuyos salen de `datos/ideas.md`.

### La elegida

Completa la línea `Idea elegida:` con la letra. Debajo, de 2 a 4 oraciones que comparen las ideas y justifiquen tu elección.

Puedes elegir una idea que no tiene el total más alto, si lo explicas: agrega la línea `Por qué no la de más puntaje:` con 40 palabras o más. Si dos ideas empatan arriba, cualquiera de las dos vale sin esa línea.

### Riesgo principal

Completa la línea `Riesgo:` con uno de los tres: `privacidad`, `error costoso` o `abuso`. Uno solo: el que más pesa en la idea elegida.

### Medida que lo acota

Un párrafo de 60 a 120 palabras: la medida concreta que acota ese riesgo y cómo se nota que funciona. «Tener cuidado» no es una medida; «una persona aprueba cada respuesta antes de enviarla» sí lo es.

## Pasos

1. **Crea tu rama** a partir de `main`:

   ```
   git switch main
   git switch -c e08-caso-de-uso
   ```

2. **Lee las 5 ideas** en `datos/ideas.md` y la regla 9 de la [política](../../expediente/politica-de-reembolsos.md).
3. **Puntúa las ideas** en la matriz, como dice [La escala](#la-escala).
4. **Elige una** y escribe por qué.
5. **Nombra su riesgo principal** y escribe la medida que lo acota.
6. **Revisa tu documento** con las pruebas (abajo) y corrige lo que te digan.
7. **Haz commit y súbelo:**

   ```
   git add ejercicios/e08-caso-de-uso/trabajo
   git commit -m "E08: la matriz de las 5 ideas y el caso de uso elegido"
   git push -u origin e08-caso-de-uso
   ```

8. **Abre el PR** de `e08-caso-de-uso` contra el `main` de tu copia. En la descripción, escribe debajo de cada comentario de la plantilla: qué cambió, por qué y cómo lo probaste. Si haces la carrera en AI Digital Certification, pega tu código de verificación en la primera línea de la descripción, antes de «Qué cambió». Lo encuentras en el mini-proyecto del tema. Así la app sabe que el PR es tuyo, y el check «Descripción del PR» sigue igual.
9. **Revisa los checks del PR:** «E08 · Caso de uso» y «Descripción del PR» deben quedar en verde.

## Cómo correr las pruebas en tu máquina

Desde la raíz del repositorio, con el entorno activado (mira «Cómo empezar» en el [README](../../README.md)):

```
python -m pytest -c pytest.ini ejercicios/e08-caso-de-uso/pruebas
```

Al empezar fallan las 6: es lo esperado. Cada prueba que falla dice qué falta y en qué sección. Las mismas pruebas corren solas en GitHub Actions cada vez que haces `git push`.

## Qué cuenta como terminado

- El PR de `e08-caso-de-uso` abierto contra el `main` de tu copia.
- El check «E08 · Caso de uso» en verde.
- La descripción del PR con «Qué cambió», «Por qué» y «Cómo lo probé», con tu texto debajo de cada una.

Las pruebas no dicen si tus puntajes son sensatos, fuera de la regla del riesgo, ni si tu medida acota el riesgo de verdad. El check verde es evidencia de que las pruebas pasaron con tu documento, nada más.

**Con un cliente real,** esta matriz te sirve de plantilla. Sus ideas y sus datos nunca van a tu repositorio público.

## Si algo sale mal

| Qué ves | Qué hacer |
|---|---|
| Una prueba dice que no encuentra la tabla | Deja los encabezados como vienen y escribe cada fila en una línea que empieza y termina con `\|`. |
| «Falta la fila de la idea …» | La columna «Idea» empieza con la letra de la idea: no la borres. |
| La medida no cuenta tus palabras | Revisa que cada `<!--` cierre con `-->`: lo que queda dentro de un comentario no cuenta. |
| **Revisión de la plantilla** sale en rojo | Cambiaste un archivo fuera de `trabajo/` o subiste algo que parece una llave. Su mensaje dice qué archivo es y qué hacer. |

## Para saber más

- [People + AI Guidebook: User Needs + Defining Success](https://pair.withgoogle.com/chapter/user-needs/): secciones 1 y 2, si la IA aporta algo que una regla no y si conviene automatizar o asistir; Google, en inglés.
- [Top 10 2025 de riesgos y mitigaciones para LLMs y aplicaciones de IA generativa](https://genai.owasp.org/resource/top-10-2025-de-riesgos-y-mitigaciones-para-llms-y-aplicaciones-de-ia-generativa/): los riesgos más comunes y cómo se acotan; OWASP, en español.
- [Guías para casos de uso comunes](https://platform.claude.com/docs/es/about-claude/use-case-guides/overview): cinco casos típicos y cómo se construyen; documentación de Claude, en español.
