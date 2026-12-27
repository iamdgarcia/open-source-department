# O-0048 result — Diagnóstico del run 52123234354 + desenlace de la release note pipecat-turn-ledger v0.1.0

**Lane:** publisher · **Packet:** O-0048 (re-issue del zombie O-0047) · **Fecha:** 2026-12-27 · **Worker:** PUBLISHER (desatendido)

## La línea de fallo, citada VERBATIM (no sale de un job log: no existe)

El run 2 (52123234354, run_number 17, event workflow_dispatch, intento 1, 14:31:36Z → 14:31:51Z, head_sha **795aed9** = nuestro árbol espejado correcto) no tiene job log. GitHub solo conservó UNA línea de fallo, en la annotation del check-run del job 161172748273 (step: ninguno registrado):

```
The job was not started because recent account payments have failed or your spending limit needs to be increased. Please check the 'Billing & plans' section in your settings
```

## Clasificación declarada: NI 401 NI 422 → BILLING (otra-causa no auto-reparable por el lane)

Evidencia completa, llamada a llamada:

1. **GET /runs/52123234354/jobs → 200** (1ª llamada): job 161172748273 `publish`, conclusion=failure, **`steps: []`**, duración 8s (14:31:42 → 14:31:50). El run fue creado contra head_sha 795aed95bddcddd4b84d6597205a3c6116323511, exactamente el espejo verificado en preflight.
2. **GET /jobs/161172748273/logs → 302** (2ª y 3ª llamadas, la 3ª como reintento): ambos fetch firmados a `productionresultssa4.blob.core.windows.net` devolvieron **404**. En el 3er intento se capturó el body XML de Azure: `<Error><Code>BlobNotFound</Code><Message>The specified blob does not exist. ...` — la SAS era válida (fallo de autenticación daría 403 AuthenticationFailed; fue 404 BlobNotFound) y la URL estaba limpia (507 chars, 0 whitespace). **El blob del log nunca se subió** porque el job nunca arrancó.
3. **GET /runs/52123234354 → 200** (5ª llamada): conclusion=failure, run_attempt 1, **`logs_expired_at: null`** (nunca hubo logs con retención), 15s de vida total.
4. **GET /check-runs/161172748273/annotations → 200** (6ª llamada): 1 annotation, level=failure, con la línea verbatim de arriba.

Esto CORRIGE a O-0028, que descartó billing por inferencia ("el run no murió en 0 steps"): O-0028 nunca hizo el GET de jobs del run 2 (el runs-list no trae steps); el GET de jobs muestra **exactamente el patrón 0-steps = billing** documentado en la casa (25-nov "check schema 0-steps = billing leido antes de decidir"; 19-nov "publish BLOQUEADO por billing Actions en factory-memory también, accion owner"; 13-nov "CI muerto = facturación GitHub acción owner"). El 17-dic la Action sí ejecutó steps (run 1, FileNotFoundError de la pieza ausente): el bloqueo billing es intermitente, volvió después del reset de ciclo.

## Rama ejecutada: needs-PI (branch "otra" no auto-reparable)

- Ni 401 (la key no fue tocada; el job nunca arrancó) ni 422 (Forem nunca vio el payload).
- La causa (billing de GitHub Actions) NO es auto-reparable con las reglas del lane: es acción del owner de la cuenta. Re-dispatch con billing bloqueado es llamada quemada y está prohibido sin causa fijable: **0 re-dispatches hechos**.
- Pieza: **sin cambios** (ningún mensaje pidió corrección; lint OK re-ejecutado en preflight: 1 link, 0 em-dash, 0 emoji). Espejo: **sin cambios** (remote HEAD 795aed95... verificado por ls-remote en preflight, 0 API).

## Instrucción exacta para el PI

1. Arreglar el bloqueo de Actions en GitHub: Settings → **Billing & plans** de la cuenta iamdgarcia (método de pago / spending limit, el mensaje de la annotation lo pide textualmente). Es el mismo bloqueo de noviembre, documentado en DIARY 13/16/19/25-nov.
2. Con billing desbloqueado, re-dispatch del workflow **por ID 412086722** (NUNCA por filename, 404 del 22-nov), ref `main`, inputs exactos de O-0028: `{"piece":"writing/devto/2026-12-17-devto-pipecat-turn-ledger-v010.md","draft":"false"}`. La pieza ya está en el espejo 795aed95 (verificado hoy por ls-remote y por el head_sha del propio run 2), lint OK. Plantilla: `packets/results/O-0028-dispatch.py`.
3. Si el run nuevo acaba success: extraer la URL del artículo del job-log (route `/jobs/{id}/logs`) y actualizar la fila de PUBLISHED.md. NO hace falta re-lint ni re-espejo: nada cambió.

## Guard anti-duplicado (criterio 1)

O-0047 sigue `status: ready` (zombie muerto, nunca reclamado) y `packets/results/O-0047-result.md` NO existe: O-0048 ejecutó. Preflight 0 API: pieza existe y trackeada (`git ls-files`), lint OK, ls-remote del espejo registrado (main = 795aed95bddcddd4b84d6597205a3c6116323511).

## Contabilidad API (api.github.com, llamada a llamada) — budget 6/6

1. GET /repos/iamdgarcia/factory-memory/actions/runs/52123234354/jobs → 200 (job 161172748273, steps [])
2. GET /repos/iamdgarcia/factory-memory/actions/jobs/161172748273/logs → 302; fetch firmado Azure → 404
3. GET .../jobs/161172748273/logs (reintento, regla del packet) → 302; fetch firmado → 404
4. GET .../jobs/161172748273/logs (con captura del body XML) → 302; fetch firmado → 404 **BlobNotFound**
5. GET /repos/iamdgarcia/factory-memory/actions/runs/52123234354 → 200 (logs_expired_at null)
6. GET /repos/iamdgarcia/factory-memory/check-runs/161172748273/annotations → 200 (la línea verbatim)

No facturables y declarados: 3 fetches firmados a Azure blob (no son api.github.com, convención O-0028), 1 `git ls-remote` del espejo (git protocol github.com), `git credential fill` local. Dispatch: 0 (no procedía).

## Estado final

- Pieza: writing/devto/2026-12-17-devto-pipecat-turn-ledger-v010.md SIN CAMBIOS (lint OK).
- Espejo factory-memory: main 795aed95 SIN CAMBIOS.
- PUBLISHED.md: única fila de esta pieza actualizada (diagnóstico del run 2 + puntero a este result), cero filas nuevas.
- Scratch: runtime/o0048_* del OSD borrado y verificado. engine/ y runtime_state/ sin tocar.
- Bugs del engine (reporte, del seed): O-0047/O-0039/O-0040 zombie por `dependencies:` con prosa (parse_packet parte por [,\s]+); la pieza ya documenta la regla de la casa para packets futuros (dependencies solo ids separados por coma/espacio).

RESULT: needs-PI
API_USED: 6
