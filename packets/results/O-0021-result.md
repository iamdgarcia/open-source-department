# O-0021: desbloquear engine (frontmatter O-0020) + sync vendored memory.py con upstream main

**Veredicto: NEEDS-PI (handback honesto, push retenido)** · repo `iamdgarcia/open-source-department`
**API_USED: 0 de 2** (ls-remote y push van por git/relay y no cuentan; sin author-check porque no hubo push)

Las dos partes del packet están EJECUTADAS y verificadas en local. El push a main está
RETENIDO por un hallazgo de clean-room pre-existente fuera de mi write_scope: el packet
O-0021 sembrado por el director (commits locales `47c728d` y `dcbd004`, nunca pusheados)
contiene el nombre de usuario de esta máquina dentro de una ruta absoluta del campo
inputs. Mi push fast-forward lo publicaría en el repo público por primera vez (origin/main
hoy tiene 0 hits). Arreglar esa línea exige editar un fichero PROHIBIDO para este worker,
así que la decisión es del PI.

## Parte 1: O-0020 reparado (unblocks validate)

Diff exacto al prescrito contra `git show HEAD:packets/O-0020-builder-memory-sync-8e2a498.md`
(original intacto, verificable):

```
 packets/O-0020-builder-memory-sync-8e2a498.md | 5 ++++-
+---
 id: O-0020
-status: ready
+status: draft
+<!-- superseded by O-0021 (sync ejecutado aqui) -->
```

Verificacion con el parser PROPIO del engine (sys.path.insert(0, 'engine'); import osd_loop;
osd_loop.parse_packet(Path('packets/O-0020-builder-memory-sync-8e2a498.md'))), sin llamar
a validate() ni emit():

```
id: 'O-0020'        non-empty=True
title: 'Re-sincronizar scripts/memory.py vendido de OSD con pi-memory-engine main 8e2a498 (...)'
lane: 'builder'     non-empty=True   lane in LANES_VALID: True
status: draft       non-empty=True
objective: 'El engine de ESTE department consume la copia vendida scripts/memory.py (...)'
OK
scan_packets ve O-0020: [{'id': 'O-0020', 'lane': 'builder', 'status': 'draft',
  'deps': ['O-0018', 'O-0019'], 'budget_api': 3, ...}]
```

Los 5 campos REQUIRED_FM no vacios, lane en LANES_VALID, status draft (no re-entra en la
cola ready). El daemon ya no halteara por missing id/title/lane/status/objective.

## Parte 2: sync vendored al HEAD de origin/main

Estado verificado al empezar:

```
vendido scripts/memory.py hash: d97a37c3fbd6b32d6c7d606e04486103422071bb   (pre-fix)
git ls-remote origin main: 8e2a498c4c4eae40a1e1535eb2474d37ea129741  refs/heads/main
clon local ../pi-memory-engine HEAD: 8e2a498 (sin avance, pull innecesario)
L202 FIX: body = re.sub(r"\n*source:.*$", "", body)   # fix presente en promote()
upstream memory.py hash: 7db2785163b94cf9ededa25d862979ca1d959e78
```

Reemplazo wholesale (sin cabecera, sin retoques):

```
hash vendido nuevo : 7db2785163b94cf9ededa25d862979ca1d959e78
hash upstream      : 7db2785163b94cf9ededa25d862979ca1d959e78
git diff --no-index exit: 0 (0 = identicos byte a byte)
```

### RED primero (copia VIEJA d97a37c3, scratch runtime/scratch-o0021/red/)

capture fact + lesson, distill genera 2 drafts con ultima linea
`source: runtime\scratch-o0021\red\episodic\2026-12-27.md`, promote --to semantic y
--to procedural. parse_entries de los stores crudos con el modulo VIEJO:

```
semantic parse_entries: 1 entrada, body='- the factory github quota is 50 calls a day
  \n\nsource: runtime\scratch-o0021\red\episodic\2026-12-27.md\n<!-- source: ... | verified: 2026-12-27 -->'
  linea ^source: DENTRO del body: True
procedural parse_entries: 1 entrada, body='- always wrap git fetch in a subprocess timeout
  \n\nsource: ...\n\n(source: ... | verified: 2026-12-27)'
  linea ^source: DENTRO del body: True
```

Ambos bodies arrastran la linea `source:` ademas del comentario/trailer de provenance:
el bug demostrado contra la copia que el department ejecuta hoy.

### GREEN con la copia nueva (7db27851, scratch runtime/scratch-o0021/green/)

Mismo flujo, mismo demo:

