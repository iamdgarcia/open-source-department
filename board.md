# Board — Open Source Department

La máquina trabaja 24/7 sobre ESTE roadmap. El PI (Daniel) ajusta prioridades
aquí; el director crea packets desde aquí cuando la cola vacía.

## Mission

Generar valor real en open source: herramientas propias útiles y originales,
participación técnica genuina en comunidades, todo medible y con evidencia.
El carril de la fábrica: voz realtime, agent harnesses, memoria de agentes,
browser-ML. Salida = código público, no contenido social.

## Prioridades (orden)

1. **pi-memory-engine** (v0.1.0 live): adopción + dogfooding. Mejorar desde
   uso real (nuestro OSD lo usa), CI, PyPI cuando valga la pena.
2. **pipecat-turn-ledger** (v0.1.0 live): CI, más métricas en las vistas,
   ejemplo ejecutable. Candidato a sponsorización (Neon aplicado 17-dic).
3. **determinize**: upgrade a v0.2 (PyPI + CI + más detectores). Segundo
   candidato a sponsorización.
4. **Community lane**: comentarios técnicos genuinos (max 2/día por el
   engine) en: pipecat-ai, livekit/agents, huggingface/transformers.js,
   google-gemini/gemini-cli, blocks/gOOSE, inspect_ai. Targets vivos y libres
   solo (claim-check del scout).
5. **Productos nuevos**: solo con la regla de originalidad (qué verá el
   visitante que no ha visto nunca) y consumidor declarado.

## Watchlist (repos que seguimos)

- pipecat-ai/pipecat (nuestros plugins vivos: thinking-backchannel,
  echo-tts, speculative-prefill, turn-ledger)
- livekit/agents (PRs #7974, #7735 dormido)
- huggingface/transformers.js (#1807)
- google-gemini/gemini-cli (#30559), blocks/gOOSE (discussions vivas)
- unit8co/determinize? no: iamdgarcia/determinize (propio)

## Reglas del department

- Cuota GitHub ~50/día GLOBAL (se comparte con la fábrica): el engine lleva
  su propio contador (github_budget) y los workers declaran API_USED.
- Voz humana siempre: ESTILO de ingeniero, sin em-dash, sin bot-speak,
  evidencia o silencio.
- Todo lo que la máquina produce queda en packets/results/ y en memory/
  (episódico automático; promoción semántica/procedimental SOLO con gate PI).
- Publicación externa: dev.to release notes permitidas (autonomía 9-nov);
  comentarios en comunidades con los gates del lane community; papers
  NUNCA automáticos (mandato: máximo 1/mes, evidencia experimental, GO humano).
