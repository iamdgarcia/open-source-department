# O-0042-result: sync wholesale de scripts/memory.py vendida con el fix de distill idempotente (O-0041)

- **worker:** builder (OSD, desatendido)
- **fecha:** 2026-12-27
- **verdict:** needs-PI (el sync esta completo y verificado en local; el push queda BLOQUEADO por el criterio 7 de clean-room: 1 hit del username de esta maquina pre-existente en el arbol, YA PUBLICO en origin; decision del PI requerida, ver ADDENDUM)
- **tip upstream registrado:** `2eb25b63f5f2b3c622361e358c4f659befee9210` en main de iamdgarcia/pi-memory-engine (el fix de O-0041)
- **commit:** el de este repo que contiene este result (sha anotado en el addendum post-push; el sha de un commit no puede autocontenerse)
- **API_USED:** 1 (author-check remoto; ver addendum). Cero logica nueva: reemplazo byte a byte.

## Preflight (criterio 1)

Ambos repos via python subprocess timeout 100, 0 API:

```
git -C pi-memory-engine pull --ff-only     -> 0  "Already up to date."
git -C pi-memory-engine ls-remote origin main -> 2eb25b63f5f2b3c622361e358c4f659befee9210 (== HEAD local)
git -C open-source-department pull --ff-only  -> 0  "Already up to date."
git -C open-source-department ls-remote origin main -> bfb5cc151b3e95907dbf08c580b72e47da4da78e
```

Distancia local-vs-origin del OSD al llegar: HEAD f97f299, origin/main bfb5cc1,
`git rev-list origin/main..HEAD --count` = **3** (f97f299 claim, cad5b7d director packet,
efaf34d result O-0041; todos ancestros nuestros que el push arrastra). No se pusheo
hasta el criterio 8. Working tree al llegar: limpio.

## Gate de dependencia (criterio 2)

```
grep -c srcid ../pi-memory-engine/memory.py -> 5 lineas; ocurrencias exactas: 6
  (el director midio 6: grep -c cuenta lineas, una linea lleva 2 ocurrencias; el gate es > 0 y pasa)
PYTHONPATH="src;." python -m pytest tests/ -q -p no:cacheprovider   (desde el root upstream)
-> 22 passed, 1 warning in 2.05s
```

Si el gate hubiera dado srcid == 0: RESULT needs-PI con 0 cambios. No fue el caso.

## Identidad byte a byte (criterios 3-4)

| | ANTES (vendida pre-sync) | UPSTREAM post-pull | DESPUES (vendida) |
|---|---|---|---|
| bytes | 17055 | 17596 | 17596 |
| sha256 | 1a7e4093d558e907... | 18b6c16f6eaf6864... | 18b6c16f6eaf6864... |
| srcid | 0 | 6 occ / 5 lineas | 6 occ / 5 lineas |

```
git hash-object upstream  -> 448f67fd619fb0939e47b3129d06abd38b0afa1c
git hash-object vendida   -> 448f67fd619fb0939e47b3129d06abd38b0afa1c  (identico)
git diff --no-index upstream scripts/memory.py -> exit 0
```

Reemplazo wholesale: `shutil.copyfile(upstream, scripts/memory.py)`. Cero
customizaciones, cero cabeceras anadidas.

## Probe RED con la copia vendida pre-sync (criterio 3)

Scratch: `runtime/scratch-o0042/` (permitido por write_scope), CLI real
(`python scripts/memory.py --root <scratch> --json ...`), 0 API. Script
`probe_o0042.py` (borrado con el scratch al acabar). Salidas verbatim:

