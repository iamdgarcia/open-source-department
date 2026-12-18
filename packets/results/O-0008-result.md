# O-0008 result: ejemplo ejecutable offline de pipecat-turn-ledger

**Lane:** builder · **Fecha:** 2026-12-18 · **Worker:** BUILDER (desatendido)
**Ticket:** O-0008 (hueco "ejemplo ejecutable", board prioridad 2, sembrado por O-0001)
**Repo:** github.com/iamdgarcia/pipecat-turn-ledger · commit `1474d0f` en main

## Qué se construyó

1. `examples/demo.py` (nuevo, 197 líneas): una conversación completa scripteada
   (turno de user con STT finals, respuesta del bot con ttfb, tool call
   `cancel_order` de 1800 ms, barge-in real, backchannel "Mm-hm", cierre con
   EndFrame) contra los fakes de `tests/conftest.py` (FakeClock + FakeWriter +
   Sink vía `make_ledger`/`flush_out`). Offline total: sin claves, sin Postgres
   (el writer asyncpg sigue opt-in). El stdout muestra: guion de la
   conversación, filas que el writer persistiría (turns con ttfb/interrupted,
   events con duraciones) y el resumen tipo `v_ledger_*` (turns, ttfb con
   mediana, barge-ins 2/5 = 40%, tool calls, duración de sesión, frames
   pass-through). Bootstrap de sys.path (src layout) para correr desde un
   checkout sin instalar; `logger.remove()` de loguru para salida limpia.
2. Sección `## Example (offline, no database)` en el README (entre The views y
   Design notes): cómo correrlo, qué aprenderás (filas + números de las views)
   y el hallazgo que el demo hace visible: en términos de frames un backchannel
   y un barge-in son el mismo evento (VAD del user mientras el bot habla); el
   texto del turno que corta es lo que los distingue, que es exactamente la
   pregunta que responde `v_ledger_barge_ins`.

## Evidencia

- `python examples/demo.py`: EXIT=0, muestra métricas (turns 9: 4 user/5 bot,
  ttfb 420/3120/4020/300/349 ms, barge-ins 2/5, tool call 1800 ms ok).
- Self-check interno del demo (asserts): exactamente 4+5 turns, 2 bot turns
  INTERRUPTED, 1 tool call 1800 ms sin error, ttfbs de los 4 primeros turns
  exactos, 0 dropped rows, 1 end_session. El demo doblea como regression check
  de la state machine.
- `pytest -q` con PYTHONPATH=src: **17 passed** (sin cambios en src/ ni tests/).
- `ruff check .`: All checks passed (CI corre ruff sobre todo el repo; los
  imports tras el bootstrap llevan `# noqa: E402`).
- Push: `6b90f12..1474d0f main -> main` (subprocess timeout 100s, SSL env).
- verify-remote: HEAD remoto en main = `1474d0f22ff4a...` ✓ aterrizado.
- author-check: author `info@iamdgarcia.com` | committer `info@iamdgarcia.com` | OK.
- CI (badge tras el push): CI - passing. Nota honesta: el badge puede reflejar
  aún el commit anterior; los checks son idénticos al run local verde
  (ruff + pytest 3.11/3.12).
- Clean-room: los 18 hits del scan son artefactos locales no trackeados
  (reflog de .git, .ruff_cache borrado tras el scan, __pycache__ aceptado).
  `git ls-files` sin basura; .gitignore cubre caches; el árbol pushado no
  contiene strings prohibidas (0 hits en contenido trackeado).

## Notas de oficio

- El ttfb del último turno da 349 ms y no 350: la state machine trunca con
  `int()` (no `round()`) y la acumulación float del FakeClock parte el
  milisegundo. Comportamiento existente de src/ (fuera de alcance): el demo lo
  documenta en su assert en vez de esconderlo.
- Las filas del demo se muestran ordenadas por idx para legibilidad; el orden
  real del batch del writer es por cierre (EndFrame manda todo en un flush).
- README: 7 em-dashes preexistentes (commits anteriores) quedaron como estaban;
  la sección nueva no añade ninguno.

## Qué falta

- Nada del ticket. Futuro posible (no hecho, sin consumidor aún): enlazar el
  demo desde la release note dev.to cuando la haya.
