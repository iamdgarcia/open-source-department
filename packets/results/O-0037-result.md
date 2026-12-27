# O-0037 result: congelar speech_ms en InterruptionFrame en pipecat-turn-ledger

**Ticket:** O-0037 (board prioridad 2; cierra el hallazgo de la seccion 4 de O-0036)
**Worker:** builder desatendido, 2026-12-28
**Repo:** github.com/iamdgarcia/pipecat-turn-ledger (local hf/prs/pipecat-turn-ledger)
**Tip de origen:** 165ae0c (165ae0cbcec6964b63b60f18c2841831ea258064) verificado en preflight contra origin
**Tip final:** **8ebc34f** (8ebc34f9df969d32e09c40a3b2dcf73e938c4fc7), pushed y verificado

## 0. Preflight (criterio 1)

- `git pull --ff-only` via python subprocess timeout 100: "Already up to date" (0 llamadas API).
- `git ls-remote origin main` via python subprocess timeout 100: `165ae0cbcec6964b63b60f18c2841831ea258064 refs/heads/main` == HEAD local. Origin NO se movio: sin rebase.
- Working tree limpio antes de tocar nada.

## 1. Que se construyo (criterio 2)

El congelado del reloj de habla del bot en el corte, exactamente lo pedido y nada mas:

- **Bloque InterruptionFrame** (ledger.py): si hay turno de bot abierto y su `speech_ms` es None, se congela `speech_ms = int(round((now - started_at) * 1000))`, el audio que el pipeline dejo pasar hasta el corte. Primera interrupcion gana: un segundo InterruptionFrame del mismo turno no sobreescribe (la guarda `is None`). Los TTSTextFrame tardios tras el corte no tocan el reloj: solo anaden texto al turno abierto, `started_at` y el valor congelado quedan intactos (cubierto por test).
- **Bloque BotStoppedSpeakingFrame** (ledger.py): `speech_ms = el congelado si no es None, duration_ms en caso contrario`. Los turnos de bot NO interrumpidos persisten `speech_ms == duration_ms` exactamente como hoy (su `speech_ms` es None hasta ese momento, cae por la rama del else: misma linea de ayer, condicionada). User turns intactos (su bloque UserStoppedSpeakingFrame no se toco: el VAD window ES su habla).
- **`_end()` sin cambios de codigo:** para bot no recalcula `speech_ms`, asi que el valor congelado sobrevive al cierre de sesion por EndFrame con el turno aun abierto (cubierto por test nuevo).
- Comentario de una linea en el bloque InterruptionFrame explicando el porque: el corte del pipeline frena el audio ahi, no en BotStoppedSpeakingFrame.
- Sin cambios de esquema, de vistas, de writer, de version ni de README: `speech_ms` ya existe como columna y el README (L95) ya describe la semantica "output transport for bots", que este fix hace verdad por primera vez. La vista `v_ledger_interrupt_cost` de O-0036 no cambia: el bug estaba en el dato, no en la consulta.

### Tipo de commit: `fix:`

Justificacion (una linea): corrige el dato persistido (`speech_ms` sobre-reportado en todo turno interrumpido, `spoken_fraction` identicamente 1.0), no anade capacidad nueva.

### Diff completo (git show 8ebc34f, 3 ficheros, +39/-8)

