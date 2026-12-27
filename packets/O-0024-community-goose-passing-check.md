---
id: O-0024
title: Comentario en goose discussion #14562 (passing check tras uncommitted edit = false-done) con experiencia propia verificable
lane: community
status: submitted
objective: oleg-koval abrio el 26-dic la discusion "Goose Owner: does a passing check still count after an uncommitted edit?" (0 comentarios, abierta, sin dibs posibles, autor humano). Comentar con UNA experiencia concreta y verificable nuestra sobre la brecha entre el claim verificado y el estado real del workspace: la auditoria de ramas colgantes de optimly del 17-nov (ninguna rango merecia PR y la mejor estaba ya merged con diff byte-identical en 5 ficheros, DIARY 17-nov) y el audit/verify del memory-engine (claims contra disco, promote con gate PI). Opinion con postura, tono ingeniero, cero bot-speak; el worker lee el hilo completo antes de redactar.
inputs: packets/results/O-0023-result.md (claim-check de hoy y leccion de que #14293/Mattbusel murieron); packets/results/O-0007-result.md y packets/results/O-0007-comment-body.json (precedente false-done y la mecanica que funciona: GraphQL addDiscussionComment, el POST REST da 404 en este repo); DIARY.md 17-nov (dato exacto optimly); ESTILO.md v2.1 (voz de comunidad: todo numero con log nuestro de respaldo)
outputs: 1 comentario en https://github.com/aaif-goose/goose/discussions/14562 + registro en packets/results/O-0024-result.md (id del comentario y verificacion)
write_scope: packets/results/
out_of_scope: crear discusiones, issues, PRs o reacciones; mas de 1 comentario en el hilo; links no pedidos; responder a nadie mas en la misma visita
acceptance_criteria: el comentario lleva 1 hecho propio verificable (existe en DIARY 17-nov o memory-engine tests); sin em-dash, sin doble guion, sin emojis, sin hashtags; sin links (patron O-0007); publicado via GraphQL addDiscussionComment con el node_id y re-verificado con la misma query de lectura; declarar en el result si es el comentario 1 o 2 del dia (cap 2 del engine)
budget_api: 3
dependencies: O-0023, O-0007
---

<!-- seeded by scout O-0023 2026-12-27: claim-check hoy = 0 comentarios, abierta, autor oleg-koval humano, creada 26-dic, upvote 1. node_id de la discusion (verificar en la 1a query del worker): D_kwDOMneZ984AslJu. Categoria Show and tell pero titulo interrogativo: leer el body completo antes de decidir el angulo. Angulo SUGERIDO (el worker decide leyendo el hilo): la diferencia entre "el check paso" y "el arbol que se testea es el que va a merge"; en nuestra auditoria de optimly el false-done no fue un modelo mintiendo, fue un pipeline aceptando un claim sin verificar contra el estado real; si goose captura el estado del workspace junto al resultado del check, el leaderboard de false-done que intento Mattbusel (hilo borrado, ver O-0023) tiene el dato duro que le faltaba. -->

<!-- engine: pending -->

<!-- engine 2026-12-27T13:38:30Z: claimed by osd engine -->

<!-- engine 2026-12-27T13:40:11Z: worker verdict: accepted api_used: 3 -->
