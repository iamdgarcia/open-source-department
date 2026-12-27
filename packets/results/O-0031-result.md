# O-0031 result: job install-smoke en la CI de pi-memory-engine

**Lane:** builder · **Fecha:** 2026-12-27 · **Worker:** BUILDER (desatendido)
**Ticket:** O-0031 (board prioridad 1: evidencia de instalabilidad para la decision PyPI)
**Repo:** github.com/iamdgarcia/pi-memory-engine · commit `21e1d3c` en main (padre `8fc1444`)

## Que se construyo

UN job nuevo `install-smoke` en `.github/workflows/ci.yml`, anadido despues del
job `test`, que produce en cada push la evidencia de instalabilidad que necesita
la decision PyPI del board sin publicar nada: construye el wheel con aislamiento
por defecto (hatchling se descarga solo en el runner), lo instala en un venv
limpio desde el fichero con `--no-index --find-links`, y ejecuta el script de
consola `memory` instalado (no el repo) contra scratch en `$RUNNER_TEMP`:
init + capture de 1 leccion con evidence + context --budget 100, encadenados con
`&&` para que exit != 0 ponga la CI roja. El job `test` (matrix, pin
pytest==9.1.1, Run tests, Run demo smoke) y el trigger no cambiaron NI UNA LINEA.

## Criterios del packet, uno a uno

1. **git pull --ff-only con subprocess timeout 100:** ejecutado antes de tocar
   nada. Salida: `Already up to date.`. Tip antes y despues:
   `8fc1444a2675014e1b61f0d93693a95666bf1b83` (igual al declarado en el packet;
   upstream no movio, no hizo falta rebase).
2. **Corrida local previa al push** (todo scratch bajo `$TEMP`, borrado al
   final, verificado inexistente):
   - (a) `python -m pip wheel . --no-deps -w <scratch>` SIN `--no-build-isolation`:
     EXIT 0, "Installing build dependencies ... done" (hatchling se descargo
     solo via aislamiento por defecto), wheel creado. Salida cruda abajo.
   - (b) Contenido del wheel via zipfile: EXACTAMENTE `memory.py` +
     `pi_memory_engine-0.1.0.dist-info/*` (METADATA, WHEEL, entry_points.txt,
     RECORD) + `pi_memory_engine-0.1.0.dist-info/licenses/LICENSE`. La config
     only-include de hatch funciona: nada del repo se cuela.
   - (c) venv limpio + `pip install --no-index --find-links <scratch>
     pi-memory-engine`: EXIT 0, "Successfully installed pi-memory-engine-0.1.0".
   - (d) Script de consola del venv (`Scripts/memory.exe` en Windows local,
     `bin/memory` en ubuntu CI): init EXIT 0, capture EXIT 0 (id 4a982d),
     context --budget 100 EXIT 0 con brief generado. Salidas crudas abajo.
   - sha256 del wheel local: `b428a4a5d9fb35c45f33de5778d7593e52b1cdae1bcfc77b55a7cb47154aad5f`
     (9857 bytes), IDENTICO al pre-check del director sobre 8fc1444.
3. **Diff del workflow** (22 lineas anadidas, cero lineas tocadas; sin flags
   nuevos, sin cambios de matrix, de pins ni de trigger):

