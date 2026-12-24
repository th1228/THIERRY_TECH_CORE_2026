# Arquitetura de Versionamento e Governanca Visual — TTC Global (THIERRY_TECH_CORE_2026)
# Versioning Architecture & Visual Governance — TTC Global (THIERRY_TECH_CORE_2026)
## Portugues (PT-BR)
### Principio de Integridade
- O nucleo de estado (`core/memoria_comum.py`, `estado_sistema.json` e cadeia `historico_biometrico`) regista **exclusivamente** telemetria produzida em execucao pelo motor biometrico e o respetivo `hash_integridade` (SHA-256).
- Ativos audiovisuais de demonstracao (`static/video/demonstracao_pt.mp4` e `static/video/demonstracao_en.mp4`) nao alteram payloads hasheados nem o `quality_gate`.
### Evolucao de Topologia e Renderizacao
- **v1.0 — Referencia Audiovisual (Demo MP4):** Material institucional que ilustra expansao/interpolacao de malha de alta densidade (referencia narrativa de **100.038 pontos** sobre a base anatomica de **478 landmarks**).
- **v2.0 — Producao Atual (AXIO / Pipeline Ativo):** Execucao deterministica em tempo real com **478 landmarks nativos** (estabilizacao One Euro), limite operacional de envio/visualizacao de malha (ex.: `MAX_PONTOS_SPLINE_ENVIO = 4096`, conforme configuracao ativa) e trilha de auditoria SHA-256.
### Nota Metodologica para PDFs e Dossies
> Nota de Governanca Visual: O material audiovisual institucional (v1.0) ilustra a representacao densa interpolada (100.038 pontos de referencia sobre 478 landmarks nativos). Em operacao (v2.0), o motor prioriza latencia e reprodutibilidade criptografica (478 landmarks nativos e malha de visualizacao otimizada ate o teto configurado), fora da tabela de evidencia SHA-256.
---
## English (EN)
### Integrity Principle
- The core state layer (`core/memoria_comum.py`, `estado_sistema.json`, and the `historico_biometrico` chain) persists **only** runtime telemetry emitted by the biometric engine together with its `hash_integridade` (SHA-256).
- Institutional demo videos (`static/video/demonstracao_pt.mp4` and `static/video/demonstracao_en.mp4`) never mutate hashed payloads or `quality_gate` outputs.
### Topology & Rendering Evolution
- **v1.0 — Audiovisual Reference (Demo MP4):** Marketing/demo reference illustrating dense mesh interpolation (**100,038 reference points** over the **478-landmark** anatomical baseline).
- **v2.0 — Current Production (AXIO / Active Pipeline):** Real-time deterministic execution on **478 native landmarks** (One Euro filtering), bounded visualization/transmission mesh ceiling (e.g., `MAX_PONTOS_SPLINE_ENVIO = 4096` per active config), and SHA-256 audit chaining.
### Methodological Footnote for PDFs & Dossiers
> Visual Governance Note: The institutional demo video (v1.0) illustrates dense interpolated mesh representation (100,038 reference points over 478 native landmarks). In production (v2.0), the engine prioritizes deterministic latency and cryptographic reproducibility (478 native landmarks and bounded rendering mesh), kept separate from the SHA-256 evidence table.