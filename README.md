# Implementar IA en una empresa · ejercicios

Ejercicios prácticos de la carrera «Implementar IA en una empresa», de AI Digital Certification, uno de los agentes de AI Career Builder ([aicareerbuilder.app](https://aicareerbuilder.app)).

Trabajas como se trabaja con un cliente: en una rama, con un PR y con pruebas que corren solas en GitHub Actions. Ningún ejercicio necesita una llave de un modelo de IA: las pruebas usan respuestas ya grabadas.

## Para quién es

- Para quien se prepara para implementar IA en una empresa y quiere practicar con un caso concreto.
- E01 no pide saber Python: la guía te dice qué línea cambiar.
- E06 y E08 son documentos: no piden programar. En E06 haces cuentas con una hoja de cálculo o con Python, como prefieras.
- E02, E03 y E07 piden Python básico: leer un archivo y escribir funciones. En E02 escribes también tus propias pruebas.

## El caso

Una tienda en línea ficticia, sin nombre, usa un asistente que redacta respuestas a solicitudes de reembolso. Dana, la líder de soporte, encontró un problema: ayer el asistente le dijo a un cliente que tenía 60 días para pedir un reembolso. La política dice 30.

La política, las solicitudes y lo demás del caso están en [`expediente/`](expediente/). Todo es ficticio.

## Antes de crear tu copia: tu correo

Tu copia de este repositorio será **pública**, y cada commit muestra el correo de quien lo hizo. Para no publicar el tuyo, haz esto antes de crearla:

1. En GitHub, entra a **Settings → Emails**.
2. Activa «Keep my email addresses private» y «Block command line pushes that expose my email».
3. Copia la dirección privada que te muestra GitHub. Termina en `@users.noreply.github.com`.
4. Ponla en Git. En tu máquina, ahora; en Codespaces, apenas lo abras (paso 3 de [Cómo empezar](#cómo-empezar)). Cambia la dirección del ejemplo por la tuya. Como nombre, puedes usar tu usuario de GitHub:

   ```
   git config --global user.email "ID+usuario@users.noreply.github.com"
   git config --global user.name "tu-usuario-de-github"
   ```

Más detalle en [Configurar tu dirección de correo de confirmación](https://docs.github.com/es/account-and-profile/how-tos/email-preferences/setting-your-commit-email-address), de GitHub, en español.

Si creaste tu copia antes de activar el correo privado, su primer commit muestra el correo de tu cuenta. Bórrala (**Settings → General → Danger Zone → Delete this repository**) y créala de nuevo después de este paso. Para revisarlo, abre el primer commit en GitHub y agrega `.patch` al final de la dirección: la línea `From:` debe terminar en `@users.noreply.github.com`.

También queda público lo demás que hagas en tu copia: ramas, commits, PR y los registros de GitHub Actions. Si un día quieres borrarlo todo, borra tu repositorio.

## Cómo empezar

1. Arriba en esta página, haz clic en **Use this template → Create a new repository**.
2. Elige tu cuenta, ponle un nombre y déjalo **público**.
3. Ábrelo en uno de estos dos lugares:
   - **GitHub Codespaces**, sin instalar nada. En tu repositorio: **Code → Codespaces → Create codespace on main**. GitHub da 60 horas gratis al mes en la máquina base. Las dependencias se instalan solas. Abre la terminal (abajo; si no la ves, menú **Terminal → New Terminal**) y corre los dos comandos `git config` de [Antes de crear tu copia](#antes-de-crear-tu-copia-tu-correo).
   - **Tu máquina**, con Git y Python 3.13:

     ```
     git clone https://github.com/TU-USUARIO/TU-REPOSITORIO.git
     cd TU-REPOSITORIO
     python -m venv .venv
     ```

     Activa el entorno según tu terminal:

     - macOS y Linux: `source .venv/bin/activate`.
     - Windows, en PowerShell: `.venv\Scripts\Activate.ps1`. Si responde que la ejecución de scripts está deshabilitada, corre antes `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned`, que vale solo para esa ventana, y vuelve a activarlo.
     - Windows, en cmd: `.venv\Scripts\activate.bat`.
     - Windows, en Git Bash: `source .venv/Scripts/activate`.

     Después:

     ```
     pip install -r requirements.txt
     ```

     En macOS y Linux, si `python` no existe, usa `python3`.
4. Abre la [guía de E01](ejercicios/e01-tu-primer-pr/GUIA.md) y empieza en su paso 2: los pasos 0 y 1 son los que acabas de hacer.

## Los ejercicios

| Ejercicio | Tema del temario | Qué necesitas |
|---|---|---|
| [E01 · Tu primer PR](ejercicios/e01-tu-primer-pr/GUIA.md) | Git y GitHub: ramas, commits y PR | Nada de Python |
| [E06 · El proceso de reembolsos y su línea base](ejercicios/e06-proceso-y-linea-base/GUIA.md) | Mapear un proceso y su línea base | Una hoja de cálculo o Python básico |
| [E07 · Regla, modelo o persona](ejercicios/e07-regla-modelo-o-persona/GUIA.md) | Qué puede y qué no puede un modelo | Python básico |
| [E08 · Elegir el caso de uso](ejercicios/e08-caso-de-uso/GUIA.md) | Elegir el caso de uso: valor, factibilidad y riesgo | Nada de Python |
| [E02 · Casos de referencia antes que código](ejercicios/e02-casos-de-referencia/GUIA.md) | Casos de referencia antes de construir | Python básico |
| [E03 · Instrucciones del asistente y salida estructurada](ejercicios/e03-instrucciones-y-salida/GUIA.md) | Primera llamada a un modelo y salida estructurada · Instrucciones de un agente | Python básico |

Hazlos en el orden de la tabla, que es el de la ruta. Cada uno va en su propia rama y en su propio PR contra el `main` de tu copia.

E06 y E08 son documentos. Sus pruebas revisan las secciones, las tablas y las cuentas, no si el documento está bien pensado.

## Reglas

- **No subas llaves ni datos reales.** Ningún ejercicio necesita una llave. Si subes una por error, rótala (revócala y crea otra) en el sitio del proveedor: aunque la borres del archivo, sigue en el historial.
- **Cambia solo archivos dentro de la carpeta `trabajo/`** de cada ejercicio. Lo demás está protegido: si lo cambias, falla un check (una de las revisiones automáticas que GitHub muestra en tu PR) y te dice cómo devolverlo.
- **El check verde es evidencia de que las pruebas pasaron con tu código, nada más.** No demuestra que sabes hacerlo ni reemplaza la revisión de otra persona.

## Qué revisa GitHub Actions

Cada vez que subes commits con `git push`, corre el flujo **Pruebas**. Cada revisión aparece en tu PR como un check: verde si pasa, rojo si falla y gris si se omitió.

1. **Revisión de la plantilla**: que no cambiaste archivos protegidos, que tus archivos y los commits de tu rama no traen llaves conocidas, y qué ejercicios tienen cambios frente a `main`.
2. Las pruebas del ejercicio que cambiaste, con su nombre: **E01 · Tu primer PR**, **E02 · Casos de referencia**, **E03 · Instrucciones y salida**, **E06 · Proceso y línea base**, **E07 · Regla, modelo o persona** o **E08 · Caso de uso**. Las de los demás quedan omitidas, en gris. En `main` quedan omitidas todas: es lo normal. Si **Revisión de la plantilla** sale en rojo, todas quedan omitidas: arregla primero lo que dice su mensaje.

En cada PR corre además **Descripción del PR**, que revisa que la descripción tenga «Qué cambió», «Por qué» y «Cómo lo probé», con tu texto debajo de cada una.

## Cómo correr las pruebas en tu máquina

Desde la raíz del repositorio, con el entorno activado:

```
python -m pytest -c pytest.ini ejercicios/e01-tu-primer-pr/pruebas
python -m pytest -c pytest.ini ejercicios/e02-casos-de-referencia/pruebas
python -m pytest -c pytest.ini ejercicios/e03-instrucciones-y-salida/pruebas
python -m pytest -c pytest.ini ejercicios/e06-proceso-y-linea-base/pruebas
python -m pytest -c pytest.ini ejercicios/e07-regla-modelo-o-persona/pruebas
python -m pytest -c pytest.ini ejercicios/e08-caso-de-uso/pruebas
```

## Licencia

MIT. El texto está en [LICENSE](LICENSE).
