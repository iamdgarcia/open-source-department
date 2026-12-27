# O-0028 result — Diagnóstico del run 49996713521 + release note pipecat-turn-ledger v0.1.0

**Lane:** publisher · **Fecha:** 2026-12-27 · **Worker:** PUBLISHER (desatendido)

## Causa del fallo del run 49996713521 (citada del log, job 154113059574)

Ninguna de las dos candidatas de O-0004 (401 / 422). El step "Publish to dev.to"
falló con un Python traceback ANTES de llamar a dev.to:

```
2026-12-17T07:00:08.8586122Z python3 - <<'PY'
2026-12-17T07:00:09.0008169Z Traceback (most recent call last):
2026-12-17T07:00:09.0026630Z   File "<stdin>", line 7, in <module>
2026-12-17T07:00:09.0048291Z FileNotFoundError: [Errno 2] No such file or directory: 'writing/devto/2026-12-17-devto-pipecat-turn-ledger-v010.md'
2026-12-17T07:00:09.0277692Z ##[error]Process completed with exit code 1.
```

El checkout del run fue EXACTAMENTE 4c721c5 y ese árbol NO contenía la pieza:

```
2026-12-17T07:00:07.7617008Z [command]/usr/bin/git -c protocol.version=2 fetch ... +4c721c5ce162ce806b7e7826e558b7b5d8482079:refs/remotes/origin/main
2026-12-17T07:00:08.8267229Z 4c721c5ce162ce806b7e7826e558b7b5d8482079
```

El env del step prueba que el secret DEVTO_API_KEY SÍ está configurado en
factory-memory (`DEVTO_API_KEY: ***` en el bloque env) y que los inputs llegaron
bien (`PIECE: writing/devto/2026-12-17-devto-pipecat-turn-ledger-v010.md`,
`DRAFT: false`). Ni billing (el runner ejecutó steps), ni 401, ni 422: la pieza
no estaba en el snapshot espejado. El pre-check de O-0004 (`os.path.exists` sobre
el workdir) validaba un workdir, no el árbol pusheado. Hipótesis del mecanismo
(no verificable ya): esa mañana hubo publish_memory concurrentes (O-0004 lo
documenta: uno murió sin pushear, el workdir quedó lockeado); el 4c721c5 que
llegó al remoto era el árbol de un intento construido ANTES del commit hf
8fcb21a (06:54:46Z, 5 minutos antes del dispatch 07:00:00Z), cuando la pieza
aún no estaba trackeada.

## Fix aplicado y verificado (0 llamadas API)

- Re-lint de la pieza con piece_lint.py: **OK** (1 link, 0 em-dash, 0 emoji),
  pieza sin cambios, 3550 chars.
- `tools/publish_memory.py` re-ejecutado (mecanismo de la casa, sin clone):
  forced update del espejo `6aa11b4e` → **795aed95** (795aed95bddcddd4b84d6597205a3c6116323511),
  remote HEAD verificado por el propio tool, clean-room 0 hits.
- Verificado en el árbol pusheado: `git ls-files writing/devto/` lista la pieza
  y `os.path.exists` + 3550 chars OK en runtime/_memory_publish (snapshot 795aed95).
  La causa del run del 17-dic queda eliminada.

## Re-dispatch y segundo fallo (run 52123234354)

- POST dispatch por workflow ID 412086722, ref main, inputs
  `{"piece":"writing/devto/2026-12-17-devto-pipecat-turn-ledger-v010.md","draft":"false"}`
  → **204**, pre-check OK contra snapshot 795aed9 (pieza trackeada y presente).
