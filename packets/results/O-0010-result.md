# O-0010 result: Plugin livekit-plugins-boundary-interruption v0.1.0

Builder, 18-dic. **Veredicto: GO ejecutado.** Repo público creado y pusheado:
**github.com/iamdgarcia/livekit-plugins-boundary-interruption** (main,
commit raíz `dad767f`, 10 ficheros). Paquete local espejo en
`hf/prs/livekit-plugins-boundary-interruption/`. Tests offline 8/8 contra el
vendor 1.9.4 real. Clean-room 0 hits.

## 1. Race-check (documentado, criterio GO/NO-GO)

Criterio (heredado del GO de O-0006): si existe un tercero VIVO que ya haya
publicado un InterruptionDetector de terceros CON REGLAS DE FRONTERA sobre
livekit-agents 1.9.x -> NO-GO, no se crea repo. Llamadas usadas:

- `GET /search/repositories?q=livekit+interruption&per_page=30&sort=updated`:
  67 resultados (2 capturados en el print truncado de gh.py: `devloperds/Maaya`
  push 17-dic = APP de voz para ventas, no un plugin; el resto del listado no
  llegó a disco por truncado local, no por fallo de la API).
- `GET /search/code?q=InterruptionDetector+in:file+language:python+-org:livekit&per_page=50`
  (respuesta completa en `runtime/racecheck_o0010_code.json`): 167 hits; 50
  capturados. 49/50 son apps de voz genéricas con ficheros propios de
  interrupción, no plugins de livekit. El único candidato in-lane:
  `di-osc/livekit-plugins-chinese` (`livekit-plugins-duplexjev-detectors`).
- `GET /repos/di-osc/livekit-plugins-chinese` (verificación del más
  prometedor): público, no fork, 60 estrellas, creado 2025-03-31, push
  17-dic 05:38Z.
- Chequeo gratis del código (raw.githubusercontent, no cuenta): su
  `interruption.py` es un detector DE AUDIO que llama a un gateway hospedado
  (`/v1/decide`, pregunta `barge_in`), NO subclassa el ABC de 1.9.4: parchea
  `AgentActivity._resolve_interruption_detection` e importa sentinels
  privados (`_FlushSentinel` etc.), escrito contra el 1.9 pre-hook.

**GO**: nadie tiene publicado un InterruptionDetector de reglas de frontera
(sin audio) sobre el hook oficial de 1.9.4. El de di-osc es otro sub-carril
(gateway de audio, patch de internals), no colisiona. Nombre libre en PyPI
(404, chequeo gratis) y no existe repo con ese nombre (el POST habría dado
422; dio 201).

## 2. Qué se construyó

- `livekit/plugins/boundary_interruption/interruption.py`: port 1:1 del
  detector del spike (`BoundaryInterruptionDetector` + stream renombrado a
  público `BoundaryInterruptionStream`), SIN reescribir la lógica de reglas.
  Addition (a) del GO: cada veredicto emite `InterruptionMetrics` vía
  `metrics_collected` en el detector, con el mismo patrón de
  `InterruptionStreamBase` upstream: `num_interruptions`/`num_backchannels`
  por veredicto (`agent_ended` inconclusivo no cuenta como backchannel),
  `detection_delay` = tiempo del onset del solape al veredicto (0.0 exacto en
  barge-in inmediato), `total_duration`/`prediction_duration`/`num_requests`
  = 0 (regla sin inferencia), `metadata` con model_name/model_provider.
- `__init__.py` exporta detector + stream + `__version__` 0.1.0; `py.typed`.
- `pyproject.toml` (hatchling, plantilla krisp) con los pins del packet:
  `livekit==1.2.1`, `livekit-protocol==2.0.1`, `livekit-api>=2.0.1`,
  `livekit-local-inference>=0.3.0`, más `livekit-agents>=1.9.4` (el import
  objetivo; krisp lo declara igual; sin él el paquete no instala en un env
  limpio). `requires-python >= 3.10` (upstream 1.9.4; el match/case lo exige).
- `tests/`: conftest bootstrap offline (vendor via `LIVEKIT_AGENTS_VENDOR` o
  el vendor del spike hermano, stub de `livekit.local_inference`, extensión de
  `livekit.__path__`) + los 7 tests del spike (import cambiado al paquete) +
  1 nuevo de metrics.
- README autoexplicativo: qué aprendes (la regla de frontera con sus 2
  números), qué hacer (wiring AgentSession verbatim + listener de metrics),
  mapping de campos, tests offline, related (thinking-backchannel).
- LICENSE MIT, .gitignore, pytest.ini (asyncio_mode=auto).

**Dos bugs reales encontrados por el metrics-test durante el port** (el spike
no los destapó porque nunca emitía eventos):

