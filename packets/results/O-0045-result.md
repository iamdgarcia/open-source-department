# O-0045 result: Release v0.1.1 de pi-memory-engine

Fecha: 2026-12-27 noche. Worker: builder desatendido. Presupuesto API del packet: 2, usado: 2.
Repos: iamdgarcia/pi-memory-engine (bump, tag, release) + open-source-department (este result).

## 1. Preflight (criterio 1)

- `git pull --ff-only`: "Already up to date" (rc 0, python subprocess timeout 100).
- `git ls-remote origin main`: `2eb25b63f5f2b3c622361e358c4f659befee9210` (rc 0), igual al SHA
  esperado por el director: no hizo falta ff ni re-medir.
- `git tag -l` ANTES del trabajo: solo `v0.1.0`; `v0.1.1` no existia por ninguna via.
- `git status --porcelain`: vacio (arbol limpio).

## 2. Suite ANTES del bump (criterio 2)

`python -m pytest tests/ -q -p no:cacheprovider` con PYTHONPATH a la raiz del clon:
**22 passed, 1 warning in 0.53s** (coincide con la foto del director).

## 3. Bump quirurgico (criterio 3)

`pyproject.toml` linea 3: `version = "0.1.0"` a `version = "0.1.1"`.
`git diff --numstat`: `1  1  pyproject.toml`. Exactamente 1 linea cambiada, nada mas.

## 4. Suite DESPUES del bump (criterio 4)

Mismo comando, mismo PYTHONPATH: **22 passed, 1 warning in 0.46s**.

## 5. Clean-room ANTES del push (criterio 5)

`git grep -i -n -E` con los 4 literales de CORP_RE (engine/osd_loop.py L203, reconstruidos
por partes en el scan) mas el username de esta maquina (no citado a proposito), sobre el
arbol trackeado del tip nuevo de cada repo:

- pi-memory-engine: **0 hits**
- open-source-department: **0 hits** con los literales exactos. Nota honesta: con un patron
  permisivo extra el scan se auto-flaggea en O-0012-result.md (el regex de clean-room
  documentado por partes), falso positivo auto-referencial conocido del department, no un
  literal. Este fichero de result verificado tambien: 0 hits tras `git add` (ver seccion 11).

## 6. Commit y push de main (criterio 6)

- Commit **d6a1eb2** "chore: bump version to 0.1.1", unico fichero pyproject.toml
  (`1 file changed, 1 insertion(+), 1 deletion(-)`), creado con
  `-c user.email=info@iamdgarcia.com -c user.name="Daniel Garcia Peña"`.
- `git log --format="%h | %an <%ae> | %cn <%ce>" -1`:
  `d6a1eb2 | Daniel Garcia Peña <info@iamdgarcia.com> | Daniel Garcia Peña <info@iamdgarcia.com>`.
- Push de main via python subprocess timeout 100: `2eb25b6..d6a1eb2  main -> main` (rc 0).
- author-check via API sobre d6a1eb2 (STATUS 200): author y committer con email correcto,
  identity OK (llamada 2 de API).

## 7. Tag anotado v0.1.1 (criterio 7)

- `git tag -a v0.1.1 -m "v0.1.1: 5 user-facing fixes (promote, capture/verify, promoted
  bodies, audit, distill), offline demo, CI matrix + install smoke"` sobre d6a1eb2.
- Objeto tag anotado `7c1967584a8088a58add84ee3232c16761deb1e8`; dereferenciado
  (`v0.1.1^{}`) = `d6a1eb265942e3a61582d4921176d9f2a6b15320` = el commit del bump.
- Push del tag separado del push de main: `* [new tag]  v0.1.1 -> v0.1.1` (rc 0).
- Aterrizaje `git ls-remote origin main refs/tags/v0.1.1`: main = `d6a1eb2659...`,
  `refs/tags/v0.1.1` = `7c196758...`. Local == remoto, 0 API.

## 8. Release v0.1.1 (criterio 8)

- `POST /repos/iamdgarcia/pi-memory-engine/releases` con tag_name `v0.1.1`, name `v0.1.1`
  y body generado SOLO de `git log --format=%h %s v0.1.0..HEAD`: **STATUS 201** (llamada 1 de API).
