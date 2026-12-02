# E06 · El proceso de reembolsos y su línea base

Practicas el tema 4 de la ruta, «Mapear un proceso y su línea base». No pide programar: calculas con una hoja de cálculo o con Python, como prefieras. Es un documento: las pruebas revisan sus secciones, sus tablas y sus cuentas, no si está bien pensado.

## La historia

Antes de proponerle IA a la tienda, hay que mostrar que entiendes cómo trabaja hoy. Dana, la líder de soporte, te da el registro de tiempos de su equipo: dos semanas de solicitudes de reembolso, con cada paso de cada caso, quién lo hizo, cuántos minutos tomó y si en ese paso hubo un error.

De memoria, Dana dice que llegan unas 40 solicitudes por semana, que cada una toma 18 minutos y que corrige 1 de cada 4. Tu línea base sale del registro, no de la memoria: si da otra cosa, vale la del registro, y la diferencia va en «Supuestos».

Con tu documento, la tienda sabe cuánto le cuesta hoy el proceso. Contra esos números se va a medir todo lo que hagas después.

## Qué hay en esta carpeta

| Archivo | Qué es | ¿Lo cambias? |
|---|---|---|
| [`datos/registro-de-tiempos.csv`](datos/registro-de-tiempos.csv) | El registro de tiempos de dos semanas, una fila por paso de cada caso | No |
| [`trabajo/PROCESO.md`](trabajo/PROCESO.md) | Tu documento. Ya trae sus títulos y los encabezados de sus tablas | Sí |
| `pruebas/` | Las pruebas que corren en GitHub Actions | No |
| `GUIA.md` | Esta guía | No |

Si escribes un script para hacer las cuentas, guárdalo en `trabajo/`: es la única carpeta que puedes cambiar.

## El registro

Cada fila es un paso de un caso. Un caso tiene varias filas, una por cada paso por el que pasó.

