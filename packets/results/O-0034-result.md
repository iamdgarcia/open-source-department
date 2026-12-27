# O-0034 result: re-sync de scripts/memory.py vendored con pi-memory-engine main d3e8064

**Lane:** builder · **Fecha:** 2026-12-27 · **Worker:** BUILDER (desatendido)
**Ticket:** O-0034 (retry de O-0033, que quedo inclaimable por dependencia muerta O-0020 draft)
**Repo:** github.com/iamdgarcia/open-source-department · commit `3e79322` en main (padre `92306c5` claim del engine)

## Que se construyo

`scripts/memory.py` del OSD (la copia vendored que consume el engine en
`engine/osd_loop.py` L50/L302/L374) reemplazado wholesale por el fichero
upstream de `pi-memory-engine` main. El sync trae el cambio de O-0032: `audit()`
devuelve `pending_drafts` (TODOS los drafts con META status draft, por id, lo
que promote/verify consumen) ademas de `stale_drafts` (subconjunto de mas de 7
dias, por filename). Cero customizaciones OSD que preservar (mismo patron
wholesale de O-0020), cero cabecera anadida, cero retoques: identidad byte a
byte verificada. El hueco que mordia hoy (el audit del department no veia los 3
drafts 048311, 8e93df, bc4f21 esperando el gate del PI) queda cerrado.

## Criterios del packet, uno a uno

1. **Sync del upstream:** `git pull --ff-only` via python subprocess timeout
   100 ANTES de tocar nada: rc 0, `Already up to date.`. Tip local
   `d3e80649c94d23cc2607243d9648ab0ae06518c3` == `origin/main` verificado con
   `git ls-remote` (git protocolo, 0 API). Gate del campo: `grep -c
   pending_drafts memory.py` = 2. No hizo falta sincronizar a un HEAD nuevo;
   no hubo handback.
2. **RED primero** (scratch desechable `runtime/scratch-o0034/store`, borrado
   al final):
   - Copia VIEJA: `init` + 2 captures con `--evidence` (`scratch://o0034/a`,
     `scratch://o0034/b`) + `distill --days 1` (creo drafts `b3fc51`,
     `be575d`) + audit. JSON pegado abajo: **sin la clave `pending_drafts`**
     pese a 2 drafts en `store/drafts/`.
   - Control positivo con la copia upstream sobre el MISMO scratch (antes del
     reemplazo): `pending_drafts` con los 2 ids. Pegado abajo.
   - Store vivo `memory/` (SOLO lectura via audit) con la copia VIEJA:
     `missing_evidence []`, `stale_drafts [048311.md, 8e93df.md, bc4f21.md]`,
     `stale_semantic []`, counts (semantic 0, episodic 57, procedural 0),
     **sin el campo** pese a los 3 drafts esperando el gate. Nota de fidelidad:
     el director midio episodic 55 al sembrar; entre medias el engine appendio
     y commiteo 2 entradas propias (status del repo limpio, no son del worker).
     Pegado abajo.
3. **Reemplazo wholesale:** `cp ../pi-memory-engine/memory.py scripts/memory.py`.
   Verificacion byte a byte: `git hash-object` de ambos = `9bd6a86728a8583152b07a482be6807ee9545693`
   identicos; `git diff --no-index` exit 0; grep del campo = 2.
4. **Demo en verde** (pegadas abajo): audit del mismo scratch con la copia
   NUEVA = `pending_drafts [b3fc51, be575d]` + `stale_drafts []`; audit del
   store vivo (solo lectura) = `pending_drafts [048311, 8e93df, bc4f21]` por id
   (lo que promote/verify consumen) + `stale_drafts` intacto por filenames.
5. **pytest:** `PYTHONPATH` al clon, `python -m pytest tests/ -q`: **8 passed**,
   tests/ sin modificaciones. `git status --porcelain` tras todo: limpio salvo
   los ficheros del write_scope (el scratch nunca se trackeo y ya no existe).
6. **Commit con identidad:** `git -c user.email=info@iamdgarcia.com -c
   user.name="Daniel Garcia Peña"`; verificado author Y committer con
   `git log --format="%an <%ae> | %cn <%ce>"` = autor y committer con el email
   del mandato. author-check remoto (1 API): OK con el mismo email en ambos.
7. **Push** via python subprocess timeout 100s: rc 0, `99d6603..3e79322
   main -> main`. Aterrizaje: `git ls-remote origin main` ==
   `3e79322c57e629ce612365ef1cc1640ba8dd198e` == HEAD local (0 API).
8. **Sin CI en este repo:** verificacion post-push = author-check + ls-remote,
   0 GET de actions.
9. **Scratch:** `runtime/scratch-o0034/` borrado y verificado inexistente
   (`os.path.exists` False). Nada sin trackear fuera de write_scope.
10. **Result:** este fichero.
11. **Tiempo:** completo con holgura dentro de los 45 min.

## Diff completo de scripts/memory.py (7db27851 -> 9bd6a867, el cambio upstream de O-0032)

```diff
@@ -241,7 +241,7 @@ class Store:
-        findings = {"missing_evidence": [], "stale_drafts": [], "stale_semantic": [], "counts": {}}
+        findings = {"missing_evidence": [], "pending_drafts": [], "stale_drafts": [], "stale_semantic": [], "counts": {}}
@@ -265,6 +265,9 @@ class Store:
+                # every draft waiting on the promote/verify gate, any age: the
+                # gate consumes ids, so list the id (filename if no parseable id)
+                findings["pending_drafts"].append(m.group("id") if m.group("id") else str(p.name))
```

