# 04 - Conduta e Operação

> Auditoria limpa sobre consentimento, privacidade, produtos intangíveis B2B e operação.
> **Auditoria limpa gerada em:** 08/12/2026 21:55 | **Arquivos ativos escaneados:** 501 | **Ocorrências:** 3528

## Conduta Oficial — Operação, Consentimento e Escopo Geográfico
- **Produtos intangíveis B2B:** Entrega focada em análises, metodologias e dossiês digitais (visagismo, tricologia e módulos ativos) com arquitetura `local-first`.
- **Consentimento e privacidade:** Consentimento explícito exigido antes da captura/processamento de imagem e emissão do relatório, com minimização de dados e conformidade aplicável (LGPD / diretrizes de privacidade e GDPR no recorte europeu).
- **Expansão gradual:** Iniciar pelos mercados prioritários definidos antes de ampliar para os demais destinos.

## Resumo do que Foi Encontrado no Código Ativo
- **Arquivos ativos com referência direta:** 281
  - `index.html` — **346** ocorrência(s) | termos: `clinica, clínica, consent, consentimento, gdpr, mesh, pdf, relatorio`
  - `index_otimizado.html` — **337** ocorrência(s) | termos: `clinica, clínica, consent, consentimento, gdpr, mesh, pdf, relatorio`
  - `core\gerador_dossies_master.py` — **93** ocorrência(s) | termos: `b2b, clínica, intangiv, pdf, rppg, tricol`
  - `extrair_raio_x_sistema.py` — **84** ocorrência(s) | termos: `b2b, clinica, gdpr, lgpd, pdf, privacidade, relatório, rppg`
  - `main.py` — **82** ocorrência(s) | termos: `clinica, clínica, pdf, relatorio, relatório, tricol, visag`
  - `docs\compliance\audit_17_cities.md` — **78** ocorrência(s) | termos: `clinica, clínica, consent, consentimento, gdpr, lgpd, privacidade, tricol`
  - `gerar_dossie_advogado.py` — **75** ocorrência(s) | termos: `b2b, clínica, consent, consentimento, gdpr, lgpd, pdf, privacidade`
  - `core\biogemio_orquestrador.py` — **67** ocorrência(s) | termos: `clinica, mesh, pdf, privacidade, relatorio, tricol, visag`
  - `varredura_sistema_pdf.py` — **66** ocorrência(s) | termos: `gdpr, lgpd, pdf, privacidade, relatório`
  - `validar_dossies_100.py` — **65** ocorrência(s) | termos: `pdf, relatorio, relatório, tricol`
  - `ajustes_auditoria\auditor_global_mercado.py` — **64** ocorrência(s) | termos: `b2b, clínica, consent, consentimento, gdpr, lgpd, pdf, privacidade`
  - `Thierry_Global_RaioX_1.py` — **55** ocorrência(s) | termos: `b2b, clinica, gdpr, lgpd, pdf, privacidade, relatório, rppg`
  - `REGISTRO_AUDITORIA_FINAL.md` — **49** ocorrência(s) | termos: `pdf, privacy, relatorio, tricol, visag`
  - `legal\contrato_global_engine.py` — **49** ocorrência(s) | termos: `b2b, clinica, clínica, consent, consentimento, gdpr, lgpd, pdf`
  - `pdfs_test_scenario.py` — **48** ocorrência(s) | termos: `pdf, relatorio, relatório`

## Evidências Pontuais no Código Ativo (Amostra)
- `index.html` (linha 15): `--accent-clinical: #38BDF8;`
- `index.html` (linha 23): `--backlit-clinical-glow: 0 0 25px rgba(56, 189, 248, 0.1), inset 0 0 15px rgba(56, 189, 248, 0.04);`
- `index.html` (linha 32): `--accent-clinical: #0284C7;`
- `index_otimizado.html` (linha 15): `--accent-clinical: #38BDF8;`
- `index_otimizado.html` (linha 23): `--backlit-clinical-glow: 0 0 25px rgba(56, 189, 248, 0.1), inset 0 0 15px rgba(56, 189, 248, 0.04);`
- `index_otimizado.html` (linha 32): `--accent-clinical: #0284C7;`
- `core\gerador_dossies_master.py` (linha 79): `from core.tricologia_ultra_avancada import C2UltraAdvancedTrichologyEngine  # type: ignore`
- `core\gerador_dossies_master.py` (linha 106): `PALAVRAS_TRICOLOGIA = (`
- `core\gerador_dossies_master.py` (linha 107): `"tricologia", "capilar", "cabelo", "fios", "densidade capilar",`
- `extrair_raio_x_sistema.py` (linha 19): `-> gera ORATORIA_THIERRY_TECHNOLOGY_CONCEPT_GLOBAL.md e .pdf`
- `extrair_raio_x_sistema.py` (linha 21): `-> gera MAPA_ESTRUTURA_THIERRY_GLOBAL.md e .pdf`
- `extrair_raio_x_sistema.py` (linha 24): `- Leitura sequencial (Biometria -> Biogêmeos -> Tricologia)`
- `main.py` (linha 16): `Módulo Master Central com Roteamento por Gateways (Biogêmeos, Clínica e Salão/Tricologia),`
- `main.py` (linha 17): `Gerador de Dossiês PDF Nativos e Criptografia ECDSA Padrão Tier-1 de Mônaco.`
- `main.py` (linha 46): `import fitz  # PyMuPDF para conversão dinâmica de PDF em imagem`
- `docs\compliance\audit_17_cities.md` (linha 5): `- **Moeda:** BRL | **Privacidade:** LGPD | **Modo Saúde/Interop:** OPTIONAL_FHIR_HL7`
- `docs\compliance\audit_17_cities.md` (linha 10): `- `/api/v1/consent/record``
- `docs\compliance\audit_17_cities.md` (linha 17): `- Privacidade e dados sensíveis: validar conformidade com LGPD (consentimento, retenção e exclusão).`
- `gerar_dossie_advogado.py` (linha 4): `Finalidade: Gera um PDF técnico-jurídico em formato A4 para apoiar a revisão`
- `gerar_dossie_advogado.py` (linha 6): `Glossário Técnico no PDF e no console, além de:`
