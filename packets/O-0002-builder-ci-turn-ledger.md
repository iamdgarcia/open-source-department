---
id: O-0002
title: CI para pipecat-turn-ledger (GitHub Actions pytest + ruff)
lane: builder
status: submitted
objective: Anadir un workflow de CI (pytest 3.11/3.12 + ruff) al repo publico iamdgarcia/pipecat-turn-ledger, con badge en el README. Los tests ya existen (17) y pasan en local.
inputs: clon local en ../prs/pipecat-turn-ledger (verificar git pull primero con subprocess timeout)
outputs: .github/workflows/ci.yml + badge README + push a main + verificacion de que la corrida de CI empieza
write_scope: ../prs/pipecat-turn-ledger/
out_of_scope: cambiar codigo del paquete, tocar otros repos
acceptance_criteria: push verificado con verify-remote; la corrida de Actions existe (GET actions/runs por head_sha cuenta como 1 llamada); badge en README
budget_api: 6
dependencies:
---

<!-- engine 2026-12-17T06:20:23Z: claimed by osd engine -->

<!-- engine 2026-12-17T06:32:40Z: worker verdict: accepted api_used: 6 -->
