# O-0036 result: vista v_interrupt_cost en pipecat-turn-ledger

**Ticket:** O-0036 (board prioridad 2: mas metricas en las vistas; demanda documentada en O-0013)
**Worker:** builder desatendido, 2026-12-27
**Repo:** github.com/iamdgarcia/pipecat-turn-ledger (local hf/prs/pipecat-turn-ledger)
**Tip de origen:** 514a673 (514a67317c7d8f9c0a53dcb195312b769afaaec6) verificado en preflight contra origin
**Tip final:** **165ae0c** (165ae0cbcec6964b63b60f18c2841831ea258064), pushed y verificado

## 0. Preflight (criterio 1)

- `git ls-remote origin main` via python subprocess timeout 100: `514a67317c7d8f9c0a53dcb195312b769afaaec6 refs/heads/main` (0 llamadas API, protocolo git).
- `git pull --ff-only` via python subprocess timeout 100: "Already up to date", HEAD = 514a673. Origin NO se movio: sin rebase necesario.
- Working tree limpio antes de tocar nada.

## 1. Que se construyo (criterio 2)

5a vista en `SCHEMA_SQL` (src/pipecat_turn_ledger/schema.py): `v_{prefix}_interrupt_cost`, una fila por turno de bot interrumpido, con lo que un ingeniero de voz pregunta tras un barge-in:

- `bot_speech_ms` / `bot_duration_ms`: columnas ya persistidas en turns.
- `spoken_fraction`: `speech_ms::numeric / duration_ms` cuando `duration_ms > 0`.
- `overlap_ms`: `extract(epoch FROM (b.ended_at - u.started_at)) * 1000`; el retardo del corte (la fila del bot cierra despues de que la del user empezo).
- `user_turn_idx`: el turno que corto (JOIN LATERAL identico al de v_barge_ins).
- `WHERE b.interrupted AND b.ended_at IS NOT NULL` (estilo defensivo de v_turn_gaps).

`CREATE OR REPLACE`, upgrade in place, cero cambios de tablas, de vistas existentes, de writer.py/processor.py, de pyproject y de version. Sin textos: las palabras siguen en v_barge_ins, unible por (session_id, bot_turn_idx). El docstring del modulo pasa de "four views" a "five views" (nota doc, no codigo ejecutable).

### Diff completo (git diff 514a673..165ae0c)

```diff
diff --git a/README.md b/README.md
index ad79a04..5cc3cc7 100644
--- a/README.md
+++ b/README.md
@@ -110,6 +110,7 @@ mid-turn), `tool_call` (paired `FunctionCallInProgressFrame` →
 | `v_ledger_barge_ins` | every interrupted bot turn with the user words that cut it |
 | `v_ledger_tool_calls` | calls, error rate and duration p50/p95 per function |
 | `v_ledger_turn_gaps` | dead air between turns: gap count and p50/p95 to the next speaker (`bot` gap = felt latency, `user` gap = human silence, negative gap = barge-in overlap) |
+| `v_ledger_interrupt_cost` | what each barge-in cost: per interrupted bot turn, how much of the answer got through (`spoken_fraction`) and how long bot and user talked over each other (`overlap_ms`) |
 
 ```sql
 -- Which sessions had the user waiting longest?
@@ -137,6 +138,13 @@ FROM v_ledger_turn_gaps
 GROUP BY session_id
 ORDER BY bot_gap_ms_p95 DESC NULLS LAST
 LIMIT 10;
