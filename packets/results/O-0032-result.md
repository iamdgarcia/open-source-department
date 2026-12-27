# O-0032 result: pending_drafts en el audit de pi-memory-engine

**Lane:** builder · **Fecha:** 2026-12-27 · **Worker:** BUILDER (desatendido)
**Ticket:** O-0032 (board prioridad 1: mejorar desde uso real; demanda documentada por O-0029)
**Repo:** github.com/iamdgarcia/pi-memory-engine · commit `d3e8064` en main (padre `21e1d3c`)

## Que se construyo

El metodo `audit()` de `memory.py` devolvia el estado pendiente del producto por
indirecta: solo tenia `stale_drafts` (drafts con mas de 7 dias), asi que un draft
de hace 6 dias no aparecia en ningun campo y quien llega a un root nuevo con
drafts esperando el gate no los ve. Ahora audit() devuelve tambien
`pending_drafts`: TODOS los drafts cuyo META status sea `draft`, de cualquier
edad, alimentados en el MISMO loop `drafts_dir.glob` que ya existia, sin tocar
`missing_evidence`, `stale_drafts`, `stale_semantic` ni `counts`. Cada entrada es
el id del META (lo que promote/verify consumen) o el filename del draft si el id
no se puede parsear (fallback defensivo: con el regex META actual el grupo id es
obligatorio, asi que en la practica siempre hay id). `stale_drafts` queda
exactamente igual: sigue listando filenames y sigue siendo el subconjunto de
mas de 7 dias. La CLI no cambia de firma ni de formato.

## Criterios del packet, uno a uno

1. **Sync del repo:** `git pull --ff-only` via python subprocess timeout 100
   ANTES de tocar nada: rc 0, `Already up to date.`. `git ls-remote origin main`
   = `21e1d3c6718c62905e2b40dcac09845770fc8f0c`, el tip declarado en el packet.
   Upstream no movio; no hizo falta rebase.
2. **Campo nuevo:** `pending_drafts` en el dict de `audit()`, mismo loop, mismo
   criterio de status draft del META; los 4 campos existentes intactos y el orden
   de las comprobaciones de stale intacto. Diff completo abajo.
3. **pytest local verde:** `PYTHONPATH` al clon desde el root,
   `python -m pytest tests/ -q`: **19 passed** (18 antes, 1 test nuevo), 0.60s.
   Sin freezegun ni dependencias nuevas: la retrodatacion reescribe el ts del
   META con `str.replace`, el mismo patron que promote usa con status.
4. **Corrida de demostracion** (scratch bajo `$TEMP`, borrado al final,
   verificado inexistente): init + 2 captures con evidence + `distill --days 7`
   + audit. JSON pegado abajo: `pending_drafts` con los 2 ids, `stale_drafts`
   vacio, resto de campos igual que siempre.
5. **Demo smoke:** `python examples/demo.py` desde el root: **EXIT 0**. Los
   asserts del demo son por clave (`report["counts"]`, `report["missing_evidence"]`,
   verificado leyendo el demo) y el campo nuevo no los rompe. El propio demo
   ahora imprime el audit con `pending_drafts: [3 ids]`. Scratch del demo
   borrado despues.
6. **Commit con identidad:** `git -c user.email=info@iamdgarcia.com -c
   user.name="Daniel Garcia Peña"`; verificado author Y committer:
   `git log --format="%an <%ae> | %cn <%ce>"` =
   `Daniel Garcia Peña <info@iamdgarcia.com> | Daniel Garcia Peña <info@iamdgarcia.com>`.
   author-check remoto: `author: info@iamdgarcia.com | committer: info@iamdgarcia.com | OK`.
7. **Push:** via python subprocess timeout 100s: rc 0, `21e1d3c..d3e8064
   main -> main`. Verificacion de aterrizaje: `git ls-remote origin main` =
   `d3e80649c94d23cc2607243d9648ab0ae06518c3` == HEAD local. 0 llamadas API.
8. **CI via SSR (0 API):** run `52126394203`
   (github.com/iamdgarcia/pi-memory-engine/actions/runs/52126394203). La pagina
   del run contiene el head sha `d3e80649c94d23cc` y el mensaje del commit
   ("expose pending drafts"), marcador `completed successfully`, sin marcador de
   fallo. La pagina del attempt lista los 4 jobs esperados (`test (3.10)`,
   `test (3.11)`, `test (3.12)`, `install-smoke`) con 5 iconos de check y 0 de
   error. El run `52125745344` que tambien aparece en la lista es el baseline de
   O-0031 sobre `21e1d3c`: verificado por SSR que su pagina lleva ese sha y no
   el nuestro. Nota de metodo: la primera lectura del run base salio cacheada
   (mostraba contenido viejo); re-fetch con cache-buster la corrigio.
