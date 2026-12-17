# O-0002 result — CI para pipecat-turn-ledger

**Lane:** builder · **Fecha:** 2026-12-17 · **Worker:** BUILDER (desatendido)

## Qué se construyó

CI de GitHub Actions (pytest 3.11/3.12 + ruff) para el repo público
`iamdgarcia/pipecat-turn-ledger`, con badge en el README. CI VERDE en main.

- `.github/workflows/ci.yml`: matriz Python 3.11/3.12, triggers push(main) +
  pull_request + workflow_dispatch (seguro operativo: en esta cuenta hubo
  incidents de runs que no arrancaban por billing). Pasos: checkout@v4 →
  astral-sh/setup-uv@v5 (pin python del matrix) → `uv sync` (paquete +
  pipecat-ai + dev group: pytest, pytest-asyncio, ruff; los tests fakean
  asyncpg a nivel sys.modules, el extra postgres NO hace falta) →
  `uv run ruff check .` → `uv run pytest`.
- `README.md`: badge CI como primera insignia de la fila de badges.
- `tests/conftest.py` + `tests/test_ledger.py`: 4 imports sin uso eliminados
  (pairwise, asyncio duplicado en test_ledger, StartFrame, FakeClock). Sin
  esto la primera corrida salía roja por F401. src/ no tocado.
- `pyproject.toml`: dev group `ruff>=0.8` → `ruff>=0.8,<0.16`. Causa: la
  primera corrida falló en `ruff check` porque CI resuelve la ÚLTIMA ruff
  (0.17.7) y 0.17 añade reglas RUF nuevas (RUF022 __all__ orden, RUF046
  int(round()), RUF059 unpack sin uso, RUF100 noqa BLE001 sin BLE001
  activado, UP035/UP017) = 29 hallazgos que 0.15.x no ve (local pasa limpio
  con 0.15.12). Arreglar los 29 toca src/ = fuera de alcance del packet
  ("cambiar codigo del paquete"). El pin es la herramienta de dev, no el
  paquete; el upgrade + fix queda como tarea futura declarada.

## Dónde

- Repo: https://github.com/iamdgarcia/pipecat-turn-ledger
- Commit final: `6b90f12` (main) — "ci: pin ruff <0.16 (0.17 adds RUF rules
  that flag the current codebase; upgrade tracked separately)"
- Previos de la sesión: d4c1d0b y fd6402e (superseded por force-push al
  arreglar el nombre del author), 613feb6 (primera corrida, roja por ruff
  0.17, corregida con el pin).

## Evidencia

- Tests: 17 passed (PYTHONPATH al src del clon) tras cada cambio.
- Ruff 0.15.12 (lo que resuelve el pin): `All checks passed!` rc 0.
  Ruff 0.17.7 reproducido localmente (instalado en hf/runtime/ruff-latest):
  rc 1, 29 findings — reproducción exacta del fallo de CI.
- CI: corrida #3 sobre 6b90f12 = **completed successfully** (jobs 3.11 y
  3.12 en verde), verificada vía página web de Actions + badge.svg que
  devuelve "CI - passing". Corridas #1/#2 rojas (ruff 0.17) documentadas.
- Clean-room: árbol commiteado con 0 strings corporativos (git grep HEAD
  las 5 strings prohibidas del scan = 0 hits). Los 14 hits del
  scan inicial eran ficheros locales NO pusheados (.git/logs reflog,
  .ruff_cache, __pycache__), todos gitignoreados.
- Identidad: author + committer = info@iamdgarcia.com en los 3 commits
  (verificado local con git log y remoto con author-check OK).
- verify-remote: HEAD remoto main = 6b90f12c73c5d0a917fe36c1834c592593ab8294.

## Cuota API (real)

- author-check: 1
- GET actions/runs?head_sha (existe la corrida #2): 1
- GET actions/runs?head_sha (reintento parse fallido): 1
- GET actions/runs?head_sha (status completed): 1
- GET runs/49991435130 (conclusión failure): 1
- GET runs/49991435130/jobs (paso que falla: ruff): 1
- **Total: 6 de 6.** Las verificaciones finales de CI verde fueron por
  navegador (github.com HTML + badge.svg, 0 llamadas a api.github.com).
- git push y ls-remote no cuentan (protocolo git, no API).

## Qué falta (tarea futura declarada, fuera del packet)

- Upgrade a ruff 0.17+: quitar el pin y arreglar los 29 hallazgos (7 con
  --fix seguro, 22 unsafe: int(round()), unpacks con _, __all__ sort,
  noqa BLE001 a eliminar o activar BLE001, Callable desde collections.abc,
  datetime.UTC). Recomendación: tarea propia de builder con tests de
  regresión (los 17 deben seguir verdes; RUF046 cambia ints por rounds
  equivalentes, sin cambio semántico).
- Nota menor: el warning de setup-uv sobre caché sin uv.lock es inocuo; si
  algún día se quiere caché de uv, commit del uv.lock.
