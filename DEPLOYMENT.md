# Deployment — OSD 24/7 en esta máquina

Estado: DEPLOYED (fecha: 2026-12-17). Instancia local: `hf/prs/open-source-department`.

## Arranque

- **Escritorio: `open_source_department.pyw` (doble click)**. Abre el panel y hace
  AUTO-ARRANQUE del engine si no estaba corriendo (el lock evita dobles engines).
- Panel a mano: `python scripts/panel.py` (Arrancar 24/7 / Parar / Ciclo ahora / Plan /
  Abrir logs / Push clean-room).
- Detached sin panel: `pythonw engine/osd_loop.py`.
- Primer día: budgets en runtime_state/state.json (workers 8, github_budget 25, community 2/día).

## Logs para auditoría (pidelos al agente cuando quieras)

- `runtime_state/logs/<día>/<tag>-<hora>.log` — prompt + OUTPUT COMPLETO de cada worker
  (desde el fix 17-dic; antes solo el tail de 400 chars en events).
- `runtime_state/events.jsonl` — eventos del engine (claim/done/validate/halt, desde 17-dic 06:12).
- `runtime_state/logs/panel.log` — acciones del panel (arranques, stops, pushes).
- `packets/results/` — los informes de los workers con evidencia (van al repo público).
- `memory/episodic/` — memoria episódica que el engine auto-captura.

## Parada / kill switch

- Elegante: botón Parar (o `runtime_state/STOP` a mano) — termina al acabar el ciclo en curso.
- Duro: matar el pid del lock (`runtime_state/engine.lock`), o taskkill del python del engine.
- El panel NO mata el engine al cerrarse (cerrar panel ≠ parar trabajo).

## Límites honestos

- 24/7 = mientras el PC esté encendido. No hay auto-wake tras reinicio (Task Scheduler fuera de hf/ = sin GO). Lanzador en Desktop: open_source_department.pyw (auto-arranca engine + panel; doble engine imposible por lock de vida completa).
- Los workers consumen la cuota global de GitHub (~50/día compartida con la fábrica). El engine lleva SU contador y para de reclamar al agotarlo; el contador humano (bus/counter.json de hf/) se anota a mano al cierre del día.
- Comunidad: max 2 comentarios/día, con claim-check y regla de evidencia. Riesgo reputacional aceptado por mandato del PI (17-dic).
- dev.to: solo release notes (mandato 1-dic + autonomía 9-nov), vía GitHub Action.
- Papers: NUNCA automáticos.
- Promoción de memoria (semantic/procedural): SOLO gate PI. El engine solo captura episódico y destila drafts.

## Qué mirar cada día

1. `git log --oneline -10` en este repo (claims/results del engine).
2. `packets/results/` (los workers dejan registro con evidencia).
3. `runtime_state/events.jsonl` (cola de eventos del engine).
4. `memory/` (episódico automático + drafts del distill para revisar/promover).

## Dogfooding

La memoria del department es el caso de uso del producto pi-memory-engine:
los drafts que salgan de trabajo real se convierten en el changelog de
aprendizajes del repo público (y en rules si el PI los promueve).
