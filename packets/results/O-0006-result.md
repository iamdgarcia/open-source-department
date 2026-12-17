# O-0006 result: Spike del hook de custom interruption detectors de livekit-agents 1.9.4

Builder, 17-dic. **Veredicto: GO.** Spike completo en
`hf/prs/livekit-agents-spike/` (detector + 7/7 pytest offline contra las clases
reales 1.9.4). Sin llamadas a api.github.com (el clon y los wheels se bajaron
por git/pip, no REST). Sin pushes (nada que publicar; el packet no pide repo).

## (a) Interfaz exacta, citada del clon (no de la release note)

Clon shallow de livekit/agents en `hf/prs/livekit-agents/`, tag
`livekit-agents@1.9.4`, commit `ff0d9a7` ("livekit-agents@1.9.4 (#9249)").

- **`livekit-agents/livekit/agents/inference/interruption.py`**
  - `class InterruptionDetector(rtc.EventEmitter[...], ABC)` (L307). Miembros
    abstractos: `model` (property, L335), `provider` (property, L340) y
    `stream(*, conn_options) -> InterruptionStream` (L350). `label` (L344)
    viene dado por defecto con el nombre cualificado de la clase.
  - `class InterruptionStream(Protocol)` (L280): `push_frame(frame)` (L287),
    `flush()`, `end_input()`, `aclose()`, `__aiter__`/`__anext__`. Los
    veredictos son `OverlappingSpeechEvent`; `is_interruption=True` corta al
    agente, `False` marca backchannel. UN veredicto por solape.
  - `InterruptionDataFrameType` (L270): `rtc.AudioFrame |
    AgentSpeechStartedEvent | AgentSpeechEndedEvent |
    OverlapSpeechStartedEvent | OverlapSpeechEndedEvent`. Los 4 eventos de
    frontera son dataclasses planos: un detector basado en reglas puede
    funcionar SIN audio.
  - `OverlappingSpeechEvent.agent_ended` (docstring L124-127): "inconclusive...
    must not be treated as a confirmed backchannel verdict" cuando el agente
    acaba primero.
- **Wiring**: `voice/turn.py` L182: `mode: Literal["adaptive", "vad"] |
  InterruptionDetector` dentro de `turn_handling={"interruption": {...}}` en
  `AgentSession` o `Agent`. Resolución en `voice/agent_activity.py`
  `_resolve_interruption_detection` (L6428): la instancia gana solo si es el
  PRIMER modo explicito (agente, luego sesion); exige VAD + STT (o realtime LLM)
  y turn_detection distinto de manual/realtime_llm; si no, warning + disabled.
  Consumo en `voice/audio_recognition.py`: `stream()` se abre L2288, la sesion
  hace `push_frame` L2256/L2301 y los veredictos entran por
  `self._hooks.on_overlap_speech(ev)` L2307 (`agent_activity.py` L3058:
  `is_interruption=True` -> `_interruption_detected`). Errores:
  `on_interruption_error` L3054 -> error no recuperable = fallback a VAD
  (`_fallback_to_vad_interruption` L6359); fallo al ABRIR el stream tambien
  cae a VAD (test upstream `tests/test_custom_interruption_detector.py`,
  `test_stream_open_failure_falls_back_to_vad`).
- **Plantilla oficial de plugin**: `livekit-plugins/livekit-plugins-krisp/
  livekit/plugins/krisp/interruption.py` (Krisp VIVA IP): mismo patron
  push/verdict, exporta el detector desde `plugins/krisp/__init__.py`.

## (b) Detector minimo + evidencia

`hf/prs/livekit-agents-spike/boundary_detector.py`:
`BoundaryInterruptionDetector(inference.InterruptionDetector)` + `_BoundaryStream`
(protocolo completo). Heuristica (nuestro know-how thinking-backchannel
destilado a regla de frontera, sin audio):

- solape que empieza > `backchannel_window` (1.0s, el mismo default de
  `backchannel_boundary` upstream) tras el inicio del turno del agente ->
  veredicto INMEDIATO `is_interruption=True` (barge-in rapido, como el server
  upstream que empuja `bargein_detected` en mitad del solape);
- si no, el veredicto espera al fin del solape: duracion <=
  `max_backchannel_duration` (1.5s) o `agent_ended=True` -> backchannel
  (`False`); solape largo que toma el turno -> `True`;
