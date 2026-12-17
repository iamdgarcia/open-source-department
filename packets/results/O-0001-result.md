# O-0001 result: Recon diario de watchlist + siembra de packets (2026-12-17)

Scout, read-only. 4 llamadas api.github.com (presupuesto 8): 1 GraphQL malformado
(comillas internas sin escapar, 400), 1 GraphQL batched watchlist completa,
1 GraphQL claim-check (5 issues + 2 discussions), 1 GraphQL frescura (tjs#1589
+ goose#5285). Scratch en $TEMP. Sin escrituras fuera de packets/.

## 1. Releases (deltas de producto)

| repo | release | fecha | señal |
|---|---|---|---|
| livekit/agents | 1.9.4 | 16-dic (AYER) | **Custom interruption detectors**: hook para enchufar detectores propios a AgentSession, "distinguish genuine interruptions from backchannels", ejemplo con krisp.TurnDetector() + krisp.InterruptionDetector(). Territorio exacto de thinking-backchannel/turn-ledger. |
| pipecat-ai/pipecat | v1.18.0 | 5-dic | expand_percentages() en VoiceFormatter (lectura de decimales en porcentajes). Sin refs nuestras. |
| google-gemini/gemini-cli | v0.74.0 | 15-dic | fixes varios, nada de nuestro carril. |
| block/goose | v1.63.0 | 10-dic | subdirectory hints para prompt cache. |
| huggingface/transformers.js | 4.3.2 | 28-oct | estable, sin delta. |

## 2. Candidatos GFI / issues (claim-check incluido)

### Descartados con evidencia

- **gemini-cli #22092** (Allow agents to call agents, help wanted, 33c): ASSIGNADO a
  pranjal2410719 (10-dic), bot rechaza dibs nuevos (Jinx-08 rechazado 16-dic), 4 PRs
  xref (2 open: #28738, 1 open; #30409 draft cerrado). NO LIBRE.
- **gemini-cli #17448** (context overflow, 45c): assignee Hariharanpugazh con PR #29822
  abierta + #30109 (paolo-perrone) + #19638/#24155. Hilo con 2+ candidatos en marcha.
  Dato util: el comentario de tonydzi (30-nov) tipo "measurement, not a fix" fue
  aceptado por el assignee: los comentarios con mediciones si tienen sitio, pero el
  hilo esta saturado. NO LIBRE.
- **gemini-cli #21165** (manual skills, 54c): assignee Hariharanpugazh, 7+ PRs xref
  (#29546, #29818, #29952, #30104, #30133, #30535...). Muy concurrido. NO LIBRE.
- **transformers.js #171** (Svelte guide, help wanted + GFI, sin assignee): NO LIBRE
  en la practica: PR #1589 abierta por mvanhorn, upd 24-nov (23d), reviewDecision
  CHANGES_REQUESTED y el autor sigue empujando (ultimo commit 24-nov: tutorial
  cambiado a streaming chat con LFM2.5-350M-ONNX). Ademas A7reus pidio hacerlo el
  9-nov. Dos candidatos en vuelo. Nota: qgallouedec marco en julio que mvanhorn abre
  PRs masivas generadas por IA: el repo esta sensible al slop, no competir ahi.
- **pipecat #2811** (outbound WhatsApp, help wanted): markbackman (maintainer) lo tiene
  a baja prioridad (20-mar: "WhatsApp restricts outbound business calling in the US"),
  PR #4451 abierta por rahulsolanki001 desde meses. No libre y fuera de nuestro carril.
- **pipecat #1015** (WordTTSService Polly): ultima actividad 28-oct, 7+ semanas fria.
  Fuera de criterio.
- **transformers.js #633 / #425**: muertos desde 2024.
- **goose #5285** (Project Health): dashboard automatico de angiejones (bot), no es
  hilo humano. Dato lateral util: 450 de 453 issues abiertos SIN labels, el triaje de
  goose esta saturado; los GFI ahi no existen como carril.

### Sembrados como packets

1. **O-0006 (builder)**: spike del hook de custom interruption detectors de livekit-agents
   1.9.4, GO/NO-GO para port. Evidencia: release de AYER con hook nuevo y sin terceros
   visibles encima (release 1 dia, riesgo de carrera anotado en el packet: re-verificar
   antes de construir).
2. **O-0007 (community)**: comentario en goose discussion #14293 ("An independent
   false-done leaderboard: would goose want a row?") de Mattbusel, creada 16-dic, 0
   comentarios, abierta, humana (no bot), sin dibs posibles. Encaje: nosotros corremos
   The Learning Curve y auditamos false-done en optimly.
3. **O-0008 (builder)**: ejemplo ejecutable de pipecat-turn-ledger (hueco declarado en
   board prioridad 2; verificado en el clon: no hay examples/ ni seccion Example en el
   README; los fakes de tests/conftest.py ya permiten demo offline con FakeClock+Sink).

## 3. Discussions revisadas

- gemini-cli: 754 discussions. Top actualizadas son self-promo (#30874, #30868) o
  moderation-heavy (#20632 bans). Nada accionable nuevo; nuestro hilo #30559 sigue
  sin respuesta de danielneuron (24 dias al 17-dic).
- goose: 371 discussions. #14293 es la unica en nuestro carril (sembrada como O-0007).
- pipecat/livekit/transformers.js: discussions desactivadas (0).

## 4. Notas de criterio

- El pool "help wanted" de gemini-cli es una granja de assigns (bot /assign con
  expiracion de 7 dias, varios usuarios rotando): para NUESTRO lane community el valor
  no esta en reclamar esas issues sino en comentarios con medicion propia (patron
  tonydzi aceptado por assignees).
- livekit 1.9.4 es la senal del dia para productos: el hook de interruption detectors
  abre carril de plugin tercero donde ya tenemos tecnologia (backchannel vs
  interrupcion real) y metricas (ledger). Accion en O-0006.

## 5. Contabilidad

- API_USED: 4 de 8. Sin fetch/clone. Sin escrituras fuera de packets/.
