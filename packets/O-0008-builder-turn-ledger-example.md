---
id: O-0008
title: Ejemplo ejecutable de pipecat-turn-ledger (examples/demo.py offline con frames mock)
lane: builder
status: submitted
objective: El board marca "ejemplo ejecutable" como hueco de turn-ledger (prioridad 2) y el repo no tiene ni carpeta examples/ ni seccion Example en el README (verificado 17-dic). Anadir examples/demo.py que simula una conversacion completa (turno de user, barge-in, backchannel, tool call, cierre) reutilizando los fakes de tests/conftest.py (FakeClock + Sink), imprime el resumen de metricas del ledger por stdout, y anadir seccion Example al README. Todo offline: sin claves de API, sin Postgres (el writer asyncpg es opt-in).
inputs: clon ../prs/pipecat-turn-ledger (git pull con subprocess timeout 100s); tests/conftest.py (fakes ya existentes, base del demo); tests/test_ledger.py (patron de frames)
outputs: examples/demo.py + seccion Example en README + push a main + result en packets/results/O-0008-result.md
write_scope: ../prs/pipecat-turn-ledger/, packets/results/
out_of_scope: cambiar codigo del paquete (src/), publicar PyPI, tocar otros repos, key Neon obligatoria (queda como opcion con env var si el writer ya lo soporta)
acceptance_criteria: python examples/demo.py corre offline y muestra metricas (turns, ttfb, barge-ins); pytest sigue en 17/17; push verificado (verify-remote) con identidades correctas (author y committer info@iamdgarcia.com)
budget_api: 2
dependencies: O-0002
---

<!-- dependencies prosa original: (CI) deseable no bloqueante: si CI ya esta instalado, el push valida solo; si no, verificar pytest local -->
<!-- seeded by scout O-0001 2026-12-17: hueco declarado en board.md prioridad 2, sin examples/ en el repo -->

<!-- engine 2026-12-18T00:07:54Z: claimed by osd engine -->

<!-- engine 2026-12-18T00:11:41Z: worker verdict: accepted api_used: 2 -->
