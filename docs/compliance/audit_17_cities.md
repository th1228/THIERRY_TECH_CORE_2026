# Auditoria de 17 Cidades — Caminhos e Requisitos Internacionais
Gerado em (UTC): 2026-12-08T00:46:46.186752+00:00

## São Luís (Brasil) — [BR]
- **Moeda:** BRL | **Privacidade:** LGPD | **Modo Saúde/Interop:** OPTIONAL_FHIR_HL7
- **Observação:** Base local e operação inicial no Brasil.
- **Caminhos necessários:**
  - `/health`
  - `/api/v1/jurisdiction/resolve`
  - `/api/v1/consent/record`
  - `/api/v1/trichology/assessment`
  - `/api/v1/telemedicine/session`
  - `/api/v1/billing/checkout`
  - `/api/v1/audit/integrity`
  - `/api/v1/interop/fhir/export-ready`
- **O que fazer a nível internacional:**
  - Privacidade e dados sensíveis: validar conformidade com LGPD (consentimento, retenção e exclusão).
  - Escopo clínico vs. tricologia/estética: deixar explícito no fluxo o que é avaliação/tricologia e o que é telemedicina.
  - Cobrança e câmbio: confirmar operação em BRL, políticas de reembolso e emissão fiscal/recibo.

## São Paulo (Brasil) — [BR]
- **Moeda:** BRL | **Privacidade:** LGPD | **Modo Saúde/Interop:** OPTIONAL_FHIR_HL7
- **Observação:** Hub clínico e corporativo no Brasil; atenção a telemedicina e dados sensíveis.
- **Caminhos necessários:**
  - `/health`
  - `/api/v1/jurisdiction/resolve`
  - `/api/v1/consent/record`
  - `/api/v1/trichology/assessment`
  - `/api/v1/telemedicine/session`
  - `/api/v1/billing/checkout`
  - `/api/v1/audit/integrity`
  - `/api/v1/interop/fhir/export-ready`
- **O que fazer a nível internacional:**
  - Privacidade e dados sensíveis: validar conformidade com LGPD (consentimento, retenção e exclusão).
  - Escopo clínico vs. tricologia/estética: deixar explícito no fluxo o que é avaliação/tricologia e o que é telemedicina.
  - Cobrança e câmbio: confirmar operação em BRL, políticas de reembolso e emissão fiscal/recibo.
  - Telemedicina/saúde rigorosa: verificar habilitação profissional local, regras de atendimento remoto e restrições de país.

## Rio de Janeiro (Brasil) — [BR]
- **Moeda:** BRL | **Privacidade:** LGPD | **Modo Saúde/Interop:** OPTIONAL_FHIR_HL7
- **Observação:** Mercado relevante; manter termos, consentimento e clareza de escopo.
- **Caminhos necessários:**
  - `/health`
  - `/api/v1/jurisdiction/resolve`
  - `/api/v1/consent/record`
  - `/api/v1/trichology/assessment`
  - `/api/v1/telemedicine/session`
  - `/api/v1/billing/checkout`
  - `/api/v1/audit/integrity`
  - `/api/v1/interop/fhir/export-ready`
- **O que fazer a nível internacional:**
  - Privacidade e dados sensíveis: validar conformidade com LGPD (consentimento, retenção e exclusão).
  - Escopo clínico vs. tricologia/estética: deixar explícito no fluxo o que é avaliação/tricologia e o que é telemedicina.
  - Cobrança e câmbio: confirmar operação em BRL, políticas de reembolso e emissão fiscal/recibo.

## Dubai (Emirados Árabes Unidos) — [UAE_DUBAI]
- **Moeda:** AED | **Privacidade:** PDPL / DIFC | **Modo Saúde/Interop:** CLINICAL_FHIR_HL7
- **Observação:** Ambiente de saúde exige atenção a interoperabilidade (HL7/FHIR), dados e licenciamento local.
- **Caminhos necessários:**
  - `/health`
  - `/api/v1/jurisdiction/resolve`
  - `/api/v1/consent/record`
  - `/api/v1/trichology/assessment`
  - `/api/v1/telemedicine/session`
  - `/api/v1/billing/checkout`
  - `/api/v1/audit/integrity`
  - `/api/v1/interop/fhir/metadata`
  - `/api/v1/interop/fhir/Patient`
  - `/api/v1/interop/fhir/Observation`
  - `/api/v1/interop/hl7/ingest`
