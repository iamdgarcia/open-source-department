# O-0019 — pi-memory-engine: promote no arrastra la línea `source:` del draft al body promovido

**Veredicto: ACCEPTED** · repo `iamdgarcia/pi-memory-engine` · commit `8e2a498` en `main`
**API_USED: 2 de 4** (author-check 1, GET runs?head_sha 1; verify-remote/ls-remote y push no cuentan)

## Qué se construyó

Fix de una localización en `promote()` (memory.py, tras `body = entries[0]["body"]`):

```python
# distill appends a trailing "source: <path>" line to every draft body;
# the provenance written below already carries that path, so drop only
# that final line (the draft file keeps its copy for the human)
body = re.sub(r"\n*source:.*$", "", body)
```

El regex anclado a fin-de-string solo elimina la última línea que empieza por
`source:` (con sus saltos previos); cubre las dos ramas (semantic y procedural)
porque ambas usan `body`. Sin tocar: distill (el draft conserva su puntero
`source:` para el humano), la extracción de provenance (sigue leyendo el texto
completo del draft, no el body), parse_entries, meta_line, verify, context,
capture ni audit. Ni bump de versión ni README (ningún claim queda invalidado).

## Evidencia

### 1. RED primero (sin el fix): 2 failed, 16 passed

```
FAILED tests/test_memory.py::test_promote_to_semantic_body_has_no_source_line
FAILED tests/test_memory.py::test_promote_to_procedural_body_has_no_source_line
2 failed, 16 passed, 1 warning in 8.41s
```

Salida del assert semantic (el body promovido arrastra la línea):

```
'- the factory quota is 50 github calls a day\n\nsource: ...\\memory\\episodic\\2026-12-27.md
<!-- source: ...\\memory\\episodic\\2026-12-27.md | verified: 2026-12-27 -->'
E       assert not <re.Match object; span=(46, 54), match='source: '>
```

El procedural idéntico: body `"always wrap git fetch in a subprocess timeout\n\nsource: ...\n\n(source: ... | verified: ...)"`.
El guard (test 3) pasó en RED, como exigía el packet. Los 15 tests existentes
sin modificar siguieron verdes en RED (sus asserts de `source:` van sobre el
texto crudo, que mantiene el comentario/trailer).

### 2. GREEN tras el fix: 18 passed

```
PYTHONPATH=<clon> python -m pytest tests/test_memory.py -q
18 passed, 1 warning in 1.41s
```

15 existentes SIN modificar + 3 nuevos:
- `test_promote_to_semantic_body_has_no_source_line`: parse_entries(semantic) == 1 entrada, sin línea `^source: ` en el body, comentario de provenance con ruta episódica + verified presente en el store crudo.
- `test_promote_to_procedural_body_has_no_source_line`: regla sin línea `^source: ` en el body, trailer `(source: ... | verified: ...)` presente.
- `test_distill_draft_keeps_source_pointer_and_promote_returns_real_provenance`: el DRAFT conserva su línea `source: <path episódico>` y promote() devuelve provenance con ruta real, no "unknown".

### 3. Regresión context() byte-identical (viejo vs nuevo)

Mismo store reconstruido con el código viejo (git stash) y el nuevo:

```
old-code rule body drags source line: True   # el store viejo SÍ arrastra
context() old == new: True                   # 339 bytes == 339 bytes
```

Brief idéntico byte a byte: `context()` renderiza `body.splitlines()[0]`, que ya
era la línea del hecho antes y después del fix. Evidencia en
`hf/runtime/o0019_ctx_old.txt` / `o0019_ctx_new.txt` (stores en `hf/runtime/o0019_store_{old,new}/`).

### 4. Push + identidad

```
62dd6fd..8e2a498  main -> main
git log -1 --format="%an <%ae> | %cn <%ce>"
  Daniel Garcia Peña <info@iamdgarcia.com> | Daniel Garcia Peña <info@iamdgarcia.com>
verify-remote: HEAD remoto: 8e2a498c4c4eae40a1e1535eb2474d37ea129741  refs/heads/main
author-check: author: info@iamdgarcia.com | committer: info@iamdgarcia.com | OK
```

ls-remote previo al empezar: origin/main == 62dd6fd == HEAD local (sin pull necesario).

### 5. CI verde

```
GET /actions/runs?head_sha=8e2a498c4c4eae40a1e1535eb2474d37ea129741
run 52111195912 CI | status: completed | conclusion: success | total_count: 1 | HTTP 200
```

Raw completo en `packets/results/O-0019-runs-raw.txt` (1º poll, sin reintentos).

### 6. Clean-room

Escáner gh.py sobre el directorio: 4 hits, todos fuera del árbol pusheado
(2 en `.git/logs/refs/remotes/origin/main` = reflog local de git, 2 en
`__pycache__` = bytecode local, aceptable por regla). Chequeo decisivo sobre el
árbol pusheado:

```
git grep -iE "<cadenas CORP>|<usuario maquina>" HEAD  ->  0 hits en el arbol pusheado
__pycache__ trackeado: ninguno; git status limpio
```

(strings prohibidas no citadas por regla del validador)

## Dogfood cubierto

El patrón verificado en los drafts `memory/drafts/048311.md` y `8e93df.md` de
este department (terminan en `source: memory\episodic\2026-12-17.md`) es
exactamente el que el fix elimina: cualquier draft con esa línea final ahora
promociona un body limpio. Los stores ya promovidos conservan su línea
histórica (migración explícitamente fuera de scope, fix forward-looking).

## Qué falta (reservado al PI, igual que O-0016/O-0017)

- M-2 (gate verified antes de promote) y el resto de M-3 (copiar evidence al meta semántico).
- L-1 (dedup distill/promote) y L-3 (appends atómicos): diseño pendiente.
- C-1, migración de stores ya promovidos, version bump/tag/release/PyPI: fuera de scope del packet.
