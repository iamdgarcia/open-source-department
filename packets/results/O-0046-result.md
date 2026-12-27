# O-0046 result: Release v0.2.0 de pipecat-turn-ledger

Fecha: 2026-12-27 noche. Worker: builder desatendido. Presupuesto API del packet: 2, usado: 2.
Repos: iamdgarcia/pipecat-turn-ledger (bump, tag, release) + open-source-department (este result).

## 1. Preflight (criterio 1)

- `git pull --ff-only`: "Already up to date" (rc 0, python subprocess timeout 100).
- `git ls-remote origin main`: `ad7159f60ec4b4f29d09bbc9545b008773144843` (rc 0), igual al SHA
  esperado por el director: no hizo falta ff ni re-medir.
- `git tag -l` y `git ls-remote --tags origin` ANTES del trabajo: solo `v0.1.0` en ambos;
  `v0.2.0` no existia por ninguna via.
- `git status --porcelain`: vacio.
- `git log --oneline v0.1.0..HEAD`: los 8 commits del packet. Nota de fidelidad al log real:
  los shas cortos y subjects difieren levemente de los citados en el packet (el fix es
  `8ebc34f`, no `8eb34f`; los subjects dicen `v_ledger_hang_ups` / `v_ledger_interrupt_cost` /
  `v_turn_gaps`). El changelog del release se genero SOLO del log real.

## 2. Suite ANTES del bump (criterio 2)

`python -m pytest tests/ -q -p no:cacheprovider` con PYTHONPATH raiz mas src, desde el root
del clon: **30 passed, 1 warning in 0.60s** (coincide con la foto del director).

## 3. Bump quirurgico (criterio 3)

- `pyproject.toml` linea 3: `version = "0.1.0"` a `version = "0.2.0"`.
- `src/pipecat_turn_ledger/__init__.py` linea 13: `__version__ = "0.1.0"` a `"0.2.0"`.
- `git diff --numstat`: `1 1  pyproject.toml` y `1 1  src/pipecat_turn_ledger/__init__.py`.
  Exactamente 2 ficheros con 1 linea cambiada cada uno, nada mas.
- `git grep -n 0.1.0` sobre el arbol trackeado tras el edit: 0 hits (la version vieja
  desaparece entera; el repo no referenciaba la version fuera de esos 2 sitios).

## 4. Suite DESPUES del bump (criterio 4)

Mismo comando, mismo PYTHONPATH: **30 passed, 1 warning in 0.60s**.

## 5. Clean-room ANTES del push (criterio 5)

`git grep -i -n -E` con los 4 literales de CORP_RE (engine/osd_loop.py L203, reconstruidos
por partes) mas el username de esta maquina (no citado a proposito), sobre el arbol
trackeado de cada repo:

- pipecat-turn-ledger: **0 hits**
- open-source-department: **0 hits** (re-escaneado tras `git add` de este result, seccion 11).

## 6. Commit y push de main (criterio 6)

- Commit **b7ba045** `b7ba045b35b3889d208402cf7b27959865fc5fe9` "chore: bump version to
  0.2.0": 2 files changed, 2 insertions(+), 2 deletions(-), creado con
  `-c user.email=info@iamdgarcia.com -c user.name="Daniel Garcia Peña"` (con eñe, la
  identidad del historial del repo).
- Verificacion local de bytes del objeto commit: author y committer en UTF-8 correcto
  (`Pe\xc3\xb1a <info@iamdgarcia.com>` en ambos).
- Push de main via python subprocess timeout 100: `ad7159f..b7ba045  main -> main` (rc 0).
- author-check via API sobre el sha completo (STATUS OK): author y committer
  info@iamdgarcia.com, identity OK (llamada 2 de API).

## 7. Tag anotado v0.2.0 (criterio 7)

- `git tag -a v0.2.0 -m "v0.2.0: 3 new SQL views (turn gaps, interrupt cost, hang ups),
  honest frozen-speech metrics, offline demo, CI matrix 3.11/3.12"`.
- Objeto tag anotado `66b6825be6862cfb086e994b3e313d5ec420f4b9`; dereferenciado
  (`v0.2.0^{}`) = `b7ba045b35b3889d208402cf7b27959865fc5fe9` = el commit del bump.
- Push del tag SEPARADO del push de main: `* [new tag]  v0.2.0 -> v0.2.0` (rc 0).
- Aterrizaje `git ls-remote origin main refs/tags/v0.2.0`: main = `b7ba045b35b3...`,
  `refs/tags/v0.2.0` = `66b6825be686...`. Local == remoto, 0 API. Arbol final limpio.

## 8. Release v0.2.0 (criterio 8)

- `POST /repos/iamdgarcia/pipecat-turn-ledger/releases` con tag_name `v0.2.0`, name
  `v0.2.0` y body generado SOLO de `git log --format=%h %s v0.1.0..v0.2.0^`:
  **STATUS 201** (llamada 1 de API).
