# O-0011 result — determinize v0.2.0 (CI + hanging_git + release)

**Lane:** builder · **Fecha:** 2026-12-18 · **Worker:** BUILDER (desatendido)

## Qué se construyó

Los 3 pasos del packet sobre `iamdgarcia/determinize`, en un commit a main
(`c9a8aea`) + tag `v0.2.0` + GitHub release publicada y verificada.

1. **CI** `.github/workflows/ci.yml`: pytest en matriz Python 3.10/3.11/3.12,
   triggers push(main) + pull_request + workflow_dispatch (patrón operativo de
   O-0002: en esta cuenta hubo runs que no arrancaban; dispatch da vía manual).
   Pasos: checkout@v4, setup-python@v5, `pip install pytest`,
   `python -m pytest tests/ -v`. El repo es stdlib-only, no hace falta más.
   Badge CI añadido al README.
2. **Detector `hanging_git`** (séptimo detector dentro de `detect()`, mismo
   patrón que los 6 existentes): cuenta llamadas bash/shell con git de red
   (`fetch`, `clone`, `pull`, `ls-remote`) que no lleven ya un timeout
   (`timeout` o `subprocess` o `gitwrap` en el comando = excluidas). Fix
   declarado: `flows/gitwrap.py`. Scaffold nuevo en SCAFFOLD: wrapper stdlib
   `subprocess.run(["git", ...], timeout=100)`, exit 124 en hang, con
   comentarios de uso. Añadido a RANK (prioridad 1), al expect del selftest
   embebido (el fixture interno ya dispara el detector: 2 bare `git fetch`),
   a la tabla del README y al paso 4 de SKILL.md.
3. **v0.2.0**: `__version__ = "0.2.0"` en determinize.py + badge de versión en
   README enlazando la release. Push a main + tag anotado + release via relay.

## Dónde

- Repo: https://github.com/iamdgarcia/determinize
- Commit: `c9a8aea6470f8f83281fdc95b220a96803b68381` (main) — "feat:
  hanging_git detector + CI + flows/gitwrap.py scaffold (v0.2.0)" (5 ficheros,
  +120/-3). Previo: cfae924 (intacto).
- Tag: `v0.2.0` (anotado, objeto 5cf6ae6, apunta a c9a8aea), pusheado.
- Release: https://github.com/iamdgarcia/determinize/releases/tag/v0.2.0
  (id 487173444, POST devolvió 201; tag_name v0.2.0; html_url de la respuesta
  del POST pegado aquí; página verificada luego por web).
- Ficheros del packet: `.github/workflows/ci.yml`, `determinize.py`,
  `tests/test_determinize.py`, `README.md`, `SKILL.md`.

## Evidencia

- **Tests locales: 5 passed** (PYTHONPATH al clon, pytest 9.1.1, Python
  3.11.8): los 2 existentes + 3 nuevos con fixture sintética pi-JSONL
  (`_session()`): positivo (4 comandos git de red → hanging_git con
  occurrences=4 y spec gitwrap), negativo (el mismo fetch envuelto en
  `subprocess.run(..., timeout=100)` via python -c → hanging_git NO flaggeado,
  junto a `git status`/`git log -1` que tampoco son de red), y el scaffold
  ejecutándose de verdad (`dz.scaffold(tmp)` + `python flows/gitwrap.py
  --version` → "git version"). Selftest embebido: PASS con hanging_git en el
  expect.
- **CI: corrida verificada con GET actions/runs?head_sha=c9a8aea...** →
  total_count 1, run 50183848202, name CI, head_branch main, **status:
  completed, conclusion: success** (raw guardado en
  packets/results/O-0011-runs-raw.txt; gh.py trunca el JSON a 8000 chars y el
  primer intento de parse client-side murió, pero los campos son legibles en
  el raw; el badge.svg además devuelve "CI - passing").
- **Release: POST 201** con id 487173444 y html_url
  https://github.com/iamdgarcia/determinize/releases/tag/v0.2.0; página
  HTML de la release: HTTP 200, title "Release v0.2.0 ·
  iamdgarcia/determinize · GitHub", cuerpo con el texto del detector visible.
- **Identidad:** `git log --format="%an <%ae> | %cn <%ce>"` en c9a8aea =
  info@iamdgarcia.com en author Y committer (local) + author-check remoto OK
  (author y committer con el mismo email). Nota menor: el nombre quedó "Daniel
  Garcia Pena" sin tilde (el email, que es lo que manda la regla, correcto en
  ambos roles; commit anterior llevaba tilde).
- **verify-remote:** main remoto = c9a8aea6470f8f83281fdc95b220a96803b68381;
  tag remoto = 5cf6ae6 (v0.2.0). git ls-remote, 0 llamadas API.
- **Clean-room:** scan del árbol = 2 hits, ambos en `__pycache__` local
  (gitignoreado, nunca pusheado; el .pyc incrusta el path de usuario de esta
  máquina). Sobre el árbol trackeado: git grep --cached de las 4 cadenas
  prohibidas + el nombre de usuario = 0 hits. Strings prohibidas en este
  result: 0 (escrito sin citarlas).
- **Números del release note:** solo del README/evidencia documentada: 3
  incidentes de git colgado en 2 días (AGENTS.md de la fábrica, sección
  factory-guard), timeout 100s (la regla permanente de la fábrica), exit 124
  (hecho del código), matriz 3.10/3.11/3.12 (el workflow). Nada inventado.

## Cuota API (real, contra budget 4)

1. GET /repos/iamdgarcia/determinize/commits/c9a8aea (author-check): 1
2. POST /repos/iamdgarcia/determinize/releases: 1 (el primer intento falló
   ANTES de salir a la red por MSYS path conversion, trampa ya conocida:
   0 llamadas; reintento con MSYS_NO_PATHCONV=1)
3. GET /actions/runs?head_sha (output truncado por gh.py, parse falló
   client-side DESPUÉS de la llamada): 1
4. GET /actions/runs?head_sha reintento, output a fichero: 1
- **Total: 4 de 4.** Verificaciones de badge/release-page por github.com HTML
  con curl (no son api.github.com). git push / ls-remote no cuentan.

## Qué falta (fuera del packet)

- PyPI: requiere credencial y decisión del PI (out_of_scope del packet).
- Menor: `examples/report.sample.md` queda del run de v0.1 (4 flows); un
  rerun con el detector nuevo sobre el mismo fixture daría 5 (hanging_git).
  Regenerar en la próxima pasada de repo o junto a la tarea PyPI. La tabla
  del README y SKILL.md ya documentan el detector nuevo.
- El 100s del wrapper es el valor de la regla de fábrica (90-120s); es
  constante editable arriba del fichero si un proyecto necesita otro.