+
+-- What did each barge-in cost the bot's answer, and how long
+-- did the two voices talk over each other?
+SELECT session_id, bot_turn_idx, spoken_fraction, overlap_ms, user_turn_idx
+FROM v_ledger_interrupt_cost
+ORDER BY overlap_ms DESC NULLS LAST
+LIMIT 20;
 ```
 
 ## Example (offline, no database)
@@ -158,7 +166,8 @@ The demo also makes one property of the data visible: in frame terms a
 backchannel and a barge-in are the same event, user VAD firing while the bot
 speaks. The ledger does not judge intent; the text of the turn that cut in is
 what tells them apart. That is exactly the question `v_ledger_barge_ins`
-answers on real data.
+answers on real data. `v_ledger_interrupt_cost` adds the numbers: how much of
+the answer was already spoken and how long the two voices overlapped.
 
 ## Design notes
 
diff --git a/examples/demo.py b/examples/demo.py
index 9fafe12..cc58fa2 100644
--- a/examples/demo.py
+++ b/examples/demo.py
@@ -47,7 +47,14 @@ from pipecat.frames.frames import (  # noqa: E402
     UserStartedSpeakingFrame,
     UserStoppedSpeakingFrame,
 )
-from tests.conftest import FakeClock, FakeWriter, flush_out, make_ledger, turn_gaps  # noqa: E402
+from tests.conftest import (  # noqa: E402
+    FakeClock,
+    FakeWriter,
+    flush_out,
+    interrupt_costs,
+    make_ledger,
+    turn_gaps,
+)
 
 
 def say(who: str, text: str):
@@ -173,6 +180,7 @@ async def conversation():
     users = [t for t in turns if t["role"] == "user"]
     ttfbs = [t["ttfb_ms"] for t in bots if t["ttfb_ms"] is not None]
     barge = [t for t in bots if t["interrupted"]]
+    costs = interrupt_costs(turns)
     tools = [e["payload"] for e in events if e["kind"] == "tool_call"]
     gaps = turn_gaps(turns)
     bot_g, user_g = gaps["bot"], gaps["user"]
@@ -183,6 +191,12 @@ async def conversation():
     print(f"  ttfb        : {', '.join(map(str, ttfbs))} ms | median {int(median(ttfbs))} ms")
     pct = 100 * len(barge) // len(bots)
     print(f"  barge-ins   : {len(barge)} of {len(bots)} bot turns interrupted ({pct}%)")
+    icost = " | ".join(
+        f'#{c["bot_turn_idx"]}: {round(100 * c["spoken_fraction"])}% of the answer'
+        f" spoken, overlap {round(c['overlap_ms'])} ms"
+        for c in costs
+    )
+    print(f"  interrupt   : {icost}")
     print(f"  tool calls  : {len(tools)}, {sum(1 for t in tools if t['error'])} errors")
     print(
         f"  turn gaps   : to bot {bot_g['gaps']} gaps, p50 {round(bot_g['gap_ms_p50'])} /"
@@ -206,6 +220,14 @@ async def conversation():
     # the barge-in and the backchannel as the two negative gaps to user.
     assert round(bot_g["gap_ms_p50"]) == 420 and round(bot_g["gap_ms_p95"]) == 1780
     assert round(user_g["gap_ms_p50"]) == -300 and bot_g["gaps"] == 5 and neg == 2
+    # v_ledger_interrupt_cost: the two interrupted bot turns. In this fixture
+    # speech_ms == duration_ms (the transport only stops at
+    # BotStoppedSpeakingFrame), so the fraction is 100% and the overlap is
+    # the number that separates the real barge-in (500 ms) from the
+    # backchannel (300 ms); the words live in v_ledger_barge_ins.
+    assert [(c["bot_turn_idx"], c["user_turn_idx"]) for c in costs] == [(3, 4), (5, 6)]
+    assert [round(c["overlap_ms"]) for c in costs] == [500, 300]
+    assert all(c["spoken_fraction"] == 1.0 for c in costs)
     assert processor.dropped_rows == 0 and len(writer.ended) == 1
 
 
diff --git a/src/pipecat_turn_ledger/schema.py b/src/pipecat_turn_ledger/schema.py
index 27d0e6a..b652f03 100644
--- a/src/pipecat_turn_ledger/schema.py
+++ b/src/pipecat_turn_ledger/schema.py
@@ -1,9 +1,9 @@
 """SQL schema created by PostgresLedgerWriter on first connect.
 
-Three tables (sessions, turns, events) and four views for the numbers a
+Three tables (sessions, turns, events) and five views for the numbers a
 voice engineer actually opens a database for: latency, the dead air between
-turns, barge-ins, tool health. Plain Postgres — runs as-is on Neon or any
-other managed Postgres.
+turns, barge-ins, what each barge-in cost the bot's answer, tool health.
+Plain Postgres — runs as-is on Neon or any other managed Postgres.
 """
 
 SCHEMA_SQL = """
@@ -113,6 +113,32 @@ SELECT
 FROM ordered
 WHERE prev_ended_at IS NOT NULL AND started_at IS NOT NULL
 GROUP BY session_id, next_role;
+
+-- The cost of each barge-in: for every interrupted bot turn, how much of
+-- the answer the bot got through (spoken_fraction) and how long the two
+-- voices talked over each other (overlap_ms: the bot's row closes after
+-- the user's row started, so the overlap is the delay of the cut). The
+-- words of the same rows live in v_{prefix}_barge_ins, joinable by
+-- (session_id, bot_turn_idx); this view holds the numbers.
+CREATE OR REPLACE VIEW v_{prefix}_interrupt_cost AS
+SELECT
+  b.session_id,
+  b.idx AS bot_turn_idx,
+  b.speech_ms AS bot_speech_ms,
+  b.duration_ms AS bot_duration_ms,
+  CASE WHEN b.duration_ms > 0
+       THEN b.speech_ms::numeric / b.duration_ms
+  END AS spoken_fraction,
+  (extract(epoch FROM (b.ended_at - u.started_at)) * 1000) AS overlap_ms,
+  u.idx AS user_turn_idx
+FROM {prefix}_turns b
+JOIN LATERAL (
+  SELECT * FROM {prefix}_turns u
+  WHERE u.session_id = b.session_id AND u.idx > b.idx AND u.role = 'user'
+  ORDER BY u.idx
+  LIMIT 1
+) u ON true
+WHERE b.interrupted AND b.ended_at IS NOT NULL;
 """
 
 #: The DDL runs once per writer on connect; views use OR REPLACE so a version
diff --git a/tests/conftest.py b/tests/conftest.py
index 6ee8e2d..4e6c97b 100644
--- a/tests/conftest.py
+++ b/tests/conftest.py
@@ -144,3 +144,30 @@ def turn_gaps(turns: list[dict]) -> dict[str, dict]:
         }
         for role, vals in ((r, sorted(v)) for r, v in gaps.items())
     }
+
+
+def interrupt_costs(turns: list[dict]) -> list[dict]:
+    """The v_{prefix}_interrupt_cost view in Python, over the in-memory turn
+    rows of one session: one row per closed interrupted bot turn, with how
+    much of the bot's answer got through (spoken_fraction = speech_ms over
+    duration_ms) and how long the two voices overlapped (overlap_ms: the
+    bot's row closed after the user's row started). bot_turn_idx joins the
+    words of v_{prefix}_barge_ins; user_turn_idx is the turn that cut in."""
+    rows = sorted(turns, key=lambda t: t["idx"])
+    out = []
+    for i, b in enumerate(rows):
+        if b["role"] != "bot" or not b["interrupted"] or b["ended_at"] is None:
+            continue
+        u = next((t for t in rows[i + 1:] if t["role"] == "user"), None)
+        if u is None:
+            continue  # the LATERAL join is inner: no following user turn, no row
+        out.append({
+            "bot_turn_idx": b["idx"],
+            "bot_speech_ms": b["speech_ms"],
+            "bot_duration_ms": b["duration_ms"],
+            "spoken_fraction": (b["speech_ms"] / b["duration_ms"])
+            if b["duration_ms"] else None,
+            "overlap_ms": (b["ended_at"] - u["started_at"]) * 1000,
+            "user_turn_idx": u["idx"],
+        })
+    return out
diff --git a/tests/test_interrupt_cost.py b/tests/test_interrupt_cost.py
new file mode 100644
index 0000000..cf22e47
--- /dev/null
+++ b/tests/test_interrupt_cost.py
@@ -0,0 +1,61 @@
+"""The interrupt-cost view: DDL shape and the cost rule it computes, offline.
+
+Same two-way check as the turn-gaps tests: statically against SCHEMA_SQL,
+and semantically against synthetic turn rows through the Python mirror of
+its rule (tests.conftest.interrupt_costs).
+"""
+
+from __future__ import annotations
+
+from pipecat_turn_ledger.schema import SCHEMA_SQL
+from tests.conftest import interrupt_costs
+
+
+async def test_interrupt_cost_view_ddl_shape():
+    sql = SCHEMA_SQL.format(prefix="ledger")
+    assert "CREATE OR REPLACE VIEW v_ledger_interrupt_cost" in sql
+    assert "b.speech_ms::numeric / b.duration_ms" in sql
+    assert "extract(epoch FROM (b.ended_at - u.started_at)) * 1000" in sql
+    assert "WHERE b.interrupted AND b.ended_at IS NOT NULL" in sql
+    assert "AS spoken_fraction" in sql
+    assert "AS overlap_ms" in sql
+    assert "AS user_turn_idx" in sql
+
+
+async def test_interrupt_cost_known_values():
+    # Built to the packet's example: the interrupted bot turn ran 1200 ms on
+    # the clock with 800 ms of speech, and its row closed 400 ms after the
+    # cutting user turn started.
+    turns = [
+        {"idx": 0, "role": "user", "started_at": 0.0, "ended_at": 1.0,
+         "duration_ms": 1000, "speech_ms": 900, "interrupted": False},
+        {"idx": 1, "role": "bot", "started_at": 1.2, "ended_at": 2.4,
+         "duration_ms": 1200, "speech_ms": 800, "interrupted": False},
+        {"idx": 2, "role": "bot", "started_at": 2.6, "ended_at": 3.4,
+         "duration_ms": 1200, "speech_ms": 800, "interrupted": True},
+        {"idx": 3, "role": "user", "started_at": 3.0, "ended_at": 3.5,
+         "duration_ms": 500, "speech_ms": 500, "interrupted": False},
+    ]
+    costs = interrupt_costs(turns)
+    assert len(costs) == 1
+    c = costs[0]
+    assert c["bot_turn_idx"] == 2 and c["user_turn_idx"] == 3
+    assert c["bot_speech_ms"] == 800 and c["bot_duration_ms"] == 1200
+    assert round(c["spoken_fraction"], 4) == 0.6667
+    assert round(c["overlap_ms"]) == 400
+
+
+async def test_uninterrupted_and_open_turns_are_excluded():
+    turns = [
+        {"idx": 0, "role": "user", "started_at": 0.0, "ended_at": 1.0,
+         "duration_ms": 1000, "speech_ms": 900, "interrupted": False},
+        # not interrupted: never a cost row, however long it ran
+        {"idx": 1, "role": "bot", "started_at": 1.2, "ended_at": 2.4,
+         "duration_ms": 1200, "speech_ms": 800, "interrupted": False},
+        # interrupted but the row never closed: excluded by the WHERE
+        {"idx": 2, "role": "bot", "started_at": 2.6, "ended_at": None,
+         "duration_ms": None, "speech_ms": None, "interrupted": True},
+        {"idx": 3, "role": "user", "started_at": 3.0, "ended_at": 3.5,
+         "duration_ms": 500, "speech_ms": 500, "interrupted": False},
+    ]
+    assert interrupt_costs(turns) == []
```

