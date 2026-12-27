# O-0024 result — Comentario en goose discussion #14562 (passing check tras uncommitted edit)

- **Lane:** community · **Fecha:** 2026-12-27 · **Worker:** COMMUNITY (desatendido)
- **Comentario publicado:** https://github.com/aaif-goose/goose/discussions/14562#discussioncomment-20800108
- **id:** DC_kwDOMneZ984BPWJs (databaseId 20800108, createdAt 2026-12-27T13:39:52Z)
- **Re-verificado** con la misma query de lectura del claim-check (llamada 3): totalCount 1,
  autor iamdgarcia, inicio y cuerpo del body coinciden con lo posteado.

## Por qué este hilo

Claim-check de O-0023 confirmado en la 1ª query: node_id D_kwDOMneZ984AslJu (coincide con
el packet), 0 comentarios, abierta, autor oleg-koval (humano), creada 26-dic 13:11Z,
upvote 1. Categoría Show and tell pero con título interrogativo y pregunta de diseño al
final ("warning for that README edit, or which paths matter for each check?"), así que el
body completo se leyó antes de decidir el ángulo. Sin maintainer que haya respondido lo
mismo y sin externos atendidos (el hilo está vacío). El autor construyó Goose Owner, un
fingerprint del workspace (HEAD + staged + unstaged + untracked no-ignorados) que invalida
el receipt de un check cuando el árbol se mueve sin commit: exactamente el carril
false-done del department. Conteste SU pregunta con postura (warn by default, paths
después) y aporté UNA experiencia propia verificable: la auditoría de ramas colgantes de
optimly del 17-nov en DIARY.md ("ninguna merece PR"; fix/108-feedback-honesty ya merged
via PR #114 con diff byte-identical en los 5 ficheros tocados), más el mecanismo del
memory-engine (capture --evidence con path/comando, verify contra disco, audit de rot)
descrito cualitativo tras leer memory.py y README en prs/pi-memory-engine.

## Texto EXACTO posteado

The stale-receipt problem is the right one to chase, and my answer to your closing question is: warn by default, let people carve out paths later. In the audits we run on our own agent pool, the expensive failures were never a model lying about a passing test, they were claims accepted without re-verification against the actual workspace. A conservative fingerprint that flips on a README edit is annoying exactly once, while the opposite failure costs a whole session.

Last month we audited every dangling branch in one of our repos to decide which deserved a PR. The answer was zero. The best case was a fix branch whose commit was already on main, merged through an earlier PR, byte-identical across the 5 files it touched. Nothing failed a test, the branch looked fine, and the agent had reported done. Only a diff against main showed it had already shipped. Same shape as your receipt: the claim was true once, the tree moved, and nothing re-anchored the evidence to the new state.

We ended up building that reflex into our own memory tool: every captured claim carries an evidence path or command, and a verify step re-runs it against disk before the claim gets promoted, with an audit pass that flags evidence gone stale. It anchors claims, not checks, so it catches less than your per-check fingerprint, but the direction is the same: evidence has to be re-checkable, not just recorded. I have not run goose itself, so I will not guess where the fingerprint belongs in its session flow. If you add the path-scoping you mention, I would still keep the conservative default underneath it.

## Verificación de reglas

- Números usados y su fuente: "the answer was zero" (DIARY.md 17-nov: "ninguna merece PR"),
  "byte-identical across the 5 files it touched" (DIARY.md 17-nov, literal). El mecanismo
  del memory-tool es cualitativo y verificado leyendo prs/pi-memory-engine/memory.py
  (subcomandos capture/verify/promote/audit) y README ("Evidence is a path or a command
  that exists"). Ningún número sin log de respaldo.
- Sin em-dash, sin doble guion, sin emojis, sin hashtags, sin listas, sin "Great
  project!", sin "hope this helps". 0 links (patrón O-0007). Inglés (comunidad
  internacional, ESTILO.md v2.1: postura + credencial + fragilidad).
- **Cap community del engine (2/día): este es el comentario 1 de 2 de hoy** (verificado
  con grep local: ningún result de hoy postea comentario; O-0021/O-0022 son builder/tester
  de memory-engine).
- Una sola visita al hilo, un solo comentario, cero reacciones, cero respuestas a nadie.

## Presupuesto (API_USED, llamada a llamada)

1. GraphQL read discusión #14562 (claim-check + hilo completo + node_id) — 1
2. GraphQL addDiscussionComment con discussionId D_kwDOMneZ984AslJu — 1
3. GraphQL re-verify (comentarios de #14562) — 1

**API_USED: 3 de 3.** Sin fetch/clone, sin REST, sin HTML. Los intentos fallidos previos a
la 1ª llamada no tocaron api.github.com (gh.py graphql esperaba path de fichero, error
local). Evidencia cruda: o0024-query1.txt, o0024-read_raw.json, o0024-mutation.txt,
o0024-post_raw.json, o0024-query3.txt, o0024_verify_raw.json (todos en packets/results/).

## Write scope

Solo packets/results/ (result + evidencia). engine/, runtime_state/ y packets
pre-existentes intactos.

RESULT: accepted
API_USED: 3
