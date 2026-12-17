# O-0003 — Auditoría de pi-memory-engine

- **Artefacto:** repo `pi-memory-engine` (clon local `../pi-memory-engine/`), commit único `faca960`
- **Auditor:** oss-coder-pro · **Segunda opinión:** gemini-2.5-pro vía gateway laya (2 llamadas, 1 reintentada por truncado de max_tokens)
- **Llamadas a la API de GitHub: 0** (clean-room y verificación de commits fueron scans locales). Llamadas laya: 2.
- Nota de engine: el prompt del lane referencia `gh.py clean-room` como herramienta, pero no existe ningún `gh.py` en `hf/tools/`; se ejecutó el equivalente local (grep sobre ficheros git-tracked + metadata del commit). Hallazgo de engine, no del repo auditado.

## 1. Checks ejecutados (no impresiones)

### 1.1 pytest (PYTHONPATH al clon)

```
platform win32 -- Python 3.11.8, pytest-9.1.1
rootdir: ...\hf\prs\pi-memory-engine
configfile: pyproject.toml
collected 8 items

tests/test_memory.py::test_capture_writes_episodic_with_meta PASSED      [ 12%]
tests/test_memory.py::test_recall_ranks_by_terms PASSED                  [ 25%]
tests/test_memory.py::test_distill_creates_drafts_only_for_fact_and_lesson PASSED [ 37%]
tests/test_memory.py::test_promote_to_semantic_appends_with_provenance PASSED [ 50%]
tests/test_memory.py::test_promote_to_procedural_writes_rule_with_evidence PASSED [ 62%]
tests/test_memory.py::test_audit_flags_rule_without_evidence PASSED      [ 75%]
tests/test_memory.py::test_context_brief_contains_all_stores_and_respects_budget PASSED [ 87%]
tests/test_memory.py::test_parse_meta_roundtrip PASSED                   [100%]
======================== 8 passed, 1 warning in 0.23s =========================
```

8/8 PASS: consistente con el claim "8/8 tests" del packet de nacimiento.

### 1.2 Lint

No hay configuración de lint en `pyproject.toml` (ni ruff ni flake8 ni black). `python -m py_compile memory.py` → OK. Sin lint que correr.

### 1.3 Claims del README/SKILL verificados contra el código

| claim | fichero del claim | evidencia en código | resultado |
|---|---|---|---|
| tabla de 4 stores (semantic/episodic/procedural/working) | README.md | `memory.py:57-60` (Store.__init__), paths coinciden | OK |
| "semantic written by promote --to semantic only" | README.md | capture solo escribe episodic (`memory.py:130-145`) | OK (ver H-1: lo que escribe está roto) |
| "audit reports rules without evidence, drafts older than a week, semantic unconfirmed for 30 days" | README.md | `memory.py:241` (`30 * 86400`), `memory.py:251` (`timedelta(days=7)`) | OK |
| "Entries without evidence are allowed but audit flags them as anecdotal" | README.md | audit solo revisa evidence en procedural y episodic (`memory.py:233-239`); **entradas semantic sin evidence no se marcan** (y promote-to-semantic ni siquiera copia el evidence al meta) | **MISMATCH** (ver M-3) |
| "8 subcommands: init/capture/recall/distill/promote/verify/audit/context" | packet / AGENTS | argparse `memory.py:299-323`, los 8 presentes, quickstart del README corrido end-to-end (rc 0 en los 4 comandos del quickstart) | OK |
| "Python ≥ 3.10" | README.md + pyproject `requires-python = ">=3.10"` | sin features >3.10 en runtime | OK |
| "one stdlib Python file, no dependencies" | README.md | imports: argparse/json/re/sys/time/uuid/datetime/pathlib, todos stdlib | OK |
| `context --budget 400` default | README.md + SKILL.md | `memory.py:324` | OK |
| MIT | README.md | LICENSE presente, pyproject `license = "MIT"` | OK |

### 1.4 Experimentos ejecutables sobre los stores (scratch bajo hf/runtime/o0003_audit_scratch/)