## 2. Tests (criterio 3)

`tests/test_interrupt_cost.py` NUEVO, 3 tests siguiendo el patron de test_turn_gaps.py:
(a) forma del DDL contra SCHEMA_SQL formateado con prefix "ledger"; (b) positivo con turns sinteticos de numeros conocidos (duration 1200, speech 800, ended_at 400 ms tras el started_at del user: spoken_fraction 0.6667, overlap 400); (c) negativo: turno sin interrupted no aparece y turno interrumpido sin ended_at se excluye.

`tests/conftest.py`: espejo Python `interrupt_costs(turns)` junto a `turn_gaps()` (incluye la semantica inner-join del LATERAL: sin user siguiente, sin fila).

```
PYTHONPATH="src;." python -m pytest tests/ -q
23 passed, 1 warning in 0.37s
```
(20 -> 23, tests preexistentes intactos. Un primer run fallo por float IEEE 3.4-3.0 = 0.3999999, assert fijado con round(); mismo patron que el resto de la suite.)

## 3. Lint como la CI (criterio 4)

El ruff del sistema es 0.17.8 (version que el repo pineo fuera en 6b90f12: anyade reglas RUF que flaggean codigo preexistente, 34 errores tambien en ficheros que NO toque). Se instalo `ruff 0.15.22` (cumple el pin `>=0.8,<0.16` de pyproject/CI) en hf/runtime/ruff015 (fuera del repo) y se corrio como la CI:

