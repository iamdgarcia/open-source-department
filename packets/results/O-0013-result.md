# O-0013 result: vista v_turn_gaps en pipecat-turn-ledger

**Lane:** builder · **Fecha:** 2026-12-27 · **Worker:** BUILDER (desatendido)
**Ticket:** O-0013 (hueco "mas metricas en las vistas", board prioridad 2; datos ya persistidos)
**Repo:** github.com/iamdgarcia/pipecat-turn-ledger · commit `514a673` en main (push `1474d0f..514a673`)

## Que se construyo

1. **Vista `v_{prefix}_turn_gaps`** en `src/pipecat_turn_ledger/schema.py` (4a vista
   en SCHEMA_SQL, patron identico a las existentes: CREATE OR REPLACE,
   percentile_cont WITHIN GROUP, filtro de nulos). Por sesion: LAG(ended_at)
   OVER (PARTITION BY session_id ORDER BY idx) contra started_at del turno
   siguiente, gap solo donde ended_at y started_at son NOT NULL, con count
   (`gaps`), p50/p95 (`gap_ms_p50`/`gap_ms_p95` ms) y separacion por quien
   arranca el turno siguiente (`next_role` user vs bot). Cero cambios de writer
   ni de tablas: los gaps salen de turns.started_at/ended_at ya persistidos.
   OR REPLACE, upgrade in place sin version bump. Un gap negativo = turnos
   solapados (barge-in: la fila del user abre antes de que cierre la del bot).
2. **tests/test_turn_gaps.py** (nuevo, 3 tests): (a) forma del DDL contra
   SCHEMA_SQL formateado; (b) positivo con turns sinteticos de gaps conocidos
   (400/600/500 ms, p50 interpolado 450, p95 495); (c) negativo: turno sin
   ended_at no genera gap saliente pero si recibe el gap del turno anterior
   cerrado. El espejo Python de la regla de la vista vive en
   `tests/conftest.py` (`turn_gaps()` + `_cont()` percentile_cont), mismo
   patron offline del repo (asyncpg se fakea a nivel sys.modules, no hay DB en
   tests).
3. **examples/demo.py**: linea nueva en el resumen ("turn gaps: to bot 5 gaps,
   p50 420 / p95 1780 ms | to user 3 gaps, p50 -300 / p95 330 ms (2 negative:
   barge-in overlap)") + 3 asserts de self-check (p50 bot 420, p95 1780 con el
   tool call de 2100 ms dentro, p50 user -300, 2 gaps negativos). El docstring
   explica el hallazgo: el aire muerto entre turnos sale de los timestamps ya
   persistidos y el gap negativo ES el barge-in en los datos.
4. **README.md**: fila nueva en la tabla The views + query de ejemplo con
   pivot FILTER por next_role + "the dead air between turns" en What you get
   y en la lista del Example. Sin em-dashes nuevos.

## Evidencia

- `pytest -q` con PYTHONPATH="src;.": **20 passed** (17 previos + 3 nuevos).
- `python -m ruff check .`: All checks passed.
- `python examples/demo.py`: **EXIT=0**; salida del resumen:
  ```
  summary (the numbers the v_ledger_* views compute for this session):
    turns       : 9 (4 user, 5 bot)
    ttfb        : 420, 3120, 4020, 300, 349 ms | median 420 ms
    barge-ins   : 2 of 5 bot turns interrupted (40%)
    tool calls  : 1, 0 errors
    turn gaps   : to bot 5 gaps, p50 420 / p95 1780 ms | to user 3 gaps, p50 -300 / p95 330 ms (2 negative: barge-in overlap)
    session     : 10.27 s, 0 dropped rows
  ```
  (los asserts del demo corrieron: la traza de gaps cuadra con el guion, el
  tool call de 1800 ms + 300 ms de pausa genera el gap de 2100 ms a bot).
- DDL: revision estatica por test + `test_schema_has_expected_objects`
  (test_writer.py, preexistente) formatea TODO el SCHEMA_SQL con prefix y pasa.
- Push: `1474d0f..514a673 main -> main` (git push via subprocess timeout 100s).
- verify-remote (git ls-remote): HEAD remoto en main = `514a67317c7d8f...` ✓.
- author-check: author `info@iamdgarcia.com` | committer `info@iamdgarcia.com` | OK.
- **CI: run #5 id 52079655890, COMPLETED / SUCCESS, branch main, 39s** (arranco
  solo con el push a las 08:11:42Z; confirmado por el JSON embebido en la
  pagina SSR del workflow y badge `passing`; sin dispatch necesario).
- Clean-room: strings prohibidas: 0 hits en contenido trackeado (git grep
  exacto). Los 14 hits del scan oficial son todos `__pycache__` (aceptado);
  `.ruff_cache` borrado antes del re-scan.

## Notas de oficio (2 para HARNESS, sin editar fuera de write_scope)

- **gh.py `get` bug:** concatena `API + arg1` sin slash; con arg1 sin `/`
  ("repos/...") la URL sale "api.github.comrepos/..." y el relay devuelve 403
  Forbidden por hostname fuera de allowlist: error engañoso (parece proxy caido
  cuando es un 403 local). Uso correcto: arg1 EMPIEZA por "/" con
  MSYS_NO_PATHCONV=1 (leccion 17-dic, hoy vista la otra cara). Segundo bug
  menor: `out()` trunca JSON a 8000 chars y la salida deja de ser JSON valido
  para payloads grandes (lista de runs). REPORTADO, no tocado (fuera de
  write_scope).
- Los 403 de esas llamadas jamas llegaron a api.github.com (rechazo local del
  relay pre-TLS, verificado con socket crudo 4/4 OK), asi que no consumieron
  cuota.
- **Contabilidad API_USED (4/4, budget exacto):** author-check (1),
  rate_limit durante el debug del 403 (1), GET /actions/runs x2 que SI
  llegaron a GitHub (2; salida inservible por el truncado de gh.py, de ahi la
  verificacion final via pagina SSR sin API). verify-remote = git ls-remote
  (0 API). Badge y paginas web = github.com, no api.github.com (0 API).

## Que falta

- Nada del ticket. Futuro posible (sin consumidor, no hecho): el propio
  dashboard/consumidor de las vistas cuando exista; % de gaps negativos como
  metrica de interrupcion cruzada con v_barge_ins.
