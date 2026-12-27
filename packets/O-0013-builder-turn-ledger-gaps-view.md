---
id: O-0013
title: Vista v_turn_gaps en pipecat-turn-ledger (latencia de turn-taking desde datos ya persistidos)
lane: builder
status: submitted
objective: El board marca "más métricas en las vistas" como hueco abierto de pipecat-turn-ledger (prioridad 2): schema.py solo define 3 vistas (v_sessions con ttfb p50/p95 y talk_ratio, v_barge_ins, v_tool_calls) y ninguna expone el tiempo muerto entre turnos, la métrica que un ingeniero de voz abre en la base de datos para saber si su agente se percibe lento (gap bot = latencia de respuesta percibida, gap user = silencio del humano). Anadir una 4a vista v_{prefix}_turn_gaps en SCHEMA_SQL que calcule, por sesion, los gaps entre ended_at de cada turno y started_at del siguiente (LAG sobre turns ordenado por idx, gaps solo donde ended_at y started_at son NOT NULL), con count, percentiles p50/p95 y separacion por quien arranca el siguiente turno (next_role user vs bot). Cero cambios de writer ni de tablas: los datos ya se persisten (turns.started_at/ended_at, verificado en schema.py commit 1474d0f). Patron identico a las vistas existentes (CREATE OR REPLACE, filtro FILTER, percentile_cont). La vista es OR REPLACE asi que actualiza bases existentes in place sin version bump.
inputs: clon ../prs/pipecat-turn-ledger (git pull con subprocess timeout 100s, regla AGENTS); src/pipecat_turn_ledger/schema.py (SCHEMA_SQL, patron de las 3 vistas existentes); tests/test_ledger.py y tests/conftest.py (fakes make_ledger/Sink, patron de asserts de vistas); examples/demo.py (su stdout imprime resumen tipo vistas, actualizar si toca para que siga mostrando numeros reales); packets/results/O-0008-result.md (el hallazgo de que en frames backchannel y barge-in son el mismo evento es la voz de producto de este repo, la seccion README nueva debe hablar el mismo idioma)
outputs: vista v_{prefix}_turn_gaps en schema.py + >=2 tests nuevos (positivo con fixture sintetica de turns con gaps conocidos y negativo con turns sin ended_at que no deben contar) + seccion de la vista en README (tabla The views) + push a main + result en packets/results/O-0013-result.md con las salidas pegadas
write_scope: hf/prs/pipecat-turn-ledger/** (schema.py, tests/, README.md, examples/demo.py si toca) y packets/results/O-0013-result.md
out_of_scope: cambios en writer.py o ledger.py, columnas nuevas en tablas, version bump o release (las vistas son OR REPLACE, upgrade in place), PyPI, cualquier repo o fichero fuera de write_scope
acceptance_criteria: pytest local verde con PYTHONPATH al clon y los tests nuevos incluidos; el DDL de la vista ejecuta sin error (correr el SCHEMA_SQL contra sqlite no vale, es SQL Postgres: validar sintaxis con el patron de las vistas existentes y via el test de writer si existe fixture de DB, si no, revision estatica + el demo EXIT 0 como humo); examples/demo.py EXIT 0 tras el cambio; push a main con author y committer info@iamdgarcia.com (-c en el commit, leccion 1-dic); CI en verde tras el push (la workflow de O-0002 ya valida; si el run no arranca solo, dispatch manual como leccion de O-0002); clean-room: 0 hits de las 4 cadenas prohibidas (constante CORP_RE en engine/osd_loop.py) en el arbol pusheado; result con API_USED real y veredicto
budget_api: 4
dependencies: O-0002
---

<!-- seeded by director 2026-12-18: cola vacia (next null en --plan), hueco declarado en board.md prioridad 2 "mas metricas en las vistas", unico hueco restante de las prioridades 1-3 tras O-0008/O-0009/O-0010/O-0011; datos ya persistidos, sin decision del PI. budget_api 4 porque el engine llevaba 21/25 gastados hoy (next_ready lo filtraba con 6); verificacion de push + estado CI + dispatch de margen -->

<!-- engine 2026-12-27T08:07:37Z: claimed by osd engine -->

<!-- engine 2026-12-27T08:15:19Z: worker verdict: accepted api_used: 4 -->
