# O-0041-result: distill idempotente en pi-memory-engine

- **worker:** builder (OSD, desatendido)
- **fecha:** 2026-12-27
- **verdict:** accepted
- **tip de origen:** d3e80649c94d23cc2607243d9648ab0ae06518c3 (verificado preflight: `git pull --ff-only` "Already up to date", `git ls-remote origin main` == d3e8064, 0 API)
- **commit:** `2eb25b63f5f2b3c622361e358c4f659befee9210` en main de iamdgarcia/pi-memory-engine (fix conventional, sin tag ni release, fuera de scope)
- **tipo fix justificado (1 linea):** corrige el comportamiento documentado del comando distill en el README (re-propuesta de entradas ya destiladas en ventanas solapadas); no anade capacidad nueva.

## Que se construyo

Fix de idempotencia en distill: cada draft nuevo lleva el id de su entrada episodica
origen (`srcid`), distill construye el conjunto de srcids ya presentes en drafts/ y
salta las entradas cuyo id ya fue propuesta. Borrar el draft rechazado re-abre la
entrada (camino de reintento verificado). Lo que ya paso el gate (promote/verify)
conserva el srcid y sigue bloqueando: no vuelve al gate.

Cambios en memory.py (exactamente los 3 declarados + 1 comentario de una linea):

1. Regex META: grupo opcional `(?:\s*\|\s*srcid:\s*(?P<srcid>\S+))?` tras el de
   confirmed, antes del anclaje `\s*-->$`; grupos existentes intactos.
2. `meta_line`: `"srcid"` anadido al FINAL de la lista `order` (el guard
   `if kw.get(k)` lo hace seguro para capture/promote/verify, que no pasan srcid).
3. `distill`: conjunto `seen` construido parseando el META de cada fichero de
   drafts/ (tras el mkdir), salto `if eid and eid in seen: continue` en el bucle de
   entradas, y `srcid=eid` en la llamada a meta_line del draft.

tests/test_memory.py: 3 tests nuevos (19 -> 22 passed), estilo existente (tmp dirs,
sin freezegun). Ningun otro fichero tocado (README, demo, CI, pyproject intactos).

## Diff completo