```
ruff 0.15.22 check . -> All checks passed!
```

Con 0.15.22 el arbol entero pasa: mis cambios no introducen violaciones.

## 4. Demo (criterio 5)

`python examples/demo.py` EXIT 0. Linea nueva en el summary + asserts de self-check derivados de la corrida real (numeros leidos de la propia corrida, no inventados):

Corrida completa:

```text
conversation (frames a pipeline would emit, FakeClock advances between them):

  user  Hi, I need to cancel order 42.
  bot   Of course, cancelling order 42 now.          [ttfb 420 ms]
  bot   (runs cancel_order)
  bot   Done, order 42 is cancelled.               [ttfb 3120 ms, tool time in it]
  bot   Your refund will arrive in five to seven business days...
  user  Actually, can you expedite it?             [barge-in]
  bot   Let me check expedited options for you.
  user  Mm-hm.                                     [backchannel]
  user  Thanks, that's all.
  bot   Anytime. Goodbye!

rows the writer would persist (a Postgres ledger would hold these):
  #0 user  1300 ms speech          "Hi, I need to cancel order 42."
  #1 bot    600 ms ttfb   420 ms   "Of course, cancelling order 42 now."
  #2 bot    400 ms ttfb  3120 ms   "Done, order 42 is cancelled."
  #3 bot   1700 ms ttfb  4020 ms    INTERRUPTED "Your refund will arrive in five to seven business d..."
  #4 user   500 ms speech          "Actually, can you expedite it?"
  #5 bot   1100 ms ttfb   300 ms    INTERRUPTED "Let me check expedited options for you."
  #6 user   300 ms speech          "Mm-hm."
  #7 user   700 ms speech          "Thanks, that's all."
  #8 bot    400 ms ttfb   349 ms   "Anytime. Goodbye!"
events:
   4.12s  tool_call cancel_order: 1800 ms, ok
   6.52s  interruption (mid-turn)
   8.12s  interruption (mid-turn)

summary (the numbers the v_ledger_* views compute for this session):
  turns       : 9 (4 user, 5 bot)
  ttfb        : 420, 3120, 4020, 300, 349 ms | median 420 ms
  barge-ins   : 2 of 5 bot turns interrupted (40%)
  interrupt   : #3: 100% of the answer spoken, overlap 500 ms | #5: 100% of the answer spoken, overlap 300 ms
  tool calls  : 1, 0 errors
  turn gaps   : to bot 5 gaps, p50 420 / p95 1780 ms | to user 3 gaps, p50 -300 / p95 330 ms (2 negative: barge-in overlap)
  session     : 10.27 s, 0 dropped rows
  pass-through: 32 frames reached the next processor untouched
EXIT 0
```

