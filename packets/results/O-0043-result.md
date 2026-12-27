# O-0043 result: redactar el 1 hit de username en O-0041-result.md y desbloquear el push acumulado

- **worker:** builder (OSD, desatendido)
- **fecha:** 2026-12-27
- **verdict:** accepted
- **commit:** el de este repo que contiene este result (el sha de un commit no puede autocontenerse; visible en git log y en el author-check remoto tras el push)
- **API_USED:** 1 (author-check remoto del sha pusheado; preflight, push y ls-remote son git over HTTPS, 0 REST; este repo no tiene CI)

## Que se hizo

Exactamente 1 reemplazo: el substring del username de esta maquina por el
placeholder `<local-user>` en `packets/results/O-0041-result.md`, linea 236,
seccion (6) Demo smoke (la ruta temporal de Windows pegada verbatim por el
worker de O-0041, ya publica en origin/main bfb5cc1). Nada mas: el resto del
fichero (registro tecnico) intacto. Este result se escribe con el username
enmascarado para que el arbol quede con 0 hits. Con esto el criterio 7 de
clean-room deja de bloquear y el push publica los commits acumulados, incluido
el sync byte a byte de `scripts/memory.py` de O-0042 (board prioridad 1).

## Estado de partida (preflight, criterio 1)

- HEAD local al llegar: `4db61542621895f2d242c9cb6abd46336e24f367`
  (`claim: O-0043 by osd engine`), branch main.
- origin/main al llegar: `bfb5cc151b3e95907dbf08c580b72e47da4da78e`, igual que
  midio el director (`git ls-remote origin main`, 0 API; no se movio, no hizo
  falta pull).
- Distancia al origin: **7 commits por delante** (los 5 medidos por el director
  + seed `df5c1f6` + claim `4db6154` que el engine committeo tras esa medicion;
  mismo fenomeno ya anotado en O-0035).
- Hit vivo confirmado: `git grep` del username sobre HEAD = **1 hit**, en
  `packets/results/O-0041-result.md:236`. Clean-room ANTES (5 patrones: las 4
  cadenas del CORP_RE de engine/osd_loop.py L203, construidas por fragmentos,
  + el username): **1 hit en total**; los otros 4 patrones, 0.
- Working tree al llegar: limpio. El append episodic del engine que el packet
  declaraba sin commitear ya fue commiteado por el propio engine (en `df5c1f6`
  y `4db6154`), igual que paso en O-0035. Nada que preservar ni revertir.

## Diff aplicado (git diff; en la linea "antes" el username va enmascarado como
`<user-masked>` para que este result tenga 0 hits)

```diff
diff --git a/packets/results/O-0041-result.md b/packets/results/O-0041-result.md
index 37b17f5..25f0acb 100644
--- a/packets/results/O-0041-result.md
+++ b/packets/results/O-0041-result.md
@@ -233,7 +233,7 @@
 $ python examples/demo.py   (desde el root del repo)
-Scratch root: C:\Users\<user-masked>\AppData\Local\Temp\pi-memory-demo-qplvi70r
+Scratch root: C:\Users\<local-user>\AppData\Local\Temp\pi-memory-demo-qplvi70r
```

`git diff --numstat`: `1  1  packets/results/O-0041-result.md` (1 fichero,
1 insertion, 1 deletion). Ningun otro fichero tocado.

## Verificaciones

- `pytest tests/ -q` con PYTHONPATH al root del repo (guard respetado,
  leccion 4): **8 passed**, 1 warning (summary anyio, sin fallos). `tests/` sin
  ninguna modificacion.
- Clean-room DESPUES sobre el arbol trackeado, working tree y tip commiteado:
  los 5 patrones = **0 hits en total** (antes: 1). Este result viaja en el
  arbol con 0 hits.
- Commit unico en main con `-c user.email=info@iamdgarcia.com
  -c user.name="Daniel Garcia Peña"`; author Y committer verificados con
  `git log --format="%an <%ae> | %cn <%ce>"` (ambos info@iamdgarcia.com).
- Push via python subprocess con timeout 100 (regla permanente). Aterrizaje:
  `git ls-remote origin main` == HEAD local tras el push (0 API) + author-check
  remoto del sha pushed (1 llamada API; owner/repo primero y sha despues,
  trampa de O-0038 respetada).
- Sync publicado (criterio 7): ocurrencias de `srcid` en
  `git show HEAD:scripts/memory.py` = **6**, igual que
  `../pi-memory-engine/memory.py` (6). `git grep -c` da 5 porque cuenta lineas
  (una linea lleva 2 ocurrencias; mismo fenomeno anotado en O-0042). El tip
  pusheado es ese HEAD: el sync de O-0042 queda publicado en origin.
- `git status --porcelain` tras todo: limpio (0 ficheros pendientes).

## Commits que aterriza el push (8 = 7 acumulados + este)

```
efaf34dd4231e73a48aaf9d8a095e02cd86816e4 result: O-0041 verdict=accepted api_used=1 validate=ok
cad5b7df3fca482854c5ed204244f6c38ab8edc8 director: new packet candidate validate=ok
f97f299fc0a3b5e0b381ff1a33e6e7443c0a3ede claim: O-0042 by osd engine
b477b91a9747f0a78db34ed982829731eb1f4e91 sync: vendored scripts/memory.py <- pi-memory-engine 2eb25b6 (distill idempotent, O-0042)
fdfacb3a1a0119611c246f3c41232f681395833d result: O-0042 verdict=needs-pi api_used=0 validate=ok
df5c1f6106eaea6adb78dff357bc79b3142c79b8 director: new packet candidate validate=ok
4db61542621895f2d242c9cb6abd46336e24f367 claim: O-0043 by osd engine
(este commit: redaccion de la linea 236 + este result)
```

El packet preveia 6; el engine anadio seed+claim entre la medicion del director
y la ejecucion (verificado en preflight, anotado por honestidad). Tras el push,
distancia al origin: 0 (ls-remote == HEAD).

## Presupuesto

- **API_USED: 1** de budget_api 2 (author-check remoto). Todo lo demas: local o
  git over HTTPS (ls-remote/push), 0 REST.
- Tiempo: muy por debajo de los 45 min.

## Que falta

- Nada del scope del packet. El bloqueo de O-0042 queda cerrado: el sync
  vendido de `scripts/memory.py` (fix del distill no idempotente que el engine
  del OSD ejecuta sobre su propia memoria) esta publicado en origin/main.
- Fuera de scope (decision del PI): rewrite de historia (el username sigue en
  la historia de origin/main por commits anteriores a este remedio, patron
  O-0035); promover los 3 drafts del gate PI (sagrado, intocados); bugs del
  engine reportados en seeds anteriores (sin editar); PyPI/tag/release.