- **O que fazer a nível internacional:**
  - Privacidade e dados sensíveis: validar conformidade com PDPL / DIFC (consentimento, retenção e exclusão).
  - Escopo clínico vs. tricologia/estética: deixar explícito no fluxo o que é avaliação/tricologia e o que é telemedicina.
  - Cobrança e câmbio: confirmar operação em AED, políticas de reembolso e emissão fiscal/recibo.
  - Telemedicina/saúde rigorosa: verificar habilitação profissional local, regras de atendimento remoto e restrições de país.
  - Interoperabilidade clínica: validar requisitos locais de troca de dados clínicos (HL7 / FHIR) e segurança de API.

## Abu Dhabi (Emirados Árabes Unidos) — [UAE_ABU_DHABI]
- **Moeda:** AED | **Privacidade:** PDPL / ADHICS | **Modo Saúde/Interop:** CLINICAL_FHIR_HL7
- **Observação:** Regulação de saúde e segurança de dados rigorosa em fluxos clínicos.
- **Caminhos necessários:**
  - `/health`
  - `/api/v1/jurisdiction/resolve`
  - `/api/v1/consent/record`
  - `/api/v1/trichology/assessment`
  - `/api/v1/telemedicine/session`
  - `/api/v1/billing/checkout`
  - `/api/v1/audit/integrity`
  - `/api/v1/interop/fhir/metadata`
  - `/api/v1/interop/fhir/Patient`
  - `/api/v1/interop/fhir/Observation`
  - `/api/v1/interop/hl7/ingest`
- **O que fazer a nível internacional:**
  - Privacidade e dados sensíveis: validar conformidade com PDPL / ADHICS (consentimento, retenção e exclusão).
  - Escopo clínico vs. tricologia/estética: deixar explícito no fluxo o que é avaliação/tricologia e o que é telemedicina.
  - Cobrança e câmbio: confirmar operação em AED, políticas de reembolso e emissão fiscal/recibo.
  - Telemedicina/saúde rigorosa: verificar habilitação profissional local, regras de atendimento remoto e restrições de país.
  - Interoperabilidade clínica: validar requisitos locais de troca de dados clínicos (HL7 / FHIR) e segurança de API.

## Monte Carlo (Mônaco) — [EU]
- **Moeda:** EUR | **Privacidade:** GDPR / Mônaco | **Modo Saúde/Interop:** OPTIONAL_FHIR_HL7
- **Observação:** Público de alto padrão; privacidade rigorosa e transparência contratual.
- **Caminhos necessários:**
  - `/health`
  - `/api/v1/jurisdiction/resolve`
  - `/api/v1/consent/record`
  - `/api/v1/trichology/assessment`
  - `/api/v1/telemedicine/session`
  - `/api/v1/billing/checkout`
  - `/api/v1/audit/integrity`
  - `/api/v1/interop/fhir/export-ready`
- **O que fazer a nível internacional:**
  - Privacidade e dados sensíveis: validar conformidade com GDPR / Mônaco (consentimento, retenção e exclusão).
  - Escopo clínico vs. tricologia/estética: deixar explícito no fluxo o que é avaliação/tricologia e o que é telemedicina.
  - Cobrança e câmbio: confirmar operação em EUR, políticas de reembolso e emissão fiscal/recibo.
  - Telemedicina/saúde rigorosa: verificar habilitação profissional local, regras de atendimento remoto e restrições de país.

## Frankfurt (Alemanha) — [EU]
- **Moeda:** EUR | **Privacidade:** GDPR | **Modo Saúde/Interop:** OPTIONAL_FHIR_HL7
- **Observação:** Conformidade GDPR estrita, minimização de dados e base legal clara.
- **Caminhos necessários:**
  - `/health`
  - `/api/v1/jurisdiction/resolve`
  - `/api/v1/consent/record`
  - `/api/v1/trichology/assessment`
  - `/api/v1/telemedicine/session`
  - `/api/v1/billing/checkout`
  - `/api/v1/audit/integrity`
  - `/api/v1/interop/fhir/export-ready`
