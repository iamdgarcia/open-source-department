# O-0014 result — CI para livekit-plugins-boundary-interruption + fila en The Learning Curve

**Lane:** builder · **Fecha:** 2026-12-27 · **Worker:** BUILDER (desatendido) · **Veredicto: ACCEPTED**

## Qué se construyó (los 5 pasos del packet, 2 commits, 0 ciclos de fix)

1. **Verificación de remoto:** `git ls-remote` (subprocess timeout 100s) sobre
   `iamdgarcia/livekit-plugins-boundary-interruption`: origin/main = `dad767f`
   (exactamente donde lo dejó O-0010, sin cambios), clon local igual. No hizo
   falta pull. TLC sí estaba atrasado: `pull --ff-only` (subprocess timeout)
   lo trajo de `cb868b6` a `fd433ce` antes de editar.
2. **CI** `.github/workflows/ci.yml` en el repo plugin: triggers
   `push` (branches: [main]) + `pull_request` + `workflow_dispatch`, runs-on
   ubuntu-latest, matriz python `["3.10", "3.12"]` (requires-python >= 3.10),
   pasos: `actions/checkout@v4`, `actions/setup-python@v5`,
   `pip install "livekit-agents==1.9.4" pytest pytest-asyncio` (pytest-asyncio
   obligatorio: pytest.ini declara `asyncio_mode = auto`),
   `python -m pytest tests/ -v`. El conftest bootstrap no necesita vendor con
   1.9.4 instalado (documentado en el propio conftest y en O-0010).
3. **Push a main + CI verificada:** commit `068cfcc` pusheado; corrida
   verificada con `GET /actions/runs?head_sha=068cfcc...`: primera consulta
   `status: in_progress`, segunda (misma query, `per_page=1`):
   **status: completed, conclusion: success**, head_branch main,
   display_title "ci: GitHub Actions workflow (py3.10/3.12) + CI badge".
   Verde al primer intento, 0 ciclos de fix. Raw de la consulta verde:
   `packets/results/O-0014-runs-raw.txt`.
4. **Badge CI** en el README del plugin (patrón O-0011): badge.svg de
   actions/workflows/ci.yml enlazando la página de Actions, bajo el título.
5. **Fila en The Learning Curve:** clon sincronizado, README editado en la
   sección Live Demos: la línea "New:" ahora encabeza con
   **livekit-plugins-boundary-interruption** y una descripción de una línea
   sin em-dash ("real barge-ins flagged on the frame they start, backchannels
   stay quiet, no audio, no model, no network call"); **event-driven-voice-
   orchestrator** se conserva movido a la lista "Code:" de esa misma sección
   (después de voice-agents-playground). trace2grammar y tool-transport-bench
   siguen en la línea "New:" como estaban (el packet no pide moverlos).

## Dónde

- Plugin: https://github.com/iamdgarcia/livekit-plugins-boundary-interruption
  commit `068cfccb4602682974ddbb6b60fe6ce7aaa8fa6b` (main, tras `dad767f`),
  ficheros: `.github/workflows/ci.yml` + `README.md` (badge).
- TLC: https://github.com/iamdgarcia/the-learning-curve commit
  `6d845a0b9e57d929f66dbe4e60c7f6cae8fff1fc` (main, tras `fd433ce`),
  fichero: `README.md` (2 líneas cambiadas).
- Este result + `packets/results/O-0014-runs-raw.txt`.

## Evidencia

- **Tests locales pre-push: 8 passed** (PYTHONPATH al clon del plugin,
  vendor 1.9.4, misma salida que O-0010).
- **CI:** GET runs?head_sha -> `status: completed, conclusion: success`
  (la corrida agrega los 2 jobs de la matriz 3.10/3.12).
- **Identidades:** local `git log --format="%an <%ae> | %cn <%ce>"` en ambos
  commits = info@iamdgarcia.com en author Y committer; remoto author-check:
  ambos commits `author: info@iamdgarcia.com | committer: info@iamdgarcia.com | OK`.
- **verify-remote:** main del plugin = 068cfcc..., main de TLC = 6d845a0...
  (git ls-remote, 0 llamadas API).
- **Clean-room:** sobre los árboles pusheados (HEAD de ambos repos,
  `git grep -I -i` de las 4 cadenas prohibidas + el nombre de usuario de esta
  máquina): **0 hits en ambos**. El scan de directorio del gh.py marca hits
  solo en `.git/logs` (reflogs locales de push, que jamás se envían: git no
  pushea reflogs; curiosidad del plugin: la línea "update by push" del reflog
  graba la identidad del git-config del clon, no la del commit) y en
  `__pycache__/*.pyc` locales (borrados). Strings prohibidas en este result: 0.

## Incidencias de herramienta (sin coste de packet)

- El relay del puerto 8899 devolvió 502 en el primer push (proceso viejo,
  incidente ya conocido del 3-dic). Reiniciado con el bat del Startup:
  nuevo PID escuchando, curl de diagnóstico 200. El ping a /zen de esa
  verificación cuenta como llamada API (ver abajo).
- `tail` no está en PATH (trampa conocida); filtros por python.
- gh.py trunca a 8000 chars y el parse JSON client-side murió 2 veces
  (truncado local, no fallo de API); resuelto guardando el raw a fichero y
  extrayendo los campos con regex, patrón O-0011.
- Nota para futuros workers de este clon: el git-config del clon plugin tiene
  la identidad corporativa local (por eso el reflog la graba); los commits
  salen bien con los flags `-c user.email`/`-c user.name` (regla ya permanente)
  y el árbol remoto está verificado limpio.

## Contabilidad (presupuesto 6)

1. GET /zen: diagnóstico del relay tras el 502: 1
2. GET /actions/runs?head_sha (in_progress): 2
3. GET /actions/runs?head_sha (completed/success): 3
4. GET /commits/068cfcc (author-check plugin): 4
5. GET /commits/6d845a0 (author-check TLC): 5
- **API_USED: 5 de 6.** git ls-remote / pull / push NO cuentan (protocolo git,
  no api.github.com). El curl del relay y los greps locales no son API.

## Qué falta (fuera del packet)

- Nada del packet. Pendientes heredados (packets futuros): addition (b) del GO
  de O-0006 (refinar la regla con audio) y publicación en PyPI.
