# O-0005 result — Dogfood del memory engine (primera semana de memoria real)

**Lane:** builder · **Fecha:** 2026-12-17 · **Worker:** BUILDER (desatendido)
**API_USED: 0** (todo local; sin git, el engine commitea claims/results).

## 1. La memoria del engine existe y es legible por el propio engine

- `memory/episodic/2026-12-17.md`: 4 entradas escritas por el engine al cerrar
  cada packet (O-0001 accepted, O-0002 accepted, O-0003 blocked, O-0004 blocked),
  todas con `evidence:` apuntando a su packet. El `scripts/memory.py` vendored
  las parsea: `recall "verdict"` devuelve las 4, `audit` cuenta `episodic: 4`,
  `missing_evidence: []`, rc 0. El loop de captura automatica funciona.

## 2. audit corre sin crash (criterio del packet)

- Antes: `{"missing_evidence": [], "stale_drafts": [], "stale_semantic": [], "counts": {"semantic": 0, "episodic": 4, "procedural": 0}}`.
- Despues del dogfood: mismo shape con `episodic: 7`, sin flags, rc 0.

## 3. Hallazgo central de la semana: el engine no puede destilar su propia historia

`distill --days 7` sobre el estado real del department (4 eventos) devuelve
`[]`. Causa: el engine captura los veredictos como `kind: event` y distill solo
procesa `fact` y `lesson`. El carril de destilacion del engine sobre SU propia
memoria produce cero drafts tal como esta cableado. Confirma ejecutivamente el
hallazgo que O-0003 ya habia senalado ("capture --kind event es un callejon sin
salida para distill"), ahora con la semana real de memoria encima. Fix para el
director en un packet aparte (engine/ fuera de alcance aqui): capturar como
`lesson` los veredictos blocked que dejen regla derivable, o hacer que distill
incluya events con cuerpo accionable.

## 4. Reglas procedimentales propuestas (3 drafts, via nativa del engine)

Capturadas 3 lessons (la unica kind que destila a procedural) con evidencia de
`packets/results/`, y `distill` genero los drafts. Derivadas del trabajo real
de los workers de esta primera semana:

| draft | propone | regla | evidencia |
|---|---|---|---|
| `8e93df` | procedural | CI: pinnear tooling de dev a la version local antes del primer push (ruff 0.17 marco 29 hallazgos invisibles al local 0.15) y reproducir el fallo de CI localmente antes de decidir fix | packets/results/O-0002-result.md |
| `048311` | procedural | Los claims de una segunda opinion LLM son hipotesis: verificar cada uno ejecutivamente; en O-0003 el HIGH del modelo fue falso positivo y el blocker real no lo visto ningun motor | packets/results/O-0003-result.md |
| `bc4f21` | procedural | Presupuesto de API: reservar el GET de logs del step fallido dentro del presupuesto declarado (O-0004 agoto 3/3 y la causa quedo desconocida); dispatch por workflow ID, nunca por filename | packets/results/O-0004-result.md |

Cada draft tiene `status: draft`, `kind: lesson`, `evidence:` a su result, y la
evidencia existe en disco. NADA promovido ni verificado (gate PI respetado):
`semantic: 0`, `procedural: 0`, drafts intactos para revision del PI.

## 5. Self-check (assert-based)

Script inline contra el vendored `Store`: 3 drafts presentes, todos
`proposes: procedural`, evidencia empieza por `packets/results/` y existe,
7 entradas episodic parseables, audit sin flags y sin promote. Salida:
`SELF-CHECK OK`. Ademas `context --budget 400` genera el brief con las 3
lessons en Recent (el loop completo capture/dsitill/context funciona).

## 6. Observaciones menores de dogfood (para el director, no fixes aqui)

- `memory/drafts/` no existia: `distill` la crea on demand (init nunca se corrio
  para esta root; audit lo tolera). OK, pero conviene `init` en el arranque del
  repo para tener semantic/ y procedural/ desde el dia 1.
- El brief de `context` muestra doble bullet (`- (2026-12-17) - Regla ...`):
  el bug cosmico de O-0003 (C-1) visible tambien en la salida de context.
- Trampa evitada: un `|` en `--evidence` hace la entrada invisible (M-4 de
  O-0003); las evidencias de esta sesion no llevan pipes.
- Los drafts de distill citan el fichero episodico con backslash de Windows en
  `source:` (`memory\episodic\...`); cosmico, pero rompe el copy-paste de ruta
  en shells POSIX.

## 7. Que falta

- Promover/verificar los 3 drafts: gate PI (fuera de este packet).
- Fix del dead-end event->distill del engine: packet de builder contra
  pi-memory-engine (upstream) o engine/ con GO del director.

RESULT: accepted
API_USED: 0