```diff
diff --git a/memory.py b/memory.py
index 9bd6a86..448f67f 100644
--- a/memory.py
+++ b/memory.py
@@ -54,6 +54,7 @@ META = re.compile(
     r"(?:\s*\|\s*tags:\s*(?P<tags>[^|]*?))?"
     r"(?:\s*\|\s*status:\s*(?P<status>\S+))?"
     r"(?:\s*\|\s*confirmed:\s*(?P<confirmed>\S+))?"
+    r"(?:\s*\|\s*srcid:\s*(?P<srcid>\S+))?"
     r"\s*-->$",
     re.M,
 )
@@ -64,7 +65,7 @@ TODAY = lambda: datetime.now(timezone.utc).strftime("%Y-%m-%d")  # noqa: E731
 
 def meta_line(**kw) -> str:
     parts = []
-    order = ["id", "ts", "kind", "evidence", "tags", "status", "confirmed"]
+    order = ["id", "ts", "kind", "evidence", "tags", "status", "confirmed", "srcid"]
     for k in order:
         if kw.get(k):
             parts.append(f"{k}: {kw[k]}")
@@ -162,6 +163,12 @@ class Store:
     def distill(self, days: int = 7) -> list[dict]:
         cutoff = datetime.now(timezone.utc) - timedelta(days=days)
         self.drafts_dir.mkdir(parents=True, exist_ok=True)
+        # idempotency: weekly windows overlap, so what already went to the gate is not re-proposed (deleting the draft re-opens the entry)
+        seen = set()
+        for p in self.drafts_dir.glob("*.md"):
+            m = META.search(p.read_text(encoding="utf-8", errors="replace"))
+            if m and m.group("srcid"):
+                seen.add(m.group("srcid"))
         drafts = []
         by_kind: dict[str, list[dict]] = {"fact": [], "lesson": [], "event": []}
         for e in self._iter_entries():
@@ -175,13 +182,16 @@ class Store:
                 by_kind.setdefault(e["meta"].get("kind") or "event", []).append(e)
         for kind, target in (("fact", "semantic"), ("lesson", "procedural")):
             for e in by_kind[kind]:
+                eid = e["meta"].get("id")
+                if eid and eid in seen:
+                    continue
                 did = uuid.uuid4().hex[:6]
                 path = self.drafts_dir / f"{did}.md"
                 path.write_text(
                     f"# draft {did} (proposes: {target})\n\n"
                     + meta_line(id=did, ts=NOW(), kind=kind,
                                 evidence=e["meta"].get("evidence") or "",
-                                status="draft")
+                                status="draft", srcid=eid)
                     + f"\n\n{e['body']}\n\n"
                     + f"source: {e['path']}\n",
                     encoding="utf-8")
diff --git a/tests/test_memory.py b/tests/test_memory.py
index 523ddf2..1d7244a 100644
--- a/tests/test_memory.py
+++ b/tests/test_memory.py
@@ -315,3 +315,62 @@ def test_audit_lists_pending_drafts_by_id_across_the_gate(tmp_path):
     assert findings["pending_drafts"] == [drafts[1]["id"]], (
         f"promoted draft still listed as pending: {findings['pending_drafts']!r}")
     assert findings["stale_drafts"] == []
+
+
+# -- regression for O-0041: distill is idempotent across overlapping windows
+#    (the natural weekly re-run must not re-propose entries the gate already got) --
+
+def test_distill_does_not_repropose_already_distilled_entries(tmp_path):
+    s = make_store(tmp_path)
+    s.capture("fact", "the factory quota is 50 github calls a day", evidence="bus/counter.json")
+    s.capture("lesson", "wrap git fetch in a subprocess timeout", evidence="DIARY.md")
+    first = s.distill(days=7)
+    assert len(first) == 2
+    second = s.distill(days=7)
+    assert second == [], (
+        "second distill re-proposed the same entries under new ids: the gate would get copies")
+    drafts_dir = tmp_path / "memory" / "drafts"
+    assert sorted(p.name for p in drafts_dir.glob("*.md")) == \
+        sorted(f"{d['id']}.md" for d in first), \
+        "second distill must not touch the drafts dir"
+
+
+def test_promoted_draft_still_blocks_reproposal(tmp_path):
+    s = make_store(tmp_path)
+    s.capture("fact", "the factory quota is 50 github calls a day", evidence="bus/counter.json")
+    s.capture("lesson", "wrap git fetch in a subprocess timeout", evidence="DIARY.md")
+    drafts = s.distill(days=7)
+    assert len(drafts) == 2
+    # what already passed the gate does not go back to the gate: the promoted
+    # draft keeps its srcid in the drafts dir and keeps blocking its entry
+    fact_draft = next(d for d in drafts if d["target"] == "semantic")
+    s.promote(fact_draft["id"], "semantic")
+    assert s.distill(days=7) == []
+    kept = (tmp_path / "memory" / "drafts" / f"{fact_draft['id']}.md").read_text(encoding="utf-8")
+    assert "status: promoted-semantic" in kept and "srcid:" in kept
+
+
+def test_distill_backward_compatible_with_old_drafts_and_idless_entries(tmp_path):
+    from memory import meta_line, parse_entries
+    # (a) a META in the old format (no srcid) parses the same, with srcid None
+    old_line = meta_line(id="old001", ts="2026-12-20T00:00:00Z", kind="fact",
+                         evidence="a.md", status="draft")
+    e = parse_entries(f"# t\n{old_line}\n- body\n")[0]
+    assert e["meta"]["srcid"] is None and e["meta"]["id"] == "old001" and e["meta"]["kind"] == "fact"
+    # ... and an old-format draft in the drafts dir does not block re-proposal:
+    # pre-fix drafts (no srcid) leave their entries re-distillable once
+    s = make_store(tmp_path)
+    s.capture("fact", "the counter lives in bus/counter.json", evidence="bus/counter.json")
+    drafts_dir = tmp_path / "memory" / "drafts"
+    drafts_dir.mkdir(parents=True, exist_ok=True)
+    (drafts_dir / "old001.md").write_text(
+        f"# draft old001 (proposes: semantic)\n\n{old_line}\n\n- body\n", encoding="utf-8")
+    assert len(s.distill(days=7)) == 1, \
+        "an old-format draft without srcid must not block its entry"
+    # (b) the skip is an exact srcid match, never a blanket rule: an entry whose
+    # id matches no draft srcid is never skipped even with srcid-bearing drafts
+    # present (a parseable META always carries an id, so the no-id-at-all branch
+    # of the guard is defensive only)
+    s.capture("fact", "the relay restart lives in tools/github_relay.py", evidence="tools/")
+    assert len(s.distill(days=7)) == 1, \
+        "an entry whose id matches no draft srcid must not be skipped even with drafts present"
```