```
### init
created runtime\scratch-o0042\red\semantic\MEMORY.md
created runtime\scratch-o0042\red\episodic
created runtime\scratch-o0042\red\procedural\rules
created runtime\scratch-o0042\red\drafts
created runtime\scratch-o0042\red\procedural\rules\000-example-rule.md
### 2 captures (--evidence)
{"id": "e1706c", "file": "runtime\\scratch-o0042\\red\\episodic\\2026-12-27.md"}
{"id": "eb0ce3", "file": "runtime\\scratch-o0042\\red\\episodic\\2026-12-27.md"}
### distill 1 --days 1 (expect 2 drafts)
[{"id": "0086be", "target": "semantic", "path": "runtime\\scratch-o0042\\red\\drafts\\0086be.md"},
 {"id": "b48992", "target": "procedural", "path": "runtime\\scratch-o0042\\red\\drafts\\b48992.md"}]
  [OK] distill1 len: got=2 want=2
### drafts dir after distill 1: ['0086be.md', 'b48992.md']
### distill 2 --days 1 (RED bug alive: expect 2 MORE drafts with new ids)
[{"id": "04f373", "target": "semantic", "path": "runtime\\scratch-o0042\\red\\drafts\\04f373.md"},
 {"id": "2103ad", "target": "procedural", "path": "runtime\\scratch-o0042\\red\\drafts\\2103ad.md"}]
  [OK] distill2 duplicates (bug alive): got=2 want=2
  [OK] distill2 ids differ from distill1: got=True want=True
### drafts dir after distill 2: ['0086be.md', '04f373.md', '2103ad.md', 'b48992.md']
### audit (expect 4 pending)
{"missing_evidence": [], "pending_drafts": ["0086be", "04f373", "2103ad", "b48992"],
 "stale_drafts": [], "stale_semantic": [],
 "counts": {"semantic": 0, "episodic": 2, "procedural": 1}}
  [OK] audit pending_drafts: got=4 want=4
PROBE RED: ALL ASSERTIONS PASSED (bug reproduced)
```

El bug vivo reproducido: el segundo distill re-propone TODO bajo ids nuevos
(4 drafts, mismos cuerpos), exactamente el motivo del sync.

## Probe GREEN con la copia nueva (criterio 5)

Scratch limpio `runtime/scratch-o0042/green/`. Salidas verbatim:

```
### 2 captures (--evidence)
{"id": "be01d5", "file": "runtime\\scratch-o0042\\green\\episodic\\2026-12-27.md"}
{"id": "fe8c9f", "file": "runtime\\scratch-o0042\\green\\episodic\\2026-12-27.md"}
### distill 1 --days 1 (expect 2 drafts)
[{"id": "d2b440", "target": "semantic", "path": "runtime\\scratch-o0042\\green\\drafts\\d2b440.md"},
 {"id": "88509d", "target": "procedural", "path": "runtime\\scratch-o0042\\green\\drafts\\88509d.md"}]
  [OK] distill1 len: got=2 want=2
### distill 2 --days 1 (expect [] and drafts dir unchanged)
[]
  [OK] distill2 empty: got=[] want=[]
  [OK] drafts dir unchanged after distill2: got=['88509d.md', 'd2b440.md'] want=['88509d.md', 'd2b440.md']
### promote first semantic draft --to semantic
source: runtime\scratch-o0042\green\episodic\2026-12-27.md | verified: 2026-12-27
### distill 3 --days 1 (expect []: promoted draft still blocks its entry)
[]
  [OK] distill3 empty: got=[] want=[]
### deleted draft 88509d.md (rejection/retry path)
### distill 4 --days 1 (expect exactly 1 re-proposal of that entry)
[{"id": "4b3af2", "target": "procedural", "path": "runtime\\scratch-o0042\\green\\drafts\\4b3af2.md"}]
  [OK] distill4 exactly 1: got=1 want=1
  [OK] re-proposed draft srcid == deleted draft's entry: got=True want=True   (srcid: fe8c9f)
PROBE GREEN: ALL ASSERTIONS PASSED
```

Los 5 pasos del criterio 5 verificados: distill 1 = 2 drafts; distill 2 = [] con
drafts/ sin cambios; promote --to semantic OK; distill 3 = [] (lo gateado no vuelve);
borrar 1 draft re-propone EXACTAMENTE esa entrada con su srcid (camino de reintento).