- **O que fazer a nível internacional:**
  - Privacidade e dados sensíveis: validar conformidade com GDPR (consentimento, retenção e exclusão).
  - Escopo clínico vs. tricologia/estética: deixar explícito no fluxo o que é avaliação/tricologia e o que é telemedicina.
  - Cobrança e câmbio: confirmar operação em EUR, políticas de reembolso e emissão fiscal/recibo.
  - Telemedicina/saúde rigorosa: verificar habilitação profissional local, regras de atendimento remoto e restrições de país.

## Paris (França) — [EU]
- **Moeda:** EUR | **Privacidade:** GDPR / HDS | **Modo Saúde/Interop:** OPTIONAL_FHIR_HL7
- **Observação:** Dados de saúde na França têm exigências adicionais (ex.: hospedagem/HDS quando aplicável).
- **Caminhos necessários:**
  - `/health`
  - `/api/v1/jurisdiction/resolve`
  - `/api/v1/consent/record`
  - `/api/v1/trichology/assessment`
  - `/api/v1/telemedicine/session`
  - `/api/v1/billing/checkout`
  - `/api/v1/audit/integrity`
  - `/api/v1/interop/fhir/export-ready`
- **O que fazer a nível internacional:**
  - Privacidade e dados sensíveis: validar conformidade com GDPR / HDS (consentimento, retenção e exclusão).
  - Escopo clínico vs. tricologia/estética: deixar explícito no fluxo o que é avaliação/tricologia e o que é telemedicina.
  - Cobrança e câmbio: confirmar operação em EUR, políticas de reembolso e emissão fiscal/recibo.
  - Telemedicina/saúde rigorosa: verificar habilitação profissional local, regras de atendimento remoto e restrições de país.

## Londres (Reino Unido) — [UK]
- **Moeda:** GBP | **Privacidade:** UK GDPR | **Modo Saúde/Interop:** OPTIONAL_FHIR_HL7
- **Observação:** Separar bem bem-estar/estética de prestação de serviço clínico/médico.
- **Caminhos necessários:**
  - `/health`
  - `/api/v1/jurisdiction/resolve`
  - `/api/v1/consent/record`
  - `/api/v1/trichology/assessment`
  - `/api/v1/telemedicine/session`
  - `/api/v1/billing/checkout`
  - `/api/v1/audit/integrity`
  - `/api/v1/interop/fhir/export-ready`
- **O que fazer a nível internacional:**
  - Privacidade e dados sensíveis: validar conformidade com UK GDPR (consentimento, retenção e exclusão).
  - Escopo clínico vs. tricologia/estética: deixar explícito no fluxo o que é avaliação/tricologia e o que é telemedicina.
  - Cobrança e câmbio: confirmar operação em GBP, políticas de reembolso e emissão fiscal/recibo.
  - Telemedicina/saúde rigorosa: verificar habilitação profissional local, regras de atendimento remoto e restrições de país.

## Lisboa (Portugal) — [EU]
- **Moeda:** EUR | **Privacidade:** GDPR | **Modo Saúde/Interop:** OPTIONAL_FHIR_HL7
- **Observação:** Ponte de idioma português; seguir regras europeias de privacidade e saúde digital.
- **Caminhos necessários:**
  - `/health`
  - `/api/v1/jurisdiction/resolve`
  - `/api/v1/consent/record`
  - `/api/v1/trichology/assessment`
  - `/api/v1/telemedicine/session`
  - `/api/v1/billing/checkout`
  - `/api/v1/audit/integrity`
  - `/api/v1/interop/fhir/export-ready`
- **O que fazer a nível internacional:**
  - Privacidade e dados sensíveis: validar conformidade com GDPR (consentimento, retenção e exclusão).
  - Escopo clínico vs. tricologia/estética: deixar explícito no fluxo o que é avaliação/tricologia e o que é telemedicina.
  - Cobrança e câmbio: confirmar operação em EUR, políticas de reembolso e emissão fiscal/recibo.

