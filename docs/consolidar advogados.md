# Consolidar Advogados — TCC Global / Thierry Technology Concept Global

**Titular / Responsável:** Genilson Rodrigues (Marca / Alias profissional: **Thiêrry** — **Thierry Technology Concept Global (TCC Global)**)
**Data de geração (UTC):** 09/12/2026 01:17:11 UTC

## 1. Arquitetura, Interface e Escopo Operacional
- **Interface oficial:** `abertura_index.html` (abertura) e `index.html` (painel principal); arquivos alternativos (`index_otimizado.html`) e pastas de teste/backup permanecem fora da linha oficial.
- **Módulos centrais mapeados:** `main.py`, `legal/licenca.py`, `legal/contrato_global_engine.py`, `config_pagamentos.py` e `core/gerador_dossies_master.py`.
- **Objeto B2B:** licenciamento de uso/acesso a análises, metodologias e dossiês/relatórios digitais (estética, visagismo, tricologia e módulos ativos), sem transferência irrestrita de código-fonte ou propriedade intelectual.
- **Delimitação de escopo:** foco principal em estética, visagismo e tricologia; eventuais fluxos de telemedicina e interoperabilidade (como FHIR/HL7) são condicionais e aplicam-se apenas quando habilitados e operados por profissional ou instituição legalmente habilitada na jurisdição correspondente.

## 2. Compra, Licenças, Segurança e Privacidade
- **Fluxo de compra e licenciamento:** contratação iniciada na interface (`index.html`), processada via Stripe e validada por webhook (`main.py`, `conectar_webhook_main.py`, `config_pagamentos.py`), com emissão/controle de acesso e tokens em `legal/licenca.py` vinculados às regras contratuais e de NDA em `legal/contrato_global_engine.py`.
- **Falhas e estornos:** sem confirmação válida ou diante de cancelamento/estorno, a licença não libera ou é bloqueada/revogada e registrada no log de auditoria.
- **Bloqueios vs. auditoria:** controles em execução protegem recursos não licenciados, sessões inválidas e licenças revogadas/vencidas; hashes e registros de auditoria servem para rastreabilidade e validação forense, sem substituir o bloqueio funcional.
- **Arquitetura e consentimento:** operação *local-first* com descarte efêmero/minimização de dados conforme o fluxo, exigindo consentimento prévio, explícito, livre, informado e revogável antes da captura/processamento de imagem e emissão de relatório, observando a LGPD e diretrizes aplicáveis (incluindo o recorte europeu/GDPR e referências regulatórias/contratuais como APDP / Lei nº 1.565).
- **Expansão gradual:** início pelos mercados prioritários definidos antes de ampliar para os demais destinos.

## 3. Pontos de Revisão Contratual e Validação com a Doutora
- **Titularidade e qualificação das partes:** formalização da assinatura e responsabilidade sob Genilson Rodrigues / marca ou alias Thiêrry (TCC Global), conferência de registros/PI e preenchimento completo dos dados do licenciado antes de qualquer assinatura.
- **Foro, lei aplicável e prevalência de idioma:** revisar a amarração de foro, lei aplicável e exequibilidade internacional (incluindo referências a Mônaco/APDP e demais jurisdições), bem como a regra de prevalência do idioma inglês frente às leis locais imperativas.
- **Relação entre raio de 100 km, território/zona econômica e escassez:** alinhar na redação do contrato como o bloqueio de 100 km e a vedação de abertura de nó concorrente (mesmo diante de oferta superior) se articulam com o território metropolitano/zona econômica selecionada, o teto de 10 vagas globais e 1 nó por vaga.
- **Licenciamento B2B, NDA e estorno:** validar as cláusulas de uso restrito, revogação/bloqueio em falha ou estorno e a separação nítida entre a licença comercial B2B e o consentimento prévio do usuário final.
- **Privacidade, imagem e dados sensíveis:** conferir o fluxo *local-first*, o descarte efêmero/retenção e a conformidade regulatória (LGPD, recorte europeu/GDPR e demais enclaves avaliados), além da separação entre estética/visagismo/tricologia e fluxos condicionais de saúde/interoperabilidade.
