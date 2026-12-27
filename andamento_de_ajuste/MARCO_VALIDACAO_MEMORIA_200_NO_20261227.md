# Marco Final — Validação em Memória (200 e Bloqueio de 2.º Nó)
- **Data:** 2026-12-27
- **Repositório / Ramo:** `THIERRY_TECH_CORE_2026` (`feat/demo-videos`)
- **Escopo:** `TestClient` em memória sobre `main.app` com `ARQUIVO_REGISTRO_LICENCAS` em `TemporaryDirectory`
## Resultados Validados
- **1.º nó (`SOV-NODE-LOCAL`):** `NO_1_STATUS: 200`
- **2.º nó (`SOV-NODE-SEGUNDO`):** `NO_2_STATUS: 403`
- **Corpo do bloqueio:** `{"detail":{"erro":"bloqueado","status_licenca":"bloqueada","mensagem":"Limite de 1 nó por vaga atingido."}}`
- **Isolamento:** arquivo temporário descartado automaticamente; bancos reais em `legal/` intactos.
