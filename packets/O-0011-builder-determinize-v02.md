---
id: O-0011
title: determinize v0.2.0 (CI + detector hanging_git + tag y release GitHub)
lane: builder
status: submitted
objective: El board marca prioridad 3 "determinize: upgrade a v0.2 (PyPI + CI + más detectores)" y el clon (verificado 18-dic, commit cfae924, remote iamdgarcia/determinize) no tiene .github/workflows, ni version, y solo 2 tests. Este packet ejecuta la parte desatendida de v0.2 en 3 pasos. (1) CI pytest con el patron ya probado de O-0002 en turn-ledger: workflow en matrix 3.10/3.11/3.12 + badge en el README. (2) Detector nuevo hanging_git en determinize.py (mismo patron que los 6 existentes dentro de detect()): contar llamadas bash con git de red sin timeout (fetch, clone, pull, ls-remote) que no esten ya envueltas en python subprocess con timeout; fix = flows/gitwrap.py, wrapper subprocess timeout=100. Evidencia del pain: AGENTS.md de la fabrica documenta 3 incidentes de git colgado en 2 dias y la regla permanente de envolver git en subprocess timeout, y la extension factory-guard existe por eso; es el flujo determinizable mas citado de nuestro propio harness. (3) Version 0.2.0 (__version__ en determinize.py + README) + push a main + tag v0.2.0 + GitHub release via relay con nota corta en ingles (estilo release note: sin em-dash, sin doble guion, numeros solo del README o de corridas locales reales, 1 link al repo). PyPI queda fuera del packet: requiere credencial y decision del PI.
inputs: clon ../prs/determinize (git pull con subprocess timeout 100s, regla AGENTS); determinize.py (detectores dentro de detect(), dataclasses Call/Flow, funcion waste(), estilo de fix/spec de los flows existentes); tests/test_determinize.py (2 tests, base de la fixture nueva); packets/results/O-0002-result.md (patron de workflow probado + leccion de pinnear el tooling a la version local); hf/AGENTS.md (evidencia de los incidentes git colgado para el body del release)
outputs: .github/workflows/ci.yml + badge README + detector hanging_git + flows/gitwrap.py + >=2 tests nuevos con fixture sintetica + __version__ 0.2.0 + push a main + tag v0.2.0 + GitHub release verificada + result en packets/results/O-0011-result.md
write_scope: ../prs/determinize/, packets/results/
out_of_scope: publicar en PyPI (decision PI de credenciales), refactor de los 6 detectores existentes, nuevos productos, tocar pi-memory-engine / turn-ledger / livekit-plugins-boundary-interruption, comentarios en comunidades (lane community), engine/ y runtime_state/
acceptance_criteria: pytest verde en local con PYTHONPATH al clon (leccion 4): los 2 tests existentes + >=2 nuevos que ejerciten hanging_git (uno positivo con comandos git de red, uno negativo con el mismo comando ya envuelto en subprocess timeout); corrida de CI verificada con 1 GET actions/runs por head_sha; release v0.2.0 verificada con 1 GET (tag_name y html_url pegados en el result); git log --format="%an <%ae> | %cn <%ce>" muestra info@iamdgarcia.com en author Y committer; clean-room del engine en 0 hits sobre el arbol pusheado (las 4 cadenas prohibidas estan en CORP_RE de engine/osd_loop.py; NO escribirlas literales en ningun fichero del repo: el checker grepea tambien los packets, causa del validate=fail del director anterior con O-0010); cualquier numero en el release sale del README o de una corrida local real pegada en el result (nada inventado); result con API_USED real y veredicto
budget_api: 4
dependencies: O-0002
---

<!-- seeded by director 2026-12-18: board prioridad 3 sin cubrir por los packets en vuelo (O-0008 turn-ledger, O-0009 memory-engine CI, O-0010 livekit plugin); deps en formato id puro para que deps_satisfied las resuelva -->

<!-- engine 2026-12-17T23:29:17Z: claimed by osd engine -->

<!-- engine 2026-12-17T23:34:10Z: worker verdict: accepted api_used: 4 -->