1. **Visibilidad de lo promovido a semantic** (H-1): capture fact → distill → promote --to semantic → `parse_entries(MEMORY.md) = 0`, `audit counts semantic: 0`, `recall('quota github')` no devuelve la entrada, y la sección Facts del brief de `context` NO contiene el hecho promovido. Evidencia completa en la salida del experimento (transcripción + ficheros scratch).
2. **Evidence con `|`** (M-4): `capture --evidence "log.txt#L1|L2"` → la entrada queda invisible para `parse_entries` (0 entradas parseadas).
3. **Gate de verificación** (M-2): draft con `status: draft` SIN `verify` previo → `promote` lo acepta y escribe la regla igualmente.
4. **Dedup de distill** (L-1): dos `distill --days 1` consecutivos crean 2 drafts duplicados del mismo episodio.
5. **Budget de context** (M-5, confirma a la segunda opinión): 30 episodios (~630 palabras) con `--budget 400` → brief de 11 líneas / 99 palabras (presupuesto real ~307 palabras): truncado por LÍNEAS contra un presupuesto de PALABRAS.

### 1.5 Clean-room (repo público)

Scan local (grep) de los strings prohibidos sobre todos los ficheros git-tracked + metadata del commit (autor/committer/mensaje): **strings prohibidas: 0 hits**. Árbol de trabajo limpio (`git status --porcelain` vacío).

### 1.6 Firmas de identidad (commits recientes)

```
faca960 author=Daniel Garcia Peña <info@iamdgarcia.com> committer=Daniel Garcia Peña <info@iamdgarcia.com>
```

Autor y committer correctos (identidad con email con scope de carpeta, la requerida para repos públicos). Repo de 1 commit (release inicial v0.1.0).

## 2. Segunda opinión (gateway laya, gemini-2.5-pro)

Revisión a ciegas de `memory.py` + README (sin pasarle mis hallazgos). Veredicto citado del modelo:

> "**VERDICT: FAIL**. The `AttributeError` crash in the core `promote` function is a release blocker. The race condition leading to data loss is also critical for a system designed for continuous operation."

Hallazgos del modelo y mi verificación ejecutable de cada uno:

| claim del modelo | mi verificación |
|---|---|
| HIGH: promote crashea con AttributeError si el draft no tiene línea `source:` | **REFUTADO ejecutivamente**: `memory.py:195` tiene el guard `source.group(1) if source else 'unknown'`; promote con draft sin source funcionó (provenance "source: unknown") |
| LOW: promote escribe `id: None` con draft malformado | **REFUTADO**: `meta_line` filtra valores falsy (`memory.py:69`); el id se omite, no se escribe None |
| MEDIUM: budget de context trunca por líneas contra un presupuesto de palabras | **CONFIRMADO** (experimento 1.4.5: 99/307 palabras) |
| MEDIUM: read-modify-write no atómico en promote/verify (race) | Confirmado por lectura del código; para CLI monousuario es LOW, pero el framing "24/7 multi-worker" lo hace relevante |
| LOW: verify usa búsqueda de substring en vez del regex META (frágil) | **CONFIRMADO** (`memory.py:217`) |
| capture --kind event es un callejón sin salida para distill | **CONFIRMADO**: distill solo procesa fact/lesson (`memory.py:172`); el README no lo aclara |
| Security: sin hallazgos | Coincide con mi revisión (sin eval/exec, sin red, sin desserialización de terceros) |

La segunda opinión FALLÓ en capturar el bug principal (H-1 abajo), que es el que bloquea de verdad. Entre ambos motores: el FAIL del modelo se apoyaba en un falso positivo, pero el audit sigue siendo FAIL por el bug que yo verifiqué ejecutivamente.

## 3. Hallazgos rankeados

