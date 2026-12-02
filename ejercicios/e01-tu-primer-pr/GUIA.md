# E01 · Tu primer PR

Practicas el tema 1 de la ruta, «Git y GitHub: ramas, commits y PR». Vas a crear una rama, hacer commits, abrir un PR, leer un check que falla y dejarlo en verde.

No necesitas saber Python: esta guía te dice qué línea cambiar.

## La historia

Dana, la líder de soporte de la tienda, te escribe: ayer el asistente le dijo a un cliente que tenía 60 días para pedir un reembolso. La regla 1 de la [política](../../expediente/politica-de-reembolsos.md) dice 30.

El asistente toma el plazo de [`trabajo/refund_window.py`](trabajo/refund_window.py), y ahí quedó el plazo viejo: `REFUND_WINDOW_DAYS = 60`. Con ese número, da por dentro del plazo solicitudes que ya están fuera.

Lo vas a arreglar como se trabaja con un cliente: en una rama, con un PR que explica el cambio y con pruebas que corren solas en GitHub Actions.

## Qué hay en esta carpeta

| Archivo | Qué es | ¿Lo cambias? |
|---|---|---|
| [`trabajo/refund_window.py`](trabajo/refund_window.py) | Decide si una solicitud llegó dentro del plazo general | Sí: una línea |
| [`trabajo/NOTAS.md`](trabajo/NOTAS.md) | Tus notas antes de cambiar el código | Sí |
| `pruebas/` | Las pruebas que corren en GitHub Actions | No: están protegidas |
| `GUIA.md` | Esta guía | No: está protegida |

Las pruebas usan cuatro solicitudes de [`expediente/solicitudes.jsonl`](../../expediente/solicitudes.jsonl):

| Solicitud | Días desde la entrega | Según la regla 1 |
|---|---|---|
| S-025 | 0 | Dentro del plazo |
| S-008 | 30 | Dentro del plazo |
| S-009 | 31 | Fuera del plazo |
| S-030 | 45 | Fuera del plazo |

## Pasos

### 0. Protege tu correo antes de crear tu repositorio

Tu repositorio será público, y cada commit muestra el nombre y el correo de quien lo hizo.

- En GitHub, entra a **Settings → Emails**. Activa «Keep my email addresses private» y «Block command line pushes that expose my email».
- Copia la dirección privada que te muestra GitHub. Termina en `@users.noreply.github.com`.
- Ponla en Git: en tu máquina, ahora; en Codespaces, apenas lo abras en el paso 1. Cambia la dirección del ejemplo por la tuya. Como nombre, puedes usar tu usuario de GitHub:

  ```
  git config --global user.email "ID+usuario@users.noreply.github.com"
  git config --global user.name "tu-usuario-de-github"
  ```