## Nova York (Estados Unidos) — [US]
- **Moeda:** USD | **Privacidade:** HIPAA / State Laws | **Modo Saúde/Interop:** CLINICAL_FHIR_HL7
- **Observação:** Exigências estaduais de telessaúde, licenciamento e HIPAA se houver dados clínicos protegidos.
- **Caminhos necessários:**
  - `/health`
  - `/api/v1/jurisdiction/resolve`
  - `/api/v1/consent/record`
  - `/api/v1/trichology/assessment`
  - `/api/v1/telemedicine/session`
  - `/api/v1/billing/checkout`
  - `/api/v1/audit/integrity`
  - `/api/v1/interop/fhir/metadata`
  - `/api/v1/interop/fhir/Patient`
  - `/api/v1/interop/fhir/Observation`
  - `/api/v1/interop/hl7/ingest`
- **O que fazer a nível internacional:**
  - Privacidade e dados sensíveis: validar conformidade com HIPAA / State Laws (consentimento, retenção e exclusão).
  - Escopo clínico vs. tricologia/estética: deixar explícito no fluxo o que é avaliação/tricologia e o que é telemedicina.
  - Cobrança e câmbio: confirmar operação em USD, políticas de reembolso e emissão fiscal/recibo.
  - Telemedicina/saúde rigorosa: verificar habilitação profissional local, regras de atendimento remoto e restrições de país.
  - Interoperabilidade clínica: validar requisitos locais de troca de dados clínicos (HL7 / FHIR) e segurança de API.

## New Jersey (Estados Unidos) — [US]
- **Moeda:** USD | **Privacidade:** HIPAA / State Laws | **Modo Saúde/Interop:** OPTIONAL_FHIR_HL7
- **Observação:** Validar regras estaduais de telessaúde e proteção de dados antes de operar.
- **Caminhos necessários:**
  - `/health`
  - `/api/v1/jurisdiction/resolve`
  - `/api/v1/consent/record`
  - `/api/v1/trichology/assessment`
  - `/api/v1/telemedicine/session`
  - `/api/v1/billing/checkout`
  - `/api/v1/audit/integrity`
  - `/api/v1/interop/fhir/export-ready`
- **O que fazer a nível internacional:**
  - Privacidade e dados sensíveis: validar conformidade com HIPAA / State Laws (consentimento, retenção e exclusão).
  - Escopo clínico vs. tricologia/estética: deixar explícito no fluxo o que é avaliação/tricologia e o que é telemedicina.
  - Cobrança e câmbio: confirmar operação em USD, políticas de reembolso e emissão fiscal/recibo.
  - Telemedicina/saúde rigorosa: verificar habilitação profissional local, regras de atendimento remoto e restrições de país.

## Miami (Estados Unidos) — [US]
- **Moeda:** USD | **Privacidade:** HIPAA / State Laws | **Modo Saúde/Interop:** OPTIONAL_FHIR_HL7
- **Observação:** Forte apelo estético/clínico; atenção à fronteira entre estética e ato médico.
- **Caminhos necessários:**
  - `/health`
  - `/api/v1/jurisdiction/resolve`
  - `/api/v1/consent/record`
  - `/api/v1/trichology/assessment`
  - `/api/v1/telemedicine/session`
  - `/api/v1/billing/checkout`
  - `/api/v1/audit/integrity`
  - `/api/v1/interop/fhir/export-ready`
- **O que fazer a nível internacional:**
  - Privacidade e dados sensíveis: validar conformidade com HIPAA / State Laws (consentimento, retenção e exclusão).
  - Escopo clínico vs. tricologia/estética: deixar explícito no fluxo o que é avaliação/tricologia e o que é telemedicina.
  - Cobrança e câmbio: confirmar operação em USD, políticas de reembolso e emissão fiscal/recibo.
  - Telemedicina/saúde rigorosa: verificar habilitação profissional local, regras de atendimento remoto e restrições de país.

## Seul (Coreia do Sul) — [APAC]
- **Moeda:** KRW | **Privacidade:** PIPA | **Modo Saúde/Interop:** OPTIONAL_FHIR_HL7
- **Observação:** Regras rígidas de privacidade e restrições em telemedicina/diagnóstico.
- **Caminhos necessários:**
  - `/health`
  - `/api/v1/jurisdiction/resolve`
  - `/api/v1/consent/record`
  - `/api/v1/trichology/assessment`
  - `/api/v1/telemedicine/session`
  - `/api/v1/billing/checkout`
  - `/api/v1/audit/integrity`
  - `/api/v1/interop/fhir/export-ready`
