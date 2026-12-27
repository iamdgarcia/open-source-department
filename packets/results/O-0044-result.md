# O-0044 result: vista v_hang_ups en pipecat-turn-ledger

**Ticket:** O-0044 (board prioridad 2: mas metricas en las vistas; la 6a vista responde la pregunta estrella del README)
**Worker:** builder desatendido, 2026-12-27
**Repo:** github.com/iamdgarcia/pipecat-turn-ledger (local hf/prs/pipecat-turn-ledger)
**Tip de origen:** a8671d4 (a8671d45b3ca8c7aa235616bc094d2460bfe3193) verificado en preflight contra origin
**Tip final:** **ad7159f** (ad7159f60ec4b4f29d09bbc9545b008773144843), pushed y verificado

## 0. Preflight (criterio 1)

- `git pull --ff-only` via python subprocess timeout 100: "Already up to date" (0 llamadas API, protocolo git).
- `git ls-remote origin main` via python subprocess timeout 100: `a8671d45b3ca8c7aa235616bc094d2460bfe3193 refs/heads/main` == HEAD local. Origin NO se movio.
- La vista no existia por otra via (SCHEMA_SQL tenia 5 vistas: sessions, barge_ins, tool_calls, turn_gaps, interrupt_cost). Sin handback.

## 1. Que se construyo (criterio 2)

6a vista en `SCHEMA_SQL` (src/pipecat_turn_ledger/schema.py): `v_{prefix}_hang_ups`, una fila por sesion CERRADA cuyo ultimo turno de bot quedo interrumpido con fila cerrada, con lo que la vista responde la pregunta que el README abre ("users hang up mid-answer"):

- Filtro: `s.ended_at IS NOT NULL AND b.ended_at IS NOT NULL AND b.interrupted AND b.idx = (SELECT max(t.idx) FROM {prefix}_turns t WHERE t.session_id = b.session_id AND t.role = 'bot')`. JOIN directo de turns con sessions por id. SIN NOT EXISTS de turno de usuario posterior (comentado en el SQL: el corte mismo suele crear ese turno con su transcripcion y filtrarlo esconderia el abandono tipico; cubre los 2 shapes: corta y se va, y corta, suelta ultima palabra y cuelga).
- Columnas: `session_id`, `bot_turn_idx`, `bot_speech_ms`, `bot_duration_ms`, `spoken_fraction` (`b.speech_ms::numeric / b.duration_ms` cuando `duration_ms > 0`; honesto desde O-0037, speech_ms congela en el corte), `session_ended_at` (`s.ended_at`), `hangup_delay_ms` (`extract(epoch FROM (s.ended_at - b.ended_at)) * 1000`).
- Comentario SQL de 6 lineas sobre los 2 shapes y el no-NOT-EXISTS.
- Docstring del modulo: "five views" a "six views" con la lista ampliada ("which calls ended on a cut").
- `CREATE OR REPLACE`: upgrade in place sin version bump. Cero cambios de writer.py, ledger.py, tablas ni vistas existentes.

## 2. Espejo y tests (criterios 3-4)

`tests/conftest.py`: espejo `hang_ups(turns, session_ended_at)` junto a los existentes, con docstring al estilo de la casa documentando la desviacion (necesita el fin de sesion como 2o argumento porque es el unico dato que las filas de turnos no llevan; None = sesion abierta = 0 filas).

`tests/test_hang_ups.py` NUEVO, 3 tests siguiendo el patron de test_interrupt_cost.py:

1. `test_hang_ups_view_ddl_shape`: forma del DDL contra SCHEMA_SQL formateado (CREATE OR REPLACE VIEW v_ledger_hang_ups, subquery max idx, s.ended_at IS NOT NULL, epoch de hangup_delay_ms, AS spoken_fraction, AS hangup_delay_ms, y NOT EXISTS ausente dentro del bloque de la vista). Nota: el assert ingenuo `NOT EXISTS not in sql` daba falso positivo por `CREATE TABLE IF NOT EXISTS`; acotado al segmento de la vista.
2. `test_hang_up_known_values_both_shapes`: ejemplo trabajado del packet (idx0 user 0.0-1.0, idx1 bot 1.2-2.9, idx2 bot 3.0-4.2 interrumpido con speech 800/1200, sesion en 4.5): 1 fila, spoken_fraction 0.6667, hangup_delay_ms 300. Shape (b) anyade idx3 user 4.0-4.4 y sesion en 4.6: SIGUE habiendo 1 fila con delay 400 (test que fija el diseno no-NOT-EXISTS).
3. `test_recovered_bot_open_session_and_no_bots_are_excluded`: bot que recupera tras el corte (max bot idx sin interrumpir) = 0 filas; session_ended_at None = 0 filas; sesion sin bots = 0 filas; corte con fila abierta (ended_at None) = 0 filas.

## 3. Suite completa (criterio 7)

```
PYTHONPATH="src;." python -m pytest tests/ -q -p no:cacheprovider
30 passed, 1 warning in 0.43s
```
(27 tests preexistentes + 3 nuevos, todos verdes. Ejecutado desde el root del clon con PYTHONPATH al repo, raiz mas src; el guard no bloqueo.)

Lint como la CI: ruff del sistema es 0.17.8 (fuera del pin `>=0.8,<0.16`); se uso el ruff 0.15.22 ya instalado en hf/runtime/ruff015/bin (cumple el pin, mismo del packet O-0036):

```
ruff 0.15.22 check . -> All checks passed!
```

## 4. README y demo (criterios 5-6)

