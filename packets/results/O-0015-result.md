# O-0015 result: Refinamiento con audio del BoundaryInterruptionDetector (addition (b) del GO de O-0006)

**Worker:** builder (desatendido) · **Fecha:** 2026-12-27 · **Repo:** github.com/iamdgarcia/livekit-plugins-boundary-interruption

## Qué se construyó

Ejecución de la addition (b) del GO de O-0006 (hueco heredado de O-0010 y
O-0014): el `BoundaryInterruptionStream` ahora consume los `rtc.AudioFrame`
que la sesión ya empuja durante un solape y los usa para ACELERAR el
veredicto de interrupción en solapes tempranos, sin esperar al fin del
solape (antes: hasta 1.5s de espera).

Diseño implementado (literal al packet):

- `push_frame` rama nueva `rtc.AudioFrame()`: solo con solape temprano
  abierto (`_overlap_started_at` seteado y `_decided False`; los solapes
  tardíos ya llegan decididos por el fast-path, así que quedan excluidos por
  construcción).
- RMS a mano sobre int16 little-endian (`_frame_rms`, stdlib `struct` +
  `math`; sin `audioop`, eliminado en 3.13). Escala lineal 0..1 (/32768).
  Maneja stereo intercalado y frames vacíos (verificado con asserts).
- Acumulador de habla sostenida: frames CONSECUTIVOS >= `min_energy_rms`
  suman `samples_per_channel / sample_rate` segundos; un frame flojo resetea
  a cero. Al alcanzar `sustained_speech_s`: veredicto inmediato
  `is_interruption=True` por el MISMO camino que el fast-path de solape
  tardío (`self._event` con `started_at` del solape, `_decided=True`,
  detection_delay 0.0, un solo veredicto por solape).
- Regla de autoridad respetada: el audio SOLO ACELERA, NUNCA reclasifica. Si
  el audio no alcanza el umbral (o no hay frames), el solape temprano se
  resuelve en `OverlapSpeechEndedEvent` con la regla de frontera de hoy,
  byte a byte igual (tests existentes sin tocar, 8/8 verdes).
- Reset del acumulador en `AgentSpeechStartedEvent`,
  `OverlapSpeechStartedEvent` y `OverlapSpeechEndedEvent` (además del reset
  por frame flojo).
- Params nuevos en `BoundaryInterruptionDetector.__init__`:
  `min_energy_rms=0.015` y `sustained_speech_s=0.5`, pasando al stream via
  `self._detector`. Documentados en README como **defaults de diseño
  ajustables, NO umbrales medidos** (no existe bench de energía nuestro;
  verificado: ni O-0006 ni thinking-backchannel documentan ningún umbral
  RMS, los hits de "rms/energy" en ese repo son falsos positivos de
  "downstream/arms").

## Dónde

- Repo: `iamdgarcia/livekit-plugins-boundary-interruption`, main.
- Commit: `bbbffcb` (base `068cfcc` verificada con ls-remote antes de
  empezar; remoto y local alineados).
- Ficheros tocados: `livekit/plugins/boundary_interruption/interruption.py`
  (+72/-6), `tests/test_boundary_detector.py` (+92, solo añadidos),
  `README.md`. Sin version bump/tag/release/PyPI (out of scope).
- Push: `068cfcc..bbbffcb main -> main` via subprocess timeout 100s.
- Raw CI: `packets/results/O-0015-runs-raw.txt`.

## Evidencia (salidas pegadas)

### 1. Tests locales (PYTHONPATH al clon, vendor 1.9.4; los 8 existentes SIN modificar)

```
tests/test_boundary_detector.py::test_matches_upstream_contract PASSED   [  8%]
tests/test_boundary_detector.py::test_backchannel_near_turn_start PASSED [ 16%]
tests/test_boundary_detector.py::test_late_overlap_interrupts_immediately PASSED [ 25%]
tests/test_boundary_detector.py::test_long_overlap_from_turn_start_interrupts PASSED [ 33%]
tests/test_boundary_detector.py::test_agent_ended_overlap_never_interrupts PASSED [ 41%]
tests/test_boundary_detector.py::test_no_verdict_without_agent_speech PASSED [ 50%]
tests/test_boundary_detector.py::test_agent_speech_end_resets_state PASSED [ 58%]
tests/test_boundary_detector.py::test_metrics_collected_per_verdict PASSED [ 66%]
tests/test_boundary_detector.py::test_loud_sustained_early_overlap_interrupts_before_end PASSED [ 75%]
tests/test_boundary_detector.py::test_weak_audio_does_not_reclassify_early_overlap PASSED [ 83%]
tests/test_boundary_detector.py::test_quiet_frame_resets_sustained_accumulator PASSED [ 91%]
tests/test_boundary_detector.py::test_audio_ignored_when_overlap_already_decided PASSED [100%]
======================== 12 passed, 1 warning in 9.37s ========================
```

