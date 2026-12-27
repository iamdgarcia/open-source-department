# O-0016 result: fix H-1 en pi-memory-engine (promote --to semantic invisible)

**Lane:** builder · **Fecha:** 2026-12-27 · **Worker:** BUILDER (desatendido)
**Repo:** https://github.com/iamdgarcia/pi-memory-engine · commit `d50abcb` (main) · push `ec75cf2..d50abcb`

## Qué se construyó

El fix del hallazgo H-1 (HIGH, bloqueante) de la auditoría O-0003, sin corregir
en main hasta hoy (verificado: clon local == origin/main == `ec75cf2` antes de
empezar):

1. `memory.py`, rama semantic de `promote()`: el provenance ya no se concatena
   tras el cierre `-->` de la línea META (lo que dejaba `parse_entries` en 0 y
   el store semántico invisible para recall/context/audit). Ahora la línea META
   va sola y el provenance vive en su propia línea de comentario sin `id:`,
   invisible para el regex META pero legible en el fichero.
2. Bug hermano del doble bullet: el prefijo `- ` solo se añade si el body no
   empieza ya por `- ` (todos los bodies que llegan de capture→distill empiezan
   por `- `, así que antes TODA promoción a semantic salía `- - texto`).
3. 3 tests nuevos en `tests/test_memory.py` (los 8 existentes SIN tocar):
   parseable post-promote (parse + status verified + recall + audit==1 +
   context), sin doble bullet, y guard de regresión de la rama procedural.
4. README.md: la frase de la sección de evidencia ahora describe lo que
   `audit()` hace de verdad (reporta reglas procedural sin evidencia, marca
   anecdotal las episodic sin evidencia, y lista como stale las semantic sin
   confirmar en 30 días). Código de `audit()` sin tocar.

No se tocó: regex META, `meta_line()`, `capture()`, `distill()`, el
comportamiento de `promote --to procedural` (guard verde antes y después del
fix), ni nada fuera de los 3 ficheros del write_scope.

## Desviación documentada del diseño prescrito (1 línea de posición)

