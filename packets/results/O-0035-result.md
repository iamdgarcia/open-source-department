# O-0035 result: sanitizar los 3 hits de username local en el árbol público

Fecha: 2026-12-27 · lane: builder · packet: `packets/O-0035-builder-sanitize-username-hits.md`
Repo: `iamdgarcia/open-source-department` (main)

## Qué se hizo

Un commit adelante en main que sustituye el substring del username local por el
placeholder `<local-user>` en los 2 ficheros trackeados que lo contenían:
exactamente 3 reemplazos (2 en `packets/results/O-0027-result.md`, 1 en
`packets/results/O-0028-clone.py`), nada más. El valor de evidencia de ambos
ficheros se conserva: las rutas siguen leyéndose, solo desaparece el nombre de
usuario. El push lleva también este result (viaja en el árbol, verificado antes
del push).

## Estado de partida (preflight)

- origin/main al empezar: `3e79322c57e629ce612365ef1cc1640ba8dd198e`
  (verificado con `git ls-remote origin main`, 0 llamadas API; no se movió,
  no hizo falta pull).
- HEAD local al empezar: `d42377a0b18f060e37330efc0a07048caf590043`
  (`claim: O-0035 by osd engine`), 2 commits por delante de origin
  (seed del packet `5b3d2dc` + claim `d42377a`). Nota: el packet describía
  partida en `2ef2e4c` con el append del engine en `memory/episodic/2026-12-27.md`
  sin commitear; entre seed y ejecución el propio engine commiteó seed + claim
  (incluido ese append), de modo que el working tree de partida estaba limpio.
  Los 3 hits seguían vivos y en las mismas líneas que diagnosticó el director.
- `git grep -c` del username sobre HEAD (antes):

  ```
  HEAD:packets/results/O-0027-result.md:2
  HEAD:packets/results/O-0028-clone.py:1
  ```

## Diff aplicado (verbatim de `git diff`; en las líneas "antes" el username se
enmascara como `<user-masked>` para que este result tenga 0 hits)

```diff
diff --git a/packets/results/O-0027-result.md b/packets/results/O-0027-result.md
index 97a513f..558965f 100644
--- a/packets/results/O-0027-result.md
+++ b/packets/results/O-0027-result.md
@@ -12,12 +12,12 @@
 2. **Rerun del CLI sobre el fixture intacto** (`examples/fixture_session.jsonl`,
    sha256 `38ea65c67c429d4d2af0857dccb4d768cc0ffa437ec25b41128bd15cb8c3637f`, 16 líneas,
    solo lectura, sin tocar): `--out` a scratch en $TEMP
-   (`C:\Users\<user-masked>\AppData\Local\Temp\determinize-O-0027`, nunca al árbol del repo).
+   (`C:\Users\<local-user>\AppData\Local\Temp\determinize-O-0027`, nunca al árbol del repo).
    Salida cruda de consola del run del worker:

    ```
    [ok] fixture_session.jsonl: 5 flows, ~413 tokens waste
-   [ok] report -> C:\Users\<user-masked>\AppData\Local\Temp\determinize-O-0027/report.md
+   [ok] report -> C:\Users\<local-user>\AppData\Local\Temp\determinize-O-0027/report.md
    ```

    Reproduce el pre-check del director (5 flows, ~413 tokens, hanging_git incluido):
diff --git a/packets/results/O-0028-clone.py b/packets/results/O-0028-clone.py
index 2b79110..9d2f80b 100644
--- a/packets/results/O-0028-clone.py
+++ b/packets/results/O-0028-clone.py
@@ -8,7 +8,7 @@ try:
 except Exception:
     pass

-HF = Path(r"C:/Users/<user-masked>/Desktop/proyectos/hf")
+HF = Path(r"C:/Users/<local-user>/Desktop/proyectos/hf")
 WORK = HF / "runtime" / "_memory_publish_o0028"
 PEM = HF / "cacert_1.clean.pem"
 env = {**os.environ,
```

`git diff --stat`: 2 files changed, 3 insertions(+), 3 deletions(-). Solo esas
3 líneas; el resto del contenido de ambos ficheros intacto.

## Verificación

- Counts de grep del username: antes 3 hits (2 + 1, bloque anterior); después
  **0 hits** con `git grep` sobre el tip local nuevo y sobre el working tree
  (exit 1, sin output), verificado tras el commit y antes del push.
- Cadenas prohibidas de `CORP_RE` (`engine/osd_loop.py`, solo lectura) con
  `git grep -i` sobre el tip local nuevo: strings prohibidas: 0 hits.
- `pytest tests/ -q` con `PYTHONPATH` al root del repo (guard respetado,
  lección 4): **8 passed**, 1 warning (summary de pytest/anyio, sin fallos);
  `tests/` sin ninguna modificación.
- Commit con `-c user.email=info@iamdgarcia.com -c user.name="Daniel Garcia Peña"`;
  author Y committer verificados con
  `git log --format="%an <%ae> | %cn <%ce>"` (ambos `info@iamdgarcia.com`).
- Push vía subprocess de python con timeout 100s (regla permanente). Aterrizaje:
  `git ls-remote origin main` == HEAD local tras el push (0 API) + author-check
  remoto del sha pushed (1 llamada API).
- Este repo no tiene workflow de CI: verificación post-push = ls-remote +
  author-check, sin GETs de actions que contar.
- `git status --porcelain` tras todo: limpio (el append de
  `memory/episodic/2026-12-27.md` ya fue commiteado por el engine en `d42377a`;
  no quedó nada sin commitear dentro ni fuera del write_scope).

## Qué falta / notas para el PI

- El username sigue vivo en la HISTORIA de origin/main (entró con `47b88a9` y
  `21e45c6`, diagnóstico en `packets/results/O-0034-result.md`); este remedio es
  commit adelante sin rewrite ni force-push, según packet. Si el PI quiere
  historia limpia, esa decisión es suya.
- Fix estructural pendiente en engine/ (reportado, no editado): el flujo push no
  audita los commits acumulados antes de pushear main (O-0034 empujó leaks de
  turnos anteriores sin que nadie los viera); y `validate()` L207 no comprueba
  deps-satisfiability (O-0033 sigue inclaimable por dependencia muerta).

API_USED: 1