```diff
diff --git a/examples/demo.py b/examples/demo.py
index cc58fa2..94fcff1 100644
--- a/examples/demo.py
+++ b/examples/demo.py
@@ -220,14 +220,16 @@ async def conversation():
     # the barge-in and the backchannel as the two negative gaps to user.
     assert round(bot_g["gap_ms_p50"]) == 420 and round(bot_g["gap_ms_p95"]) == 1780
     assert round(user_g["gap_ms_p50"]) == -300 and bot_g["gaps"] == 5 and neg == 2
-    # v_ledger_interrupt_cost: the two interrupted bot turns. In this fixture
-    # speech_ms == duration_ms (the transport only stops at
-    # BotStoppedSpeakingFrame), so the fraction is 100% and the overlap is
-    # the number that separates the real barge-in (500 ms) from the
-    # backchannel (300 ms); the words live in v_ledger_barge_ins.
+    # v_ledger_interrupt_cost: the two interrupted bot turns. The ledger
+    # freezes speech_ms at the InterruptionFrame, so spoken_fraction is the
+    # part of the answer that got through before the cut, not a flat 100%:
+    # 1200 of 1700 ms for the real barge-in, 800 of 1100 for the
+    # backchannel. The overlap (500 vs 300 ms) and the words in
+    # v_ledger_barge_ins tell the two events apart.
     assert [(c["bot_turn_idx"], c["user_turn_idx"]) for c in costs] == [(3, 4), (5, 6)]
     assert [round(c["overlap_ms"]) for c in costs] == [500, 300]
-    assert all(c["spoken_fraction"] == 1.0 for c in costs)
+    assert [(c["bot_speech_ms"], c["bot_duration_ms"]) for c in costs] == [(1200, 1700), (800, 1100)]
+    assert [round(100 * c["spoken_fraction"]) for c in costs] == [71, 73]
     assert processor.dropped_rows == 0 and len(writer.ended) == 1
 
 
diff --git a/src/pipecat_turn_ledger/ledger.py b/src/pipecat_turn_ledger/ledger.py
index b0e6926..1d0f82f 100644
--- a/src/pipecat_turn_ledger/ledger.py
+++ b/src/pipecat_turn_ledger/ledger.py
@@ -244,7 +244,11 @@ class TurnLedgerProcessor(FrameProcessor):
             if turn:
                 turn["ended_at"] = now
                 turn["duration_ms"] = int(round((now - turn["started_at"]) * 1000))
-                turn["speech_ms"] = turn["duration_ms"]
+                turn["speech_ms"] = (
+                    turn["speech_ms"]
+                    if turn["speech_ms"] is not None
+                    else turn["duration_ms"]
+                )
                 turn["interrupted"] = self._interrupted
                 self._turns.append(turn)
                 self._open_bot = None
@@ -254,6 +258,10 @@ class TurnLedgerProcessor(FrameProcessor):
 
         if isinstance(frame, InterruptionFrame):
             self._interrupted = True
+            # the pipeline cut stops the audio here, not BotStopped: freeze what got through
+            bot = self._open_bot
+            if bot is not None and bot["speech_ms"] is None:
+                bot["speech_ms"] = int(round((now - bot["started_at"]) * 1000))
             self._events.append({
                 "at": now,
                 "kind": "interruption",
diff --git a/tests/test_ledger.py b/tests/test_ledger.py
index ed6596b..b99d251 100644
--- a/tests/test_ledger.py
+++ b/tests/test_ledger.py
@@ -123,17 +123,38 @@ async def test_interruption_marks_bot_turn():
     processor, sink, push, writer, clock = await make_ledger()
     await push(TTSTextFrame("let me explain the whole", "sentence"))
     await push(BotStartedSpeakingFrame())
-    await push(InterruptionFrame())
+    clock.advance(1.2)
+    await push(InterruptionFrame())  # the cut: 1.2 s of audio got through
+    clock.advance(0.5)
     await push(BotStoppedSpeakingFrame())
     await push(EndFrame())
     await flush_out(processor)
     all_turns = [t for _, ts in writer.turns for t in ts]
     bot = next(t for t in all_turns if t["role"] == "bot")
     assert bot["interrupted"] is True
+    # speech froze at the interruption; the row still closes at BotStopped
+    assert bot["speech_ms"] == 1200 and bot["duration_ms"] == 1700
     events = [e for _, es in writer.events for e in es]
     assert any(e["kind"] == "interruption" for e in events)
 
 
+async def test_double_interruption_first_wins_and_endframe_keeps_frozen():
+    processor, sink, push, writer, clock = await make_ledger()
+    await push(TTSTextFrame("long answer", "sentence"))
+    await push(BotStartedSpeakingFrame())
+    clock.advance(0.8)
+    await push(InterruptionFrame())
+    clock.advance(0.4)
+    await push(InterruptionFrame())  # second cut: the first one already froze speech
+    await push(EndFrame())  # the session closes with the bot turn still open
+    await flush_out(processor)
+    all_turns = [t for _, ts in writer.turns for t in ts]
+    bot = next(t for t in all_turns if t["role"] == "bot")
+    assert bot["interrupted"] is True
+    assert bot["speech_ms"] == 800  # the first interruption wins
+    assert bot["duration_ms"] == 1200  # the row still spans to the EndFrame
+
+
 async def test_tool_call_duration_and_error():
     processor, sink, push, writer, clock = await make_ledger()
     await push(FunctionCallInProgressFrame("get_weather", "c1", {"city": "x"}))
```

## 2. Tests (criterio 3)

- `tests/test_ledger.py`: `test_interruption_marks_bot_turn` extendido (clock.advance(1.2) antes del corte, advance(0.5) hasta BotStopped; asiertos nuevos `speech_ms == 1200 < duration_ms == 1700`, el numero exacto del fixture) + 1 test nuevo de borde `test_double_interruption_first_wins_and_endframe_keeps_frozen` (doble InterruptionFrame: primera gana, 800 ms; y turno interrumpido cerrado por EndFrame conserva el congelado, 800 de 1200).
- Tests preexistentes intactos: el test de user turn (~L56) no se toco, `tests/test_interrupt_cost.py`, `test_turn_gaps.py` y `test_writer.py` solo lectura y siguen verdes.

```
PYTHONPATH="src;." python -m pytest tests/ -q
24 passed, 1 warning in 0.33s
```
(23 -> 24. Segundo run tras los cambios del demo: 24 passed, 0.44s.)