Asserts anyadidos (examples/demo.py, derivados de la corrida de arriba):

```python
    # v_ledger_interrupt_cost: the two interrupted bot turns. In this fixture
    # speech_ms == duration_ms (the transport only stops at
    # BotStoppedSpeakingFrame), so the fraction is 100% and the overlap is
    # the number that separates the real barge-in (500 ms) from the
    # backchannel (300 ms); the words live in v_ledger_barge_ins.
    assert [(c["bot_turn_idx"], c["user_turn_idx"]) for c in costs] == [(3, 4), (5, 6)]
    assert [round(c["overlap_ms"]) for c in costs] == [500, 300]
    assert all(c["spoken_fraction"] == 1.0 for c in costs)
```

**Hallazgo honesto del fixture:** en este fixture `speech_ms == duration_ms` para los turnos bot cerrados (el ledger no congela speech en InterruptionFrame; el transporte solo para en BotStoppedSpeakingFrame), asi que spoken_fraction sale 100% en los 2 barge-ins y el numero que separa el barge-in real del backchannel en el fixture es el overlap (500 vs 300 ms). En datos reales con TTS cortado en la interrupcion, speech < duration y la fraccion diferencia. La vista usa unicamente columnas persistidas (correccion de la metrica queda a futura decision del board; ledger.py esta fuera del write_scope de este packet).

