# O-0038 result: sincronizar v_sessions con la semantica speech_ms de O-0037

**Ticket:** O-0038 (board prioridad 2; metricas honestas en pipecat-turn-ledger)
**Worker:** builder desatendido, 2026-12-27
**Repo:** github.com/iamdgarcia/pipecat-turn-ledger (local hf/prs/pipecat-turn-ledger)
**Tip de origen:** 8ebc34f (8ebc34f9df969d32e09c40a3b2dcf73e938c4fc7) verificado en preflight contra origin
**Tip final:** **a8671d4** (a8671d45b3ca8c7aa235616bc094d2460bfe3193), pushed y verificado

## 0. Preflight (criterio 1)

- `git pull --ff-only` via python subprocess timeout 100: "Already up to date" (0 llamadas API).
- `git ls-remote origin main` via python subprocess timeout 100: `8ebc34f9df969d32e09c40a3b2dcf73e938c4fc7 refs/heads/main` == HEAD local. Origin NO se movio: sin rebase.
- Working tree limpio antes de tocar nada (el append del engine en memory/episodic/ del OSD quedo intacto y sin commitear).

## 1. Que se construyo (criterio 2)

La regla de O-0036/O-0037 llevada a la vista agregada, exactamente lo pedido y nada mas:

- **schema.py, bloque v_sessions de SCHEMA_SQL:** las 3 expresiones de habla cambian `sum(t.duration_ms)` por `sum(coalesce(t.speech_ms, t.duration_ms))` (4 sustituciones: user_speech_ms, bot_speech_ms, y numerador y denominador del CASE del talk_ratio) + 1 comentario de una linea ("speech over duration: speech_ms freezes at the cut (O-0037), duration_ms is the fallback"). El WHEN del CASE se queda en duration_ms: con el ledger los users tienen speech_ms == duration_ms siempre (UserStoppedSpeakingFrame), asi que el guard y el denominador disparan igual; son las 4 sustituciones que pide el packet, ni una linea mas. Nombres de columnas, vistas y tablas intactos; las otras 4 vistas intactas; el resto del fichero intacto (verificado: 5 CREATE OR REPLACE VIEW, 4 sumas coalesce).
- **tests/conftest.py:** espejo Python `sessions(turns)` junto a turn_gaps() e interrupt_costs(), misma regla coalesce, mismo estilo (docstring que referencia la vista, sums por role, ratio None si no hay user speech).
- **tests/test_session_speech.py (NUEVO):** 3 tests con el patron de test_interrupt_cost.py: (a) forma del DDL contra SCHEMA_SQL formateado con prefix (3 nombres de columna + count de 4 sumas coalesce), (b) positivo con numeros de construccion (bot interrumpido speech 800 de 1200 + bot no interrumpido 900 + user 1000: bot_speech_ms 1700, talk_ratio 1.7), (c) compatibilidad pre-fix (bot speech_ms None cae a duration_ms 900 + bot speech==duration 600: bot_speech_ms 1500 = 900+600, el valor de antes del fix).
- **examples/demo.py:** 1 linea nueva en el summary (`session speech: user 2800 ms, bot 3400 ms, talk ratio 1.21`) + import del espejo + asserts derivados de la corrida real (metodo O-0037: correr, leer, pegar; los asserts se anadieron DESPUES de la primera corrida y se re-verificaron en la segunda). ledger.py, writer.py, processor.py, README.md, pyproject.toml, .github/ y los tests preexistentes: sin tocar.

### Tipo de commit: `fix:`

Justificacion (una linea): corrige el dato agregado (la vista seguia sumando duration_ms alli donde O-0037 congelo speech_ms, sobre-reportando la habla del bot en todo turno interrumpido), no anade capacidad nueva.

### Diff completo (commit a8671d4, 4 ficheros, +96/-4)

