# O-0030 result: demo como smoke test en la CI de pi-memory-engine

**Lane:** builder · **Fecha:** 2026-12-27 · **Worker:** BUILDER (desatendido)
**Ticket:** O-0030 (board prioridad 1: pi-memory-engine, hueco declarado por O-0029)
**Repo:** github.com/iamdgarcia/pi-memory-engine · commit `8fc1444` en main (padre `326c59c`)

## Que se construyo

Un paso nuevo en `.github/workflows/ci.yml`, `Run demo smoke`, inmediatamente
despues de `Run tests`, que ejecuta `python examples/demo.py`. El demo invoca
el CLI real via subprocess con asserts internos que fallan con exit != 0 si la
salida no cuadra, asi que ahora la CI se pone roja en el mismo push si alguien
rompe capture/recall/distill/audit/context en `memory.py`, en vez de dejar el
demo podrido en silencio.

## Criterios del packet, uno a uno

1. **git pull --ff-only con subprocess timeout 100:** ejecutado antes de
   tocar nada. Salida: `Already up to date.`. Tip registrado antes y despues:
   `326c59c11786e8a1a1b2a77b5a8962b906b4ca64` (igual al declarado en el
   packet; upstream no movio, no hizo falta rebase).
2. **Corrida local previa al push:** `python examples/demo.py` desde el root
   del repo, EXIT=0, salida cruda abajo. Scratch local del demo borrado
   despues con shutil.rmtree (verificado inexistente). En CI no se limpia:
   el runner es efimero.
3. **Diff exacto del workflow** (3 lineas anadidas, cero lineas tocadas;
   sin flags nuevos, sin cambios de matrix, de pins ni de trigger):

```diff
diff --git a/.github/workflows/ci.yml b/.github/workflows/ci.yml
index bd9773e..5382b25 100644
--- a/.github/workflows/ci.yml
+++ b/.github/workflows/ci.yml
@@ -23,3 +23,6 @@ jobs:
       - name: Run tests
         # python -m pytest puts the repo root on sys.path, so `import memory` resolves here
         run: python -m pytest tests/ -q
+      - name: Run demo smoke
+        # the demo drives the real CLI end to end with internal asserts; exit != 0 turns CI red
+        run: python examples/demo.py
```

4. **Identidades:** commit con `-c user.email=info@iamdgarcia.com -c
   user.name="Daniel Garcia Peña"`. Local: `git log --format="%an <%ae> |
   %cn <%ce>" -1` = `Daniel Garcia Peña <info@iamdgarcia.com> | Daniel
   Garcia Peña <info@iamdgarcia.com>`. Remoto via author-check (1 llamada
   API): `author: info@iamdgarcia.com | committer: info@iamdgarcia.com | OK`.
5. **Push y aterrizaje:** push via python subprocess timeout 100, RC 0,
   `326c59c..8fc1444 main -> main`. Verificacion con `git ls-remote origin
   main` = `8fc1444a2675014e1b61f0d93693a95666bf1b83` == HEAD local (0 API).
6. **CI verde en las 3 patas via SSR** (paginas HTML de github.com, 0 API):
   run `52124821621`, head sha `8fc1444` (6 menciones del sha en la pagina,
   titulo del run = mensaje del commit). Jobs de la matrix: `test (3.10)`
   (job 161177835927), `test (3.12)` (job 161177836161), `test (3.11)` (job
   161177836232). Las 3 paginas de job muestran el paso `Run demo smoke` y
   aria-label `completed successfully`; la pagina del run reporta 4 x
   `completed successfully` (run + 3 jobs) y 0 estados queued/in_progress/
   failure. Los unicos strings `failed`/`failure` presentes en el HTML son
   feature-flags de copilot y el template SVG `step-icon-failure`, no estados
   reales. El paso de pytest pin `pytest==9.1.1`, la matrix y el trigger no
   cambiaron (diff arriba lo prueba).
7. **pytest local sigue verde:** `python -m pytest tests/ -q` con PYTHONPATH
   al clon, desde el root: `18 passed, 1 warning in 1.02s` (baseline de
   O-0029 sin regression).
8. **Clean-room:** `git grep` sobre contenido trackeado (HEAD) con las 5
   cadenas prohibidas del config del department: **0 hits** (recuento; no se
   citan las cadenas). El scan completo `gh.py clean-room` sobre el directorio
   reporta hits SOLO en `.git/logs` (reflog local que contiene la identidad
   del clone original, preexistente a la regla de identidad por-carpeta; el
   reflog nunca se transmite en push) y en `__pycache__/*.pyc` (path local
   compilado; `__pycache__` es aceptable segun la regla). Remoto limpio:
   verificado por `git grep HEAD` + author-check.
