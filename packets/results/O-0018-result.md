# O-0018 result: sincronizar scripts/memory.py vendido con pi-memory-engine main 62dd6fd

**Lane:** builder · **Fecha:** 2026-12-27 · **Worker:** BUILDER (desatendido)
**Repo:** https://github.com/iamdgarcia/open-source-department · fichero `scripts/memory.py`
**Upstream de referencia:** `iamdgarcia/pi-memory-engine` main `62dd6fd` (verificado ANTES de
empezar con `git ls-remote` subprocess timeout 100s: `62dd6fd4bda74e0b490cb5471bc476b16d2f0958 refs/heads/main`;
el clon local `hf/prs/pi-memory-engine` HEAD == 62dd6fd, limpio, sin pull necesario).

## Qué se construyó

La copia vendida que consume ESTE department (engine/osd_loop.py L50: `MEMORY_CLI = ROOT / "scripts" / "memory.py"`,
subprocess en L302 y L374) era la v0.1.0 del commit inicial y arrastraba los 4 bugs de la
auditoría O-0003 que O-0016 y O-0017 ya arreglaron upstream. Antes de tocar nada verifiqué el
diff completo `scripts/memory.py` vs `../pi-memory-engine/memory.py`: 4 hunks, exactamente los
4 fixes upstream (capture L115, promote-semantic L195, verify L214, context L288), 31 líneas +,
5 -, CERO customizaciones OSD-specific que preservar. La sincronización es therefore una copia
wholesale, sin fusión:

1. `scripts/memory.py` reemplazado byte a byte por el fichero upstream de main 62dd6fd.
   Verificación de identidad: `git hash-object` de ambos = **`d97a37c3fbd6b32d6c7d606e04486103422071bb`**
   (idénticos), `read_bytes() ==` True, 16492 bytes. Sin cabecera añadida, sin retoques; el
   provenance de la sincronización vive SOLO en este result.
2. NADA más tocado: `engine/` (solo lectura), `tests/` (8 tests intactos), `memory/` (store vivo),
   `runtime_state/`, sin version bump ni tag (el vendido no lleva versión declarada).

Los 4 fixes que aterrizan en el department: (H-1) promote --to semantic escribe la línea META
sola y el provenance en su propio comentario tras el body, con guard de doble bullet;
(M-4) capture rechaza `|` en --evidence/--tags con SystemExit ANTES de escribir nada;
(M-5) context trunca por PALABRAS conservando líneas enteras con marcador `[... truncated to budget]`;
(L-2) verify matchea el draft por META id (no por substring del body).

## Evidencia (salidas pegadas)

### RED primero: los 4 demos contra la copia VIEJA (scratch `runtime/scratch-o0018/`, borrado al final)

Driver: subprocess CLI real contra `scripts/memory.py` (la vía que usa osd_loop.py) + `parse_entries`
importado de la copia bajo test.

**(a) M-4, capture con pipe escribe una entrada invisible (parse 0):**

```
### DEMO (a) M-4: capture --evidence with '|'
capture rc=0
  stdout: {"id": "f3d075", "file": "...\\runtime\\scratch-o0018\\a\\episodic\\2026-12-27.md"}
  episodic day files written: ['2026-12-27.md']
  raw meta line: <!-- id: f3d075 | ts: 2026-12-27T12:40:02Z | kind: event | evidence: x.md#L1|L2 | tags: t1 -->
  parse_entries(episodic file) = 0
```

rc 0, fichero escrito con `|` dentro de evidence, y el parser devuelve 0: la ingesta se pierde
silenciosamente.

**(b) H-1, promote --to semantic deja el store semántico invisible:**

```
### DEMO (b) H-1: promote --to semantic invisible
  distill -> [('59e68e', 'semantic')]
  promote rc=0 stdout=source: ...\\b\\epi...
  --- semantic MEMORY.md crudo ---
  | <!-- id: 59e68e | ts: 2026-12-27T12:40:09Z | status: verified | confirmed: 2026-12-27 --> source: ...\\episodic\\2026-12-27.md | verified: 2026-12-27
  | - - the factory quota is 50 github calls a day
  parse_entries(semantic) = 0
  recall('quota github') hits: ['[episodic] ...\\b\\episodic\\2026-12-27.md (35e26c)']
```

El provenance en la MISMA línea tras `-->` rompe el regex META anclado a fin de línea (y de paso
sale el doble bullet `- -`); el store semántico queda con parse_entries 0 y recall no encuentra
ningún hit semantic, solo el episódico original.

