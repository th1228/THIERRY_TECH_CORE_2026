# Auditoria Completa — 17 Praças, Rotas Reais e Checklist
Gerado em (UTC): 2026-12-08T01:53:39.257730+00:00
- **Arquivos JSON em `config/paises`:** 17
- **JSONs com pendência/revisão:** 0
- **Rotas reais encontradas no código ativo:** 61

## 1. Checklist Prioritário
1. Verificar equivalentes ja existentes com outro nome ou implementar no nucleo apenas o que faz sentido agora: /api/v1/jurisdiction/resolve, /api/v1/consent/record, /api/v1/trichology/assessment, /api/v1/telemedicine/session, /api/v1/billing/checkout, /api/v1/audit/integrity.
2. Manter rotas FHIR/HL7 fora do nucleo imediato e so criar/ativar quando houver integracao clinica real exigindo.
3. Validar com apoio juridico e contabil o escopo (tricologia/estetica vs. telemedicina), dados sensiveis/biometricos e cobranca por praca antes de operar.

## 2. Arquivos em `config/paises`
- `AE.json` — ISO: `AE` | Tipo: `pais` | Nome: `Emirados Árabes Unidos` | Moeda: `AED` | Idioma: `ar` | Lei: `PDPL_UAE`
- `BR.json` — ISO: `BR` | Tipo: `pais` | Nome: `Brasil` | Moeda: `BRL` | Idioma: `pt` | Lei: `LGPD_BRASIL`
- `CH.json` — ISO: `CH` | Tipo: `pais` | Nome: `Suíça` | Moeda: `CHF` | Idioma: `fr` | Lei: `FADP_SUICA`
- `DE.json` — ISO: `DE` | Tipo: `pais` | Nome: `Alemanha` | Moeda: `EUR` | Idioma: `de` | Lei: `GDPR_ALEMANHA`
- `FR.json` — ISO: `FR` | Tipo: `pais` | Nome: `França` | Moeda: `EUR` | Idioma: `fr` | Lei: `GDPR_FRANCA`
- `KR.json` — ISO: `KR` | Tipo: `parametro_regional` | Nome: `Coreia do Sul` | Moeda: `KRW` | Idioma: `` | Lei: ``
- `MC.json` — ISO: `MC` | Tipo: `pais` | Nome: `Mônaco` | Moeda: `EUR` | Idioma: `fr` | Lei: `GDPR_MONACO`
- `QA.json` — ISO: `QA` | Tipo: `pais` | Nome: `Catar` | Moeda: `QAR` | Idioma: `ar` | Lei: `PDPPL_QATAR`
- `SG.json` — ISO: `SG` | Tipo: `pais` | Nome: `Singapura` | Moeda: `SGD` | Idioma: `en` | Lei: `PDPA_SINGAPURA`
- `UK.json` — ISO: `UK` | Tipo: `pais` | Nome: `Reino Unido` | Moeda: `GBP` | Idioma: `en` | Lei: `UK_GDPR`
- `US-AS.json` — ISO: `US-AS` | Tipo: `enclave` | Enclave: `Aspen` | Estado: `Colorado` | Matriz: `Estados Unidos`
- `US-AT.json` — ISO: `US-AT` | Tipo: `enclave` | Enclave: `Atherton` | Estado: `Califórnia` | Matriz: `Estados Unidos`
- `US-BH.json` — ISO: `US-BH` | Tipo: `enclave` | Enclave: `Beverly Hills` | Estado: `Califórnia` | Matriz: `Estados Unidos`
- `US-HB.json` — ISO: `US-HB` | Tipo: `enclave` | Enclave: `Hillsborough / Newport Beach` | Estado: `Califórnia` | Matriz: `Estados Unidos`
- `US-PB.json` — ISO: `US-PB` | Tipo: `enclave` | Enclave: `Palm Beach` | Estado: `Flórida` | Matriz: `Estados Unidos`
- `US-RH.json` — ISO: `US-RH` | Tipo: `enclave` | Enclave: `Rolling Hills / Bel-Air` | Estado: `Califórnia` | Matriz: `Estados Unidos`
- `US.json` — ISO: `US` | Tipo: `pais` | Nome: `Estados Unidos` | Moeda: `USD` | Idioma: `en` | Lei: `US_STATE_PRIVACY_FRAMEWORK`

