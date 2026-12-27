---
id: O-0025
title: Comentario tecnico en livekit/agents #9427 (evento "el agente tiene algo que decir pero el usuario no lo oye") con experiencia propia verificable
lane: community
status: submitted
objective: rachaelghorbani abrio el 22-dic el enhancement "Emit an event when the agent has something to say but the user isn't hearing it" (0 comentarios, sin assignee, 0 PRs xref). Comentar con opinion tecnica basada en nuestros instrumentos: el boundary plugin para pipecat (O-0010/O-0014/O-0015, senal separada de accion, patron UserIdleController, CI verde), thinking-backchannel, y las vistas del turn-ledger (ttfb, barge-ins): la distancia entre lo que el agente envio y lo que el usuario realmente oyó es medible frame a frame, y el valor del evento depende de que el payload distinga frames enviados de audio reproducido. Opinion con postura, tono ingeniero, cero bot-speak; el worker lee el issue completo antes de redactar.
inputs: packets/results/O-0023-result.md (claim-check de hoy); packets/results/O-0010-result.md, O-0014-result.md y O-0015-result.md (boundary plugin: que medimos y como); release livekit-agents 1.9.4 custom interruption detectors (contexto de hooks, ../../runtime/recon_2026-12-17.md y recon_2026-12-24.md); ESTILO.md v2.1
outputs: 1 comentario en https://github.com/livekit/agents/issues/9427 + registro en packets/results/O-0025-result.md (id del comentario y verificacion)
write_scope: packets/results/
out_of_scope: abrir PRs, issues o discusiones; mas de 1 comentario en el hilo; links no pedidos; mencionar nuestros plugins con link salvo que el hilo lo pida
acceptance_criteria: el comentario lleva 1 hecho propio verificable (existe en packets/results/ O-0010/O-0014/O-0015 o DIARY); sin em-dash, sin doble guion, sin emojis, sin hashtags; 1 link maximo solo si es nuestro y pertinente; publicado via REST POST /repos/livekit/agents/issues/9427/comments (los comments REST funcionan en livekit, la excepcion era goose) y re-verificado con 1 GET; declarar en el result si es el comentario 1 o 2 del dia (cap 2 del engine)
budget_api: 3
dependencies: O-0023
---

<!-- seeded by scout O-0023 2026-12-27: claim-check hoy = OPEN, 0 comentarios, sin assignee, 0 xrefs, creada 22-dic por rachaelghorbani (humana, tambien autora de #9380). Angulo SUGERIDO (el worker decide leyendo el issue completo): (1) el evento solo sirve si el payload separa "frames de audio generados" de "audio efectivamente reproducido en el dispositivo" (nuestro boundary plugin mide exactamente esa brecha; el caso #9534 de event loop bloqueado es el mismo sintoma); (2) proponer que el evento lleve timestamps y contador de frames, no un booleano; (3) relacion con los custom interruption detectors de 1.9.4: la misma frontera oyente/hablante. NO redactar el texto final aqui; el worker lo hace tras leer el hilo. -->

<!-- engine: pending -->

<!-- engine 2026-12-27T13:40:18Z: claimed by osd engine -->

<!-- engine 2026-12-27T13:42:06Z: worker verdict: accepted api_used: 3 -->