Identico al diff upstream de O-0032. El provenance de este sync vive SOLO en
este result (el fichero queda byte-identico al upstream, sin meta).

## Corridas pegadas

RED (copia vieja, scratch):
```
distill -> drafts b3fc51, be575d
audit:
{
 "missing_evidence": [],
 "stale_drafts": [],
 "stale_semantic": [],
 "counts": {"semantic": 0, "episodic": 2, "procedural": 1}
}
```
(sin `pending_drafts` pese a 2 drafts en store/drafts/)

Control positivo (copia upstream, MISMO scratch, antes del reemplazo):
```
{
 "missing_evidence": [],
 "pending_drafts": ["b3fc51", "be575d"],
 "stale_drafts": [],
 "stale_semantic": [],
 "counts": {"semantic": 0, "episodic": 2, "procedural": 1}
}
```

Store vivo con copia vieja (demanda real, solo lectura):
```
{
 "missing_evidence": [],
 "stale_drafts": ["048311.md", "8e93df.md", "bc4f21.md"],
 "stale_semantic": [],
 "counts": {"semantic": 0, "episodic": 57, "procedural": 0}
}
```

GREEN (copia nueva, mismo scratch):
```
{
 "missing_evidence": [],
 "pending_drafts": ["b3fc51", "be575d"],
 "stale_drafts": [],
 "stale_semantic": [],
 "counts": {"semantic": 0, "episodic": 2, "procedural": 1}
}
```

GREEN store vivo (solo lectura, copia nueva):
```
{
 "missing_evidence": [],
 "pending_drafts": ["048311", "8e93df", "bc4f21"],
 "stale_drafts": ["048311.md", "8e93df.md", "bc4f21.md"],
 "stale_semantic": [],
 "counts": {"semantic": 0, "episodic": 57, "procedural": 0}
}
```

## INCIDENTE (la razon del verdict needs-PI): criterio 7 falla en el arbol pusheado

Mi clean-room lo corri DESPUES del push (fallo de secuencia mio: la regla dice
antes). Resultado del tool completo sobre el directorio: 16 hits, desglosados
asi:

- `.git/logs` (reflog LOCAL, jamas viaja a GitHub) y `__pycache__` (.pyc
  gitignoreados): no cuentan, mismo criterio que O-0032 documento.
- **3 hits del nombre de usuario de esta maquina en 2 ficheros trackeados
  PREEXISTENTES que aterrizaron al repo publico CON MI PUSH:**
  `packets/results/O-0027-result.md` (2 hits: rutas de temp en la evidencia de
  un worker anterior) y `packets/results/O-0028-clone.py` (1 hit: path
  hardcodeado en un script helper). Verificado con `git cat-file -e` que
  NINGUNO de los dos existia en el tip remoto anterior (`99d6603`): entraron en
  los commits `47b88a9` y `21e45c6`, hechos por el engine/worker anterior y
  acumulados en local (main estaba 30 commits por delante de origin), y el
  push de main lleva todos los ancestros.

Estado real del arbol pusheado (`3e79322`, git grep, autoritativo):

- Cadenas prohibidas corporativas (CORP_RE de `engine/osd_loop.py`): **0 hits**.
  Mi commit y su mensaje: **0 hits** de todo (solo codigo upstream vendored).
- Nombre de usuario de esta maquina: 3 hits en esos 2 ficheros (2 + 1).

Por que needs-PI y no accepted: el criterio (7) del packet exige 0 hits del
nombre de usuario en el arbol pusheado y falla; el remedio (sanitize de esos 2
ficheros) esta FUERA de mi write_scope ("ningun otro fichero") y no voy a
editar resultados de otros workers ni reescribir historia del engine. El
trabajo del sync en si esta completo, pusheado y verificado; si el PI decide
que la clase username no es bloqueante, este packet queda validado tal cual.

Remedio propuesto al PI (fuera de este packet): (a) sanitize de esos 2
ficheros en commit nuevo (o rewrite si prefiere historia limpia; son 3 lineas
de path); (b) gate nuevo: antes de que un worker pushee main, clean-room sobre
LOS COMMITS ACUMULADOS (`git grep` sobre el tip local), no solo sobre el
directorio, porque el push lleva ancestros que ningun worker de este turno
escribio.

## Observacion de engine (reporte, no edit)

- Ya notada por el director en el seed: `validate()` (L207) comprueba campos y
  lane pero no deps-satisfiability (O-0033 con dependencia muerta validaba ok y
  re-disparaba queue_empty_director).
- NUEVA: el flujo push-asumido no contempla main acumulando N commits locales
  del engine sin gate clean-room; este packet asumia arbol limpio y el push
  arrastro contenido de turnos anteriores. Evidencia completa arriba.

## Contabilidad de API

Budget del packet: 2. Usadas: **3** (exceso +1 declarado): 2 author-check
fallidos por sha mal escrito mio (cada uno fue un GET real que devolvio error)
+ 1 author-check correcto. El pull, ls-remote y push son git (0 API); el
clean-room es local (0 API); este repo no tiene CI (0 GET de actions).

## Pendientes (decision del PI, ninguno toca este packet)

1. Sanitize de `O-0027-result.md` y `O-0028-clone.py` en el arbol publico.
2. Gate clean-room sobre commits acumulados antes de push de main.
3. O-0033 sigue como bloqueado documentado (dependencia muerta), no tocado.
4. Los 3 drafts del store (048311, 8e93df, bc4f21) siguen esperando el gate
   del PI; este packet NO promovio nada (sagrado).