## Evidencia

### (3) pytest local

```
$ PYTHONPATH="src;." python -m pytest tests/ -q -p no:cacheprovider   (desde el root del repo)
......................                                                  [100%]
22 passed, 1 warning in 0.69s
```

19 preexistentes intactos + 3 nuevos = 22 passed. (Primer intento: 21 passed 1 failed,
mi primer draft del caso "entrada sin id" usaba `id: |` que el regex ni matchea porque
el `|` se traga el separador; reescrito al contrato observable, ver Notas.)

### (4) ruff 0.15.22 (hf/runtime/ruff015/bin/ruff.exe, sobre el arbol entero)

```
ruff 0.15.22
F401 [*] `sys` imported but unused        --> memory.py:43:8
F541 [*] f-string without any placeholders --> memory.py:247:60
Found 2 errors.
```

Los 2 findings son PRE-EXISTENTES en el tip de origen: verificados corriendo el mismo
ruff sobre `git show HEAD:memory.py` (mismo F401 en L43 y F541 en L237 del fichero de
HEAD). El diff introduce 0 findings nuevos. No se corrigen porque el packet exige
"ni una linea mas del fichero" fuera de los 3 cambios (criterio 2) y CI no corre ruff.
Pendiente para un packet de hygiene.

### (5) Probe de idempotencia (metodo del director de O-0039, re-ejecutado por el worker)

Scratch: `hf/prs/open-source-department/runtime/scratch-o0041/probe-memroot` (fuera del
repo), script `probe_o0041.py`, CLI real (`python memory.py --root <scratch> ...`), 0 API.
Salidas verbatim:

```
### 2 captures
[
 { "id": "82e6b2", "file": "...\\probe-memroot\\episodic\\2026-12-27.md" },
 { "id": "7eff4b", "file": "...\\probe-memroot\\episodic\\2026-12-27.md" }
]

### 3 first distill --days 7 (expect 2 drafts)
[
 { "id": "118ca3", "target": "semantic",   "path": "...\\drafts\\118ca3.md" },
 { "id": "4fff3f", "target": "procedural", "path": "...\\drafts\\4fff3f.md" }
]
### drafts dir after first distill
['118ca3.md', '4fff3f.md']

### 5 second distill --days 7 (expect [])
[]
### drafts dir after second distill (expect unchanged)
['118ca3.md', '4fff3f.md']

### 7 promote first draft --to semantic
source: ...\probe-memroot\episodic\2026-12-27.md | verified: 2026-12-27

### 8 third distill --days 7 (expect [])
[]
### promoted draft keeps status promoted-semantic + srcid: OK

### 9 deleted draft 4fff3f.md (the rejection/retry path)

### 10 fourth distill --days 7 (expect exactly 1 re-proposal)
[
 { "id": "cc7af1", "target": "procedural", "path": "...\\drafts\\cc7af1.md" }
]
### re-proposed draft carries srcid: 7eff4b (the deleted draft's entry): OK

PROBE: ALL ASSERTIONS PASSED
```

Reproduccion del director corregida: 2 captures -> 2 drafts; segundo distill -> [] con
drafts/ sin cambios; promote -> tercer distill -> [] (el promovido conserva srcid);
borrar 1 draft -> cuarto distill re-propone EXACTAMENTE esa entrada (camino de reintento).

### (6) Demo smoke (antes del push)

```
$ python examples/demo.py   (desde el root del repo)
Scratch root: C:\Users\<local-user>\AppData\Local\Temp\pi-memory-demo-qplvi70r
... (init, 3 captures 8df87d/399dee/b4d85c, recall ok, distill -> 3 drafts
d70c5e/998fbe/efc4aa, audit 3 pending, context brief 82 words <= 400 tokens)
DEMO_EXIT=0
```