9. **Este result** con diff, corrida local y estado CI pegados, API_USED real.

## Evidencia: corrida local previa al push (salida cruda, EXIT=0)

Ruta del usuario sanitizada como `C:/Users/<user>/`. Salida completa tal cual:

```
Scratch root: C:/Users/<user>/AppData/Local/Temp\pi-memory-demo-ae07xcpm
(every command below runs against this scratch, never against your repo)

==================== 1. init: create the three stores plus drafts ====================

$ python memory.py --root <temp scratch> init
created ...\pi-memory-demo-ae07xcpm\semantic\MEMORY.md
created ...\pi-memory-demo-ae07xcpm\episodic
created ...\pi-memory-demo-ae07xcpm\procedural\rules
created ...\pi-memory-demo-ae07xcpm\drafts
created ...\pi-memory-demo-ae07xcpm\procedural\rules\000-example-rule.md

==================== 2. capture: three lessons, each with evidence ====================

$ python memory.py --root <temp scratch> capture --kind lesson --text Long shell commands must always run under a subprocess timeout, or one hung process blocks the whole session. --evidence ops/runlog-2026-12-01.md --tags shell,timeout
{"id": "7e3fbe", "file": "...\\2026-12-27.md"}

$ python memory.py --root <temp scratch> capture --kind lesson --text Retry loops need a hard cap: an uncapped retry burned through a daily API budget in minutes. --evidence ops/runlog-2026-12-02.md --tags retries,budget
{"id": "cffded", "file": "...\\2026-12-27.md"}

$ python memory.py --root <temp scratch> capture --kind lesson --text First run after a dependency upgrade is cold: warm the cache before measuring anything. --evidence ops/runlog-2026-12-03.md --tags cache,benchmarking
{"id": "074546", "file": "...\\2026-12-27.md"}

==================== 3. recall: query scores the matching lesson ====================

$ python memory.py --root <temp scratch> recall shell timeout
[episodic] ...\2026-12-27.md (7e3fbe)
  - Long shell commands must always run under a subprocess timeout, or one hung process blocks the whole session.

==================== 4. distill: proposes one draft per lesson ====================

$ python memory.py --root <temp scratch> distill --days 7
[
 {"id": "f45523", "target": "procedural", "path": "...\\drafts\\f45523.md"},
 {"id": "590d95", "target": "procedural", "path": "...\\drafts\\590d95.md"},
 {"id": "fa4edd", "target": "procedural", "path": "...\\drafts\\fa4edd.md"}
]

==================== 5. audit: the rot report sees the pending state ====================

$ python memory.py --root <temp scratch> audit
{
 "missing_evidence": [],
 "stale_drafts": [],
 "stale_semantic": [],
 "counts": {"semantic": 0, "episodic": 3, "procedural": 1}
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
Scratch kept for inspection (plain markdown): ...\pi-memory-demo-ae07xcpm
Delete it whenever you like.
EXIT=0
```

## Evidencia: estado CI post-push

- Run: `52124821621` (paginas SSR `github.com/iamdgarcia/pi-memory-engine/
  actions/runs/52124821621` y las 3 de job), head `8fc1444`.
- Resumen: `completed successfully` x4 (run + jobs 3.10/3.11/3.12), 0
  in_progress, 0 queued, 0 failure real.
- Cada job muestra los pasos `Set up job`, `Run tests`, `Run demo smoke`,
  `Complete job` con estado `completed successfully`.
- Baseline a batir de O-0029 (CI #5 verde sobre 326c59c) mantenido sin
  regression: los 3 jobs de la matrix siguen verdes y ahora incluyen el smoke.

## Presupuesto

- **API_USED: 1** (author-check del commit 8fc1444; unico GET a api.github.com).
- Los fetch de paginas Actions fueron HTML SSR de github.com (0 API), push y
  ls-remote van por protocolo git (0 API). Dentro del budget 2 del packet.
- Tiempo total del trabajo: dentro de los 45 min del packet.

## Que falta

- Nada del ticket. El hueco declarado por O-0029 queda cerrado. Nota no
  bloqueante: el reflog local del clone (`.git/logs/`) contiene la identidad
  corporativa del clone original, previa a la regla de identidad por-carpeta;
  es metadata local que nunca se transmite y el repo publico esta limpio
  (verificado). Si el director quiere higiene total del clone, borrar
  `.git/logs/refs/remotes/origin/` es seguro pero queda fuera de alcance de
  este packet.