## Verificacion local post-sync (criterio 6)

```
PYTHONPATH="." python -m pytest tests/ -q -p no:cacheprovider   (root del OSD)
-> 8 passed, 1 warning in 2.19s   (incluye test_memory_cli_dogfood de la copia vendida: verde)

python scripts/memory.py --json audit   (store vivo, SOLO lectura; rc=0)
{"missing_evidence": [], "pending_drafts": ["048311", "8e93df", "bc4f21"],
 "stale_drafts": ["048311.md", "8e93df.md", "bc4f21.md"], "stale_semantic": [],
 "counts": {"semantic": 0, "episodic": 71, "procedural": 0}}

python scripts/memory.py --json context --budget 60   (rc=0; brief bajo presupuesto)
```

- pending_drafts [048311, 8e93df, bc4f21] intacto, missing_evidence [], **nada promovido**
  (los 3 drafts siguen `status: draft`, verificado read-only sobre memory/drafts/*.md).
- audit() y context() son de solo lectura (solo glob/read_text; verificado en el codigo
  ANTES de ejecutarlos contra el store vivo).
- episodic 71 vs 70 del director: el engine anadio 1 entrada episodic hoy tras su
  medicion (appends episodic = contenido del engine, intocado).
- Los 3 drafts viejos sin srcid NO se re-proponen en este sync: no se corrio distill
  contra el store vivo (prohibido; solo scratch). Su re-propuesta unica una vez ya esta
  declarada y aceptada (O-0039/O-0041).

`git status --porcelain` tras el trabajo local: ` M scripts/memory.py` y este result,
solo. Scratch borrado y verificado inexistente antes del commit.

## Clean-room (criterio 7, ANTES del push, sobre el ARBOL TRACKEADO)

`git grep -iI` sobre HEAD local (el push arrastra los 3 ancestros acumulados + este
commit) con las cadenas prohibidas del department + el username de esta maquina,
construidas por fragmentos en el checker para no citarlas: **5 patrones, 0 hits en
total**. Este result (viaja en el arbol) tambien 0 hits, verificado antes del push.

## Commit e identidades (criterio 8)

Commit unico en main con `-c user.email=info@iamdgarcia.com -c user.name="Daniel Garcia Pena"`:

```
f8c10f84cc1d5a08df56f8ce530759a19156e291 Daniel Garcia Pena <info@iamdgarcia.com> | Daniel Garcia Pena <info@iamdgarcia.com>
```

Author Y committer correctos. El push y su verificacion: NO ejecutados, ver ADDENDUM
(push bloqueado por criterio 7; las identidades del commit local si estan verificadas).

## Presupuesto y notas

- **API_USED: 1** (author-check remoto del sha; ver addendum). Preflight (pull/ls-remote),
  push y verificacion de aterrizaje: git over HTTPS, 0 REST. Probes, suites y store:
  locales, 0. Este repo no tiene CI. budget_api del packet: 2. Dentro de presupuesto.
- Nota 1: el primer run del probe RED tenia un bug en MI helper de probe (leia el drafts
  dir en una ruta que no existe en el layout del store); se corrigio y se re-ejecuto RED
  y GREEN con el script final. Las aserciones centrales pasaron identicas en ambos runs;
  las salidas pegadas son las del script final.
- Nota 2: grep -c cuenta lineas (5), no ocurrencias (6). El "6 hits" del director son
  ocurrencias. El gate es > 0 y pasa por ambas medidas; registrado por honestidad.
- Tiempo: muy por debajo de los 45 min.

## Que falta

- Nada del scope del packet. Fuera de scope (decision del PI): los 3 drafts del gate PI
  (sagrado); hygiene del repo; bugs del engine reportados en seeds (dependencies-as-prose
  en parse_packet, validate sin chequeo de deps-satisfiability); PyPI/tag/release;
  la skill .agents/skills/memory-engine/ de la fabrica (otra copia, packet propio).

## ADDENDUM: push BLOQUEADO por clean-room (criterio 7), incidente previo detectado

### Lo que paso

El clean-room pre-push sobre el ARBOL TRACKEADO de HEAD local (git grep -iI, 5 patrones:
las 4 cadenas corporativas del department + el username de esta maquina, construidos por
fragmentos para no citarlos) dio **1 hit del patron username** en
`packets/results/O-0041-result.md`, seccion (6) Demo smoke, la linea "Scratch root:
C:\Users\...\AppData\Local\Temp\pi-memory-demo-..." (ruta temporal de Windows con el
username incrustado, pegada verbatim por el worker de O-0041).

Verificacion adicional (misma tecnica, 0 API):

```
 git grep sobre origin/main bfb5cc1 (mismos 5 patrones) -> 1 hit (el MISMO, mismo fichero)
 git log origin/main..HEAD -- packets/results/O-0041-result.md -> vacio (ningun commit
   del rango del push toca ese fichero)
 git diff origin/main..HEAD (los 5 patrones) -> 0 hits
```

Conclusion doble:

1. **Mi push NO introduciria ningun string prohibido nuevo** (diff del rango: 0 hits;
   el hit pre-existe y YA esta publico en origin/main).
2. **El gate del criterio 7 exige 0 hits sobre el arbol trackeado de HEAD, y el arbol
   tiene 1** (en un ancestro ya pusheado). Ademas es un INCIDENTE PREVIO real: el
   username de esta maquina esta YA PUBLICO en el repo publico iamdgarcia/
   open-source-department desde un push anterior (bfb5cc1 o antes, fuera de este
   packet). La clase se declaro cerrada en O-0035 y el result de O-0041 la
   re-introdujo (la verificacion clean-room de O-0041 declaro "este result 0 hits";
   el hit entra por la seccion Demo smoke, anadida/commiteada despues de esa
   verificacion, via commit del engine).

### Decision aplicada (al pie de la letra del packet)

"si hay hits en ancestros: NO push, handback honesto con causa". Ademas la regla
permanente exige clean-room 0 hits ANTES de pushear a repo publico. **NO se pusheo.**
Y write_scope PROHIBE editar packets distintos del propio ("PROHIBIDO editar los
packets O-0039, O-0040 y O-0041"): este worker NO sanitiza el fichero.

### Estado local que queda (nada se pierde, todo verificado)

```
f8c10f8 sync: vendored scripts/memory.py <- pi-memory-engine 2eb25b6 (distill idempotent, O-0042)
f97f299 claim: O-0042 by osd engine
cad5b7d director: new packet candidate validate=ok
efaf34d result: O-0041 verdict=accepted api_used=1 validate=ok
(4 por delante de origin/main bfb5cc1; working tree limpio)
```

El commit f8c10f8 contiene el sync completo (identidad byte a byte verificada,
probes RED y GREEN verdes, suite OSD 8 passed, store vivo intacto). El push queda
listo para el siguiente worker en cuanto se autorice la redaccion.

### Decision requerida del PI

1. Autorizar un packet de redaccion (patron O-0035) sobre LA linea del result de
   O-0041: reemplazar la ruta temporal por una redactada (p.ej. "C:\Users\<redacted>
   \AppData\..."). El fichero es un registro: la redaccion no altera su contenido
   tecnico, solo el string del username.
2. El incidente YA PUBLICO en origin requiere esa redaccion + push igualmente (aqui
   el push SI arrastra la correccion).
3. Tras la redaccion, pushear los 4 commits locales (push verificado: ls-remote ==
   HEAD + author-check, 1 API) y re-ejecutar el clean-room (debe dar 0 hits).

### Presupuesto final

- **API_USED: 0.** No hubo push ni sha remoto que verificar, asi que el author-check
  remoto (la 1 llamada prevista) NO se ejecuto. Todo lo demas fue local o git over
  HTTPS (pull/ls-remote/diff/grep: 0 REST).
- Tiempo total: muy por debajo de los 45 min.