```diff
diff --git a/.github/workflows/ci.yml b/.github/workflows/ci.yml
--- a/.github/workflows/ci.yml
+++ b/.github/workflows/ci.yml
@@ -23,6 +23,28 @@ jobs:
       - name: Run demo smoke
         # the demo drives the real CLI end to end with internal asserts; exit != 0 turns CI red
         run: python examples/demo.py
+
+  install-smoke:
+    # proves what PyPI would publish works end to end: build the wheel with
+    # default build isolation, install it into a clean venv from the file, and
+    # drive the installed console script (no repo code on sys.path)
+    runs-on: ubuntu-latest
+    steps:
+      - uses: actions/checkout@v4
+      - uses: actions/setup-python@v5
+        with:
+          python-version: "3.12"
+      - name: Build wheel (default build isolation; hatchling downloads itself)
+        run: python -m pip wheel . --no-deps -w dist
+      - name: Install wheel into a clean venv from the file
+        run: |
+          python -m venv venv-smoke
+          venv-smoke/bin/python -m pip install --no-index --find-links dist pi-memory-engine
+      - name: Smoke the installed memory console script
+        run: |
+          venv-smoke/bin/memory --root "$RUNNER_TEMP/pime-smoke" init && \
+          venv-smoke/bin/memory --root "$RUNNER_TEMP/pime-smoke" capture --kind lesson --text "install-smoke: wheel installs in a clean venv and the console script works" --evidence ".github/workflows/ci.yml" --tags "ci,install-smoke" && \
+          venv-smoke/bin/memory --root "$RUNNER_TEMP/pime-smoke" context --budget 100
```

   (hunks de contexto abreviados; el diff real es exactamente estas 22 lineas +
   las 3 de contexto, `git show 21e1d3c --stat` = 1 file changed, 22 insertions).
   YAML validado parseandolo (jobs: test, install-smoke; on sin cambios).
4. **Identidades:** commit con `-c user.email=info@iamdgarcia.com -c
   user.name="Daniel Garcia Peña"`. Local: `git log --format="%an <%ae> |
   %cn <%ce>" -1` = `Daniel Garcia Peña <info@iamdgarcia.com> | Daniel
   Garcia Peña <info@iamdgarcia.com>`. Remoto via author-check (1 llamada
   API): `author: info@iamdgarcia.com | committer: info@iamdgarcia.com | OK`.
5. **Push y aterrizaje:** push via python subprocess timeout 100, RC 0,
   `8fc1444..21e1d3c main -> main`. Verificacion con `git ls-remote origin
   main` = `21e1d3c6718c62905e2b40dcac09845770fc8f0c` == HEAD local (0 API).
6. **CI verde via SSR** (paginas HTML de github.com, 0 API):
   - Run `52125745344`, head sha `21e1d3c` (6 menciones del sha en la pagina,
     titulo del run = mensaje del commit). Pagina del run: 5 x
     `completed successfully` (run + 4 jobs), 0 in_progress, 0 queued.
   - **install-smoke** = job `161180753911`: pagina del job muestra los pasos
     `Build wheel (default build isolation; hatchling downloads itself)`,
     `Install wheel into a clean venv from the file`, `Smoke the installed
     memory console script` y reporta `completed successfully` x4, 0
     aria-label de fallo.
   - **3 patas de test** = jobs `161180754134`, `161180754211`, `161180754320`:
     cada una muestra `Install pytest`, `Run tests`, `Run demo smoke` con
     `completed successfully` x4 y 0 fallos. Sin regresion: el baseline de
     O-0030 (run 52124821621 verde) se mantiene y ahora hay 4 jobs.
7. **pytest local sigue verde:** `python -m pytest tests/ -q` con PYTHONPATH al
   clon, desde el root: `18 passed, 1 warning in 0.50s` (baseline de O-0030 sin
   regression).
8. **Clean-room:** `git grep` sobre contenido trackeado (HEAD) con las 5
   cadenas prohibidas del config del department (leidas del config, no
   impresas): **0 hits**. El scan de directorio `gh.py clean-room` reporta 6
   hits SOLO en `.git/logs` (reflog local con la identidad del clone original,
   preexistente; nunca se transmite en push) y en `__pycache__/*.pyc`
   (aceptable segun la regla). Autor verificado remoto: info@iamdgarcia.com x2.
9. **Este result** con diff, corridas locales y estado CI pegados, API_USED real.
10. **Tiempo:** trabajo completo en ~15 min, dentro de los 45 del packet.

## Evidencia: build del wheel (aislamiento por defecto, EXIT 0)