**(c) M-5, context excede el presupuesto de palabras (trunca por líneas):**

```
### DEMO (c) M-5: context truncates by LINES against a WORDS budget
  context --budget 250: 276 words (budget 192), 13 lines, marker=True
  EXCEEDS BUDGET: True
  context --budget 400: 272 words (budget 307), marker=False
```

4 hechos semánticos de 60 palabras por línea: el brief sale con 276 palabras contra un presupuesto
de int(250/1.3)=192. El truncado por LÍNEAS no corta nada (13 líneas < 192), así que el marcador
que imprime es deshonesto: marca un recorte que no ocurrió. (Nota honesta: el código viejo siempre
appendea el marcador cuando words > max_words; el problema demostrado es que el brief excede el
presupuesto porque cuenta líneas contra un presupuesto de palabras, exactamente el repro de O-0017.)

**(d) L-2, verify por substring verifica el draft equivocado:**

```
### DEMO (d) L-2: verify matches by body substring, wrong draft
  verify(bbb222) rc=0 -> verified: ...\\d\\drafts\\aaa.md
  aaa.md: status now = verified
  bbb.md: status now = draft
  WRONG DRAFT VERIFIED
```

El primer draft en orden sorted (aaa.md) cita `id: bbb222` en su BODY; el substring match
`f"id: {entry_id}" in text` verifica aaa.md y bbb222 queda draft para siempre.

### Reemplazo wholesale + identidad byte a byte

```
scripts/memory.py  : d97a37c3fbd6b32d6c7d606e04486103422071bb
upstream memory.py : d97a37c3fbd6b32d6c7d606e04486103422071bb
IDENTICAL: True
byte-for-byte: True | bytes: 16492
```

### GREEN: los mismos 4 demos contra la copia nueva (stores scratch regenerados de cero)

**(a)** rechazo antes de escribir:

```
capture rc=1
  stderr: '|' is not allowed in --evidence/--tags: it would break the meta line and the entry would be silently unparsable
  episodic day files written: []
  parse_entries(episodic file) = 0
```

rc 1, mensaje claro, CERO escritura parcial (el fichero del día no llegó a crearse).

**(b)** store semántico vivo:

```
  --- semantic MEMORY.md crudo ---
  | <!-- id: 3679b2 | ts: 2026-12-27T12:40:47Z | status: verified | confirmed: 2026-12-27 -->
  | - the factory quota is 50 github calls a day
  |
  | source: ...\\b\\episodic\\2026-12-27.md
  | <!-- source: ...\\b\\episodic\\2026-12-27.md | verified: 2026-12-27 -->
  parse_entries(semantic) = 1
  recall('quota github') hits: ['[episodic] ... (26db5c)', '[semantic] ...\\b\\semantic\\MEMORY.md (3679b2)']
```

META en línea propia, un solo bullet, provenance en comentario sin `id:` tras el body;
parse 1 y recall devuelve el hit semantic (3679b2) además del episódico.

**(c)** presupuesto respetado con marcador honesto cuando toca y sin truncar cuando no excede:

```
  context --budget 250: 134 words (budget 192), 6 lines, marker=True
  EXCEEDS BUDGET: False
  context --budget 400: 272 words (budget 307), marker=False
```

Con budget 250 el brief queda en 134 palabras (≤192) conservando líneas enteras y con el
marcador `[... truncated to budget]`; con budget 400 el mismo store sale completo (272 ≤ 307)
sin marcador.

**(d)** verify matchea por META id:

```
  verify(bbb222) rc=0 -> verified: ...\\d\\drafts\\bbb.md
  aaa.md: status now = draft
  bbb.md: status now = verified
  right draft verified
```

### Smoke end-to-end (copia nueva, CLI real)

`python scripts/memory.py --root runtime/scratch-o0018/smoke init/capture/recall/audit/context --budget 250`:

```
created runtime\scratch-o0018\smoke\semantic\MEMORY.md
created runtime\scratch-o0018\smoke\episodic
created runtime\scratch-o0018\smoke\procedural\rules
created runtime\scratch-o0018\smoke\drafts
created runtime\scratch-o0018\smoke\procedural\rules\000-example-rule.md
{"id": "131804", "file": "runtime\\scratch-o0018\\smoke\\episodic\\2026-12-27.md"}
[episodic] runtime\scratch-o0018\smoke\episodic\2026-12-27.md (131804)
  - smoke test entry for O-0018
{
 "missing_evidence": [],
 "stale_drafts": [],
 "stale_semantic": [],
 "counts": { "semantic": 0, "episodic": 1, "procedural": 1 }
}
# Working memory
## Facts (semantic)
## How (procedural)
- 000-example-rule: Steps for the thing you do repeatedly. Delete this file.
## Recent (episodic)
- (2026-12-27) - smoke test entry for O-0018
```