## 3. Lint como la CI (criterio 4)

ruff 0.15.22 (el de hf/runtime/ruff015, cumple el pin >=0.8,<0.16) sobre el arbol entero:

```
ruff 0.15.22 check . -> All checks passed!
```

## 4. Demo (criterio 5)

`python examples/demo.py` EXIT 0 tras el fix. La linea interrupt muestra fracciones MENORES de 100% (con el fix, antes de reescribir asserts, la corrida dio `#3: 71% ... | #5: 73% ...`; el assert viejo de O-0036 `all(spoken_fraction == 1.0)` fallo como se esperaba y fue sustituido). Corrida completa final:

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
  interrupt   : #3: 71% of the answer spoken, overlap 500 ms | #5: 73% of the answer spoken, overlap 300 ms
  tool calls  : 1, 0 errors
  turn gaps   : to bot 5 gaps, p50 420 / p95 1780 ms | to user 3 gaps, p50 -300 / p95 330 ms (2 negative: barge-in overlap)
  session     : 10.27 s, 0 dropped rows
  pass-through: 32 frames reached the next processor untouched
EXIT 0
```

Asserts nuevos del demo, derivados de esta corrida real y verificados contra ella (no de la aritmetica del packet): `bot_speech_ms/bot_duration_ms == [(1200, 1700), (800, 1100)]` y `round(100*spoken_fraction) == [71, 73]`. Los numeros coinciden con lo esperado por el director (barge-in 1: 1200 de 1700, ~0.7059; barge-in 2: 800 de 1100, ~0.7273; overlaps 500 y 300 sin cambio).

## 5. Commit, push, aterrizaje (criterios 6-7)

- Commit: `8ebc34f` "fix: freeze bot speech_ms at the interruption so spoken_fraction is real" con `-c user.email=info@iamdgarcia.com -c user.name="Daniel Garcia Peña"`.
- `git log --format="%an <%ae> | %cn <%ce>" -1`: `Daniel Garcia Peña <info@iamdgarcia.com> | Daniel Garcia Peña <info@iamdgarcia.com>` (author Y committer verificados).
- Push via python subprocess timeout 100: RC 0, `165ae0c..8ebc34f main -> main` (0 llamadas API).
- `git ls-remote origin main` post-push: `8ebc34f9df969d32e09c40a3b2dcf73e938c4fc7` == HEAD local (0 llamadas API).
- Author-check remoto via gh.py sobre el sha: `author: info@iamdgarcia.com | committer: info@iamdgarcia.com | OK` (1 llamada API).

## 6. CI via SSR (criterio 8)

Paginas HTML de github.com + navegador real, 0 llamadas API:

- Run **52131558045** (run **#7**), titulo "fix: freeze bot speech_ms at the interruption so spoken_fraction is real", commit **8ebc34f**, actor iamdgarcia, branch main, trigger push.
- Estado: **Success**, "2 jobs completed", duracion total 18s.
- Jobs **161199394420** (ci (3.11)) y **161199394643** (ci (3.12)): ambos presentes en la pagina del run con el sha, matriz completa.
- 4 annotations de warning preexistentes (deprecacion Node 20 en actions/checkout@v4 y setup-uv@v5, uv cache glob sin lockfile): no son fallos, ya estaban en el run #6 de O-0036.
- Evidencia guardada: runtime/ci_run_body.txt y runtime/ci_run_page.html (en open-source-department).

## 7. Clean-room (criterio 9)

- git grep case-insensitive sobre el arbol trackeado del sha 8ebc34f de las cadenas prohibidas del department + username de la maquina (leidas de gh_common.py, sin citarlas): **0 hits en los 6 patrones**.
- `gh.py clean-room` sobre el directorio: los unicos hits son artefactos locales NO versionados (reflog de .git que nunca viaja en un push, .ruff_cache y __pycache__, ambos en .gitignore): `git status --porcelain` limpio y el commit toca exactamente los 3 ficheros del write_scope. El arbol publico queda en 0 hits.
- Este fichero de result verificado: 0 hits (scan con el mismo metodo antes de cerrar).

## 8. Cuota (criterio 10)

- API_USED: **1** (author-check via gh.py). Preflight pull/ls-remote, push y post-verify: protocolo git, 0. CI: SSR, 0.
- Presupuesto del packet: 2. Dentro.

## 9. Que falta / fuera de alcance (inalterado)

- Migracion de datos historicos: no hay base productiva conocida; si la hubiera, decision del PI.
- Version/tag/release/PyPI: decision del PI.
- Dashboard o consumidor de las vistas: decision del board (apuntado por O-0013).
- Bugs del engine OSD: ninguno encontrado (nota menor: el guard de pytest me bloqueo un comando python de SSR sin relacion con tests por estar en prs/; se resolvio prefixando PYTHONPATH, comportamiento correcto del guard, sin perdida).

RESULT: accepted
API_USED: 1
