---
id: O-0005
title: Dogfood del memory engine dentro del OSD (primera semana de memoria real)
lane: builder
status: submitted
objective: Verificar que la memoria dogfooded del department funciona de verdad: la memory/ del repo tiene entradas episodicas del engine, correr scripts/memory.py distill + audit, y proponer (drafts) 2-3 reglas procedimentales derivadas del trabajo real de los workers. NO promover nada (gate PI).
inputs: memory/ del repo, scripts/memory.py (vendored), packets/results/
outputs: drafts en memory/drafts/ + informe en packets/results/O-0005-result.md
write_scope: memory/, packets/results/
out_of_scope: promover o verificar drafts (gate PI), editar engine/
acceptance_criteria: audit corre sin crash; los drafts citan evidencia de packets/results/; cero llamadas API
budget_api: 0
dependencies: O-0001
---

<!-- engine 2026-12-17T07:01:39Z: claimed by osd engine -->

<!-- engine 2026-12-17T07:03:03Z: worker verdict: accepted api_used: 0 -->
