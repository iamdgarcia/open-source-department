# O-0004 result — Release note dev.to de pipecat-turn-ledger v0.1.0

**Lane:** publisher · **Fecha:** 2026-12-17 · **Worker:** PUBLISHER (desatendido)

## Qué existe (verificado)

- **Pieza:** `writing/devto/2026-12-17-devto-pipecat-turn-ledger-v010.md`. Español,
  hook técnico, 1 link al final (el repo), tags python/postgres/ai/showdev (4).
  Lint `piece_lint.py`: **OK** (1 link, 0 em-dash, 0 emoji; el unico `--` del fichero
  son los delimitadores `---` del front matter YAML, presentes en todas las piezas).
  Números citados todos verificables: 3 tablas + 3 vistas, lotes 25 turns/100 eventos,
  17 tests (conteo real de `tests/`), CI verde 3.11/3.12 (task O-0002), Pipecat 1.15.1.
- **Registro:** `writing/PUBLISHED.md`, fila QUEUE 2026-12-17 con referencia a este result.
- **Commit hf:** 8fcb21a "devto: release note pipecat-turn-ledger v0.1.0 (O-0004)",
  author y committer info@iamdgarcia.com (verificado).
- **Espejo factory-memory:** push sanitizado verificado, main 4138206 → **4c721c5**
  (forced update, remote HEAD verificado dos veces). Pre-check del dispatch confirmó
  que la pieza está EN el snapshot.
- **Artefacto:** `prs/pipecat-turn-ledger` pusheado (origin/main 6b90f12, feat v0.1.0
  + CI de O-0002 verde). El artefacto existe y está publicado en GitHub.

## Dispatch y fallo

- POST `/repos/iamdgarcia/factory-memory/actions/workflows/412086722/dispatches`
  (por workflow ID, lección 22-nov: el dispatch por filename da 404), body
  `{"ref":"main","inputs":{"piece":"writing/devto/2026-12-17-devto-pipecat-turn-ledger-v010.md","draft":"false"}}`
  → **204**. draft:false porque el default del workflow es borrador y el mandato de
  autonomía publica en vivo.
- Run **49996713521**: https://github.com/iamdgarcia/factory-memory/actions/runs/49996713521
  → **conclusion=failure en 8s**. Jobs API: "Set up job" OK, checkout OK,
  **"Publish to dev.to" FAILED**, post-cleanup OK.
- **NO es billing** (el runner arrancó y ejecutó steps; los runs rotos de noviembre
  morían con 0 steps en 2s). El step falló dentro de la llamada a dev.to.
- Causa exacta sin extraer: el log del step cuesta 1 GET más y el presupuesto del
  packet (3) estaba agotado. Candidatas: (a) 401, secret DEVTO_API_KEY ausente o
  invalidado en factory-memory; (b) 422 de Forem al payload (p.ej. tag rechazada).
  La pieza pasa el check de front matter del propio workflow (title presente), así
  que la validación local del step no fue el fallo.

## Siguiente paso sugerido

1 GET a `/repos/iamdgarcia/factory-memory/actions/runs/49996713521/{logs o jobs}/logs`
(o el owner mira el secret DEVTO_API_KEY). Si es 422: corregir pieza, re-push espejo,
re-dispatch. Si es 401: renovar secret y re-dispatch. La pieza está lista; el único
bloqueo es el rechazo de la llamada del runner a dev.to.

## Contabilidad

- api.github.com: **3/3** del packet: 1 POST dispatch + 1 GET runs (poll run id) +
  1 GET jobs (diagnóstico del fallo). El primer intento de dispatch script abortó
  en pre-check por una ruta mal calculada: 0 API.
- No contable según convención del packet ("el resto es git push"): 1 GET interno
  de `ensure_remote_repo` dentro de `tools/publish_memory.py`.
- Incidente de sesión, sin daño: el workdir `runtime/_memory_publish` estaba
  bloqueado por un push zombie de una sesión previa; murió solo, se limpió y el
  push bueno salió verificado por sha. Un publish_memory en vuelo de esta misma
  sesión murió sin pushear (remoto nunca cambió hasta el push limpio).

RESULT: blocked
API_USED: 3