## 5. Commit, push, aterrizaje (criterios 6-7)

- Commit: `165ae0c` "feat: v_ledger_interrupt_cost view, what each barge-in cost the bot's answer" con `-c user.email=info@iamdgarcia.com -c user.name="Daniel Garcia Peña"`.
- `git log --format="%an <%ae> | %cn <%ce>" -1`: `Daniel Garcia Peña <info@iamdgarcia.com> | Daniel Garcia Peña <info@iamdgarcia.com>` (author Y committer verificados).
- Push via python subprocess timeout 100: RC 0, `514a673..165ae0c main -> main` (0 llamadas API).
- `git ls-remote origin main` post-push: `165ae0cbcec6964b63b60f18c2841831ea258064` == HEAD local (0 llamadas API).
- Author-check remoto via gh.py: `author: info@iamdgarcia.com | committer: info@iamdgarcia.com | OK` (1 llamada API).

## 6. CI via SSR (criterio 8)

Paginas HTML de github.com, 0 llamadas API:

- Run **52130701101** (run #6), titulo "feat: v_ledger_interrupt_cost view...", commit **165ae0c**, actor iamdgarcia, branch main.
- Pagina del run: "completed successfully" x4, 0 menciones de fallo.
- Jobs 161196625603 y 161196625960 (matrix ci (3.11) / ci (3.12)): success x4 c/u, pasos ejecutados `uv sync` + `uv run ruff` + `uv run pytest`. Ci (3.11) y ci (3.12) visibles en la pagina del run.

## 7. Clean-room (criterio 9)

git grep case-insensitive de las 5 cadenas prohibidas del department + username de la maquina, sobre el sha 165ae0c (arbol trackeado): **0 hits en las 5** (sin citar cadenas). Este fichero de result tambien verificado: 0 hits.

## 8. Cuota (criterio 10)

- API_USED: **1** (author-check via gh.py). ls-remote, pull, push: protocolo git, 0. CI: SSR, 0.
- Presupuesto del packet: 2. Dentro.

## 9. Que falta / fuera de alcance (inalterado)

- Dashboard o consumidor de las vistas: decision del board (ya apuntado por O-0013).
- Version/tag/release/PyPI: decision del PI. CREATE OR REPLACE hace el upgrade in place sin bump.
- Congelar speech_ms en InterruptionFrame (cambiaria spoken_fraction en fixtures): engine, fuera de write_scope, reportado arriba como hallazgo.
- Bugs del engine OSD: ninguno encontrado.

RESULT: accepted
API_USED: 1
