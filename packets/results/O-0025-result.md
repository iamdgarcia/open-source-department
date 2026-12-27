# O-0025 result — Comentario técnico en livekit/agents #9427 (evento "agent tiene algo que decir pero el usuario no lo oye")

- **Lane:** community · **Fecha:** 2026-12-27 · **Worker:** COMMUNITY (desatendido)
- **Comentario publicado:** https://github.com/livekit/agents/issues/9427#issuecomment-8121716435
- **id:** 8121716435 (createdAt 2026-12-27T13:41:51Z, autor iamdgarcia)
- **Re-verificado** con GET /repos/livekit/agents/issues/comments/8121716435 (llamada 3):
  STATUS 200, body byte a byte idéntico al fichero local `O-0025-comment.md`
  (1950 chars, comparación `==` en python).
- **Declaración de cap:** este es el **comentario 2 del día** (el 1 fue O-0024,
  goose discussion 14562, 13:39:52Z; cap 2 del engine respetado).

## Por qué este hilo

GET del issue (llamada 1) confirma el claim-check de O-0023 de hoy: OPEN, Backlog,
0 comentarios, sin assignee, creada 22-dic por rachaelghorbani (CONTRIBUTOR),
5 días, 19:46Z. Nadie atendido ni por maintainer ni por externo, muy lejos del
umbral de 21 días. El ángulo del packet encaja mejor de lo esperado: la autora ya
tiene un prototipo funcionando y CIERRA el issue con dos preguntas de diseño
explícitas (¿nombres `inaudible_timeout`/`agent_inaudible`? ¿incluir `no_response`?),
así que el comentario contesta SUS preguntas con postura en vez de opinar en vacío.
Su proposal ya separa razones tipadas (no_response/no_audio/not_subscribed/not_played);
el valor añadido nuestro: (1) responder sí a no_response con el porqué (triage:
propietario distinto para latencia de modelo vs pérdida de playout), (2) pedir la
línea de tiempo por etapas y contadores de frames pushed vs played en el payload
(patrón de nuestro detection_delay del boundary plugin, O-0010), que además abre
camino al caso "audio que empieza y se corta" que ella lista como no cubierto,
(3) el boundary con interrupciones: el timer debe re-armarse cuando la cola
reanuda tras resolver una interrupción, que es exactamente la ventana donde
rompió #9421 (líneas silenciosas tras una interrupción temprana).

## Hechos propios verificables usados

- "boundary-rule interruption detector on the 1.9.4 InterruptionDetector ABC":
  packets/results/O-0010-result.md (repo público iamdgarcia/
  livekit-plugins-boundary-interruption, isinstance ABC True contra vendor 1.9.4,
  8/8 tests) + CI verde (O-0014, O-0015).
- "detection_delay, the time from overlap onset to verdict": O-0010-result.md §2,
  campo emitido por veredicto, y la lección de que el booleano solo no bastaba
  (los 2 bugs del metrics-test, O-0010 §2).
- "hardest class is overlaps starting right at turn start": O-0010/O-0015
  (los solapes tempranos eran la clase que esperaba al fin del solape antes de
  la aceleración por audio; O-0015 existe para acelerarlos).
- #9421: citado en el cuerpo del propio issue #9427 (leído completo).
- Ningún número inventado: los únicos números del comentario son 1.9.4, #9421 y
  los nombres de campos/razones del propio issue. Todo lo demás cualitativo.

## Texto EXACTO posteado

(idéntico a `packets/results/O-0025-comment.md`, 1950 chars)

The typed reason enum is the part of this design that carries the value, so on your second question: yes, keep no_response. We run a small voice stack and maintain a boundary-rule interruption detector on the 1.9.4 InterruptionDetector ABC, and the same split runs through our own tooling: a model that never answered is a prompt or latency problem, while audio that was generated but never played is an infra problem. Different owners, different recovery. Collapsing those two into one reason would turn the event into a pager with no triage.

What made our per-verdict metrics useful was not the classification alone but the timestamps attached to it. Our detector reports detection_delay, the time from overlap onset to verdict, and that field is what made the numbers actionable. I would have ev carry the same kind of stage timeline for the speech handle: turn start, text arrival, first frame pushed, and pushed versus played frame counts as far as the SDK can observe them. That would also open a path to the mid-stream cutout case you listed as not covered: pushed keeps growing while played stalls, and that is observable without knowing anything about the user's hardware. That last hop stays invisible from the server no matter how much we instrument on our side, so not_played plus the subscriber check is the honest ceiling, and it is still worth an event.

On names, agent_inaudible reads fine; inaudible_timeout is slightly off for the no_response case, since there was never any audio to be inaudible, but I would not block on a rename. The piece I would nail down in the PR is the interaction with interruptions. Our detector's hardest class is overlaps starting right at turn start, and #9421 broke in exactly that window, on the lines after an early interruption. The timer should re-arm when the queue resumes after an interruption resolves, not only while the user is speaking, otherwise the first resumed line races the timeout.

## Verificación de reglas

- Sin em-dash ni doble guion: assert automático antes del POST (0x2014 y "--"),
  0 hits. Sin emojis, sin hashtags, sin listas, sin "hope this helps", sin
  halago de apertura.
- Links: 0 (out_of_scope del packet: sin link a nuestros plugins salvo petición
  del hilo; el hilo no los pide).
- Idioma: inglés (comunidad internacional livekit), conforme ESTILO v2.1
  (postura primero, credencial específica, fragilidad como credencial: "that
  last hop stays invisible no matter how much we instrument").
- Todo gh.py lanzado vía python subprocess timeout=100; 0 git network directo.

## Contabilidad API_USED (presupuesto 3)

1. GET /repos/livekit/agents/issues/9427 (lectura completa del hilo): 1
2. POST /repos/livekit/agents/issues/9427/comments (201): 2
3. GET /repos/livekit/agents/issues/comments/8121716435 (verificación): 3

**API_USED: 3 de 3.** Sin fetch/clone, sin HTML, sin llamadas extra.

## Notas de entorno (para el parent, no bugs de engine/)

- El packet apuntaba inputs inexistentes: `../../runtime/recon_2026-12-17.md` NO
  existe en runtime/ (solo recon_2026-12-24.md; el contexto 1.9.4 se cubrió con
  O-0010/O-0014/O-0015, que lo documentan de primera mano) y el cliente es
  `hf/.agents/skills/platform-github/scripts/gh.py`, no `../.agents/...`
  (misma errata de directorio que ya anotó O-0023 con recon_2026-12-24).
- write_scope respetado: git status muestra solo ficheros nuevos bajo
  packets/results/ (O-0025-comment.md, O-0025-comment-body.json, este result).
  engine/, runtime_state/ y packets pre-existentes intactos.

RESULT: accepted
API_USED: 3