El packet pedía el comentario de provenance "inmediatamente después de la
línea META". Va DESPUÉS de la línea del body, no entre META y body. Razón
medida: `parse_entries` incluye como body todo el texto entre una META y la
siguiente, y `context()` renderiza `body.splitlines()[0]`; con el comentario
entre META y body, la primera línea del body parseado sería el comentario y el
brief de `context()` mostraría `<!-- source: ... -->` en la sección Facts en
vez del hecho, es decir, exactamente la invisibilidad que H-1 corrige. El test
1 que prescribe el propio packet ("el brief de context() incluye la primera
línea del hecho", mismo requisito en la propuesta F-0001 de O-0003 §5: "context
lo incluye en Facts") solo puede pasar con el hecho como primera línea. El
comentario cumple igualmente todo lo que motivaba el diseño: línea propia, sin
`id:`, invisible para el parser META, legible en el fichero y adyacente a su
entrada. Nada más se desvía.

## Evidencia (salidas pegadas)

### RED (memory.py sin tocar, PYTHONPATH al clon, pytest 9.1.1 / Python 3.11.8)

```
........FF.                                                              [100%]
FAILED tests/test_memory.py::test_promote_to_semantic_entry_stays_parseable
FAILED tests/test_memory.py::test_promote_to_semantic_no_double_bullet - Asse...
2 failed, 9 passed, 1 warning in 2.58s
```

Fallo del test 1 (repro del H-1):

```
E       AssertionError: parse_entries(semantic) = 0: promoted fact invisible to the parser
E       assert (0 >= 1)
E        +  where 0 = len([])
```

Fallo del test 2:

```
E       AssertionError: body already starting with '- ' must not gain a second bullet
E         '- - ' is contained here:
E           - - always verify author and committer after amend
```

El guard procedural (test 3) pasó en RED, como debe: la rama procedural estaba
sana y el guard existe para detectar si el fix la rompe.

### Repro ejecutivo RED (parse/recall/audit en 0)

```
--- MEMORY.md crudo ---
<!-- id: 773a1c | ts: 2026-12-27T08:38:06Z | status: verified | confirmed: 2026-12-27 --> source: ...\episodic\2026-12-27.md | verified: 2026-12-27
- - the factory quota is 50 github calls a day

--- estado del engine ---
parse_entries(semantic): 0
recall(quota github): [('episodic', '9e5d90')]
audit counts: {'semantic': 0, 'episodic': 1, 'procedural': 0}
```

(rutas relativas recortadas; scratch bajo hf/runtime/o0016_scratch/)

### GREEN tras el fix (11 passed: 8 existentes + 3 nuevos)

```
...........                                                             [100%]
11 passed, 1 warning in 0.59s
```

Repro ejecutivo post-fix:

```
--- MEMORY.md crudo ---
<!-- id: d83d72 | ts: 2026-12-27T08:39:08Z | status: verified | confirmed: 2026-12-27 -->
- the factory quota is 50 github calls a day

source: ...\episodic\2026-12-27.md
<!-- source: ...\episodic\2026-12-27.md | verified: 2026-12-27 -->

--- estado del engine ---
parse_entries(semantic): 1
recall(quota github): [('semantic', 'd83d72'), ('episodic', '2710b9')]
audit counts: {'semantic': 1, 'episodic': 1, 'procedural': 0}
fact en context(): True
```

El hecho promovido es el primer hit de recall, audit cuenta semantic == 1 y el
brief de context lo incluye en Facts. `python -m py_compile memory.py` OK.

### README (1 bloque, em-dashes)

Diff de un solo bloque en la frase de evidencia. Conteo de U+2014 en README:
5 antes → 4 después (desaparece el de la frase reescrita, 0 añadidos). Los 4
restantes son preexistentes en otras secciones, fuera del alcance de este
packet.

### Identidad y aterrizaje

```
d50abcbf76fc701fa41b4f49e10f49a2882d5bd2
Daniel Garcia Peña <info@iamdgarcia.com> | Daniel Garcia Peña <info@iamdgarcia.com>
fix: keep promote --to semantic entries parseable and single-bulleted
```

Commit con `-c user.email` y `-c user.name` explícitos; author Y committer
correctos en el log local. Push subprocess timeout 100s rc 0:
`ec75cf2..d50abcb main -> main`.

- verify-remote (gh.py, git-based): `HEAD remoto: d50abcbf76fc701fa41b4f49e10f49a2882d5bd2 refs/heads/main` = sha local.
- author-check (API, 1 llamada): `author: info@iamdgarcia.com | committer: info@iamdgarcia.com | OK`.

### Clean-room

`gh.py clean-room` sobre el clon: 4 hits, TODOS locales NO pusheados: 2 en
`.git/logs/refs/remotes/origin/main` (reflog local de pushes antiguos de esta
máquina, metadata que GitHub jamás recibe) y 2 en `__pycache__/` (categoría
aceptada). Verificación del árbol commiteado real (lo único que GitHub
recibe), `git grep -i -E` sobre HEAD con las 4 cadenas prohibidas + el usuario
de máquina: **0 hits en las 5**. Strings prohibidas: 0 hits en el árbol
pusheado.

### CI

`GET /repos/iamdgarcia/pi-memory-engine/actions/runs?head_sha=d50abcb...`
STATUS 200, total_count 1, raw completo en `packets/results/O-0016-runs-raw.txt`:

```
run 52082801466 | CI | completed | success | push | head d50abcb
https://github.com/iamdgarcia/pi-memory-engine/actions/runs/52082801466
```

Verde a la primera (matrix 3.10/3.11/3.12).

## Cuota API (real): 2 de 4 presupuestadas

- author-check: 1
- GET /actions/runs?head_sha (final, único): 1
- git push, ls-remote, verify-remote: 0 (protocolo git, precedente O-0002/O-0009).

## Qué falta / observado sin tocar

- El body promovido arrastra la línea `source: <path episódico>` que distill
  escribe al final del draft (queda como segundo párrafo del body en
  MEMORY.md). Comportamiento PREEXISTENTE del pipeline distill→promote, fuera
  del alcance ("NADA mas tocado"); detectable para una futura tarea si el
  director quiere bodies limpios en semantic.
- M-2 (gate verified antes de promote) y M-3 (evidence de semantic no se copia
  al meta) siguen abiertos: decisiones de diseño reservadas al PI, sin tocar
  por mandato del packet.
- SKILL.md revisada: no documenta el formato de la línea META, no hay drift.

RESULT: accepted
API_USED: 2