```
draft 074832 conserva su linea source (guard humano):
  'source: runtime\scratch-o0021\green\episodic\2026-12-27.md'
promote semantic:  source: ...\green\episodic\2026-12-27.md | verified: 2026-12-27
promote procedural: source: ...\green\episodic\2026-12-27.md | verified: 2026-12-27

semantic parse_entries: 1 entrada, body='- the factory github quota is 50 calls a day
  \n<!-- source: runtime\scratch-o0021\green\episodic\2026-12-27.md | verified: 2026-12-27 -->'
  linea ^source: en body: False | provenance presente: True (ruta real, no unknown)
procedural parse_entries: 1 entrada, body='- always wrap git fetch in a subprocess timeout
  \n\n(source: runtime\scratch-o0021\green\episodic\2026-12-27.md | verified: 2026-12-27)'
  linea ^source: en body: False | trailer presente: True
```

Smoke CLI punta a punta con la copia nueva (init/capture/distill/promote/context):

```
python scripts/memory.py --root runtime/scratch-o0021/green context --budget 250
# Working memory
## Facts (semantic)
- - the factory github quota is 50 calls a day
## How (procedural)
- 000-example-rule: Steps for the thing you do repeatedly. Delete this file.
- always-wrap-git-fetch-in-a-subprocess: - always wrap git fetch in a subprocess timeout
## Recent (episodic)
- (2026-12-27) - the factory github quota is 50 calls a day
- (2026-12-27) - always wrap git fetch in a subprocess timeout
```

### Tests

```
PYTHONPATH=. python -m pytest tests/ -q
8 passed, 1 warning in 1.91s
```

Los 8 tests del repo verdes SIN modificaciones. Scratch `runtime/scratch-o0021/` borrado
al terminar (no existe, nunca trackeado). git status limpio salvo los ficheros del write_scope.

## Por que el push queda retenido (hallazgo para el PI)

Clean-room antes de pushear (gh.py clean-room .): 15 hits, desglosados:

- 6 en `.git/logs/` = reflog local (aceptable por regla).
- 5 en `__pycache__/` = bytecode local (aceptable por regla).
- 1 REAL: `packets/O-0021-builder-unblock-and-sync-vendored.md`, linea 7, el nombre de
  usuario de esta maquina dentro de la ruta absoluta del clon upstream del campo inputs.

Contexto del hit:

- Lo introdujo el director en `dcbd004` (packet O-0021, validate=fail en su momento).
- Ese commit y los del ciclo O-0019/0020 (`0820879`..`4938ae8`, 7 commits) estan SOLO
  locales: origin/main = `637a2a0` = merge-base. Nunca se publicaron.
- `git grep` sobre origin/main: 0 hits. Sobre HEAD local: 1 hit (el packet del director).
- El fichero NO esta en mi write_scope (PROHIBIDO tocar cualquier otro packet), asi que
  no puedo sanearlo yo.

Push fast-forward desde `637a2a0` a mi HEAD publicaria esa cadena en el repo publico por
primera vez: eso es incidente segun la regla de clean-room (0 hits en el arbol pusheado,
solo reflog y pycache aceptables). Aplico el protocolo del packet (HANDBACK honesto sin
pushear nada): commits locales hechos, push retenido a la espera del PI.

Rutas de desbloqueo que propone este worker (decision del PI, no ejecuto ninguna):

1. El director sanea la linea 7 del packet O-0021 (ruta absoluta -> relativa
   `../pi-memory-engine`, como ya hizo el propio packet en el resto del texto) y el
   siguiente ciclo empuja todo el historial local pendiente.
2. Alternativa: el director re-siembra el packet O-0021 y enmienda los 2 commits locales
   propios (47c728d, dcbd004) antes del push; los commits de workers (O-0019/O-0021)
   estan limpios.

## Ciclos local-no-pusheado (hallazgo operativo adicional)

Los commits de los ciclos O-0019 y O-0020/O-0021 nunca llegaron a origin (el tip remoto
es del ciclo O-0018). Independiente de la cadena prohibida: el mecanismo de push del
department (panel/daemon) lleva 3 ciclos sin empujar, o los workers anteriores tampoco
pushearon. Vale la pena que el PI lo revise junto con la decision de arriba.

## Qué falta

- Push a main + verificacion post-push (author-check remoto del sha + verify-remote del
  HEAD, sin GET de actions: este repo no tiene CI). Retenido por el hallazgo de clean-room.
- El resto igual que O-0019: M-2, resto de M-3, L-1, L-3 (decisiones del PI), migracion
  de stores historicos, drift-check del vendored (decision del board).

Cadenas prohibidas en el arbol pusheado una vez saneado el packet del director: 0 hits
esperados; en el arbol local de este ciclo, los unicos hits son el packet del director
(pre-existente) y reflog/pycache. En este result no se citan las cadenas ni el usuario.
