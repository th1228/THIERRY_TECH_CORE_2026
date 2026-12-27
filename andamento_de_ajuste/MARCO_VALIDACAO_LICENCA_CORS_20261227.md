# Marco de Validação: Licença HTTP e Guarda de CORS (2026-12-27)
- **Branch / Commit:** `feat/demo-videos` (`17e4ad6`)
- **Porta validada:** `127.0.0.1:801`
- **Snapshot associado:** `andamento_de_ajuste/snapshots/20261227_152818_17e4ad6`
## Resultados Confirmados em Runtime
- `GET /api/v1/health` → `200`
- `OPTIONS /api/v1/pdfs/listar` (`Origin: http://127.0.0.1:801`) → `200`
- `OPTIONS /api/v1/pdfs/listar` (`Origin: https://app.seudominio.com`) → `Disallowed CORS origin`
- `GET /api/v1/pdfs/listar` (sem header `X-TTC-License`) → `401`
- `GET /api/v1/pdfs/listar` (`X-TTC-License: TCC-SOV-TESTE-0000`) → `403`
- `GET /api/v1/pdfs/listar` (`X-TTC-License: TCC-SOV-BLOQUEADO-15D`) → `403`
## Estado de Backup e Infraestrutura
- Backup local criado em `$env:TEMP\estado_pagamentos_backup.json` (`BACKUP_OK`)
- `CORSMiddleware` endurecido em `main.py` (`_CORS_REGEX_PROD_GUARD`)
- Template `Caddyfile` criado na raiz do projeto para uso futuro em VPS com TLS
