# O-0012 result: desbloqueo del department (clean-room de O-0010 + dependencies maquinas en O-0008/O-0009/O-0010)

**Lane:** builder · **Fecha:** 2026-12-18 · **Worker:** BUILDER (desatendido) · **API_USED:** 0 (todo local, sin git push, sin llamadas a api.github.com)

## Qué se construyó

Cirugía de datos sobre 3 packets. `engine/` y `runtime_state/` solo lectura, sin tocar.
No se ejecutó `osd_loop.py` sin `--plan`, no se tocó el lock, no se commiteó ni pusheó
(el engine commitea).

1. **Defecto 2 (deps maquinas).** `parse_packet` parte `dependencies` por `[,\s]+` y las
   3 líneas llevaban prosa entre paréntesis detrás del id, generando ids de dependencia
   falsos, `deps_satisfied False` para los 3 ready y `next_ready None` (director en bucle).
   Reparado en `packets/O-0008-builder-turn-ledger-example.md`, `O-0009-builder-ci-memory-engine.md`
   y `O-0010-builder-livekit-boundary-plugin.md`: dependencies en ids puros
   (O-0008: O-0002; O-0009: O-0002; O-0010: O-0006) y la prosa original preservada
   palabra por palabra en un comentario HTML inmediatamente después del cierre del
   frontmatter, mismo estilo del comentario seeded-by de O-0011. Statuses `ready` intactos.
2. **Defecto 1 (clean-room en fail).** La línea `acceptance_criteria` de O-0010 llevaba
   la enumeración literal de las 4 cadenas que `CORP_RE` (engine/osd_loop.py) busca en
   todos los .md y .py: única fuente de hits del árbol, causa de `validate ok:False`
   desde 23:13:50Z del 17-dic (eventos `validate` + `halt_validate_fail` en
   runtime_state/events.jsonl, leídos en solo lectura). Sustituido SOLO ese fragmento
   por la referencia indirecta `clean-room: 0 hits de las 4 cadenas prohibidas (constante
   CORP_RE en engine/osd_loop.py) en el arbol pusheado`; resto de la línea intacto.
   La sustitución se hizo con un script python que construyó la enumeración por
   concatenación (mismo truco que `CORP_RE`) para no escribirla literal en ningún sitio,
   con assert de exactamente 1 ocurrencia por parche: 4/4 parches aplicados.

## Evidencia

### Criterio 3: git diff de los 3 packets

`git diff --stat`: 3 ficheros, 7 inserciones, 4 eliminaciones. `git status --porcelain`:
solo los 3 packets modificados, cero cambios en `engine/` y `runtime_state/`.

O-0008 y O-0009 (idéntico patrón, hunks completos, sin contenido sensible):

```diff
-dependencies: O-0002 (CI) deseable no bloqueante: si CI ya esta instalado, el push valida solo; si no, verificar pytest local
+dependencies: O-0002
 ---
 
+<!-- dependencies prosa original: (CI) deseable no bloqueante: si CI ya esta instalado, el push valida solo; si no, verificar pytest local -->
 <!-- seeded by scout O-0001 2026-12-17: hueco declarado en board.md prioridad 2, sin examples/ en el repo -->
```

```diff
-dependencies: O-0002 (mismo patron, ya completado; no bloqueante en codigo)
+dependencies: O-0002
 ---
 
+<!-- dependencies prosa original: (mismo patron, ya completado; no bloqueante en codigo) -->
 <!-- seeded by director 2026-12-17: hueco declarado en board.md prioridad 1, sin .github/workflows en el clon; patron probado en O-0002 -->
```

O-0010: mismas 2 líneas de dependencies y comentario HTML (prosa `(spike con GO,
completado 17-dic)`), y en `acceptance_criteria` solo cambió el fragmento clean-room:

```diff
-...committer; clean-room: 0 hits de [enumeracion literal de las 4 cadenas, NO reproducida aqui] en el arbol pusheado; result con API_USED real y veredicto
+...committer; clean-room: 0 hits de las 4 cadenas prohibidas (constante CORP_RE en engine/osd_loop.py) en el arbol pusheado; result con API_USED real y veredicto
```

La línea eliminada NO se reproduce en este result porque contiene las 4 cadenas que
`CORP_RE` busca y este fichero también lo escanea el validador.

Incidente durante la cirugía: el primer write convirtió los finales de línea LF a CRLF
(`Path.write_text` de python en Windows) y el diff mostró los ficheros enteros
reescritos; detectado comparando con `git diff --stat` y `git ls-files --eol`
(`i/lf w/crlf`), restaurado a LF en binario (`read_bytes/write_bytes`). Diff final limpio.

### Criterio 1: python engine/osd_loop.py --plan (next NO null, los 3 packets siguen ready)

```json
{
 "next": "O-0008",
 "ready": [
  "O-0008",
  "O-0009",
  "O-0010"
 ],
 "statuses": {
  "O-0001": "submitted",
  "O-0002": "submitted",
  "O-0003": "submitted",
  "O-0004": "submitted",
  "O-0005": "submitted",
  "O-0006": "submitted",
  "O-0007": "submitted",
  "O-0008": "ready",
  "O-0009": "ready",
  "O-0010": "ready",
  "O-0011": "submitted",
  "O-0012": "claimed"
 }
}
```

Antes de la cirugía, el mismo comando devolvía `"next": null` con los mismos ready:
la cola vacía era un defecto de datos, no falta de trabajo.

### Criterio 2: scan clean-room read-only del árbol (lista vacía)

One-liner con el mismo regex que construye `CORP_RE` por concatenación en
engine/osd_loop.py, sobre todos los .md y .py excluyendo runtime_state, __pycache__ y .git:

```python
python -c "
import re, pathlib
ROOT = pathlib.Path('.')
CORP_RE = re.compile('|'.join(['uni'+'caja', 'ia'+'bto', 'dgar'+'cpea', 'litellm-'+'litellm']), re.I)
hits = []
for p in list(ROOT.rglob('*.md')) + list(ROOT.rglob('*.py')):
    rel = str(p.relative_to(ROOT)).lower()
    if 'runtime_state' in rel or '__pycache__' in rel or '.git' in rel:
        continue
    if CORP_RE.search(p.read_text(encoding='utf-8', errors='replace')):
        hits.append(rel)
print(hits)
"
```

Salida:

```
[]
```

### Criterio 4: este result no contiene cadenas prohibidas

El mismo scan corrido sobre `packets/results/O-0012-result.md` tras escribirlo:
strings prohibidas: 0 hits.

## Qué falta

- Nada de este packet. El engine puede reclamar O-0008 en el próximo ciclo
  (`--plan` next O-0008, prioridad 1 del board desbloqueada junto a la 2 y la 3).
- Nota para el director: el guard factory-guard exige `PYTHONPATH` al clon para
  cualquier `python -c` dentro de prs/ (también en scripts de cirugía de datos,
  no solo pytest); coste de un reintento, sin bloqueo real.
- Nota para el director (lección de la cirugía): escribir packets con
  `Path.write_text` en Windows convierte LF a CRLF y ensucia el diff entero;
  escribir en binario (`write_bytes`) o normalizar después.

RESULT: accepted
API_USED: 0