9. **Clean-room:** `git grep -i` de las cadenas prohibidas del department sobre
   contenido trackeado (HEAD): **0 hits**. El tool `gh.py clean-room` completo
   encontro referencias solo en `.git/logs` (reflog LOCAL: identidad del proceso
   push de esta maquina, los reflog jamas viajan a GitHub; los objetos pusheados
   llevan info@iamdgarcia.com verificado) y en `__pycache__` (aceptable por
   regla). Cadenas prohibidas citadas: ninguna.
10. **Result:** este fichero, con diffs, corridas, estado CI y pendientes.
11. **Tiempo:** completo con holgura dentro de los 45 min.

## Diff completo de memory.py (21e1d3c..d3e8064)

```diff
@@ -241,7 +241,7 @@ class Store:
     # -- audit / context -----------------------------------------------------

     def audit(self) -> dict:
-        findings = {"missing_evidence": [], "stale_drafts": [], "stale_semantic": [], "counts": {}}
+        findings = {"missing_evidence": [], "pending_drafts": [], "stale_drafts": [], "stale_semantic": [], "counts": {}}
         entries = self._iter_entries()
         for store in ("semantic", "episodic", "procedural"):
             findings["counts"][store] = sum(1 for e in entries if e["store"] == store)
@@ -265,6 +265,9 @@ class Store:
             text = p.read_text(encoding="utf-8", errors="replace")
             m = META.search(text)
             if m and m.groupdict().get("status") == "draft":
+                # every draft waiting on the promote/verify gate, any age: the
+                # gate consumes ids, so list the id (filename if no parseable id)
+                findings["pending_drafts"].append(m.group("id") if m.group("id") else str(p.name))
                 try:
                     ts = datetime.fromisoformat(m.groupdict()["ts"].replace("Z", "+00:00"))
                     if datetime.now(timezone.utc) - ts > timedelta(days=7):
```

## Test nuevo (tests/test_memory.py, 37 lineas)

`test_audit_lists_pending_drafts_by_id_across_the_gate`, cubre las 3 piezas:
(a) 2 drafts frescos de distill y `pending_drafts` los lista con sus ids
mientras `stale_drafts == []`; (b) retrodatar el ts del META de un draft
(reescritura con replace, sin freezegun ni deps) lo mantiene en
`pending_drafts` Y lo anade a `stale_drafts` como filename; (c) promote del
mismo draft lo saca de `pending_drafts` y el otro draft sigue listado.

## Corrida de demostracion (scratch en $TEMP, borrado)

```
distill: ['37c55a', '09aa65']
{
 "missing_evidence": [],
 "pending_drafts": [
  "09aa65",
  "37c55a"
 ],
 "stale_drafts": [],
 "stale_semantic": [],
 "counts": {
  "semantic": 0,
  "episodic": 2,
  "procedural": 1
 }
}
OK: scratch deleted
```

## Estado

- Push a main verificado (`ls-remote` == HEAD). CI verde por SSR (run
  `52126394203`, 4 jobs, 0 fallos).
- pytest 19 passed; demo smoke EXIT 0; demostracion en scratch limpia.

## Pendientes (fuera de scope de este packet, para el director)

1. **Sync vendored:** `scripts/memory.py` del OSD (copia vendored del engine)
   NO se ha tocado: patron O-0020, se siembra como packet aparte cuando el
   director lo decida. Hasta entonces el audit del OSD sigue sin
   `pending_drafts`.
2. **Demo ensenando pending_drafts (opcional):** `examples/demo.py` ya muestra
   el campo en su salida del audit pero no assertea sobre el; si el director
   quiere que el smoke lo assertee explicitamente, packet aparte.
3. README/SKILL sin tocar: el comando audit no cambia de firma ni de formato
   CLI, y el README no enumera campos de salida.

## API_USED

1 (author-check via gh.py). El pull, ls-remote y push son git sobre HTTPS (0
API); toda la verificacion de CI fue SSR sobre paginas HTML de github.com (0
API); clean-room fue local (0 API).