## 3. Rotas Reais Encontradas no Código Ativo
- `core/api_server.py:81` -> `@app.get("/")`
- `core/api_server.py:91` -> `@app.get("/dossie", response_class=HTMLResponse)`
- `core/api_server.py:108` -> `@app.post("/api/v1/checkout/criar-sessao")`
- `core/api_server.py:139` -> `@app.get("/api/v1/telemetria/status")`
- `core/api_server.py:151` -> `@app.post("/api/v1/camera/desligar")`
- `core/biogemio_orquestrador.py:483` -> `@app.get("/", response_class=HTMLResponse)`
- `core/biogemio_orquestrador.py:514` -> `@app.get("/video_feed")`
- `core/biogemio_orquestrador.py:519` -> `@app.post("/api/v1/camera/receber-frame")`
- `core/biogemio_orquestrador.py:528` -> `@app.post("/api/gateway/biogemeos")`
- `core/biogemio_orquestrador.py:548` -> `@app.post("/api/gateway/clinica")`
- `core/biogemio_orquestrador.py:565` -> `@app.post("/api/gateway/salao")`
- `core/biogemio_orquestrador.py:582` -> `@app.post("/api/v1/stripe/webhook-notificacao")`
- `core/biogemio_orquestrador.py:606` -> `@app.post("/api/pdf/{tipo_relatorio}")`
- `core/biogemio_orquestrador.py:742` -> `@app.post("/api/v1/gerar-report-monaco")`
- `core/biogemio_orquestrador.py:769` -> `@app.get("/api/v1/compliance/verificar-ledger")`
- `core/biogemio_orquestrador.py:774` -> `@app.get("/api/v1/fila-arquivos")`
- `core/biogemio_orquestrador.py:783` -> `@app.get("/api/v1/pdfs/listar")`
- `core/biogemio_orquestrador.py:805` -> `@app.get("/api/v1/pdfs/abrir/{nome_arquivo}")`
- `core/biogemio_orquestrador.py:813` -> `@app.get("/api/v1/pdfs/renderizar/{nome_arquivo}")`
- `core/interface_dashboard.py:94` -> `@app.get("/")`
- `core/interface_dashboard.py:100` -> `@app.websocket("/ws/dados")`
- `core/motor_biometrico.py:124` -> `@app.websocket("/ws/biometria")`
- `core/servidor_local.py:130` -> `@app.websocket("/ws/visagismo")`
- `core/servidor_local.py:312` -> `@app.get("/")`
- `main.py:895` -> `@app.get("/api/v1/i18n/{lang}")`
- `main.py:908` -> `@app.get("/api/v1/health")`
- `main.py:932` -> `@app.get("/favicon.ico", include_in_schema=False)`
- `main.py:950` -> `@app.get("/", response_class=HTMLResponse)`
- `main.py:963` -> `@app.get("/painel", response_class=HTMLResponse)`
- `main.py:972` -> `@app.get("/sovereign-elite.css")`
- `main.py:1002` -> `@app.get("/video_feed")`
- `main.py:1007` -> `@app.post("/api/v1/camera/receber-frame")`
- `main.py:1017` -> `@app.post("/api/gateway/biogemeos")`
- `main.py:1049` -> `@app.post("/api/gateway/clinica")`
- `main.py:1078` -> `@app.post("/api/gateway/salao")`
- `main.py:1107` -> `@app.post("/api/v1/processar-gerenciador-mibo")`
- `main.py:1141` -> `@app.post("/obter-link-licenca-executiva")`
- `main.py:1144` -> `@app.post("/obter-link-stripe")`
- `main.py:1168` -> `@app.post("/api/v1/stripe/webhook-notificacao")`
- `main.py:1212` -> `@app.get("/api/v1/legal/contrato-global")`
- `main.py:1232` -> `@app.post("/api/v1/legal/aceite")`
- `main.py:1243` -> `@app.post("/api/v1/voz/salvar-conduta")`
- `main.py:1280` -> `@app.api_route("/gerar-pdf", methods=["GET", "POST"])`
- `main.py:1363` -> `@app.post("/enviar-relatorio-canal")`
- `main.py:1425` -> `@app.post("/api/pdf/{tipo_relatorio}")`
- `main.py:1452` -> `@app.post("/api/v1/gerar-relatorio-executivo")`
- `main.py:1455` -> `@app.post("/api/v1/gerar-relatorio-monaco")`
- `main.py:1483` -> `@app.post("/api/v1/salvar-estado-preditivo")`
- `main.py:1496` -> `@app.get("/api/v1/compliance/verificar-ledger")`
- `main.py:1501` -> `@app.post("/api/v1/admin/validar-senha")`
- `main.py:1506` -> `@app.post("/api/v1/admin/alterar-status")`
- `main.py:1511` -> `@app.get("/api/v1/admin/verificar-vigencia/{token_ou_empresa}")`
- `main.py:1516` -> `@app.get("/api/v1/admin/listar-empresas")`
- `main.py:1521` -> `@app.get("/api/v1/fila-arquivos")`
- `main.py:1532` -> `@app.get("/api/v1/pdfs/listar")`
- `main.py:1555` -> `@app.get("/api/v1/pdfs/abrir/{nome_arquivo}")`
- `main.py:1564` -> `@app.get("/api/v1/pdfs/renderizar/{nome_arquivo}")`
- `main.py:1588` -> `@app.get("/video-demo")`
- `modulos_organizados/servidor_backend.py:20` -> `@app.get("/")`
- `preparar_video_local.py:19` -> `@app.get("/video-demo")`
- `tools/diagnostico_conexao.py:37` -> `@app.post("/obter-link-stripe")`

## 4. Cruzamento com Rotas de Referência
### Já presentes
- `/api/v1/health` (1 ocorrência(s))
### Ainda não definidas com esse nome exato
- `/api/v1/jurisdiction/resolve` *[CORE_OPERACAO]*
- `/api/v1/consent/record` *[CORE_OPERACAO]*
- `/api/v1/trichology/assessment` *[CORE_OPERACAO]*
- `/api/v1/telemedicine/session` *[CORE_OPERACAO]*
- `/api/v1/billing/checkout` *[CORE_OPERACAO]*
- `/api/v1/audit/integrity` *[CORE_OPERACAO]*
- `/api/v1/interop/fhir/export-ready` *[INTEROP_FHIR_HL7]*
- `/api/v1/interop/fhir/metadata` *[INTEROP_FHIR_HL7]*
- `/api/v1/interop/fhir/Patient` *[INTEROP_FHIR_HL7]*
- `/api/v1/interop/fhir/Observation` *[INTEROP_FHIR_HL7]*
- `/api/v1/interop/hl7/ingest` *[INTEROP_FHIR_HL7]*
