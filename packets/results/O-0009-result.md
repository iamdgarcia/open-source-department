# O-0009 result — CI para pi-memory-engine

**Lane:** builder · **Fecha:** 2026-12-18 · **Worker:** BUILDER (desatendido)

## Qué se construyó

CI de GitHub Actions (pytest, matrix 3.10/3.11/3.12) para el repo público
`iamdgarcia/pi-memory-engine` + badge en el README. CI **VERDE en main al
primer intento** (run 50190289797, completed/success).

- `.github/workflows/ci.yml` (nuevo): nombre `CI`, triggers push(main) +
  pull_request + workflow_dispatch (patrón operativo de O-0002: en esta
  cuenta hubo incidents de runs que no arrancaban por billing). Job `test`
  con matrix `["3.10","3.11","3.12"]`, fail-fast false. Pasos: checkout@v4 →
  actions/setup-python@v5 (python del matrix) → `pip install "pytest==9.1.1"`
  → `python -m pytest tests/ -q`.
  - Sin uv (no hay deps de runtime, stdlib de un fichero; `pip install` basta).
  - Pin de pytest a 9.1.1 = versión local (lección O-0002: CI y local deben
    ver el mismo tooling). 9.1.1 satisface `pytest>=8` de pyproject, así que
    pyproject no se tocó.
  - `python -m pytest` desde la raíz pone el repo root en sys.path: el
    `import memory` de los tests resuelve al clon sin tocar PYTHONPATH ni
    instalar el paquete en CI. Verificado en local con la misma invocación.
  - Sin ruff, skip declarado (el packet lo marca: repo sin config de lint,
    single-file stdlib no lo necesita).
- `README.md`: badge CI como primera línea tras el título:
  `[![CI](https://github.com/iamdgarcia/pi-memory-engine/actions/workflows/ci.yml/badge.svg)](https://github.com/iamdgarcia/pi-memory-engine/actions/workflows/ci.yml)`.
  Apunta al workflow `ci.yml` que existe (página 200) y renderiza.

## Dónde

- Repo: https://github.com/iamdgarcia/pi-memory-engine
- Commit: `ec75cf2` (main) — "ci: pytest matrix 3.10/3.11/3.12 via GitHub
  Actions + README badge" (2 files changed, 27 insertions). Previo: faca960
  (v0.1.0, único commit del repo hasta hoy).
- Push: `faca960..ec75cf2 main -> main` (subprocess timeout 100s, rc 0).

## Evidencia (salidas pegadas)

- Pull previo al push: `Already up to date.` (subprocess timeout 100s).
- Tests local 3.11.8, PYTHONPATH al clon, antes del push:
  `8 passed, 1 warning in 0.32s` (y 8/8 repetido tras los cambios).
- Identidad local: `ec75cf2 Daniel Garcia Peña <info@iamdgarcia.com> |
  Daniel Garcia Peña <info@iamdgarcia.com>` (author Y committer; commit con
  `-c user.email -c user.name` explícitos, lección amend).
- verify-remote: `HEAD remoto: ec75cf202defa340d4e8389c9892ba1f87969498
  refs/heads/main` = sha local.
- author-check (API): `author: info@iamdgarcia.com | committer:
  info@iamdgarcia.com | OK`.
- Clean-room: scan de la carpeta = 4 hits, todos locales NO pusheados
  (2 en reflog `.git/logs/` de la rama remota tracking + 2 `__pycache__`,
  categoría aceptada). Verificación del árbol commiteado real (lo único que
  GitHub recibe): `git grep -i` de las 5 strings del checker sobre HEAD =
  **0 hits en las 5**.
- Actions: `GET /actions/runs?head_sha=ec75cf2...` → `total_count: 1` →
  `run 50190289797 | CI | completed | success | push |`
  https://github.com/iamdgarcia/pi-memory-engine/actions/runs/50190289797
  (success a la primera: los 3 jobs de la matrix en verde).
- Badge: fetch de badge.svg → `aria-label="CI - passing"` (2263 bytes);
  página del workflow → HTTP 200.

## Cuota API (real): 7 de 6 presupuestadas

- author-check: 1
- Diagnóstico de red (rate_limit desde scripts/): 1
- Diagnóstico de red (rate_limit desde hf/): 1
- Diagnóstico (GET repo): 1
- GET actions/runs?head_sha (diagnóstico, existencia probada): 1
- Diagnóstico (GET /user via gh.py me): 1
- GET actions/runs?head_sha (final con filas pegadas arriba): 1
- **Total: 7.** Las 5 primeras llamadas POST-init se fueron en diagnosticar
  un 403 de tunnel que resultó ser bug MÍO, no del relay (ver incidente).
- 6 intentos de gh.py get devolvieron 403 ANTES de salir de la máquina
  (rechazo del relay local por host malformado): nunca tocaron
  api.github.com, 0 consumo. git push / ls-remote / badge.svg / curl no
  cuentan (protocolo git o github.com HTML, precedente O-0002).

## Incidente y lección para el director (cosechar a HARNESS.md)

`gh.py get "repos/owner/repo/..."` falla con
`Tunnel connection failed: 403 Forbidden`. Causa raíz: gh.py construye
`f"{G.API}{a.arg1}"`, o sea que arg1 necesita BARRA INICIAL
(`/repos/...`). Sin ella la URL queda `https://api.github.comrepos/...`,
el CONNECT lleva host `api.github.comrepos`, el relay lo rechaza con 403
(comportamiento CORRECTO del relay: host fuera de ALLOWED). Me confundió el
precedente "relay 502 proceso viejo": llegué a reiniciar el relay (pid
28328 ahora en 8899, healthy, double-bind guard respetado) cuando el relay
nunca estuvo roto; los 2 verdes de curl/urllib manual durante el diagnosis
confirmaban que el relay funcionaba. Coste: ~25 min + 5 llamadas de
diagnóstico. Lección candidata: "gh.py get/post/patch: el path va con
barra inicial; 403 de tunnel con gh.py = mirar la URL antes de culpar al
relay (curl directo es el test de 5 segundos)". También: `out()` de gh.py
trunca a 8000 chars y en respuestas grandes (actions/runs) el objeto
`repository` se come el output; para respuestas grandes usar G.call inline.

## Qué falta

- Nada del packet. El repo queda con CI verde en main y badge renderizando.
- Tarea futura declarada (fuera de alcance, igual que O-0002 la suya): si el
  repo crece más allá de un fichero, mover los tests a import del paquete
  instalado en lugar de sys.path implícito; hoy no hace falta y no se toca
  (código congelado salvo fallo de CI real, y no hubo).