1. **H-1 (HIGH, bloqueante) — `promote --to semantic` corrompe la línea de meta y la entrada promovida se vuelve invisible para el propio engine.** `memory.py:199`: el provenance (`source: ... | verified: ...`) se concatena en la MISMA línea DESPUÉS del `-->`, y el regex META (`memory.py:50`) exige que la línea termine en `-->`. Demostrado ejecutivamente: tras promote, `parse_entries` devuelve 0 entradas, `audit` cuenta 0 en semantic, `recall` no encuentra el hecho, y el brief de `context` no lo incluye. El test `test_promote_to_semantic_appends_with_provenance` no lo pilla porque solo comprueba substrings en el texto crudo, y `test_context_brief_contains_all_stores_and_respects_budget` pasa por accidente (el hecho se cuela por la sección episodic). Para un producto cuyo core es recall/context/audit, esto derrota el loop completo del store semántico. Bug hermano cosmético en la misma línea: el body se escribe con doble bullet (`- - texto`).
2. **M-2 (MEDIUM) — el gate de promoción no está aplicado en código.** `memory.py:186-212`: promote no comprueba `status: verified`; cualquier draft puede promoverse sin `verify`. El README ("let a human (or a PI gate) promote") y SKILL.md venden el gate como garantía; en código es honor-system. Decisión de diseño pendiente (¿exigir verified en promote, o documentar que verify es solo un sello?): es para el director.
3. **M-3 (MEDIUM) — claim del README sin sustento en semantic.** README.md, sección "The four stores": "Entries without one are allowed but `audit` flags them as anecdotal". Falso para semantic: `memory.py:233-239` solo revisa evidence en procedural y episodic, y promote-to-semantic ni siquiera copia el evidence del draft al meta. Cada número/claim del README debe existir en código: este no existe.
4. **M-4 (MEDIUM-LOW) — un `|` en `--evidence` hace la entrada invisible.** `memory.py:50-58` (grupo `evidence:[^|]*?`): demostrado, 0 entradas parseadas. Fallo silencioso de ingesta; el usuario no se entera.
5. **M-5 (MEDIUM-LOW) — budget de context trunca por líneas contra un presupuesto de palabras.** `memory.py:277-279`: demostrado, 99/307 palabras. El brief pierde la mayoría del contenido con muchos episodios cortos; dirección conservadora (no desborda), pero incumple lo que el flag promete.
6. **L-1 (LOW) — distill sin dedup y promote sin chequeo de duplicados.** `memory.py:157-184`: re-ejecutar distill duplica drafts; promover dos veces el mismo hecho crea reglas/hechos duplicados.
7. **L-2 (LOW) — verify() frágil** (`memory.py:217`): substring search; un id citado en un body podría verificar el draft equivocado. Coincide con la segunda opinión.
8. **L-3 (LOW) — appends no atómicos** (`memory.py:140`, `memory.py:198`): race teórica multi-proceso; relevante solo por el framing 24/7 multi-worker del producto.
9. **C-1 (cosmético) —** `init` escribe cabecera `# Memory memory` (stem "MEMORY" + " memory"); y el README dice que procedural se escribe "by promote only" pero init también crea `000-example-rule.md` (ejemplo intencional, citarlo en el README).

## 4. Veredicto

**FAIL (bloqueante: H-1).** Los tests pasan (8/8), el clean-room está limpio (0 hits), las identidades son correctas, el quickstart funciona, y no hay exceso de ingeniería (la segunda opinión coincide en que el diseño es apropiadamente simple). Pero el bug H-1 es ejecutivamente demostrado y derrota el claim central del producto: lo que promocionas a semantic desaparece de recall, context y audit. Los tests existentes no lo detectan (test mal diseñado, `or True` en `tests/test_memory.py:70`). La segunda opinión (gemini-2.5-pro) da FAIL aunque su blocker citado resultó ser un falso positivo; el audit falla por evidencia propia verificada.

## 5. Packet de fix propuesto

**F-0001 (builder): fix de H-1 + suite de regresión de parseo post-promote.**
1. `memory.py:199`: escribir el provenance en la línea siguiente al meta (o dentro del meta como campo `source:`), y no duplicar el bullet (`- {body}` sin prefijo si body ya empieza por `- `).
2. Test de regresión nuevo: tras `promote --to semantic`, `parse_entries(semantic) >= 1` Y `recall` encuentra el hecho Y `context` lo incluye en Facts Y `audit counts.semantic >= 1` (el test actual de promote debe dejar de mirar substrings crudos).
3. Arreglo barato del mismo pase: M-4 (sanitizar `|` en evidence o documentarlo), M-5 (truncar por palabras, no por líneas), L-2 (usar META en verify).
4. Decisiones al director (no del builder): M-2 (¿promote exige verified?) y M-3 (¿audit marca semantic sin evidence, o el README baja el claim?).
5. Añadir config de lint mínima (ruff) al `pyproject.toml`.

---
RESULT: blocked
API_USED: 0
