---
id: O-0009
title: CI para pi-memory-engine (GitHub Actions pytest matrix + badge README)
lane: builder
status: submitted
objective: El board marca CI como hueco explicito de pi-memory-engine (prioridad 1) y el repo no tiene .github/workflows (verificado 17-dic en el clon, commit unico faca960). Anadir el mismo patron de CI que O-0002 instalo en turn-ledger: workflow pytest en matrix 3.10/3.11/3.12 (README y pyproject claim "Python >= 3.10") + badge en el README. Los 8 tests existen y pasan en local 3.11.8 (verificado en O-0003). Sin ruff: el repo no tiene config de lint y un single-file stdlib no lo necesita (skip declarado).
inputs: clon ../prs/pi-memory-engine (git pull con subprocess timeout 100s, regla AGENTS); packets/results/O-0002-result.md (patron de workflow ya probado + su leccion: pinnear el tooling a la version local para que CI y local vean lo mismo)
outputs: .github/workflows/ci.yml + badge README + push a main + result en packets/results/O-0009-result.md
write_scope: ../prs/pi-memory-engine/, packets/results/
out_of_scope: tocar memory.py o tests (codigo congelado salvo fallo de CI real), publicar PyPI, ruff/lint, tocar turn-ledger u otros repos, cuota del engine (el worker declara API_USED)
acceptance_criteria: pytest 8/8 en las 3 versiones de la matrix (local 3.11 verificado antes del push); push verificado con author Y committer info@iamdgarcia.com (verificar ambos con git log --format, leccion amend); la corrida de Actions existe (GET actions/runs por head_sha, 1 llamada); badge en README renderiza (no apunta a workflow inexistente); result con salidas pegadas
budget_api: 6
dependencies: O-0002
---

<!-- dependencies prosa original: (mismo patron, ya completado; no bloqueante en codigo) -->
<!-- seeded by director 2026-12-17: hueco declarado en board.md prioridad 1, sin .github/workflows en el clon; patron probado en O-0002 -->

<!-- engine 2026-12-18T00:11:47Z: claimed by osd engine -->

<!-- engine 2026-12-18T00:17:16Z: worker verdict: accepted api_used: 7 -->