| Columna | Qué es |
|---|---|
| `caso` | El identificador del caso, por ejemplo `C-001`. |
| `fecha` | El día en que se atendió, `AAAA-MM-DD`. Son dos semanas, de lunes a viernes. |
| `categoria` | La categoría de la solicitud, con los ids de [las 7 categorías](../e02-casos-de-referencia/GUIA.md#las-7-categorías) de E02. |
| `paso` | El nombre del paso. |
| `rol` | Quién lo hizo: un rol, no una persona. |
| `minutos` | Los minutos de trabajo de ese paso en ese caso. |
| `error` | `sí` si en ese paso hubo un error que encontró la revisión: un dato omitido, una regla mal aplicada o una categoría equivocada. Si no, `no`. |

No todos los casos pasan por todos los pasos. Por ejemplo, un paso puede pasar solo cuando falta un dato, y otro solo cuando la revisión encontró un error.

## Las cuentas

| Qué | Cómo se calcula |
|---|---|
| Minutos de un paso | El promedio: la suma de los minutos de sus filas ÷ cuántas filas tiene ese paso. |
| Minutos de un paso en total | La suma de los minutos de todas sus filas. |
| Volumen semanal | Los casos distintos ÷ 2 semanas. |
| Minutos por caso | La suma de todos los minutos del registro ÷ los casos distintos. |
| Tasa de error | Los casos con al menos un `sí` en `error` ÷ los casos distintos × 100. |

**Cuidado: cuenta casos, no filas.** Un caso tiene varias filas. El volumen y la tasa de error cuentan casos distintos, y un caso con dos errores cuenta una sola vez.

Las pruebas aceptan una diferencia de 0,5 minutos en el promedio de un paso y de 1 % en la línea base y en el total del paso con más minutos.

### Con una hoja de cálculo

1. En GitHub, abre [`datos/registro-de-tiempos.csv`](datos/registro-de-tiempos.csv) y descárgalo con el botón **Download raw file**.
2. Impórtalo en Google Sheets (**Archivo → Importar**) o en Excel (**Datos → Desde texto/CSV**), con la coma como separador.
3. Para cada paso, una tabla dinámica (**Insertar → Tabla dinámica**) con `paso` en las filas y `minutos` en los valores, una vez como **Promedio** y otra como **Suma**.
4. Para los casos distintos, en Google Sheets: `=CONTAR.UNICOS(A2:A)`. Para los casos con error, filtra `error` en `sí` y cuenta los casos distintos que quedan.

### Con Python

Desde la raíz del repositorio, este código lee el registro. Las cuentas las sigues tú:

```python
import csv
from pathlib import Path

path = Path("ejercicios/e06-proceso-y-linea-base/datos/registro-de-tiempos.csv")
with path.open(encoding="utf-8", newline="") as handle:
    rows = list(csv.DictReader(handle))

print(len(rows), "filas")
print(rows[0])
cases = {row["caso"] for row in rows}
print(len(cases), "casos distintos")
```

Los minutos llegan como texto: conviértelos con `int(row["minutos"])` antes de sumar.

## El documento

`trabajo/PROCESO.md` tiene cinco secciones. Deja los títulos y los encabezados de las tablas como vienen, y escribe fuera de los comentarios `<!-- -->`.

### Proceso actual

Una fila por cada paso del registro, en el orden en que pasan:

- **Paso:** el nombre tal como está en la columna `paso`.
- **Quién:** el rol del registro. Nunca el nombre de una persona: un documento para el cliente nombra roles, y así sigue sirviendo cuando el equipo cambia.
- **Qué hace:** una línea con tus palabras.
- **Minutos:** el promedio de ese paso, con un decimal.

Una fila bien escrita se ve así (el paso es de otro proceso, no de este registro):

```
| Paso | Quién | Qué hace | Minutos |
|---|---|---|---|
| Registrar la llamada | agente de soporte | Anota quién llamó y por qué | 2,4 |
```

### Línea base

Los tres indicadores ya tienen su fila: escribe el valor y, en la última columna, la cuenta que hiciste. La tasa de error va en porcentaje, por ejemplo `12,5 %`.

### Dónde se pierde el tiempo

Completa la primera línea con el paso y sus minutos en total en las dos semanas, por ejemplo: `Paso con más minutos en total: Registrar la llamada (212 minutos)`. Debajo, dos o tres oraciones: por qué ese paso y qué harías con él.

El paso con más minutos en total no siempre es el más lento por caso: un paso largo que pasa pocas veces puede sumar menos que uno corto que pasa siempre.

### Preguntas de entrevista

Tres preguntas para el equipo de soporte, que destapen dónde se pierde el tiempo. Cada una termina en `?` y lleva debajo su línea `Qué busca destapar:`. Por ejemplo, para otro proceso:

```
1. ¿Qué haces cuando un proveedor manda la factura incompleta?
   Qué busca destapar: si hay un paso informal que no aparece en el registro.
```

Pregunta por lo que la persona hace, no por lo que cree que debería hacer.

### Supuestos

Lo que diste por hecho al calcular. Por ejemplo, si dos semanas alcanzan para representar el mes, o si el registro trae todos los pasos. Di también en qué se diferencia tu línea base de lo que Dana dice de memoria.

## Pasos

1. **Crea tu rama** a partir de `main`:

   ```
   git switch main
   git switch -c e06-proceso
   ```

2. **Lee el registro.** Ábrelo en GitHub, que lo muestra como tabla, o en tu editor.
3. **Haz las cuentas** con una hoja de cálculo o con Python, como dice [Las cuentas](#las-cuentas).
4. **Escribe tu documento** en `trabajo/PROCESO.md`, sección por sección, como dice [El documento](#el-documento).
5. **Revísalo** con las pruebas (abajo) y corrige lo que te digan.
6. **Haz commit y súbelo:**

   ```
   git add ejercicios/e06-proceso-y-linea-base/trabajo
   git commit -m "E06: el proceso de reembolsos y su línea base"
   git push -u origin e06-proceso
   ```

7. **Abre el PR** de `e06-proceso` contra el `main` de tu copia. En la descripción, escribe debajo de cada comentario de la plantilla: qué cambió, por qué y cómo lo probaste. Si haces la carrera en AI Digital Certification, pega tu código de verificación en la primera línea de la descripción, antes de «Qué cambió». Lo encuentras en el mini-proyecto del tema. Así la app sabe que el PR es tuyo, y el check «Descripción del PR» sigue igual.
8. **Revisa los checks del PR:** «E06 · Proceso y línea base» y «Descripción del PR» deben quedar en verde.

## Cómo correr las pruebas en tu máquina

Desde la raíz del repositorio, con el entorno activado (mira «Cómo empezar» en el [README](../../README.md)):

```
python -m pytest -c pytest.ini ejercicios/e06-proceso-y-linea-base/pruebas
```

Al empezar, con el documento vacío, fallan las 6 primeras: es lo esperado. Cada prueba que falla dice qué falta y en qué sección. Las mismas pruebas corren solas en GitHub Actions cada vez que haces `git push`.

## Qué cuenta como terminado

- El PR de `e06-proceso` abierto contra el `main` de tu copia.
- El check «E06 · Proceso y línea base» en verde.
- La descripción del PR con «Qué cambió», «Por qué» y «Cómo lo probé», con tu texto debajo de cada una.

Las pruebas revisan la forma y las cuentas: no dicen si tus preguntas destapan algo ni si tus supuestos son razonables. El check verde es evidencia de que las pruebas pasaron con tu documento, nada más.

**Con un cliente real,** este documento te sirve de plantilla. Sus datos nunca van a tu repositorio público: ni sus registros ni los nombres de su equipo.

## Si algo sale mal

| Qué ves | Qué hacer |
|---|---|
| Una prueba dice que no encuentra una tabla | Deja los encabezados como vienen en el archivo de arranque y escribe cada fila en una línea que empieza y termina con `\|`. |
| Escribiste y una sección sigue sin texto | Revisa que cada `<!--` cierre con `-->`: lo que queda dentro de un comentario no cuenta. |
| La línea base no coincide | Revisa que contaste casos distintos y no filas. |
| **Revisión de la plantilla** sale en rojo | Cambiaste un archivo fuera de `trabajo/` o subiste algo que parece una llave. Su mensaje dice qué archivo es y qué hacer. |

## Para saber más

- [Qué es un mapa de procesos y cómo crear uno](https://www.atlassian.com/es/work-management/project-management/process-mapping): Atlassian, en español.
- [Mapa de procesos: ejemplos](https://asana.com/es/resources/process-mapping): Asana, en español.
- [People + AI Guidebook: User Needs + Defining Success](https://pair.withgoogle.com/chapter/user-needs/): Google, en inglés; incluye cómo mapear el flujo de trabajo actual.