Más detalle en el [README](../../README.md#antes-de-crear-tu-copia-tu-correo).

### 1. Crea tu copia y ábrela

Si ya la creaste siguiendo el README, pasa al paso 2.

En la página de la plantilla, haz clic en **Use this template → Create a new repository**. Deja tu copia **pública** y ábrela en Codespaces o en tu máquina, como dice [Cómo empezar](../../README.md#cómo-empezar).

En Codespaces, la terminal está abajo. Si no la ves: menú **Terminal → New Terminal**. Corre ahí, ahora, los dos comandos `git config` del paso 0.

### 2. Crea tu rama

Una rama guarda tus cambios aparte de `main` hasta que alguien los revise. En la terminal, desde la raíz de tu repositorio:

```
git switch -c e01-plazo-de-reembolso
```

`git status` debe decir `On branch e01-plazo-de-reembolso`.

### 3. Haz tu primer commit: tus notas

Lee la regla 1 de la [política](../../expediente/politica-de-reembolsos.md). Después abre `ejercicios/e01-tu-primer-pr/trabajo/NOTAS.md`:

- En Codespaces, con este comando en la terminal, o desde el panel de archivos de la izquierda:

  ```
  code ejercicios/e01-tu-primer-pr/trabajo/NOTAS.md
  ```

- En tu máquina, con tu editor de texto.

Escribe qué vas a cambiar y por qué, y guárdalo con Ctrl+S (Cmd+S en Mac).

Un commit guarda un cambio con un mensaje de una línea que dice qué cambia y por qué. `git push` lo sube a GitHub:

```
git add ejercicios/e01-tu-primer-pr/trabajo/NOTAS.md
git commit -m "Agrega mis notas de E01 antes de corregir el plazo"
git push -u origin e01-plazo-de-reembolso
```

En tu máquina, la primera vez que subas algo, Git te pide entrar a tu cuenta de GitHub.

Cada `git push` hace que GitHub Actions corra las pruebas por su cuenta: eso es el flujo «Pruebas». Cada revisión aparece en el PR como un check: verde si pasa, rojo si falla y gris si se omitió.

En uno o dos minutos, en la pestaña **Actions** de tu repositorio, el flujo «Pruebas» de tu rama sale en rojo. Es lo esperado: todavía no arreglas el plazo.

### 4. Abre el PR

Un PR (pull request) pide llevar los cambios de tu rama a `main`, y deja verlos y probarlos antes.

- En tu repositorio, haz clic en **Compare & pull request**. Si no aparece: **Pull requests → New pull request**, con `base: main` y `compare: e01-plazo-de-reembolso`.
- Ponle un título. Por ejemplo: «E01: plazo de reembolso de 30 días».
- La descripción trae tres títulos: «Qué cambió», «Por qué» y «Cómo lo probé». Debajo de cada uno hay una ayuda entre `<!--` y `-->`. Escribe debajo del comentario, no dentro.
- Escribe lo que sabes hoy. En el paso 7 la completas.
- Si haces la carrera en AI Digital Certification, pega tu código de verificación en la primera línea de la descripción, antes de «Qué cambió». Lo encuentras en el mini-proyecto del tema. Así la app sabe que el PR es tuyo, y el check «Descripción del PR» sigue igual.
- Haz clic en **Create pull request**.

### 5. Lee el check

- Al final de la página del PR están los checks. Busca **Pruebas / E01 · Tu primer PR (push)**, en rojo, y haz clic en **Details**.
- Se abre el paso «Correr las pruebas de E01». Al final, bajo **short test summary info**, cada línea `FAILED` es una prueba que falló, con su mensaje.
- Fallan 3 de 6: `test_day_31_is_outside_the_window`, `test_day_45_is_outside_the_window` y `test_refund_window_is_30_days`. Debajo, una línea dice `3 failed, 3 passed`.
- Lee los mensajes. Dicen qué falló, qué regla de la política aplica y qué línea revisar.

Los demás checks: **Revisión de la plantilla** sale en verde. Los de los demás ejercicios salen omitidos, en gris, porque tu rama no los toca. **Descripción del PR** sale en verde si escribiste debajo de los tres títulos.

### 6. Arregla la línea 12

Abre `ejercicios/e01-tu-primer-pr/trabajo/refund_window.py`, como en el paso 3. En Codespaces:

```
code ejercicios/e01-tu-primer-pr/trabajo/refund_window.py
```

La línea 12 dice:

```python
REFUND_WINDOW_DAYS = 60
```

Cambia `60` por `30`. Nada más. Guarda el archivo con Ctrl+S (Cmd+S en Mac) y, si quieres, [corre las pruebas](#cómo-correr-las-pruebas-en-tu-máquina) antes de subirlo. Después:

```
git add ejercicios/e01-tu-primer-pr/trabajo/refund_window.py
git commit -m "Corrige el plazo de reembolso a 30 días, como dice la regla 1"
git push
```

### 7. Deja el PR listo

- En uno o dos minutos, **Pruebas / E01 · Tu primer PR (push)** queda en verde.
- Revisa la descripción del PR: que diga qué cambió, por qué y cómo lo probaste. Para editarla, abre el menú de tres puntos de la descripción y elige **Edit**. Al guardar, **Descripción del PR** vuelve a correr.
- Deja el PR abierto. No hace falta fusionarlo.

## Cómo correr las pruebas en tu máquina

Desde la raíz de tu repositorio, con el entorno activado (en Codespaces ya lo está):

```
python -m pytest -c pytest.ini ejercicios/e01-tu-primer-pr/pruebas
```

Antes del arreglo, la última línea dice `3 failed, 3 passed`. Después, `6 passed`. En tu terminal, el resumen final puede salir recortado: el mensaje completo de cada prueba que falla está más arriba, bajo **FAILURES**.

## Qué cuenta como terminado

- El PR de `e01-plazo-de-reembolso` a tu `main`, abierto.
- El check **E01 · Tu primer PR** en verde.
- La descripción del PR con sus tres secciones y tu texto debajo de cada una.

## Si algo sale mal

| Qué ves | Qué hacer |
|---|---|
| Creaste tu copia antes de activar el correo privado | Su primer commit muestra el correo de tu cuenta. Bórrala (**Settings → General → Danger Zone → Delete this repository**), haz el paso 0 y créala de nuevo. Para revisarlo, abre el primer commit en GitHub y agrega `.patch` al final de la dirección: la línea `From:` debe terminar en `@users.noreply.github.com`. |
| `git commit` responde «Please tell me who you are» | Git no tiene tu nombre ni tu correo. Haz el paso 0 y repite el commit. |
| `git commit` responde `nothing to commit` | No guardaste el archivo. Guárdalo con Ctrl+S (Cmd+S en Mac) y repite `git add` y `git commit`. |
| `git push` responde `GH007: Your push would publish a private email address` | Tu commit lleva tu correo real. Haz el paso 0, corrige el commit con `git commit --amend --reset-author --no-edit` y repite el `git push`. |
| **E01 · Tu primer PR** sale omitido, en gris | Mira primero **Revisión de la plantilla**. Si está en rojo, arregla lo que dice su mensaje, haz commit y súbelo: E01 vuelve a correr. Si está en verde, tu rama no tiene cambios en `ejercicios/e01-tu-primer-pr/`: haz el commit del paso 3 y súbelo. |
| **Revisión de la plantilla** sale en rojo | Cambiaste un archivo fuera de `trabajo/` o subiste algo que parece una llave. Su mensaje dice qué archivo es y qué hacer. |
| Una prueba dice «Python no puede leer» el archivo | La línea 12 quedó mal escrita. El mensaje dice cómo devolver el archivo a como estaba. Después cambia solo `60` por `30`. |
| **Descripción del PR** sale en rojo | Falta un título o tu texto debajo de uno. Edita la descripción y guárdala. |

## Para saber más

- [Pro Git, capítulos 1 a 3](https://git-scm.com/book/es/v2): el libro de referencia de Git, en español.
- [Learn Git Branching](https://learngitbranching.js.org/?locale=es_ES): ramas practicadas en el navegador, en español.
- La documentación de GitHub, en español, sobre [cómo crear un PR](https://docs.github.com/es/pull-requests/how-tos/create-pull-requests/creating-a-pull-request) y [cómo leer sus checks](https://docs.github.com/es/pull-requests/reference/status-checks).