- **id 499789732**, html_url
  `https://github.com/iamdgarcia/pipecat-turn-ledger/releases/tag/v0.2.0`,
  draft False, prerelease False.
- Body: 3 vistas (514a673 turn gaps, 165ae0c interrupt cost, ad7159f hang ups), 2 fixes de
  metricas honestas (8ebc34f speech_ms congelado en la interrupcion, a8671d4 v_sessions
  cuenta habla congelada), ejemplo offline (1474d0f) y CI (613feb6 matriz 3.11/3.12 mas
  badge, 6b90f12 pin de ruff), 1 linea y sha corto cada uno. Los 8 shas validados por
  script con asserts contra el log real ANTES del POST (set de shas del body == set del
  log, sin nada inventado). Sin em-dash, sin doble guion, sin emojis; unica cifra del body
  que no es sha o version: la matriz 3.11/3.12, que viene del subject del propio commit de
  CI. El subject del pin de ruff se parafraseo a "ruff pinned below 0.16" para que el body
  no renderice `<` como HTML.
- Nota de ejecucion honesta: 2 corridas previas del script abortaron en el assert del
  rango (con el bump ya en main, `v0.1.0..HEAD` y `v0.1.0..v0.2.0` dan 9 commits = 8 mas
  el propio bump; rango correcto `v0.1.0..v0.2.0^`). 0 consumo API en esos intentos: el
  assert va antes del POST. El POST se lanzo importando gh_common directamente (patron
  O-0045 seccion 8), sin pasar por el CLI, para esquivar el mangling MSYS de rutas.

## 9. Verificacion SSR (criterio 9, 0 API)

- Pagina de la release: HTTP 200, `<title>Release v0.2.0 · iamdgarcia/pipecat-turn-ledger
  · GitHub</title>`, y en el HTML servido aparecen los 5 fragmentos del body verificados
  (v_turn_gaps, v_ledger_interrupt_cost, v_ledger_hang_ups, freeze bot speech_ms, 3.11/3.12).
  El pem de la fabrica se fijo explicito en la ruta (hallazgo SSL de O-0045 seccion 12).
- CI del tip nuevo (SSR de /actions y de la pagina del run):
  - Run **52141665861**, pagina HTTP 200, title `chore: bump version to 0.2.0 ·
    iamdgarcia/pipecat-turn-ledger@b7ba045 · GitHub`.
  - "completed successfully" x4, 0 menciones de fallo, 0 "in progress", 0 "queued",
    0 "completed with failures". El commit b7ba045 aparece en la pagina del run.
    CI verde en el commit del bump: el empaquetado queda validado por CI sin trabajo extra.

## 10. Cuota (criterio 10)

- API_USED: **2**, llamada a llamada: (1) POST releases 201; (2) GET commits/b7ba045...
  para author-check OK. Presupuesto del packet: 2. Exacto.
- 0 API: pull, ls-remote x3, push main, push tag (protocolo git); release page, /actions y
  pagina del run (SSR con urllib sobre el pem de la fabrica).

## 11. Commit y push de este result en el OSD

- `runtime/scratch_o0046/` (make_release.py, verify_ssr.py, release_resp.json) borrado al
  acabar, inexistencia verificada por os.path.exists.
- Result anadido con `git add`, re-scan clean-room sobre el arbol trackeado del OSD: 0 hits
  (incluido este fichero).
- Commit del result con `-c user.email=info@iamdgarcia.com`, author Y committer verificados
  en el log del OSD, push via python subprocess timeout 100 y aterrizaje verificado contra
  `git ls-remote origin main`.

## 12. Bugs del engine / hallazgos

- Ningun bug del engine OSD en este packet (no se toco codigo en ningun repo).
- Hallazgo menor reutilizable (sin edit de engine): para el patron de release, el rango del
  changelog debe ser `vX.Y.Z^` (o `v_anterior..HEAD~1`) si el tag ya apunta al commit del
  bump, porque `v_anterior..vX.Y.Z` incluye el propio commit de version. O-0045 no lo
  encontro porque ahi el tag fue el mismo commit y el body se genero de `v0.1.0..HEAD`
  antes de tagear.

## 13. Fuera de alcance (inalterado, sin accion)

- PyPI (decision del PI), release note en dev.to (lane publisher, packet propio), edits de
  README o badge (el repo no referencia la version fuera de pyproject y __init__),
  cambios de codigo (ninguno: el packet solo empaqueta), tag o release de pi-memory-engine
  (v0.1.1 ayer) o determinize (v0.2.0), packets stale O-0033/O-0039/O-0040 (superados, solo
  reporte), O-0026 retenida por el cap de comunidad de hoy.
