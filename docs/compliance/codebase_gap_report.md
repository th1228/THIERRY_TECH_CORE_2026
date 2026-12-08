# Coordenadas do Projeto — O que JÁ TEM vs. O que NÃO TEM
Gerado em (UTC): 2026-12-08T00:58:38.607786+00:00
- **Arquivos analisados:** 1130
- **Rotas/Caminhos verificados:** 12
- **JÁ TEM no código:** 12
- **NÃO TEM no código:** 0

## 1. JÁ TEM (Com Coordenadas Exatas)
### `/health` (exigida em 17 cidades)
- **backups_video_local/20261203_212929/main.py** — linha **785**: `print(f"{CYAN}  HEALTH CHECK      : http://{ip_rede}:{TTC_PORT}/api/v1/health{RESET}")`
- **backups_video_local/20261203_212929/main.py** — linha **894**: `@app.get("/api/v1/health")`
- **core/audit_17_cites.py** — linha **45**: `"/health",`
- **main.py** — linha **801**: `print(f"{CYAN}  HEALTH CHECK      : http://{ip_rede}:{TTC_PORT}/api/v1/health{RESET}")`
- **main.py** — linha **910**: `@app.get("/api/v1/health")`

### `/api/v1/jurisdiction/resolve` (exigida em 17 cidades)
- **core/audit_17_cites.py** — linha **46**: `"/api/v1/jurisdiction/resolve",`

### `/api/v1/consent/record` (exigida em 17 cidades)
- **core/audit_17_cites.py** — linha **47**: `"/api/v1/consent/record",`

### `/api/v1/trichology/assessment` (exigida em 17 cidades)
- **core/audit_17_cites.py** — linha **48**: `"/api/v1/trichology/assessment",`

### `/api/v1/telemedicine/session` (exigida em 17 cidades)
- **core/audit_17_cites.py** — linha **49**: `"/api/v1/telemedicine/session",`

### `/api/v1/billing/checkout` (exigida em 17 cidades)
- **core/audit_17_cites.py** — linha **50**: `"/api/v1/billing/checkout",`

### `/api/v1/audit/integrity` (exigida em 17 cidades)
- **core/audit_17_cites.py** — linha **51**: `"/api/v1/audit/integrity",`

### `/api/v1/interop/fhir/export-ready` (exigida em 14 cidades)
- **core/audit_17_cites.py** — linha **62**: `paths.append("/api/v1/interop/fhir/export-ready")`

### `/api/v1/interop/fhir/metadata` (exigida em 3 cidades)
- **core/audit_17_cites.py** — linha **56**: `"/api/v1/interop/fhir/metadata",`

### `/api/v1/interop/fhir/Patient` (exigida em 3 cidades)
- **core/audit_17_cites.py** — linha **57**: `"/api/v1/interop/fhir/Patient",`

### `/api/v1/interop/fhir/Observation` (exigida em 3 cidades)
- **core/audit_17_cites.py** — linha **58**: `"/api/v1/interop/fhir/Observation",`

### `/api/v1/interop/hl7/ingest` (exigida em 3 cidades)
- **core/audit_17_cites.py** — linha **59**: `"/api/v1/interop/hl7/ingest",`

## 2. NÃO TEM (Pendente de Implementação ou Mapeamento)
- Todas as rotas mapeadas já constam no código.