```diff
diff --git a/examples/demo.py b/examples/demo.py
index 94fcff1..387981c 100644
--- a/examples/demo.py
+++ b/examples/demo.py
@@ -53,6 +53,7 @@ from tests.conftest import (  # noqa: E402
     flush_out,
     interrupt_costs,
     make_ledger,
+    sessions,
     turn_gaps,
 )
 
@@ -204,6 +205,12 @@ async def conversation():
         f" p50 {round(user_g['gap_ms_p50'])} / p95 {round(user_g['gap_ms_p95'])} ms"
         f" ({neg} negative: barge-in overlap)"
     )
+    spk = sessions(turns)
+    ratio = f"{spk['talk_ratio']:.2f}" if spk["talk_ratio"] is not None else "n/a"
+    print(
+        f"  session speech: user {spk['user_speech_ms']} ms,"
+        f" bot {spk['bot_speech_ms']} ms, talk ratio {ratio}"
+    )
     duration = writer.ended[0][1] - writer.sessions[0]["started_at"]
     print(f"  session     : {duration:.2f} s, {processor.dropped_rows} dropped rows")
     print(f"  pass-through: {len(sink.frames)} frames reached the next processor untouched")
@@ -230,6 +237,11 @@ async def conversation():
     assert [round(c["overlap_ms"]) for c in costs] == [500, 300]
     assert [(c["bot_speech_ms"], c["bot_duration_ms"]) for c in costs] == [(1200, 1700), (800, 1100)]
     assert [round(100 * c["spoken_fraction"]) for c in costs] == [71, 73]
+    # v_sessions speak time: user speech is the VAD windows; bot speech is
+    # speech_ms, frozen at each cut (3400 ms actually spoken of the 4200 ms
+    # the rows span), so the talk ratio is the spoken 3400/2800, not 4200/2800.
+    assert (spk["user_speech_ms"], spk["bot_speech_ms"]) == (2800, 3400)
+    assert round(spk["talk_ratio"], 2) == 1.21
     assert processor.dropped_rows == 0 and len(writer.ended) == 1
 
 
diff --git a/src/pipecat_turn_ledger/schema.py b/src/pipecat_turn_ledger/schema.py
index b652f03..de6208c 100644
--- a/src/pipecat_turn_ledger/schema.py
+++ b/src/pipecat_turn_ledger/schema.py
@@ -50,11 +50,12 @@ SELECT
     FILTER (WHERE t.role = 'bot' AND t.ttfb_ms IS NOT NULL) AS ttfb_ms_p50,
   percentile_cont(0.95) WITHIN GROUP (ORDER BY t.ttfb_ms)
     FILTER (WHERE t.role = 'bot' AND t.ttfb_ms IS NOT NULL) AS ttfb_ms_p95,
-  coalesce(sum(t.duration_ms) FILTER (WHERE t.role = 'user'), 0) AS user_speech_ms,
-  coalesce(sum(t.duration_ms) FILTER (WHERE t.role = 'bot'), 0) AS bot_speech_ms,
+  -- speech over duration: speech_ms freezes at the cut (O-0037), duration_ms is the fallback
+  coalesce(sum(coalesce(t.speech_ms, t.duration_ms)) FILTER (WHERE t.role = 'user'), 0) AS user_speech_ms,
+  coalesce(sum(coalesce(t.speech_ms, t.duration_ms)) FILTER (WHERE t.role = 'bot'), 0) AS bot_speech_ms,
   CASE WHEN sum(t.duration_ms) FILTER (WHERE t.role = 'user') > 0
-       THEN sum(t.duration_ms) FILTER (WHERE t.role = 'bot')::numeric
-            / sum(t.duration_ms) FILTER (WHERE t.role = 'user')
+       THEN sum(coalesce(t.speech_ms, t.duration_ms)) FILTER (WHERE t.role = 'bot')::numeric
+            / sum(coalesce(t.speech_ms, t.duration_ms)) FILTER (WHERE t.role = 'user')
   END AS talk_ratio
 FROM {prefix}_sessions s
 LEFT JOIN {prefix}_turns t ON t.session_id = s.id
diff --git a/tests/conftest.py b/tests/conftest.py
index 4e6c97b..1a179ee 100644
--- a/tests/conftest.py
+++ b/tests/conftest.py
@@ -171,3 +171,22 @@ def interrupt_costs(turns: list[dict]) -> list[dict]:
             "user_turn_idx": u["idx"],
         })
     return out
+
+
+def sessions(turns: list[dict]) -> dict:
+    """The speak-time columns of the v_{prefix}_sessions view in Python, over
+    the in-memory turn rows of one session: the same coalesce rule as the SQL
+    (speech_ms is the real spoken audio, frozen at the cut for interrupted
+    bot turns; duration_ms is the fallback where the ledger wrote none)."""
+    def speak(role: str) -> int:
+        return sum(
+            t["speech_ms"] if t["speech_ms"] is not None else t["duration_ms"]
+            for t in turns if t["role"] == role
+        )
+
+    user, bot = speak("user"), speak("bot")
+    return {
+        "user_speech_ms": user,
+        "bot_speech_ms": bot,
+        "talk_ratio": bot / user if user > 0 else None,
+    }
diff --git a/tests/test_session_speech.py b/tests/test_session_speech.py
new file mode 100644
index 0000000..9c2bb33
--- /dev/null
+++ b/tests/test_session_speech.py
@@ -0,0 +1,60 @@
+"""The v_sessions speak-time columns: DDL shape and the coalesce rule.
+
+Same two-way check as the interrupt-cost tests: statically against
+SCHEMA_SQL, and semantically against synthetic turn rows through the
+Python mirror of its rule (tests.conftest.sessions).
+"""
+
+from __future__ import annotations
+
+from pipecat_turn_ledger.schema import SCHEMA_SQL
+from tests.conftest import sessions
+
+
+async def test_sessions_view_ddl_shape():
+    sql = SCHEMA_SQL.format(prefix="ledger")
+    assert "CREATE OR REPLACE VIEW v_ledger_sessions" in sql
+    assert "AS user_speech_ms" in sql
+    assert "AS bot_speech_ms" in sql
+    assert "END AS talk_ratio" in sql
+    # the speak-time sums take speech_ms with a duration_ms fallback, not the
+    # raw duration the view summed before O-0037 (user, bot, ratio num, ratio den)
+    assert sql.count("sum(coalesce(t.speech_ms, t.duration_ms))") == 4
+
+
+async def test_sessions_known_values():
+    # Built to the packet's example: one interrupted bot turn (speech frozen
+    # at 800 of 1200 ms), one uninterrupted bot turn (speech == duration) and
+    # one user turn. The view must count the bot's frozen speech, not the
+    # full duration its rows span.
+    turns = [
+        {"idx": 0, "role": "user", "started_at": 0.0, "ended_at": 1.0,
+         "duration_ms": 1000, "speech_ms": 1000, "interrupted": False},
+        {"idx": 1, "role": "bot", "started_at": 1.2, "ended_at": 2.4,
+         "duration_ms": 1200, "speech_ms": 800, "interrupted": True},
+        {"idx": 2, "role": "bot", "started_at": 2.6, "ended_at": 3.5,
+         "duration_ms": 900, "speech_ms": 900, "interrupted": False},
+    ]
+    s = sessions(turns)
+    assert s["user_speech_ms"] == 1000
+    assert s["bot_speech_ms"] == 1700  # 800 frozen + 900 spoken, not 2100 of duration
+    assert round(s["talk_ratio"], 6) == 1.7
+
+
+async def test_speech_none_falls_back_to_duration():
+    # Compatibility with the pre-O-0037 value: a bot turn closed without
+    # BotStoppedSpeakingFrame and without an interruption has speech_ms None
+    # and must sum its duration_ms; a bot with speech == duration sums the
+    # same either way.
+    turns = [
+        {"idx": 0, "role": "user", "started_at": 0.0, "ended_at": 1.0,
+         "duration_ms": 1000, "speech_ms": 1000, "interrupted": False},
+        {"idx": 1, "role": "bot", "started_at": 1.2, "ended_at": 2.4,
+         "duration_ms": 900, "speech_ms": None, "interrupted": False},
+        {"idx": 2, "role": "bot", "started_at": 2.6, "ended_at": 3.5,
+         "duration_ms": 600, "speech_ms": 600, "interrupted": False},
+    ]
+    s = sessions(turns)
+    assert s["user_speech_ms"] == 1000
+    assert s["bot_speech_ms"] == 1500 == 900 + 600
+    assert round(s["talk_ratio"], 6) == 1.5
```

