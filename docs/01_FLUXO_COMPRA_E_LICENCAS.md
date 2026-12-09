# 01 - Fluxo de Compra e Licenciamento

> Auditoria limpa do código ativo sobre checkout, pagamentos, licenças, falhas e entrega de produtos intangíveis.
> **Auditoria limpa gerada em:** 08/12/2026 21:55 | **Arquivos ativos escaneados:** 501 | **Ocorrências:** 3375

## Conduta Oficial — Compra, Licenciamento e Falhas
- **Origem e confirmação:** Contratação iniciada na interface (`index.html`), processada via Stripe e validada por webhook (`main.py`, `conectar_webhook_main.py`, `config_pagamentos.py`).
- **Emissão:** Liberação de acesso e token gerenciada por `legal/licenca.py` vinculada às regras contratuais e de NDA em `legal/contrato_global_engine.py`.
- **Falhas, pendências e estornos:** Sem confirmação válida ou com estorno/cancelamento, a licença não libera ou é bloqueada/revogada e registrada no log de auditoria.
- **Objeto B2B:** O cliente adquire licença de uso/acesso a análises, metodologias e dossiês/relatórios digitais — nunca propriedade irrestrita do código-fonte ou PI.

## Resumo do que Foi Encontrado no Código Ativo
- **Arquivos ativos com referência direta:** 468
  - `main.py` — **132** ocorrência(s) | termos: `assinatura, checkout, erro, falha, licenca, license, licença, pagamento`
  - `legal\licenca.py` — **114** ocorrência(s) | termos: `assinatura, checkout, compra, erro, falha, licenca, license, licença`
  - `ajustes_auditoria\auditor_global_mercado.py` — **112** ocorrência(s) | termos: `assinatura, erro, falha, licença, plano, stripe`
  - `guardiao_organizador.py` — **77** ocorrência(s) | termos: `assinatura, erro, falha, license, plano`
  - `index.html` — **72** ocorrência(s) | termos: `assinatura, checkout, erro, license, licença, pagamento, plano, stripe`
  - `tools\verificar_status_final.py` — **69** ocorrência(s) | termos: `erro, falha, licenca, license`
  - `config_pagamentos.py` — **54** ocorrência(s) | termos: `assinatura, checkout, compra, erro, falha, licenca, license, licença`
  - `core\gerador_dossies_master.py` — **54** ocorrência(s) | termos: `assinatura, erro, falha, plano`
  - `core\mibo_deep_valuation_engine.py` — **52** ocorrência(s) | termos: `erro, licenca, licença, pagamento, plano, stripe`
  - `legal\contrato_global_engine.py` — **52** ocorrência(s) | termos: `assinatura, billing, erro, licenca, license, licença, payment, plano`
  - `index_otimizado.html` — **49** ocorrência(s) | termos: `assinatura, checkout, compra, erro, license, licença, pagamento, plano`
  - `gerar_dossie_advogado.py` — **44** ocorrência(s) | termos: `assinatura, compra, erro, falha, licenca, license, licença, stripe`
  - `conectar_webhook_main.py` — **42** ocorrência(s) | termos: `assinatura, checkout, erro, falha, licenca, pagamento, refund, stripe`
  - `core\biogemio_orquestrador.py` — **42** ocorrência(s) | termos: `assinatura, checkout, erro, falha, licenca, pagamento, payment, stripe`
  - `core\joia_tecnologica_real.py` — **39** ocorrência(s) | termos: `erro, licenca, license, pagamento, payment, plano, stripe`

## Evidências Pontuais no Código Ativo (Amostra)
- `main.py` (linha 9): `distribution, reverse engineering, or usage without a signed NDA/License`
- `main.py` (linha 47): `import stripe  # SDK oficial da Stripe para pagamentos reais`
- `main.py` (linha 52): `# === CONEXAO_LICENCAS_WEBHOOK_TCC ===`
- `legal\licenca.py` (linha 9): `distribution, reverse engineering, or usage without a signed NDA/License`
- `legal\licenca.py` (linha 42): `ARQUIVO_REGISTRO_LICENCAS = os.path.join(BASE_DIR, "registro_tokens_ativos_global.json")`
- `legal\licenca.py` (linha 43): `ARQUIVO_LOCK_LICENCAS = os.path.join(BASE_DIR, "registro_tokens_ativos_global.lock")`
- `ajustes_auditoria\auditor_global_mercado.py` (linha 145): `assinatura_b64 = base64.b64encode(sha256_hex.encode("utf-8")).decode("utf-8")[:44] + "=="`
- `ajustes_auditoria\auditor_global_mercado.py` (linha 146): `return selo_no, assinatura_b64, timestamp_local`
- `ajustes_auditoria\auditor_global_mercado.py` (linha 186): `with open(caminho, "r", encoding="utf-8", errors="ignore") as f:`
- `guardiao_organizador.py` (linha 9): `distribution, reverse engineering, or usage without a signed NDA/License`
- `guardiao_organizador.py` (linha 150): `with open(caminho, "r", encoding="utf-8", errors="ignore") as f:`
- `guardiao_organizador.py` (linha 371): `base_assinatura = json.dumps(`
- `index.html` (linha 2192): `<button class="btn-master-trigger locked-report" id="btn-open-stripe-modal" onclick="openStripeModal()" data-i18n="btn-stripe-lic">Ativar Licença E...`
- `index.html` (linha 2286): `<!-- MODAL DE CHECKOUT DA STRIPE COM DUPLA CAMADA DE BOTÕES DE RETORNO -->`
- `index.html` (linha 2287): `<div id="stripe-checkout-modal" class="uhnw-modal-overlay">`
- `tools\verificar_status_final.py` (linha 9): `distribution, reverse engineering, or usage without a signed NDA/License`
- `tools\verificar_status_final.py` (linha 117): `("LicencaForense", ["licenca", "core.licenca", "security.licenca"]),`
- `tools\verificar_status_final.py` (linha 145): `except ValueError:`
- `config_pagamentos.py` (linha 9): `distribution, reverse engineering, or usage without a signed NDA/License`
- `config_pagamentos.py` (linha 14): `# config_pagamentos.py`