- un veredicto por solape; audio ignorado (la regla es de frontera).

Tests: `tests/test_boundary_detector.py`, **7 passed** contra las clases
REALES 1.9.4 (`python -m pytest`, 2.95s; salida completa en la sesion):
contrato del ABC/Protocol, backchannel en inicio de turno, interrupcion
inmediata por solape tardio (y sin segundo veredicto), solape largo -> True,
`agent_ended=True` -> False, sin veredicto sin habla del agente, reset entre
turnos. Sin red, sin claves, sin frames de rtc.

Entorno offline (conftest.py): `vendor/` con los wheels exactos de la release
(`livekit-agents==1.9.4`, `livekit==1.2.1`, `livekit-protocol==2.0.1`,
`livekit-api==2.0.1`, `pip --no-deps --target vendor`) + stub vacio de
`livekit.local_inference` (el paquete pide >=0.3.0; la maquina tiene 0.2.7 y
solo lo usan los modulos EOT/VAD nativos, ajenos al hook). Instalado
site-packages (1.8.8/protocol 1.1.27) es incompatible con 1.9.4: sin vendor el
import falla en `AmdCategory.AMD_MACHINE_SCREENING` (protocol viejo) y
`TokenGrants` (livekit-api 1.2.1). Aprendizaje de packaging anotado abajo.

## (c) Veredicto: GO, con un proximo paso concreto

**GO** para portear nuestro know-how al ecosistema livekit. Razones:

1. La interfaz es un ABC/Protocol de 3 miembros + un stream de 5 eventos;
   nuestro detector de frontera ya la implementa y pasa tests offline. El
   mapping es 1:1 con thinking-backchannel: `is_interruption` ES la
   clasificacion backchannel vs interrupcion real que ya hacemos en pipecat.
2. El hook es first-class upstream (test dedicado en el repo, plugin de
   terceros de referencia con krisp) y el fallback a VAD hace que un detector
   nuestro nunca rompa la sesion del usuario.
3. `AgentSession` re-emite cada veredicto como evento `overlapping_speech`
   (agent_activity.py L3062) y el stream consume `metrics_collected`
   (`InterruptionMetrics`): superficie de observabilidad exacta para que
   turn-ledger registre barge-ins sin tocar internals.

**Proximo paso concreto:** crear `livekit-plugins-boundary-interruption` al
estilo del plugin krisp (paquete `livekit/plugins/boundary_interruption/` con
`InterruptionDetector` + `InterruptionDetectorStream`, export en `__init__`),
semilla = el detector de este spike, con dos additions antes de publicar:
(a) emitir `InterruptionMetrics` via `metrics_collected` para paridad de
observabilidad, (b) refinar la regla con audio (energia/duracion del solape,
frames que la sesion ya empuja) usando los umbrales medidos de
thinking-backchannel. Packaging con pins `livekit==1.2.1`,
`livekit-protocol==2.0.1`, `livekit-api>=2.0.1` (los gaps que sufrimos en el
spike: sin pins el import se rompe contra installs viejos).

## Riesgos / pendientes

- Race check (scout anoto re-verificar): la release tiene 1 dia y NO re-verifique
  si hay un tercero encima del carril (presupuesto REST 0 usado; busqueda de
  GitHub quedo fuera). Re-verificar con 2 llamadas REST antes de invertir en el
  plugin completo.
- `livekit.local_inference>=0.3.0` es dependencia dura del paquete principal;
  en entornos restringidos (sin wheel nuevo) el import de `livekit.agents`
  falla aunque el hook no lo use. No bloquea el port en installs normales
  (pip la resuelve), pero condiciona demos offline como este spike.
- El detector de frontera es un floor, no el producto: sin audio su latency de
  veredicto en solapes que empiezan temprano espera al fin del solape. La
  version con audio del port es la que compite de verdad.

## Contabilidad

- API_USED: 0 (de 3 presupuestadas). Red usada: 1 git ls-remote + 2 git clone
  (1 fallido por nombre de tag) + 5 pip (download/install) via proxy, ninguno
  REST de api.github.com.
- Escrituras: hf/prs/livekit-agents/ (clon shallow), hf/prs/livekit-agents-spike/
  (spike), este fichero. Nada fuera de hf/.