- Run **52123234354** (creado 2026-12-27T14:31:36Z): **conclusion=failure** otra vez.
- La línea exacta de este segundo fallo NO se pudo extraer dentro de las reglas
  del packet, por tres bloqueos documentados:
  1. Presupuesto api.github.com agotado en 6/6 (ver contabilidad); el log del job
     exige 1-2 GET más.
  2. La URL firmada del ZIP de logs del run (route `/runs/{id}/logs`, 302 ya
     gastado) apunta a un host de Azure que el proxy Netskope rechaza con
     403 en el CONNECT (`Tunnel connection failed: 403 Forbidden`). El route por
     JOB (`/jobs/{id}/logs`) sí pasa por un host permitido, pero cuesta el GET
     de jobs primero.
  3. github.com HTML del run da 404 sin sesión web (repo privado) y el navegador
     local no tiene sesión de GitHub autenticada; dev.to está bloqueado por
     Netskope, así que tampoco puedo verificar si el artículo llegó a quedar live.
- Lo que SÍ se puede descartar del run 2: no es FileNotFoundError de nuevo (la
  pieza está en 795aed95, verificado en el árbol exacto pusheado) y no es
  billing (el run no murió en 0 steps en el patrón de noviembre; el dispatch
  llegó a crear el run completo). Restan como candidatas: 401 de dev.to (key
  presente pero invalidada) o 422 de Forem al payload, la misma disyuntiva de
  O-0004 ahora sí dentro del step tras el open().

## Por qué needs-PI y no otro ciclo

El packet manda: sin causa citada del log, re-dispatch ciego PROHIBIDO; y si el
presupuesto se agota en el 2º ciclo de diagnóstico, needs-PI honesto. Es lo que
pasa: el diagnóstico del run 2 exige 1 GET de jobs + 1 GET de job-log (o el
owner mirando el secret), fuera del budget 6. Con el log se decide en un minuto:
si dice `dev.to 401: ...` → renovar DEVTO_API_KEY en factory-memory y
re-dispatch; si dice `dev.to 422: ...` → corregir la pieza según el mensaje,
lint, re-espejar y re-dispatch. La pieza y el espejo están LISTOS; el único
bloqueo es leer esa línea.

## Estado final de los artefactos

- Pieza: writing/devto/2026-12-17-devto-pipecat-turn-ledger-v010.md (sin cambios,
  lint OK 2026-12-27, 3550 chars). NO corregida porque ningún mensaje de error
  pidió corrección (el run 2 no dejó mensaje legible).
- Espejo factory-memory: main 795aed95 con la pieza dentro (remote HEAD verificado).
- Fila en writing/PUBLISHED.md: sigue QUEUE, actualizada con los 2 run ids y el
  puntero a este result (única fila tocada, permiso del packet).
- Artículo dev.to: NO live confirmable (no hay link; no re-dispatch ciego).

## Contabilidad API (api.github.com, llamada a llamada)

1. GET /repos/iamdgarcia/factory-memory/actions/runs/49996713521/jobs → 200
2. GET /repos/iamdgarcia/factory-memory/actions/jobs/154113059574/logs → 302
   (el fetch firmado falló con 401 de Azure por reenvío del Bearer; reintento)
3. GET /repos/iamdgarcia/factory-memory/actions/jobs/154113059574/logs → 302 +
   fetch firmado OK (16.105 chars; aquí sale el FileNotFoundError citado)
4. POST /repos/iamdgarcia/factory-memory/actions/workflows/412086722/dispatches → 204
5. GET /repos/iamdgarcia/factory-memory/actions/runs?event=workflow_dispatch → 200
   (run 52123234354, conclusion failure)
6. GET /repos/iamdgarcia/factory-memory/actions/runs/52123234354/logs → 302 (el
   fetch firmado del ZIP fue bloqueado por Netskope 403; el GET api ya contó)

No facturables según convención del packet ("el resto es git push"): el GET
interno de ensure_remote_repo dentro de publish_memory.py (convención O-0004) y
los fetch firmados de Azure (no son api.github.com). No facturables y
declarados: 2 fetch HTML de github.com (404, repo privado sin sesión) y 2
aperturas de navegador (perfil público; run page 404 anónima). Lint, snapshot,
push y ls-remote del espejo: 0 API.

Limpieza: scratch del clon fallido runtime/_memory_publish_o0028 borrado; el
clon murió en timeout 100s (trampa conocida de fetch/clone en esta máquina) sin
dejar nada. engine/ y runtime_state/ sin tocar.

RESULT: needs-PI
API_USED: 6