- **id 499785108**, html_url `https://github.com/iamdgarcia/pi-memory-engine/releases/tag/v0.1.1`,
  draft False, prerelease False.
- Body: 5 fixes (d50abcb, 62dd6fd, 8e2a498, d3e8064, 2eb25b6), demo (326c59c), CI
  (ec75cf2, 8fc1444, 21e1d3c), cada uno con sha corto y 1 linea. Los 9 shas validados por
  script contra el log real (asserts) antes del POST. Sin em-dashes, sin doble guion, sin
  emojis; sin numeros inventados (unicas cifras: versiones reales y la matriz 3.10/3.11/3.12
  del propio subject de ec75cf2). El flag de promote del commit d50abcb aparece reescrito
  como "promote to semantic" para que el body no lleve doble guion.
- Nota de ejecucion: la primera invocacion del POST via CLI gh.py fallo ANTES de salir a
  red: git-bash convirtio el path de la API en `/Program Files/Git/repos/...` (InvalidURL
  client-side, la llamada nunca llego a api.github.com, 0 consumo). Reintento importando
  gh_common directamente con el mismo endpoint y body: 201. Trampa MSYS ya conocida en el
  department (17-dic), anotada de nuevo aqui porque aplico a gh.py post con path absoluto.

## 9. Verificacion SSR (criterio 9, 0 API)

- Pagina de la release: HTTP 200, `<title>Release v0.1.1 · iamdgarcia/pi-memory-engine ·
  GitHub</title>`, texto del body presente en el HTML servido.
- CI del tip nuevo (SSR de la pagina /actions y de la pagina del run):
  - Run **52141110891**, titulo "chore: bump version to 0.1.1", commit **d6a1eb2**, actor
    iamdgarcia, branch main, duracion mostrada 37s.
  - Pagina del run HTTP 200, title `...@d6a1eb2`, "completed successfully" x5, 0 menciones
    de fallo, 0 "in progress", 0 "queued", 0 "completed with failures".
  - La matriz (3.10/3.11/3.12) y el job install-smoke (construye la wheel 0.1.1 y arrastra
    el console script) corren dentro de ese run verde: el bump queda validado por CI sin
    trabajo extra.

## 10. Cuota (criterio 10)

- API_USED: **2**, llamada a llamada: (1) POST releases 201; (2) GET commits/d6a1eb2 para
  author-check 200. Presupuesto del packet: 2. Exacto.
- 0 API: pull, ls-remote x2, push main, push tag (protocolo git); release page, /actions y
  pagina del run (SSR con requests ssl sobre el pem de la fabrica).

## 11. Commit y push de este result en el OSD

- `runtime/scratch_o0045/` (release_body.json) borrado al acabar, inexistencia verificada.
- Result anadido, re-scan clean-room sobre el arbol trackeado del OSD tras `git add`: 0 hits
  (incluido este fichero).
- Commit del result con `-c user.email=info@iamdgarcia.com`, author Y committer verificados
  en el log del OSD, push via subprocess timeout 100 y aterrizaje verificado contra el remote.

## 12. Bugs del engine / hallazgos

- Ningun bug del engine OSD en este packet (no se toco codigo: `git status` limpio en
  pi-memory-engine tras el push).
- Hallazgo de entorno para HARNESS (sin editar aqui): SSL_CERT_FILE de la sesion apuntaba a
  un pem inexistente de otro proyecto; el pem correcto vive en la raiz de hf/. Los scripts
  SSR de este packet fijan la ruta del pem explicita en vez de confiar en el env.

## 13. Fuera de alcance (inalterado, sin accion)

- PyPI (decision del PI), release note dev.to (lane publisher), README/SKILL/badge (el repo
  no referencia la version fuera de pyproject), skill de la fabrica (otra copia, packet
  propio), packets stale O-0033/O-0039/O-0040 (solo reporte: el sync con srcid quedo
  publicado en O-0043 y el fix de distill aterrizo en O-0041), O-0026 retenida por el cap
  de comunidad de hoy.

RESULT: accepted
API_USED: 2