1. Faltaba `super().__init__()`: el EventEmitter de rtc inicializa `_events`
   en su __init__; sin la llamada, el primer `emit("metrics_collected")`
   revienta con AttributeError. Fix 1 línea + comentario.
2. Mezcla de relojes: en veredicto inmediato, `detected_at` venía del clock
   inyectable mientras `started_at` viene del frame de STT (epoch wall). Con
   FakeClock eso producía `detection_delay` NEGATIVO (-3.0). Fix: el veredicto
   inmediato aterriza en tiempo de evento sobre `started_at` (delay 0.0
   exacto, coherente con el camino diferido que usa `ended_at`).

## 3. Evidencia

**pytest offline** (vendor 1.9.4, PYTHONPATH al repo, 8/8):

```
tests/test_boundary_detector.py::test_matches_upstream_contract PASSED
tests/test_boundary_detector.py::test_backchannel_near_turn_start PASSED
tests/test_boundary_detector.py::test_late_overlap_interrupts_immediately PASSED
tests/test_boundary_detector.py::test_long_overlap_from_turn_start_interrupts PASSED
tests/test_boundary_detector.py::test_agent_ended_overlap_never_interrupts PASSED
tests/test_boundary_detector.py::test_no_verdict_without_agent_speech PASSED
tests/test_boundary_detector.py::test_agent_speech_end_resets_state PASSED
tests/test_boundary_detector.py::test_metrics_collected_per_verdict PASSED
======================== 8 passed, 1 warning in 5.16s =========================
```

(warning = PytestAssertRewriteWarning de anyio, ajeno al paquete.)

**Import contra el vendor 1.9.4** (bootstrap idéntico al conftest):

```
livekit.agents version: 1.9.4
isinstance upstream ABC: True
detector: boundary-backchannel | iamdgarcia | pkg version 0.1.0
stream type ok: True
```

**Repo público verificado con 1 GET** (STATUS 200):

```
full_name: iamdgarcia/livekit-plugins-boundary-interruption
private: false
default_branch: main
created_at: 2026-12-18T00:22:50Z
```

**Identidades** (local `git log --format="%an <%ae> | %cn <%ce>"`):
`Daniel Garcia Pena <info@iamdgarcia.com> | Daniel Garcia Pena
<info@iamdgarcia.com>`. Confirmado además contra el remoto con author-check
sobre `dad767f`: `author: info@iamdgarcia.com | committer:
info@iamdgarcia.com | OK`. verify-remote: `refs/heads/main` = dad767f
(aterrizaje confirmado).

**Clean-room**: primera pasada 4 hits, todos `__pycache__/*.pyc` (aceptables
por regla y gitignoreados, pero borrados porque los .pyc embeben rutas
locales); segunda pasada: **0 hits** de las 5 cadenas prohibidas.

## 4. Contabilidad

- **API_USED: 8** (presupuesto 6; +2 por incidentes de herramienta propios,
  desglosados). Las 8: (1) GET /zen diagnóstico tras un 403 del relay causado
  por MI URL sin slash inicial (formaba el host "api.github.comsearch", el
  relay lo rechazó en CONNECT, nunca llegó a GitHub); (2)+(3) dos
  /search/repositories con la misma query: la 1a llegó 200 pero el pipe local
  que la parseaba murió por truncado de gh.py a 8000 chars y perdí la salida;
  la 2a es la documentada arriba; (4) /search/code (race-check, respuesta
  completa salvada); (5) GET repo di-osc (verificación race-check); (6) GET
  commit dad767f (author-check post-push, exigido por las reglas git); (7)
  POST /user/repos; (8) GET repo final. Los pushes NO cuentan; los fetches de
  raw.githubusercontent (código de di-osc) y el 404 de PyPI tampoco.
- Escrituras: `hf/prs/livekit-plugins-boundary-interruption/` (nuevo),
  `packets/results/` (este fichero), `hf/runtime/` (3 ficheros de evidencia:
  racecheck_o0010_search.json, racecheck_o0010_code.json,
  racecheck_o0010_verify_diosc.json, repo_create_o0010.json). Nada fuera de
  hf/. No se tocó engine/ ni runtime_state/.

## 5. Qué falta (packets futuros, del propio GO de O-0006)

- (b) del GO: refinar la regla con AUDIO (energía/duración del solape con los
  umbrales medidos de thinking-backchannel): el detector actual es el floor
  de frontera; en solapes que empiezan temprano su veredicto espera al fin
  del solape.
- PyPI: publicado SOLO como repo (out-of-scope del packet).
- CI del repo nuevo (patrón O-0002) y fila en The Learning Curve.
- El conftest offline apunta por defecto al vendor del spike hermano
  (`../livekit-agents-spike/vendor`, override con LIVEKIT_AGENTS_VENDOR);
  local-only, documentado en el propio conftest. En un env con
  livekit-agents >= 1.9.4 instalado no se necesita vendor.