```
scratch: C:\Users\<user>\AppData\Local\Temp\pime-o0031
BUILD rc= 0
Processing .\.
  Installing build dependencies: started
  Installing build dependencies: finished with status 'done'
  Getting requirements to build wheel: started
  Getting requirements to build wheel: finished with status 'done'
  Preparing metadata (pyproject.toml): started
  Preparing metadata (pyproject.toml): finished with status 'done'
Building wheels for collected packages: pi-memory-engine
  Building wheel for pi-memory-engine (pyproject.toml): started
  Building wheel for pi-memory-engine (pyproject.toml): finished with status 'done'
  Created wheel for pi-memory-engine: filename=pi_memory_engine-0.1.0-py3-none-any.whl size=9857 sha256=b428a4a5d9fb35c45f33de5778d7593e52b1cdae1bcfc77b55a7cb47154aad5f
Successfully built pi-memory-engine

wheel: pi_memory_engine-0.1.0-py3-none-any.whl size: 9857
sha256: b428a4a5d9fb35c45f33de5778d7593e52b1cdae1bcfc77b55a7cb47154aad5f
contents:
   memory.py
   pi_memory_engine-0.1.0.dist-info/METADATA
   pi_memory_engine-0.1.0.dist-info/WHEEL
   pi_memory_engine-0.1.0.dist-info/entry_points.txt
   pi_memory_engine-0.1.0.dist-info/licenses/LICENSE
   pi_memory_engine-0.1.0.dist-info/RECORD
```

## Evidencia: install en venv limpio desde el fichero (EXIT 0)

```
VENV rc= 0
INSTALL rc= 0
Looking in links: c:\Users\<user>\AppData\Local\Temp\pime-o0031
Processing c:\users\<user>\appdata\local\temp\pime-o0031\pi_memory_engine-0.1.0-py3-none-any.whl
Installing collected packages: pi-memory-engine
Successfully installed pi-memory-engine-0.1.0

console script exists: True -> ...\pime-o0031\venv-smoke\Scripts\memory.exe
```

## Evidencia: smoke del script de consola instalado (EXIT 0 x3)

```
SMOKE --root ...\pime-o0031\smoke-root init rc= 0
created ...\smoke-root\semantic\MEMORY.md
created ...\smoke-root\episodic
created ...\smoke-root\procedural\rules
created ...\smoke-root\drafts
created ...\smoke-root\procedural\rules\000-example-rule.md

SMOKE --root ...\smoke-root capture rc= 0
{"id": "4a982d", "file": "...\\smoke-root\\episodic\\2026-12-27.md"}
(capture con --kind lesson, --text con leccion, --evidence .github/workflows/ci.yml, --tags ci,install-smoke)

SMOKE --root ...\smoke-root context rc= 0
# Working memory

## Facts (semantic)

## How (procedural)
- 000-example-rule: Steps for the thing you do repeatedly. Delete this file.

## Recent (episodic)
- (2026-12-27) - install-smoke: wheel installs in a clean venv and the console script works
```

Scratch `pime-o0031` borrado al final (verificado inexistente).

## Evidencia: estado CI post-push

- Run: `52125745344` (SSR de `github.com/iamdgarcia/pi-memory-engine/actions/
  runs/52125745344` y las 4 paginas de job), head `21e1d3c`.
- Resumen: `completed successfully` x5 (run + 4 jobs), 0 in_progress, 0 queued,
  0 aria-label de fallo en ninguna pagina de job.
- install-smoke (job 161180753911): los 3 pasos nuevos presentes y verdes.
- test (3.10/3.11/3.12) (jobs 161180754134/211/320): verdes, pasos intactos.

## Presupuesto

- **API_USED: 1** (author-check del commit 21e1d3c; unico GET a api.github.com).
- Build/venv/smoke/pytest: local (0 API). Push y ls-remote: protocolo git (0
  API). Verificacion CI: HTML SSR de github.com (0 API). Dentro del budget 2.
- Tiempo total: ~15 min de los 45 permitidos.

## Que falta

- Nada del ticket. El job install-smoke queda en la CI produciendo en cada push
  la evidencia de instalabilidad (build con aislamiento + install limpio +
  consola instalada) que el board necesita para decidir el salto a PyPI. La
  publicacion en si (credenciales, trusted publishing, twine) sigue siendo
  decision del PI segun board; este packet no la toca.
