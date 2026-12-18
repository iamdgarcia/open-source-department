---
id: O-0010
title: Plugin livekit-plugins-boundary-interruption v0.1.0 (race-check + port del spike + repo publico)
lane: builder
status: submitted
objective: Ejecutar el proximo paso concreto del GO de O-0006: convertir el detector de frontera del spike en un paquete propio estilo plugin krisp y publicarlo como repo publico iamdgarcia/livekit-plugins-boundary-interruption (solo codigo, NO PyPI). Orden obligatorio: (1) race-check con 2 llamadas REST (search de repos + una verificacion del resultado mas prometedor) para confirmar que nadie ha publicado ya un InterruptionDetector de terceros con reglas de frontera sobre livekit-agents 1.9.x; si hay un tercero vivo con el mismo carril, parar, NO crear el repo y dejar el veredicto NO-GO razonado en el result. (2) Scaffold del paquete: livekit/plugins/boundary_interruption/ con __init__.py que exporta BoundaryInterruptionDetector, pyproject con pins livekit==1.2.1, livekit-protocol==2.0.1, livekit-api>=2.0.1 y local_inference>=0.3.0 (lecciones de packaging del O-0006). (3) Port del detector y del stream desde el spike (boundary_detector.py como semilla, sin reescribir la logica) mas la addition (a) del GO: emitir InterruptionMetrics via metrics_collected usando los campos de la dataclass en el clon 1.9.4. (4) Tests offline contra las clases reales 1.9.4 reusando vendor/ y conftest.py del spike: los 7 tests del spike verdes + al menos 1 nuevo que verifique la emision de metrics. (5) Crear el repo publico via API (relay) y push a main; commit con author y committer info@iamdgarcia.com (-c en el commit, leccion 1-dic); clean-room check antes del push.
inputs: hf/prs/livekit-agents-spike/ (boundary_detector.py, tests/test_boundary_detector.py 7 passed, conftest.py, pytest.ini, vendor/ con los wheels exactos de 1.9.4); hf/prs/livekit-agents/ (clon shallow tag livekit-agents@1.9.4 commit ff0d9a7: dataclass InterruptionMetrics, plugin krisp como plantilla de packaging, fichero inference/interruption.py); packets/results/O-0006-result.md (GO, pins, mapping de wiring, riesgos)
outputs: paquete local hf/prs/livekit-plugins-boundary-interruption/ (pyproject.toml + livekit/plugins/boundary_interruption/{__init__.py,interruption.py} + tests/ + README basico con uso en AgentSession) + repo publico iamdgarcia/livekit-plugins-boundary-interruption creado y pusheado a main + result en packets/results/O-0010-result.md
write_scope: ../prs/livekit-plugins-boundary-interruption/ (directorio nuevo), packets/results/
out_of_scope: refinar la regla con audio (energia/duracion del solape, packet futuro), publicar en PyPI, abrir issues/discussions/PRs upstream o comentarios en comunidades (lane community), CI del repo nuevo (patron O-0002 en packet futuro), tocar turn-ledger, pi-memory-engine, determinize, engine/, runtime_state/ o cualquier otro repo
acceptance_criteria: race-check documentado en el result con las 2 llamadas y el criterio de decision GO/NO-GO; pytest offline verde (7 del spike + >=1 nuevo de metrics) con la salida pegada en el result; import de livekit.plugins.boundary_interruption resuelve BoundaryInterruptionDetector contra el vendor 1.9.4; repo publico creado y verificado con 1 GET (full_name y private=false en la salida del result); git log --format="%an <%ae> | %cn <%ce>" en main muestra info@iamdgarcia.com en author Y committer; clean-room: 0 hits de las 4 cadenas prohibidas (constante CORP_RE en engine/osd_loop.py) en el arbol pusheado; result con API_USED real y veredicto
budget_api: 6
dependencies: O-0006
---

<!-- dependencies prosa original: (spike con GO, completado 17-dic) -->
<!-- seeded by director 2026-12-17: GO de O-0006 con next-step concreto; nadie ha tocado aun el carril; race-check barato primero -->

<!-- engine 2026-12-18T00:17:23Z: claimed by osd engine -->

<!-- engine 2026-12-18T00:23:36Z: worker verdict: accepted api_used: 8 -->