### Tests del repo (sin tocar)

`PYTHONPATH=<este repo> python -m pytest tests/ -q` (guard del factory respetado, nunca contra
site-packages): baseline pre-cambio **8 passed**; post-cambio **8 passed, 1 warning**.
`test_engine.py` intacto (git status: solo `scripts/memory.py` modificado + result nuevo).

## Push, identidad y aterrizaje

- Commit sync `11dce64d5005df43d34122b4aa55eff6a27aefc9` `sync: vendored scripts/memory.py from pi-memory-engine main 62dd6fd (O-0018: H-1/M-4/M-5/L-2)` con `-c user.email=info@iamdgarcia.com` explícito; push `7bff811..11dce64 main -> main` subprocess timeout 100s rc 0; author-check remoto de ese sha: `author: info@iamdgarcia.com | committer: info@iamdgarcia.com | OK`.
- Commit result `8dc89b1f09c0cea54cab4b7dfa22b5278641200f` `result: O-0018 push/clean-room evidence` (evidencias de aterrizaje y clean-room añadidas al result tras el primer push); push `11dce64..8dc89b1 main -> main` rc 0; author-check de ese sha: OK.
- Commit `298dcfe0077a69ab23fba51ccb74fc8dd388a2f4` `result: O-0018 api count` (recuento honesto de author-checks); push `8dc89b1..298dcfe main -> main` rc 0; author-check de ese sha: OK.
- Commit final de evidencia (este fichero, cierre del recuento): mismo flag `-c user.email=info@iamdgarcia.com`, aterrizaje verificado con verify-remote (git-based, 0 API); el patrón de identidad quedó verificado con author-check remoto en los 3 commits anteriores.

## Clean-room

`gh.py clean-room`: 10 hits, TODOS locales NO pusheados: 2 en `.git/logs/refs/remotes/origin/main`
(reflog local de pushes de esta máquina, metadata que GitHub jamás recibe) y 8 en `__pycache__/`
(categoría aceptada). Verificación del árbol commiteado real (lo único que GitHub recibe),
`git grep -i -E` sobre HEAD con las 4 cadenas de `CORP_RE` + el usuario de esta máquina:
**0 hits en las 5** (el patrón se ensambla en runtime desde engine/osd_loop.py, las cadenas no se
citan ni aquí ni en salidas). Strings prohibidas: 0 hits en lo pusheado. `runtime/scratch-o0018/`
BORRADO al terminar (no existe, nunca trackeado);
`git status` limpio salvo los ficheros del write_scope ya commiteados.

## Cuota API (real)

- author-check: 3 (uno por commit pusheado con código: 11dce64 sync, 8dc89b1 y 298dcfe result)
- verify-remote, ls-remote, push: 0 (protocolo git/relay)
- CI: este repo NO tiene workflows (.github/workflows vacío, verificado por el director): no hay
  GETs de actions que contar.
- **Total: 3 de 3 presupuestadas.** Nota de proceso: dos amendments accidentales tras push
  (el result se editó después de pushear) obligaron a recuperarlos con reset --soft + commit
  nuevo, sin force-push, y cada commit aterrizado consumió su author-check; sin fuerza, historial
  lineal, sin reescritura del remoto.

## Qué falta (fuera de alcance por diseño del packet)

- M-2 (gate verified antes de promote), resto de M-3 (evidence al meta semántico), L-1 (dedup
  distill/promote) y L-3 (appends atómicos): decisiones de diseño reservadas al PI, igual que
  en O-0016/O-0017; el wholesale no las toca.
- La sincronización es puntual: si upstream avanza, la copia volverá a quedarse atrás. Un check
  periódico de drift (o vendor con hash pin en el engine) es decisión del board, no de este packet.
- Nota de O-0016 sigue vigente upstream: la línea `source:` del draft arrastra al body semántico.
- Sin CI en este repo: la verificación post-push aquí es author-check + verify-remote (sin runs).

RESULT: accepted
API_USED: 3
