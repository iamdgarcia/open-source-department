# O-0029 result: examples/demo.py offline en pi-memory-engine

**Lane:** builder · **Fecha:** 2026-12-27 · **Worker:** BUILDER (desatendido)
**Ticket:** O-0029 (board prioridad 1: pi-memory-engine, hueco de adopcion, vidriera ejecutable)
**Repo:** github.com/iamdgarcia/pi-memory-engine · commit `326c59c` en main

## Que se construyo

1. `examples/demo.py` (nuevo, ~140 lineas): script stdlib offline que corre el
   ciclo completo del engine contra un scratch bajo $TEMP (nunca el tree del
   repo, nunca el root del OSD), invocando el CLI real via subprocess
   (`python memory.py --root <scratch> ...`): init, 3 captures kind=lesson
   con evidence y tags (textos neutros en ingles, estilo quickstart), recall
   con una query que puntua exactamente 1 leccion, distill --days 7 (propone
   3 drafts target procedural en el scratch), audit (rot report) y context
   --budget 400 (brief final). Sin red, sin dependencias.
2. **El demo NO llama a promote y su salida lo dice** (mensaje final "GATE
   CHECK: this demo never called promote ... promote stays with a human or a
   PI gate. That gate is the feature, not a missing step."). El audit
   exhibe el estado pendiente: counts `{semantic: 0, episodic: 3,
   procedural: 1}` donde el 1 es la example-rule del init; ninguna de
   nuestras lecciones llega al rule book sin el gate.
3. Seccion `## Example (offline)` en el README (entre Why y The four stores):
   como correrlo + que aprenderas (la memoria es markdown auditable que el
   demo deja en disco para abrir, y distill propone lo que un humano decide).
   Sin em-dash ni doble guion en la seccion nueva; el resto del README sin
   cambios (los em-dashes preexistentes de commits anteriores quedan, mismos
   de siempre).

## Self-checks internos del demo (falla con exit != 0 si no cuadran)

- init crea semantic/episodic/procedural/drafts.
- 3 captures con id distinto y fichero episodic escrito.
- recall "shell timeout": exactamente 1 hit y es la leccion del timeout.
- distill: 3 drafts, todos target procedural, todos dentro del scratch,
  todos con `status: draft` en disco.
- audit: counts exactos `{semantic: 0, episodic: 3, procedural: 1}` y
  `missing_evidence == []` (toda leccion lleva evidence; nada promovido).
- context: brief empieza por `# Working memory`, contiene la leccion
  capturada y respeta el presupuesto (82 words <= 400 tokens).

## Evidencia (salida cruda del run real del worker)

`python examples/demo.py` → EXIT=0:

```
Scratch root: C:/Users/<user>/AppData/Local/Temp\pi-memory-demo-iha1i7cq
(every command below runs against this scratch, never against your repo)

==================== 1. init: create the three stores plus drafts ====================

$ python memory.py --root <temp scratch> init
created C:/Users/<user>/AppData/Local/Temp\pi-memory-demo-iha1i7cq\semantic\MEMORY.md
created C:/Users/<user>/AppData/Local/Temp\pi-memory-demo-iha1i7cq\episodic
created C:/Users/<user>/AppData/Local/Temp\pi-memory-demo-iha1i7cq\procedural\rules
created C:/Users/<user>/AppData/Local/Temp\pi-memory-demo-iha1i7cq\drafts
created C:/Users/<user>/AppData/Local/Temp\pi-memory-demo-iha1i7cq\procedural\rules\000-example-rule.md

==================== 2. capture: three lessons, each with evidence ====================

$ python memory.py --root <temp scratch> capture --kind lesson --text Long shell commands must always run under a subprocess timeout, or one hung process blocks the whole session. --evidence ops/runlog-2026-12-01.md --tags shell,timeout
{"id": "6cb749", "file": "C:\\Users\\<user>\\AppData\\Local\\Temp\\pi-memory-demo-iha1i7cq\\episodic\\2026-12-27.md"}

$ python memory.py --root <temp scratch> capture --kind lesson --text Retry loops need a hard cap: an uncapped retry burned through a daily API budget in minutes. --evidence ops/runlog-2026-12-02.md --tags retries,budget
{"id": "be0f0d", "file": "C:\\Users\\<user>\\AppData\\Local\\Temp\\pi-memory-demo-iha1i7cq\\episodic\\2026-12-27.md"}

$ python memory.py --root <temp scratch> capture --kind lesson --text First run after a dependency upgrade is cold: warm the cache before measuring anything. --evidence ops/runlog-2026-12-03.md --tags cache,benchmarking
{"id": "2995f5", "file": "C:\\Users\\<user>\\AppData\\Local\\Temp\\pi-memory-demo-iha1i7cq\\episodic\\2026-12-27.md"}

==================== 3. recall: query scores the matching lesson ====================

$ python memory.py --root <temp scratch> recall shell timeout
[episodic] C:/Users/<user>/AppData/Local/Temp\pi-memory-demo-iha1i7cq\episodic\2026-12-27.md (6cb749)
  - Long shell commands must always run under a subprocess timeout, or one hung process blocks the whole session.

==================== 4. distill: proposes one draft per lesson ====================

$ python memory.py --root <temp scratch> distill --days 7
[
 {
  "id": "9f20ce",
  "target": "procedural",
  "path": "C:\\Users\\<user>\\AppData\\Local\\Temp\\pi-memory-demo-iha1i7cq\\drafts\\9f20ce.md"
 },
 {
  "id": "86e041",
  "target": "procedural",
  "path": "C:\\Users\\<user>\\AppData\\Local\\Temp\\pi-memory-demo-iha1i7cq\\drafts\\86e041.md"
 },
 {
  "id": "946068",
  "target": "procedural",
  "path": "C:\\Users\\<user>\\AppData\\Local\\Temp\\pi-memory-demo-iha1i7cq\\drafts\\946068.md"
 }
]

==================== 5. audit: the rot report sees the pending state ====================

$ python memory.py --root <temp scratch> audit
{
 "missing_evidence": [],
 "stale_drafts": [],
 "stale_semantic": [],
 "counts": {
  "semantic": 0,
  "episodic": 3,
  "procedural": 1
 }
}

>> audit reads: 3 lessons recorded, 3 drafts pending, rule book untouched.

==================== 6. context: the working-memory brief ====================

$ python memory.py --root <temp scratch> context --budget 400
# Working memory

## Facts (semantic)

## How (procedural)
- 000-example-rule: Steps for the thing you do repeatedly. Delete this file.

## Recent (episodic)
- (2026-12-27) - Long shell commands must always run under a subprocess timeout, or one hung process blocks the whole session.
- (2026-12-27) - Retry loops need a hard cap: an uncapped retry burned through a daily API budget in minutes.
- (2026-12-27) - First run after a dependency upgrade is cold: warm the cache before measuring anything.

>> brief honors the budget: 82 words <= 400 tokens.

============================================================
GATE CHECK: this demo never called promote.
distill proposed 3 drafts; the audit confirms the rule book
holds only the init example. promote stays with a human or a
PI gate. That gate is the feature, not a missing step.
Scratch kept for inspection (plain markdown): C:/Users/<user>/AppData/Local/Temp\pi-memory-demo-iha1i7cq
Delete it whenever you like.
EXIT=0
```

## Verificaciones

- **Pull previo:** `git pull --ff-only` via subprocess timeout 100s →
  "Already up to date", tip `8e2a498c4c4eae40a1e1535eb2474d37ea129741` ==
  tip del packet (paridad con origin confirmada, sin rebase necesario).
- **pytest:** `python -m pytest tests/ -q` desde el root con PYTHONPATH al
  clon (el guard bloqueo el primer intento sin PYTHONPATH, con razon):
  **18 passed** (baseline del directorio, sin cambios en tests/).
- **Push:** subprocess timeout 100s → `8e2a498..326c59c main -> main`.
- **Landing:** `gh.py verify-remote iamdgarcia/pi-memory-engine` → HEAD
  remoto en main = `326c59c11786e8a1a1b2a77b5a8962b906b4ca64` ✓ (git
  ls-remote, 0 llamadas API).
- **Identidad:** `git log -1` local → author
  `Daniel Garcia Peña <info@iamdgarcia.com>` | committer
  `Daniel Garcia Peña <info@iamdgarcia.com>` ✓; `gh.py author-check` sobre
  el SHA en el remoto → author + committer info@iamdgarcia.com | OK
  (1 llamada API).
- **CI (0 API, pagina SSR como O-0013/O-0027):** github.com/iamdgarcia/
  pi-memory-engine/actions muestra "CI #5: docs: add offline demo of the
  full memory cycle (examples/demo.py)" commit `326c59c` → **completed
  successfully** (19s, matrix 3.10/3.11/3.12).
- **Clean-room:** scan completo = 6 hits, todos artefactos locales NO
  trackeados (reflog de .git con la URL del proxy en el origin y
  __pycache__, mismo patron documentado en O-0008). `git grep` sobre
  contenido trackeado de las 4 cadenas prohibidas del department +
  usuario corporativo: **0 hits** declarado (no se citan las cadenas).
- **Estado final:** scratch del demo borrado
  (`pi-memory-demo-iha1i7cq` removed), `git status` limpio en el repo.
- **Fuera de alcance respetado:** memory.py, tests/, pyproject.toml,
  SKILL.md, .github/ sin tocar; sin tags ni releases; sin PyPI; ningun
  draft del OSD promocionado (gate PI); 0 comentarios en comunidades.

## Notas de oficio

- El packet pedia "audit reportando la leccion pendiente". El engine no
  lista drafts frescos en el reporte (solo stale_drafts > 7 dias, y tocar
  memory.py esta fuera de alcance), asi que el estado pendiente se exhibe
  con lo que el audit SI emite: counts con procedural en 1 (solo la
  example-rule del init, 0 de nuestras lecciones) + los 3 ficheros con
  `status: draft` verificados en el scratch. El assert de counts es
  exacto, y la salida del demo lo traduce en lenguaje plano.
- El demo deja el scratch en disco a proposito e imprime su ruta: la
  promesa del producto es "memoria = markdown auditable", asi que la
  vidriera invita a abrir los ficheros. Mi scratch de verificacion fue
  borrado tras el run.
- Budget API: 1/2 usadas (author-check; verify-remote es ls-remote = 0,
  CI via SSR = 0). push/commit: 0 API.

## Que falta

- Nada del ticket. Futuro posible (sin consumidor aun, no hecho): un paso
  de CI que ejecute el demo como smoke test (requiere edit de ci.yml,
  fuera de alcance de este packet).
