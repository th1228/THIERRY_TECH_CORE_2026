# Bateria Consolidada — Guardas HTTP, CORS e Latência (Porta 801)
- **Data:** 2026-12-27
- **Repositório / Ramo:** `THIERRY_TECH_CORE_2026` (`feat/demo-videos`)
- **Endpoint testado:** `http://127.0.0.1:801/api/v1/pdfs/listar`
## Resultados
- **Guarda de licença inválida:** `403_OK: 403`
- **Preflight CORS (`OPTIONS`):** `CORS_STATUS: 200` com `Access-Control-Allow-Headers: X-TTC-License,X-TTC-Node-Id,X-TTC-Mercado`
- **Latência local (20 amostras, caminho de guarda):**
  - `Min_ms`: `1,31`
  - `Med_ms`: `1,75`
  - `P95_ms`: `14,01`
  - `Max_ms`: `14,01`