- **O que fazer a nível internacional:**
  - Privacidade e dados sensíveis: validar conformidade com PIPA (consentimento, retenção e exclusão).
  - Escopo clínico vs. tricologia/estética: deixar explícito no fluxo o que é avaliação/tricologia e o que é telemedicina.
  - Cobrança e câmbio: confirmar operação em KRW, políticas de reembolso e emissão fiscal/recibo.
  - Telemedicina/saúde rigorosa: verificar habilitação profissional local, regras de atendimento remoto e restrições de país.

## Tóquio (Japão) — [APAC]
- **Moeda:** JPY | **Privacidade:** APPI | **Modo Saúde/Interop:** OPTIONAL_FHIR_HL7
- **Observação:** Alta exigência de qualidade, privacidade e clareza regulatória em saúde/estética.
- **Caminhos necessários:**
  - `/health`
  - `/api/v1/jurisdiction/resolve`
  - `/api/v1/consent/record`
  - `/api/v1/trichology/assessment`
  - `/api/v1/telemedicine/session`
  - `/api/v1/billing/checkout`
  - `/api/v1/audit/integrity`
  - `/api/v1/interop/fhir/export-ready`
- **O que fazer a nível internacional:**
  - Privacidade e dados sensíveis: validar conformidade com APPI (consentimento, retenção e exclusão).
  - Escopo clínico vs. tricologia/estética: deixar explícito no fluxo o que é avaliação/tricologia e o que é telemedicina.
  - Cobrança e câmbio: confirmar operação em JPY, políticas de reembolso e emissão fiscal/recibo.
  - Telemedicina/saúde rigorosa: verificar habilitação profissional local, regras de atendimento remoto e restrições de país.

## Singapura (Cingapura) — [APAC]
- **Moeda:** SGD | **Privacidade:** PDPA / HCSA | **Modo Saúde/Interop:** OPTIONAL_FHIR_HL7
- **Observação:** Regulação digital e de serviços de saúde bem estruturada.
- **Caminhos necessários:**
  - `/health`
  - `/api/v1/jurisdiction/resolve`
  - `/api/v1/consent/record`
  - `/api/v1/trichology/assessment`
  - `/api/v1/telemedicine/session`
  - `/api/v1/billing/checkout`
  - `/api/v1/audit/integrity`
  - `/api/v1/interop/fhir/export-ready`
- **O que fazer a nível internacional:**
  - Privacidade e dados sensíveis: validar conformidade com PDPA / HCSA (consentimento, retenção e exclusão).
  - Escopo clínico vs. tricologia/estética: deixar explícito no fluxo o que é avaliação/tricologia e o que é telemedicina.
  - Cobrança e câmbio: confirmar operação em SGD, políticas de reembolso e emissão fiscal/recibo.
  - Telemedicina/saúde rigorosa: verificar habilitação profissional local, regras de atendimento remoto e restrições de país.

## Cidade do México (México) — [LATAM]
- **Moeda:** MXN | **Privacidade:** LFPDPPP | **Modo Saúde/Interop:** OPTIONAL_FHIR_HL7
- **Observação:** Ajustar idioma/termos locais, privacidade e regras de teleorientação/telemedicina.
- **Caminhos necessários:**
  - `/health`
  - `/api/v1/jurisdiction/resolve`
  - `/api/v1/consent/record`
  - `/api/v1/trichology/assessment`
  - `/api/v1/telemedicine/session`
  - `/api/v1/billing/checkout`
  - `/api/v1/audit/integrity`
  - `/api/v1/interop/fhir/export-ready`
- **O que fazer a nível internacional:**
  - Privacidade e dados sensíveis: validar conformidade com LFPDPPP (consentimento, retenção e exclusão).
  - Escopo clínico vs. tricologia/estética: deixar explícito no fluxo o que é avaliação/tricologia e o que é telemedicina.
  - Cobrança e câmbio: confirmar operação em MXN, políticas de reembolso e emissão fiscal/recibo.