Los 4 tests nuevos cubren exactamente los 3 del packet + 1 de gate:

1. `test_loud_sustained_early_overlap_interrupts_before_end`: solape temprano
   + 5 frames fuertes (0.5s) → veredicto True ANTES del end; el end no
   produce segundo veredicto (StopAsyncIteration).
2. `test_weak_audio_does_not_reclassify_early_overlap`: 10 frames flojos
   (1s) → sin veredicto (TimeoutError); el end corto llega → False (el audio
   no reclasificó).
3. `test_quiet_frame_resets_sustained_accumulator`: 4 fuertes (0.4s) + 1
   flojo + 4 fuertes (0.4s) → nunca llega a 0.5s consecutivos, sin
   veredicto; end corto → False.
4. `test_audio_ignored_when_overlap_already_decided`: solape tardío ya
   decidido + frames fuertes → sin segunda emisión (gate `_decided`).

### 2. Self-checks de `_frame_rms` (asserts)

```
self-checks OK: _frame_rms exact/stereo/empty, accumulator init
```

(3276/32768 exacto; frame vacío → 0.0; stereo intercalado → RMS sobre ambos
canales.)

### 3. Identidad del commit (autor Y committer, lección 1-dic)

```
author: info@iamdgarcia.com | committer: info@iamdgarcia.com | OK
```

(gh.py author-check sobre bbbffcb; el commit se hizo con flags `-c
user.email="info@iamdgarcia.com" -c user.name="Daniel Garcia Peña"` y el
log local confirma `%an <%ae> | %cn <%ce>` = `Daniel Garcia Peña
<info@iamdgarcia.com> | Daniel Garcia Peña <info@iamdgarcia.com>`.)

### 4. Aterrizaje remoto

```
HEAD remoto: bbbffcb1ff7da2ec636859126302f77c4185e4ef	refs/heads/main
```

### 5. CI verde (GET /actions/runs?head_sha, raw completo en O-0015-runs-raw.txt)

```
{
 "name": "CI",
 "head_sha": "bbbffcb1ff7da2ec636859126302f77c4185e4ef",
 "status": "completed",
 "conclusion": "success",
 "html_url": "https://github.com/iamdgarcia/livekit-plugins-boundary-interruption/actions/runs/52081687698",
 "run_number": 2
}
```

3 GETs: in_progress, in_progress, completed/success.

### 6. Clean-room

Strings prohibidas (CORP_RE del engine, 4 cadenas) + nombre de usuario de la
máquina en el árbol completo del repo: **0 hits**.

### 7. README

- Los 2 params nuevos documentados en "How it decides" (punto 4) y en el
  ejemplo de Usage, como **design defaults, not measured thresholds**.
- Principio de autoridad: "The authority rule: **audio only accelerates, the
  boundary decides.**"
- Em-dashes: 0 antes, 0 después. Dobles guiones: 0 antes, 0 después.
- El README se explica solo: qué aprenderás (cuándo empieza el solape importa
  más que cuánto dura) + qué hacer (instalar, pasar al AgentSession, log de
  metrics).

## Presupuesto API

- author-check (GET /commits/bbbffcb): 1
- GET /actions/runs?head_sha x3 (2 in_progress + 1 completed): 3
- **API_USED: 4 de 5.** (ls-remote/pull/push son protocolo git, NO cuentan;
  el curl al relay y los greps locales tampoco. El primer verify-remote falló
  por formato de arg y usó git ls-remote, no api.github.com.)

## Qué falta

- Nada del packet. Notas para packets futuros (no acometidas, fuera de
  alcance): los defaults de energía son de diseño; un bench con audio real
  (grabaciones del thinking-backchannel o VAD del spike) los convertiría en
  umbrales medidos; publicación en PyPI sigue pendiente del GO (out of scope
  aquí, igual que en O-0010/O-0014).
- Bugs del engine: ninguno encontrado. Nota menor de ergonomía:
  `gh.py verify-remote` espera `owner/repo` (un path con más segmentos
  construye una URL inválida); el error es autoexplicativo.

RESULT: accepted
API_USED: 4
