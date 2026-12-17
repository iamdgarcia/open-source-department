---
id: O-0006
title: Spike del hook de custom interruption detectors de livekit-agents 1.9.4 (GO/NO-GO para port)
lane: builder
status: submitted
objective: livekit-agents 1.9.4 (publicada 16-dic, ayer) estrena un hook para enchufar detectores de interrupcion propios a AgentSession ("distinguish genuine interruptions from backchannels"). Hacer un spike: leer la interfaz real en el repo, escribir un detector minimo + test offline, y emitir veredicto GO/NO-GO para portear nuestro know-how (thinking-backchannel clasifica backchannel vs interrupcion real; turn-ledger registra barge-ins) al ecosistema livekit.
inputs: release notes 1.9.4 en packets/results/O-0001-result.md; clon shallow de livekit/agents en ../prs/livekit-agents (SIEMPRE subprocess timeout 100s, regla AGENTS); skills platform-github si hace falta re-verificar
outputs: packets/results/O-0006-result.md con (a) interfaz exacta citada (fichero + clase + metodo del clon), (b) detector minimo que corre offline con pytest, (c) veredicto GO/NO-GO con el proximo paso concreto
write_scope: ../prs/livekit-agents/, ../prs/livekit-agents-spike/, packets/results/
out_of_scope: PRs a livekit/agents, publicar paquete, tocar nuestros plugins de pipecat existentes, cuentas livekit cloud
acceptance_criteria: el veredicto cita fichero y clase exactos del clon (no de la release note); el detector minimo pasa pytest sin claves de API ni red; informe ejecutable en menos de 45 min de trabajo del builder
budget_api: 3
dependencies:
---

<!-- seeded by scout O-0001 2026-12-17: evidencia en packets/results/O-0001-result.md -->

<!-- engine 2026-12-17T07:03:06Z: claimed by osd engine -->

<!-- engine 2026-12-17T07:08:10Z: worker verdict: accepted api_used: 0 -->