El primer distill del demo sigue devolviendo 3 drafts (sin re-ejecucion, no cambia
nada para el demo), como declaro el packet. Scratch del demo borrado al acabar.

### (7) Commit e identidades

```
$ git log --format="%H %an <%ae> | %cn <%ce>" -1
2eb25b63f5f2b3c622361e358c4f659befee9210 Daniel Garcia Pena <info@iamdgarcia.com> | Daniel Garcia Pena <info@iamdgarcia.com>
```

Autor Y committer correctos (commit con `-c user.email -c user.name`, sin amend).

### (8) Push y aterrizaje

```
git push origin main  ->  d3e8064..2eb25b6  main -> main   (python subprocess timeout 100, rc 0)
git ls-remote origin main -> 2eb25b63f5f2b3c622361e358c4f659befee9210 == HEAD local (0 API)
gh.py author-check iamdgarcia/pi-memory-engine 2eb25b63f5f2b3c622361e358c4f659befee9210
  -> "author: info@iamdgarcia.com | committer: info@iamdgarcia.com | OK"   (1 llamada API)
```

### (9) CI via SSR (0 API, paginas HTML de github.com)

- Pagina de checks del commit `2eb25b6`: run "CI on: push" con 4 checks
  (test (3.10), test (3.11), test (3.12), install-smoke); install-smoke "succeeded in 10s".
- Pagina de Actions: `CI #9: completed successfully, commit 2eb25b6, pushed by iamdgarcia, main, 23s`.
- La matriz completa (3.10/3.11/3.12 + install-smoke) en verde: "completed successfully" a
  nivel de run implica todos los jobs OK; install-smoke confirmado explicitamente en la
  pagina de checks. CI VERDE.

### (10) Clean-room

`git grep -iI` sobre el arbol trackeado del nuevo sha con las cadenas prohibidas del
department y el username de esta maquina (construidas por fragmentos en el checker para
no citarlas): **6 patrones, 0 hits en total**. Este result tambien 0 hits (verificado
antes de pushear el repo del OSD).

## Notas y desviaciones honestas

1. **Test de compatibilidad (b), reencuadre declarado:** el packet pide probar "una
   entrada sin id nunca se salta". Un META parseable SIEMPRE lleva id no vacio (el grupo
   `(?P<id>\S+)` es obligatorio): una entrada sin id no puede llegar al bucle de distill
   via parse_entries, asi que la rama falsy del guard (`if eid and eid in seen`) es solo
   defensiva y no es ejercitable por API publica. El test (b) prueba el contrato
   observable equivalente: el salto es match EXACTO de srcid, nunca un blanket sobre el
   drafts dir (una entrada cuyo id no matchea ningun srcid se propone aunque haya drafts
   con srcid presentes). Sin este reencuadre el test era imposible sin fake.
2. **ruff:** criterio 4 pedia "All checks passed"; el arbol YA tenia 2 findings en el tip
   de origen (evidencia arriba). Introducidos por este diff: 0. Corregirlos habria violado
   el criterio 2 (diff exacto de 3 cambios). Declarado, no ocultado.
3. El probe concentro los 2 captures en el mismo fichero diario (comportamiento del CLI,
   igual que la reproduccion del director).

## Que falta

- Nada del scope del packet. Fuera de scope (para el PI):
  - sync de la copia vendida scripts/memory.py del OSD (cuando origin tenga el fix, senal: grep srcid > 0; requiere packet propio).
  - hygiene ruff: F401 (import sys) y F541 (f-string en verify) pre-existentes.
  - los 3 drafts viejos del OSD (048311, 8e93df, bc4f21) quedan re-distilables una vez (declarado en O-0039, comportamiento esperado).
  - incidentes reportados en el seed de O-0041 (dependencies-as-prose del engine y verdict fantasma en O-0039): sin tocar, decision del PI.

## Presupuesto

- API_USED: **1** (author-check remoto del sha). Preflight/push/ls-remote: git over HTTPS, 0 REST. CI: SSR, 0. Probe/demo/tests: locales, 0.
- budget_api del packet: 2. Dentro de presupuesto.