## 2. Tests (criterio 3)

```
PYTHONPATH="src;." python -m pytest tests/ -q
27 passed, 1 warning in 0.81s
```
(24 -> 27: los 3 tests nuevos de test_session_speech.py. Tests preexistentes intactos y verdes, incluido test_writer.py L97-99 sin editar.)

## 3. Lint como la CI (criterio 4)

ruff 0.15.22 (el de hf/runtime/ruff015, cumple el pin >=0.8,<0.16) sobre el arbol entero:

```
ruff 0.15.22 check . -> All checks passed! (exit 0)
```

## 4. Demo (criterio 5)

`python examples/demo.py` EXIT 0 antes del push. La linea nueva del summary:

```
  session speech: user 2800 ms, bot 3400 ms, talk ratio 1.21
```

Corrida completa (la misma que O-0037, ahora con la linea de session speech; los numeros se leyeron de esta corrida, no del packet):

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
  session speech: user 2800 ms, bot 3400 ms, talk ratio 1.21
  session     : 10.27 s, 0 dropped rows
  pass-through: 32 frames reached the next processor untouched
EXIT 0
```

Chequeo del criterio duro: bot_speech_ms **BAJO de 4200 a 3400** (600 + 400 + 1200 congelado + 800 congelado + 400); talk_ratio 1.21 = 3400/2800. Los asserts del demo (user 2800, bot 3400, ratio 1.21) quedaron en verde en la segunda corrida y en todas las siguientes.

## 5. Commit, push, aterrizaje (criterios 6-7)

- Commit: `a8671d4` "fix: v_sessions counts frozen bot speech, not full turn duration" con `-c user.email=info@iamdgarcia.com -c user.name="Daniel Garcia Peña"`.
- `git log --format="%an <%ae> | %cn <%ce>" -1`: `Daniel Garcia Peña <info@iamdgarcia.com> | Daniel Garcia Peña <info@iamdgarcia.com>` (author Y committer verificados).
- Push via python subprocess timeout 100: RC 0, `8ebc34f..a8671d4 main -> main` (0 llamadas API).
- `git ls-remote origin main` post-push: `a8671d45b3ca8c7aa235616bc094d2460bfe3193` == HEAD local (0 llamadas API).
- Author-check remoto via gh.py sobre el sha: `author: info@iamdgarcia.com | committer: info@iamdgarcia.com | OK`.

## 6. CI via SSR (criterio 8)

Paginas HTML de github.com, 0 llamadas API:

- Run **52132430869** (run **#8**), titulo "fix: v_sessions counts frozen bot speech, not full turn duration", commit **a8671d4** (enlace al sha completo presente en la pagina), actor iamdgarcia, branch main, trigger push.
- Estado: **completed successfully**, badges de success en la pagina del run, 0 "failure", 0 in_progress, 0 queued.
- Jobs **ci (3.11)** y **ci (3.12)** presentes en la pagina (ruff y pytest son steps de cada job de la matriz segun .github/workflows/ci.yml, no jobs separados: mismo layout que el run #7 de O-0037).
- Evidencia guardada: runtime/ci_run_page.html (en open-source-department).

## 7. Clean-room (criterio 9)

- `git grep -i -I` sobre el arbol trackeado del nuevo sha a8671d4 de las cadenas prohibidas del department + username de esta maquina (leidas de gh_common.py CORP_STRINGS, sin citarlas): **0 hits en los 5 patrones**.
- `gh.py clean-room` sobre el directorio: los unicos hits son artefactos locales NO versionados (reflog de .git que nunca viaja en un push, y .ruff_cache en .gitignore). `git status --porcelain` limpio tras el commit; el commit toca exactamente los 4 ficheros del write_scope. El arbol publico queda en 0 hits.
- Este fichero de result verificado con el mismo scan antes de cerrar: 0 hits.

## 8. Cuota (criterio 10)

- API_USED: **2** (author-check via gh.py x2: la primera llamada fallo por orden de argumentos invertido, `author-check <owner/repo> <sha>` y no al reves, GET 404 que cuenta; la segunda OK). Preflight pull/ls-remote, push, post-verify y CI SSR: 0. Presupuesto del packet: 2. Dentro.

## 9. Que falta / fuera de alcance (inalterado)

- Migracion de datos historicos: no hay base productiva conocida; si la hubiera, decision del PI.
- Version/tag/release/PyPI: decision del PI.
- Dashboard o consumidor de las vistas: decision del board (apuntado por O-0013).
- Bugs del engine OSD: ninguno encontrado.

RESULT: accepted
API_USED: 2
