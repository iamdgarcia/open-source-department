# O-0027 result — regenerar examples/report.sample.md de determinize con hanging_git (v0.2)

- worker: builder (osd engine), 2026-12-27 ~14:00-14:10Z
- repo: `hf/prs/determinize` (iamdgarcia/determinize), lane builder
- cierre del pendiente "Que falta" de O-0011: el sample vuelve a ser la salida fiel del CLI.

## Qué hice

1. **git pull** (python subprocess timeout 100s): `Already up to date.` Tip remoto antes y
   después del pull: `c9a8aea6470f8f83281fdc95b220a96803b68381` (paridad con origin
   confirmada con `git ls-remote origin main`).
2. **Rerun del CLI sobre el fixture intacto** (`examples/fixture_session.jsonl`,
   sha256 `38ea65c67c429d4d2af0857dccb4d768cc0ffa437ec25b41128bd15cb8c3637f`, 16 líneas,
   solo lectura, sin tocar): `--out` a scratch en $TEMP
   (`C:\Users\<local-user>\AppData\Local\Temp\determinize-O-0027`, nunca al árbol del repo).
   Salida cruda de consola del run del worker:

   ```
   [ok] fixture_session.jsonl: 5 flows, ~413 tokens waste
   [ok] report -> C:\Users\<local-user>\AppData\Local\Temp\determinize-O-0027/report.md
   ```

   Reproduce el pre-check del director (5 flows, ~413 tokens, hanging_git incluido):
   sin discrepancia que anotar.
3. **Sample regenerado**: el `report.md` del scratch se copió byte-exacto a
   `examples/report.sample.md` (13 insertions, 7 deletions; diff verificado). README.md:
   **0 cambios** (la referencia "see examples/report.sample.md for the report format on a
   synthetic session" sigue siendo cierta tal cual; SKILL.md sin referencias, intacto).

## Bloque de flows pegado del run (details del nuevo sample)

```
# determinize report

tool calls analyzed: 8 | flows detected: 5 | estimated wasted context: ~413 tokens

Estimates: chars/4 per result + 60 tokens overhead per avoidable call.

| # | flow | occurrences | est. waste (tokens) | deterministic fix |
|---|------|-------------|---------------------|-------------------|
| 1 | commands re-tried right after failing | 1 | ~78 | wrap the flaky command in flows/guarded.sh: timeout + one retry + the environment fix baked in; the model stops re-deriving the workaround |
| 2 | network git commands run bare (no timeout) | 2 | ~138 | run every network git (fetch/clone/pull/ls-remote) through flows/gitwrap.py: a python subprocess with timeout=100; a hung git transport pins the whole session for minutes |
| 3 | environment prologue re-typed in shell calls | 1 | ~68 | write the exports once to flows/env.sh and make the harness source it (hook or first instruction); the model never re-derives TLS/proxy boilerplate |
| 4 | files re-read with no edit in between | 1 | ~65 | bundle the files once (flows/ctx.sh) or keep a project map; the model re-reads because the transcript no longer trusts its own context |
| 5 | read-only commands re-run with no edit in between | 1 | ~64 | capture the result once (append to a scratch file or the task state); or turn the query into a script whose name says what it returns |

### 2. network git commands run bare (no timeout) (`hanging_git`)
- spec: `flows/gitwrap.py <git args...> (subprocess timeout=100, exit 124 on hang)`
- `git fetch origin main`
- `git fetch origin main`
```

Formato preservado: cabecera de 3 contadores + tabla de 5 columnas + details con spec y
evidencia por flow. Los 4 flows previos (retry_loop, env_preamble, repeat_read,
readonly_rerun) intactos, renumerados 1/3/4/5 con hanging_git como #2. La spec de
hanging_git es consistente con la tabla del README (flows/gitwrap.py, subprocess
timeout=100, exit 124 on hang).

## Verificaciones (criterios de aceptación)

- (1) pull subprocess timeout 100s OK; tip remoto registrado: c9a8aea → sin novedad upstream.
- (2) rerun sobre fixture intacto, --out a $TEMP; salida cruda pegada arriba; números del
  run real del worker, no copiados del packet (coinciden: 8 calls, 5 flows, ~413 tokens).
- (3) formato del sample preservado; hanging_git añadido sin romper los 4 flows previos.
- (4) pytest local verde con PYTHONPATH al clon: **5 passed** (tests/ sin cambios).
- (5) commit `25c5272` con `-c user.email=info@iamdgarcia.com`; author Y committer
  verificados: `Daniel Garcia Peña <info@iamdgarcia.com> | Daniel Garcia Peña <info@iamdgarcia.com>`.
- (6) push via subprocess timeout 100s OK (`c9a8aea..25c5272 main -> main`);
  `git ls-remote origin main` = `25c527206e0275828264cdf86e044798c0f95c1a` == HEAD local (0 API).
- (7) clean-room: git grep -i sobre contenido trackeado con las 4 cadenas prohibidas del
  department: **0 hits** (strings prohibidas no citadas aqui por regla del validador).
- (8) CI confirmada SIN coste de API (página SSR de github.com/actions/workflows/ci.yml,
  como O-0013): run 52119614200 para commit 25c5272 = WORKFLOW_RUN_STATUS_COMPLETED /
  WORKFLOW_RUN_CONCLUSION_SUCCESS.
- (9) scratch borrado (verificado inexistente); `git status --porcelain` vacío tras el push.

## Qué falta

- Nada de este packet. Pendiente preexistente fuera de alcance: `flows/` no existe como
  directorio en el repo (el scaffold vive como spec en el report; el commit v0.2.0 no
  trackeó ningún fichero bajo flows/), sin acción pedida.

RESULT: accepted
API_USED: 0
