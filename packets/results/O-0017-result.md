# O-0017 — Fix M-4, M-5 y L-2 de la auditoría O-0003 en pi-memory-engine

**Veredicto: ACCEPTED (pending PI review).** Los 3 hallazgos baratos que O-0003 dejó
abiertos (M-4 pipe en evidence/tags, M-5 truncado por líneas contra presupuesto de
palabras, L-2 verify por substring) están arreglados en `iamdgarcia/pi-memory-engine`
main, con RED→GREEN documentado, los 11 tests existentes intactos, CI verde y
identidad verificada.

## Qué se construyó

Repo: `iamdgarcia/pi-memory-engine` (clon `hf/prs/pi-memory-engine`).
Commit: **62dd6fd** `fix: reject pipes in capture meta, truncate context by words, verify by META id`
Push: `d50abcb..62dd6fd main -> main` (rc 0). Ni un cambio más: 2 ficheros,
+99/-4, regex META intacto, meta_line() intacta, promote/audit/distill intactos.

1. **M-4** (`memory.py`, capture ~L115): rechazo con `SystemExit` y mensaje claro de
   cualquier `|` en `--evidence` o `--tags` ANTES de escribir nada. Rechazar, no
   sanitizar (sanitizar falsificaría el puntero de evidencia). Verificado también por
   CLI: `python memory.py capture ... --evidence "log.txt#L1|L2"` → rc 1 con el mensaje,
   y el store queda sin fichero episodic (cero escritura parcial).
2. **M-5** (`memory.py`, context ~L288): truncado por PALABRAS conservando líneas
   enteras: acumula líneas mientras el total no exceda `max_words = int(budget/1.3)`,
   descarta la línea que desbordaría (y lo que venga después) y añade
   `[... truncated to budget]`; el brief final, marcador incluido, no excede max_words.
3. **L-2** (`memory.py`, verify ~L226): match del draft por `META.search` comparando
   grupo `id` con entry_id (y grupo `status == draft`), mismo replace y mismo mensaje
   de retorno.

Tests: 4 nuevos en `tests/test_memory.py` (los 11 existentes SIN modificar):
repro M-4 (evidence y tags, SystemExit + cero entradas parseables + cero línea META
parcial), repro M-5 (≤307 palabras + marcador), guard M-5 (store pequeño y budget 400
no trunca), repro L-2 (draft primero en orden sorted cita en su BODY el id del segundo;
verify(segundo_id) verifica el fichero cuyo META id == segundo_id).

## Evidencia

**RED primero** (memory.py sin tocar): `3 failed, 12 passed` — fallan exactamente los
repros (1), (2) y (4); el guard (3) y los 11 existentes pasan.

```
FAILED tests/test_memory.py::test_capture_rejects_pipe_in_evidence_and_tags
E  AssertionError: capture must reject '|' in --evidence/--tags with SystemExit: ...
E  assert 0 == 2                       <- capture aceptó el pipe y escribió invisible

FAILED tests/test_memory.py::test_context_truncates_by_words_not_lines
E  AssertionError: context brief has 475 words, budget is 307:
E  truncation counts lines against a words budget

FAILED tests/test_memory.py::test_verify_matches_by_meta_id_not_body_substring
E  AssertionError: verify must flip the draft whose META id matches
E  assert 'status: verified' in '...id: bbb222 ... | status: draft -->...'
   <- el substring match verificó aaa111 (cuyo BODY cita "id: bbb222"); bbb222 quedó draft
```

Nota honesta: la primera corrida RED del test L-2 falló por un bug MÍO del test
(`drafts.mkdir` sin `exist_ok=True`, porque `s.init()` ya crea drafts/); corregí el
test, no el código, y el segundo RED ya muestra el fallo real del producto (verify
equivocado). El repro M-5 cuadra con O-0003 experimento 1.4.5: brief por encima del
presupuesto porque el recorte contaba líneas.

**GREEN** (tras los 3 fixes): `15 passed, 1 warning in 0.67s` (11 existentes + 4
nuevos), PYTHONPATH al clon, pytest 9.1.1 (mismo pin que CI).

**Regresión byte-a-byte del guard M-5**: `context(budget=400)` sobre el mismo store
pequeño construido dos veces (código viejo vs nuevo) → `BYTE-IDENTICAL: True`. El test
guard (3) además pasa en RED y en GREEN.

**Clean-room**: 0 hits de las cadenas prohibidas y del usuario de esta máquina en el
árbol tracked pusheado (git grep sobre HEAD: NONE). Los únicos hits del checker son
`__pycache__` (aceptable por regla) y 2 entradas en `.git/logs/refs/remotes/origin/main`
(metadato LOCAL del reflog que graba quién hizo push desde esta máquina; nunca forma
parte del árbol pusheado).

**Push y aterrizaje**: subprocess timeout 100s, rc 0, `d50abcb..62dd6fd main -> main`;
`gh.py verify-remote` → HEAD remoto `62dd6fd4bda74e0b490cb5471bc476b16d2f0958`;
`gh.py author-check` → `author: info@iamdgarcia.com | committer: info@iamdgarcia.com | OK`
(`git log --format="%an <%ae> | %cn <%ce>"` local coincide).

**CI**: GET `/actions/runs?head_sha=62dd6fd...` → run **52109197218**, workflow CI,
`status: completed | conclusion: success` (raw completo en
`packets/results/O-0017-runs-raw.txt`). Primera consulta lo encontró `queued`; tras
esperar, completado con éxito al primer intento post-cola (sin ciclos de fix).

## Qué falta (fuera de alcance por diseño del packet)

- M-2 (gate verified antes de promote) y el resto de M-3 (copiar evidence del draft al
  meta semántico): decisiones de diseño reservadas al PI, igual que en O-0016.
- L-1 (dedup distill/promote) y L-3 (appends atómicos): diseño pendiente.
- Línea `source:` que distill arrastra al body semántico (notada en O-0016).
- El rechazo de `|` hoy cubre capture; los drafts escritos a mano por el agente con `|`
  en su meta seguirían invisibles para parse_entries (validación solo en el límite de
  capture, tal como pedía el packet).

API_USED: 3 de 4 (author-check 1, GET runs?head_sha 2; verify-remote/ls-remote y push
usan git/relay, no cuentan).