README: 1 fila nueva en la tabla The views (`v_ledger_hang_ups` explica sola que pregunta responde), 1 ejemplo SQL nuevo (count de llamadas acabadas en corte + avg de spoken_fraction) y 1 frase en la prosa del Example que conecta la vista con la pregunta del Why. Sin em-dashes ni emojis en lo anyadido.

`python examples/demo.py` EXIT 0 (offline). Escena nueva ANTES del EndFrame: el bot arranca una linea extra ("would you rate this call..."), el usuario la corta con InterruptionFrame y cuelga sin mas turnos (el colgar no es un turno); el EndFrame cierra la sesion 200 ms despues. Linea nueva en el summary:

```
  hang-ups    : #9: 75% of the answer spoken, call closed 200 ms after the cut
```

Corrida completa (EXIT 0):

```text
rows the writer would persist:
  #0 user  1300 ms speech          "Hi, I need to cancel order 42."
  #1 bot    600 ms ttfb   420 ms   "Of course, cancelling order 42 now."
  #2 bot    400 ms ttfb  3120 ms   "Done, order 42 is cancelled."
  #3 bot   1700 ms ttfb  4020 ms    INTERRUPTED "Your refund will arrive in five to seven business d..."
  #4 user   500 ms speech          "Actually, can you expedite it?"
  #5 bot   1100 ms ttfb   300 ms    INTERRUPTED "Let me check expedited options for you."
  #6 user   300 ms speech          "Mm-hm."
  #7 user   700 ms speech          "Thanks, that's all."
  #8 bot    400 ms ttfb   349 ms   "Anytime. Goodbye!"
  #9 bot   1200 ms ttfb  1250 ms    INTERRUPTED "One more thing, would you rate this call out of ten?"
summary:
  turns       : 10 (4 user, 6 bot)
  ttfb        : 420, 3120, 4020, 300, 349, 1250 ms | median 835 ms
  barge-ins   : 3 of 6 bot turns interrupted (50%)
  interrupt   : #3: 71% of the answer spoken, overlap 500 ms | #5: 73% of the answer spoken, overlap 300 ms
  hang-ups    : #9: 75% of the answer spoken, call closed 200 ms after the cut
  tool calls  : 1, 0 errors
  turn gaps   : to bot 6 gaps, p50 460 / p95 1700 ms | to user 3 gaps, p50 -300 / p95 330 ms (2 negative: barge-in overlap)
  session speech: user 2800 ms, bot 4300 ms, talk ratio 1.54
  session     : 12.17 s, 0 dropped rows
  pass-through: 34 frames reached the next processor untouched
```

Asserts re-medidos ejecutando (ningun numero inventado): turns (4,6), barge 3, ttfbs[5] in (1249,1250) medido 1250, bot_gaps p50 460 / p95 1700 / 6 gaps, spk bot 4300 y talk_ratio 1.54. Asserts que NO se movieron y se mantienen verdes: costs (el corte nuevo no tiene turno de usuario despues y el inner join lo excluye), user_g, neg 2, tools, dropped_rows.

## 5. Commit, push, aterrizaje (criterio 9)

- Clean-room ANTES del push sobre el arbol trackeado (`git add` + `git grep --cached -i` de las 4 cadenas prohibidas del department + username de la maquina): **0 hits**. El gh.py clean-room de directorio completo lista 23 hits pero TODOS son artefactos locales que no viajan: `__pycache__` (aceptado por el packet), `.ruff_cache` (gitignoreado) y `.git/logs` (reflog local del clon); verificado con grep trackeado 0 hits.
- Commit: `ad7159f` "feat: v_ledger_hang_ups view, calls that ended on a cut bot answer" con `-c user.email=info@iamdgarcia.com -c user.name="Daniel Garcia Peña"`.
- `git log --format="%an <%ae> | %cn <%ce>" -1`: author Y committer correctos (visible en la salida del commit).
- Push via python subprocess timeout 100: RC 0, `a8671d4..ad7159f main -> main` (0 llamadas API).
- `git ls-remote origin main` post-push: `ad7159f60ec4b4f29d09bbc9545b008773144843` == HEAD local (0 llamadas API).
- Author-check remoto via gh.py (owner/repo primero, sha despues): `author: info@iamdgarcia.com | committer: info@iamdgarcia.com | OK` (1 llamada API).

## 6. CI via SSR (criterio 10)

Paginas HTML de github.com con el navegador, 0 llamadas API:

- Run **52140557474** (run #9 del workflow CI), titulo "feat: v_ledger_hang_ups view, calls that ended on a cut bot answer", commit **ad7159f**, actor iamdgarcia, branch main, triggered via push.
- Status: **Success**, Total duration 19s, 2 jobs completed (ci (3.11) y ci (3.12)).
- 4 warnings en la pagina, todos preexistentes de infraestructura (deprecation de Node 20 en actions y cache glob de uv), 0 fallos.

## 7. Cuota (criterio API_USED)

- API_USED: **1** (author-check via gh.py). pull, ls-remote, push: protocolo git, 0. CI: SSR, 0. Sin creacion de repo ni release.
- Presupuesto del packet: 2. Dentro.

## 8. Que falta / fuera de alcance (inalterado)

- Migracion de datos historicos: CREATE OR REPLACE actualiza in place; no hay base productiva conocida.
- PyPI/tag/release/version bump: decision del PI.
- Dashboard o consumidor de las vistas: decision del board (apuntado por O-0013).
- Bugs del engine OSD: ninguno encontrado.
- Scratch de verificacion borrado y verificado inexistente (ci_run_page.txt del cwd del OSD y demo_out.txt del temp).

RESULT: accepted
API_USED: 1
