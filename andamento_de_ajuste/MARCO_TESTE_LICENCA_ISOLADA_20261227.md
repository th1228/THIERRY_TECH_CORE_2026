# Marco de Validação — Emissão Isolada e Teste HTTP (801)
- **Data:** 2026-12-27
- **Repositório / Ramo:** `THIERRY_TECH_CORE_2026` (`feat/demo-videos`)
- **Escopo:** `legal/licenca.py` e `GET http://127.0.0.1:801/api/v1/pdfs/listar`
## Regras Confirmadas no Código
- `GLOBAL_SOVEREIGN_TIERS`: `limite_total_vagas_mundo = 10`, `nos_por_licenca = 1`, `raio_exclusividade_km = 100`, `prazo_tolerancia_atraso_dias = 15`.
- Arquivos de registro em `carregar_banco_tokens`: `legal\registro_tokens_ativos_global.json` (principal) e `legal\registro_tokens_ativos_monaco.json` (legado/fallback).
## Execução e Resultados
1. **Sem licença (`401`):** `Invoke-WebRequest` sem `X-TTC-License` retornou `licenca_ausente`.
2. **Emissão isolada:** geração via `gerar_tokens_soberanos` apontando temporariamente para `$env:TEMP\ttc_licencas_teste.json` produziu `TCC-SOV-BR-83E8CF92`.
3. **Teste no Uvicorn (`403`):** chamada `GET /api/v1/pdfs/listar` com `X-TTC-License: TCC-SOV-BR-83E8CF92`, `X-TTC-Node-Id: SOV-NODE-LOCAL` e `X-TTC-Mercado: BR` retornou `invalida` ("Token inválido ou inexistente.").
## Diagnóstico e Pendências
- O guarda HTTP (`401`/`403`) funcionou como esperado; o `403` ocorreu porque o processo Uvicorn em `127.0.0.1:801` não lê o arquivo temporário em `$env:TEMP`.
- Pendente: validar `200` e conflito de segundo nó (`nos_permitidos: 1`) via `TestClient` com *monkeypatch* em memória (ou ambiente de teste isolado), limpar `$env:TTC_TMP_DB` e confirmar que os JSONs de `legal/` permanecem fora do commit.
