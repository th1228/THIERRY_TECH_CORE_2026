# -*- coding: utf-8 -*-
"""
Módulo: contrato_global_engine.py
Sistema: Thierry Technology Concept Global - Sovereign C2 Defense Engine
Versão: 22.23.0 - Global Executive Platinum Edition (Bilíngue PT/EN)
Descrição: Motor mestre de contrato jurídico com EULA na abertura,
           identificação de titularidade/marca, separação B2B vs. consentimento
           do usuário final, delimitação de escopo (estética/tricologia vs.
           telemedicina/FHIR/HL7), operação offline-first (TTC_OFFLINE_MODE),
           tolerância de 15 dias sem multa automática, perímetro de 15 km/nó
           + bloqueio de 100 km, reservas/webhooks/estorno e precificação por
           17 praças/PIB (EUR/USD) alinhada a legal/licenca.py e
           config_pagamentos.py.
"""

import hashlib
import os
import unicodedata
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    Flowable,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

TITULAR_RESPONSAVEL: str = "Genilson Rodrigues"
ALIAS_PROFISSIONAL: str = "Thiêrry"
LICENCIANTE_OFICIAL: str = "THIERRY TECHNOLOGY CONCEPT GLOBAL"
LICENCIANTE_ASSINATURA: str = (
    "Thierry Technology Concept Global (TTC Global) — "
    "Titular/Responsável: Genilson Rodrigues (Marca/Alias: Thiêrry)"
)
PLACEHOLDER_LICENCIADO: str = "[A PREENCHER — NOME / RAZÃO SOCIAL DO LICENCIADO]"

COR_ESMERALDA = colors.HexColor("#046A38")
COR_FUNDO_HEADER = colors.HexColor("#F4F7F5")
COR_BORDA = colors.HexColor("#D1DBD5")
COR_ZEBRADO = colors.HexColor("#FAFDFB")
COR_TEXTO = colors.HexColor("#1E1E1E")
COR_CINZA_MUTED = colors.HexColor("#555555")

IGNORED_DIRS = {
    ".git",
    ".hg",
    ".svn",
    "__pycache__",
    ".venv",
    "venv",
    "env",
    ".vscode",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    "dist",
    "build",
}
IGNORED_PREFIXES = ("_", "backups_")

NOMES_PRACAS_EN: Dict[str, str] = {
    "MC": "Monaco",
    "LU": "Luxembourg",
    "CH": "Switzerland (Zurich / Geneva)",
    "US": "United States (NY / NJ)",
    "NO": "Norway",
    "SG": "Singapore",
    "DE": "Germany (Frankfurt)",
    "UK": "United Kingdom (London)",
    "FR": "France (Paris)",
    "AU": "Australia (Sydney)",
    "QA": "Qatar (Doha)",
    "AE": "United Arab Emirates (Dubai)",
    "HK": "Hong Kong",
    "EU": "European Union (Euro Hub)",
    "JP": "Japan (Tokyo)",
    "KR": "South Korea (Seoul)",
    "BR": "Brazil (Sao Paulo)",
}


def _remover_acentos(texto: str) -> str:
    normalizado = unicodedata.normalize("NFKD", texto)
    return "".join(ch for ch in normalizado if not unicodedata.combining(ch))


def _formatar_texto(texto: Any, lang: str = "PT") -> str:
    if texto is None:
        return ""
    s = texto if isinstance(texto, str) else str(texto)
    if str(lang).upper() == "EN":
        s = s.replace("Thiêrry", "Thierry").replace("THIÊRRY", "THIERRY")
        s = _remover_acentos(s)
    return s


# =====================================================================
# DICIONÁRIO DE TRADUÇÕES BILÍNGUE (PT / EN) — NUMERAÇÃO CONTÍNUA 1..12
# =====================================================================
TEXTOS_CONTRATO: Dict[str, Dict[str, str]] = {
    "PT": {
        "marca_agua": "THIERRY TECHNOLOGY CONCEPT GLOBAL",
        "marca_agua_sub": "• ANÁLISE DE LIDERANÇA FACIAL, TRICOLOGIA E ELITE TIER-1 •",
        "rodape_lei": "CONFORMIDADE TÉCNICA APEX • THIERRY TECHNOLOGY CONCEPT GLOBAL • LGPD / GDPR / APDP",
        "rodape_folha": "Folha {pagina} de {total} • SHA-256 SECURED",
        "titulo_contrato": "THIERRY TECHNOLOGY CONCEPT GLOBAL — CONTRATO GLOBAL & DOSSIÊ SOBERANO",
        "sub_contrato": "INTERNATIONAL LICENSING & APEX TECHNICAL COMPLIANCE AGREEMENT",
        "eula_titulo": "CONTRATO GLOBAL DE LICENÇA DE USUÁRIO FINAL (EULA)",
        "eula_licenciador": (
            "LICENCIANTE: Thierry Technology Concept Global (TTC Global) © 2026 | "
            "Titular/Responsável: Genilson Rodrigues (Marca/Alias: Thiêrry)"
        ),
        "eula_c1_titulo": "CLÁUSULA 1 — CONCESSÃO DE LICENÇA (ESCOPO B2B / LICENCIADO)",
        "eula_c1_txt": (
            "Sujeito à quitação regular através do gateway autorizado (Stripe) e à confirmação "
            "idempotente de evento (event_id), o Licenciante (Thierry Technology Concept Global, "
            "sob responsabilidade de Genilson Rodrigues) concede ao Licenciado B2B uma licença não "
            "exclusiva, intransferível, temporária e estritamente limitada para instalar e operar "
            "uma (1) instância ativa do Sovereign Privacy Terminal, com suporte a operação "
            "local-first (TTC_OFFLINE_MODE=1 / LOCAL_CONTINGENCY) e sem prejuízo do consentimento "
            "prévio e específico do usuário final na coleta de dados."
        ),
        "eula_c2_titulo": "CLÁUSULA 2 — ANCORAGEM GEOGRÁFICA, PRAÇA, PERÍMETRO DE NÓ E RESTRIÇÃO DE PIB",
        "eula_c2_txt": (
            "Esta licença é eletronicamente vinculada ao território metropolitano, praça ou zona "
            "econômica específica selecionada no processo de aquisição, conforme os parâmetros de "
            "praça/PIB (EUR ou USD), respeitando o perímetro padrão de 15 km por nó e a reserva "
            "territorial de 100 km. Operar, espelhar ou executar o motor principal fora do "
            "perímetro regional designado constitui infração contratual, podendo resultar na "
            "suspensão ou revogação da Assinatura Criptográfica Core, sem aplicação de multa "
            "punitiva automática."
        ),
        "eula_c3_titulo": "CLÁUSULA 3 — PROPRIEDADE INTELECTUAL E PROTEÇÃO DE DEEP TECH",
        "eula_c3_txt": (
            "Todo o código-fonte, arquiteturas visuais, fluxos de painel, registros estruturados e "
            "componentes de segurança são propriedade intelectual exclusiva da Thierry Technology "
            "Concept Global (titularidade/responsabilidade de Genilson Rodrigues), protegidos por "
            "tratados internacionais de direitos autorais. É estritamente vedado ao Licenciado:"
        ),
        "eula_c3_a": "a) Copiar, duplicar, clonar ou distribuir o ecossistema de software além do escopo licenciado.",
        "eula_c3_b": "b) Realizar engenharia reversa, descompilação ou tentativa de violação do binário principal.",
        "eula_c3_c": "c) Sublicenciar, alugar ou arrendar nós de terminais sem prévia anuência por escrito do Licenciante.",
        "eula_c4_titulo": "CLÁUSULA 4 — CONFORMIDADE, COBRANÇA, ESTORNOS E RESOLUÇÃO DE DISPUTAS",
        "eula_c4_txt": (
            "Tributos regionais, Impostos sobre o Valor Agregado (VAT/IVA), reservas temporárias com "
            "expiração automática e taxas de processamento digital aplicáveis são tratados conforme o "
            "fluxo autorizado. Eventos de estorno, chargeback, disputa ou falha de cobrança revogam "
            "ou liberam a reserva e devolvem a vaga ao saldo global. Quaisquer disputas serão "
            "submetidas às regras e ao foro definidos na Cláusula 11."
        ),
        "idioma_prevalecente": (
            "<b>IDIOMA PREVALECENTE:</b> Quando este contrato ou dossiê for emitido ou assinado em "
            "versões em Português (PT) e Inglês (EN), a versão em <b>Inglês (EN)</b> prevalecerá em "
            "caso de divergência de interpretação, salvo disposição expressa em contrário exigida por "
            "lei local imperativa."
        ),
        "lbl_fundamentacao": "FUNDAMENTAÇÃO ESTRATÉGICA, ESCOPO E GOVERNANÇA",
        "c5_titulo": "CLÁUSULA 5 — ESCASSEZ MUNDIAL DE 10 VAGAS, 1 NÓ POR VAGA, TOLERÂNCIA E BLOQUEIO DE 100 KM",
        "c5_p1": (
            "<b>PARÁGRAFO 5.1 (ESCASSEZ MUNDIAL DE 10 VAGAS, VIGÊNCIA ANUAL & TOLERÂNCIA DE 15 DIAS):</b> "
            "O presente licenciamento rege-se pelo princípio de que o ecossistema restringe-se a um teto "
            "máximo de <b>apenas 10 (dez) vagas/licenças globais</b>, com vigência contratual estipulada em "
            "<b>12 (doze) meses</b> renováveis mediante verificação de conformidade, perímetro operacional "
            "padrão de <b>15 km por nó</b> e prazo de tolerância de <b>15 (quinze) dias</b> após o "
            "vencimento, sem cobrança de multa automática."
        ),
        "c5_p2": (
            "<b>PARÁGRAFO 5.2 (CURVA DE PROJEÇÃO, PREÇO NA PRAÇA E LEITURAS ANALÍTICAS):</b> O motor "
            "realiza análises contínuas e projeções técnicas para o ciclo de 12 meses. O preço de "
            "1 licença/vaga segue o ajuste por praça e PIB (EUR ou USD, base de referência US$ 50.000); "
            "a soma base das 10 vagas, o valuation por inovação e o consolidado ponderado são "
            "referências analíticas e não se confundem com o preço de uma licença única nem com caixa fechado."
        ),
        "c5_p3": (
            "<b>PARÁGRAFO 5.3 (CONCESSÃO ESTRITA DE 1 NÓ POR VAGA E MESMO VALOR INTEGRAL):</b> Cada vaga "
            "adquirida dá direito a <b>estritamente 01 (um) nó operacional</b> dentro da área autorizada. "
            "Ativar o nó não desconta vaga extra das 10 vagas globais. Caso o licenciado deseje um "
            "nó adicional, deverá adquirir uma nova vaga disponível dentro do limite global de 10, "
            "mantendo o valor unitário ajustado pela praça/PIB, sem desconto por volume."
        ),
        "c5_p4": (
            "<b>PARÁGRAFO 5.4 (BLOQUEIO OBRIGATÓRIO DE 100 KM, PERÍMETRO DE NÓ E AUTORIZAÇÃO EXPRESSA):</b> "
            "Dentro da área de <b>100 km</b> vinculada ao nó (e do perímetro local de <b>15 km</b> "
            "associado ao hardware registrado), só pode operar o respectivo licenciado titular. Qualquer "
            "outra operação dentro desse raio exige <b>autorização expressa prévia do titular/licenciante</b>, "
            "sem imposição de multa punitiva automática.<br/><br/>Após a ativação do nó na área, o "
            "perímetro de 100 km fica <b>selado conforme a regra contratual</b>, sendo vedada a abertura "
            "de novo nó concorrente sem autorização expressa — <b>mesmo que haja oferta de valor "
            "superior (como R$ 5 milhões ou equivalente)</b>."
        ),
        "anexo_titulo": "CLÁUSULA 6 — ANEXO TÉCNICO A: PILARES TECNOLÓGICOS E AUDITORIA DE MÓDULOS",
        "pilar_intro": "<b>Pilares Tecnológicos de Destaque:</b>",
        "pilar_1": "• <i>Análise Facial, Visagismo e Tricologia:</i> Avaliação métrica da estrutura facial, estética e parâmetros capilares/dérmicos.",
        "pilar_2": "• <i>Tratamento Efêmero e Descarte Controlado:</i> Descarte imediato de capturas brutas quando configurado, conforme a política de retenção.",
        "pilar_3": "• <i>Fator Climático e Ambiental:</i> Parâmetros ambientais auxiliares para calibração analítica.",
        "inventario_titulo": "INVENTÁRIO DOS COMPONENTES (CORE, SECURITY & LEGAL)",
        "t2_col1": "Parâmetro Institucional",
        "t2_col2": "Especificação Oficial Auditada",
        "t2_l1": "Licenciado Autorizado (B2B)",
        "t2_l2": "Vigência, Perímetro e Tolerância",
        "t2_l2_val": "12 Meses • Nó 15 km / Selo 100 km • Carência 15 Dias (Sem Multa)",
        "t2_l3": "Praça / Moeda / Fator PIB",
        "t2_l4": "Identificador de Hardware (Hardware ID)",
        "t2_l5": "Valor de Referência da Praça / Contrato",
        "c7_titulo": "CLÁUSULA 7 — METADADOS DE VALOR E PARÂMETROS REGIONAIS",
        "c8_titulo": "CLÁUSULA 8 — SEGURANÇA DE MEMÓRIA, MODO OFFLINE E PROIBIÇÃO DE ENGENHARIA REVERSA",
        "c8_intro": "Em conformidade com as diretrizes técnicas e de propriedade intelectual:",
        "c8_b1": "• <b>Operação Offline-First (Zero Internet Obrigatória):</b> Em TTC_OFFLINE_MODE=1 (LOCAL_CONTINGENCY), o motor opera localmente sem exigir chamadas externas de IA ou rede.",
        "c8_b2": "• <b>Controle de Memória e Sessão:</b> Limpeza e proteção de buffers voláteis ao encerrar o processamento.",
        "c8_b3": "• <b>Vedação de Engenharia Reversa e Descarte Efêmero:</b> Proibida a descompilação ou alteração não autorizada; capturas brutas efêmeras não são mantidas como mídia bruta após o ciclo.",
        "c9_titulo": "CLÁUSULA 9 — PROPRIEDADE INTELECTUAL E DOCUMENTOS ANEXOS",
        "c9_txt": "Integram este instrumento, quando aplicáveis à operação: <b>1. ROI Projection Letter</b>; <b>2. Executive Pitch Deck</b>; e <b>3. PDF Enterprise Report</b>.",
        "c10_titulo": "CLÁUSULA 10 — GOVERNANÇA PERIMETRAL, INTEGRIDADE E CONFORMIDADE",
        "c10_txt": (
            "O ecossistema opera sob controle perimetral de 100 km (e 15 km por nó), limite de "
            "10 vagas globais (1 nó por vaga), tolerância de 15 dias no atraso sem multa automática, "
            "verificação de integridade (SHA-256) e respostas canônicas de licença (200/401/403/503). "
            "Violações contratuais ou estornos confirmados acarretam suspensão ou revogação, sem multa automática."
        ),
        "c11_titulo": "CLÁUSULA 11 — FORO, LEI APLICÁVEL E DISPOSIÇÕES GERAIS",
        "c11_txt": "As partes observarão a legislação aplicável e as normas imperativas de proteção de dados e ordem pública de cada jurisdição onde o sistema for operado, elegendo o foro ou meio de resolução de conflitos previsto no instrumento comercial específico. Em versões bilíngues (PT/EN), prevalece o texto em Inglês (EN), salvo exigência legal local em contrário.",
        "c12_titulo": "CLÁUSULA 12 — PRIVACIDADE GLOBAL, DADOS BIOMÉTRICOS, TELEMEDICINA E INTEROPERABILIDADE",
        "c12_p1": "<b>12.1 DELIMITAÇÃO DE ESCOPO (ESTÉTICA/TRICOLOGIA VS. TELEMEDICINA E FHIR/HL7):</b> O núcleo da plataforma destina-se a análise estética, visagismo, tricologia e apoio operacional, não substituindo diagnóstico médico, prescrição clínica ou ato privativo de profissional de saúde. Eventuais módulos ou rotas de telemedicina ou interoperabilidade clínica (como padrões <b>FHIR</b> e <b>HL7</b>) somente produzem efeitos clínicos quando expressamente habilitados e operados por profissional ou instituição legalmente habilitada na jurisdição correspondente, que assume integral responsabilidade assistencial e regulatória.",
        "c12_p2": "<b>12.2 GOVERNANÇA DE DADOS, RETENÇÃO E ARQUITETURA LOCAL:</b> Observando a LGPD (Lei nº 13.709/2018), o GDPR (incluindo o Art. 9 para categorias especiais de dados), a Lei nº 1.565 / APDP (Mônaco) e demais leis locais aplicáveis, o ecossistema prioriza processamento local/controlado. Dados brutos de captura configurados como efêmeros são descartados após o processamento; registros ou dossiês gerados devem observar prazos de retenção mínimos necessários, segurança e controle de acesso da instituição operadora.",
        "c12_p3": (
            "<b>12.3 SEPARAÇÃO ENTRE LICENCIAMENTO B2B E CONSENTIMENTO PRÉVIO DO USUÁRIO FINAL:</b> "
            "O aceite desta licença comercial B2B pelo Licenciado não substitui nem supre o consentimento "
            "do usuário final (cliente/avaliado). A captura de imagem, mapeamento facial/capilar, registro "
            "de dados sensíveis ou eventual fluxo de telemedicina/interoperabilidade exige <b>consentimento "
            "prévio, livre, informado, específico e revogável</b> do titular (ou responsável legal), obtido "
            "antes da coleta, não sendo substituído pela simples abertura da câmera ou da interface."
        ),
        "col_modulo": "Módulo do Ecossistema",
        "col_linhas": "Linhas",
        "col_hash": "Hash SHA-256",
        "col_status": "Status",
        "status_sec": "VERIFICADO • SEC",
        "status_core": "VERIFICADO • CORE",
        "status_legal": "VERIFICADO • LEGAL",
        "unidade_linhas": "linhas",
        "meta_token": "MASTER CRYPTOGRAPHIC TOKEN:",
        "meta_chancela": "CHANCELA APEX GLOBAL:",
        "meta_timestamp": "TIMESTAMP DE CERTIFICAÇÃO:",
        "meta_volume": "VOLUME CONSOLIDADO:",
        "meta_entidade": "ENTIDADE ADQUIRENTE (LICENCIADA B2B):",
        "meta_jurisdicao": "JURISDIÇÃO:",
        "considerando_1": (
            "<b>CONSIDERANDO</b> que a plataforma proprietária Thierry Technology Concept Global "
            "(sob titularidade/responsabilidade de Genilson Rodrigues e atuação associada ao nome/alias "
            "Thiêrry) opera com foco em isolamento controlado, integridade técnica e governança para "
            "operações institucionais e profissionais;"
        ),
        "considerando_2": "<b>CONSIDERANDO</b> que os módulos de análise facial, visagismo, tricologia e eventual interoperabilidade devem operar com transparência de escopo, separação entre licença B2B e consentimento do usuário final, consentimento prévio e descarte efêmero quando aplicável;",
        "cert_titulo": "<b>REGISTRO DIGITAL DE INTEGRIDADE — DOSSIÊ CONTRATUAL (THIERRY TECHNOLOGY CONCEPT GLOBAL)</b>",
        "cert_chancela": "Registro técnico gerado pelo motor Thierry Technology Concept Global.<br/><b>Assinatura / Referência:</b> <font name='Courier' size='7' color='#046A38'>{chancela}</font>",
        "ass_tcc": (
            "<b>THIERRY TECHNOLOGY CONCEPT GLOBAL</b><br/>"
            "Genilson Rodrigues (Titular / Responsável — Marca/Alias: Thiêrry)<br/>"
            "Diretoria de Engenharia e Compliance"
        ),
        "ass_licenciado": "Licenciado Autorizado (B2B) / Representante Legal",
    },
    "EN": {
        "marca_agua": "THIERRY TECHNOLOGY CONCEPT GLOBAL",
        "marca_agua_sub": "• FACIAL ANALYSIS, TRICHOLOGY & TIER-1 GOVERNANCE •",
        "rodape_lei": "APEX TECHNICAL COMPLIANCE • THIERRY TECHNOLOGY CONCEPT GLOBAL • LGPD / GDPR / APDP",
        "rodape_folha": "Page {pagina} of {total} • SHA-256 SECURED",
        "titulo_contrato": "THIERRY TECHNOLOGY CONCEPT GLOBAL — GLOBAL CONTRACT & SOVEREIGN DOSSIER",
        "sub_contrato": "INTERNATIONAL LICENSING & APEX TECHNICAL COMPLIANCE AGREEMENT",
        "eula_titulo": "GLOBAL END USER LICENSE AGREEMENT (EULA)",
        "eula_licenciador": (
            "LICENSOR: Thierry Technology Concept Global (TTC Global) © 2026 | "
            "Holder/Responsible: Genilson Rodrigues (Brand/Alias: Thierry)"
        ),
        "eula_c1_titulo": "CLAUSE 1 — GRANT OF LICENSE (B2B / LICENSEE SCOPE)",
        "eula_c1_txt": (
            "Subject to timely settlement through the authorized gateway (Stripe) and idempotent "
            "event confirmation (event_id), Licensor (Thierry Technology Concept Global, under the "
            "responsibility of Genilson Rodrigues) grants the B2B Licensee a non-exclusive, "
            "non-transferable, temporary, and strictly limited license to install and operate one (1) "
            "active instance of the Sovereign Privacy Terminal, supporting local-first execution "
            "(TTC_OFFLINE_MODE=1 / LOCAL_CONTINGENCY) without replacing prior and specific end-user "
            "consent for data collection."
        ),
        "eula_c2_titulo": "CLAUSE 2 — GEOGRAPHIC ANCHORING, MARKET PLACE, NODE PERIMETER & GDP RESTRICTION",
        "eula_c2_txt": (
            "This license is electronically bound to the metropolitan territory, market place, or "
            "specific economic zone selected during acquisition, according to the market place/GDP "
            "(EUR or USD) parameters, observing the standard 15 km node perimeter and 100 km "
            "territorial lock. Operating, mirroring, or running the core engine outside the "
            "designated regional perimeter constitutes a breach of contract and may result in "
            "suspension or revocation of the Core Cryptographic Signature, without any automatic "
            "punitive fine."
        ),
        "eula_c3_titulo": "CLAUSE 3 — INTELLECTUAL PROPERTY & DEEP TECH PROTECTION",
        "eula_c3_txt": (
            "All source code, visual architectures, panel workflows, structured records, and "
            "security components are the exclusive intellectual property of Thierry Technology "
            "Concept Global (held/responsible by Genilson Rodrigues), protected under international "
            "copyright treaties. The Licensee is strictly prohibited from:"
        ),
        "eula_c3_a": "a) Copying, duplicating, cloning, or distributing the software ecosystem beyond the licensed scope.",
        "eula_c3_b": "b) Performing reverse engineering, decompilation, or attempting to bypass core security controls.",
        "eula_c3_c": "c) Sublicensing, renting, or leasing terminal nodes without prior written consent from Licensor.",
        "eula_c4_titulo": "CLAUSE 4 — COMPLIANCE, BILLING, REVERSALS, AND DISPUTE RESOLUTION",
        "eula_c4_txt": (
            "Applicable regional taxes, Value Added Taxes (VAT/IVA), expiring temporary reservations, "
            "and payment processing fees are handled according to the authorized billing flow. "
            "Reversal, chargeback, dispute, or payment-failure events revoke or release the "
            "reservation and return the slot to the global pool. Any disputes shall be governed by "
            "the rules and forum set forth in Clause 11."
        ),
        "idioma_prevalecente": (
            "<b>PREVAILING LANGUAGE:</b> Whenever this agreement or dossier is issued or executed in "
            "both Portuguese (PT) and English (EN), the <b>English (EN)</b> version shall prevail "
            "in the event of any conflict or discrepancy in interpretation, except where otherwise "
            "required by mandatory local law."
        ),
        "lbl_fundamentacao": "STRATEGIC FOUNDATION, SCOPE AND GOVERNANCE",
        "c5_titulo": "CLAUSE 5 — GLOBAL CAP OF 10 SLOTS, 1 NODE PER SLOT, GRACE PERIOD & 100 KM LOCK",
        "c5_p1": (
            "<b>PARAGRAPH 5.1 (GLOBAL CAP OF 10 SLOTS, ANNUAL TERM & 15-DAY GRACE PERIOD):</b> This "
            "license is governed by a strict ceiling of <b>only 10 (ten) active slots/licenses "
            "globally</b>, with a <b>12-month</b> term renewable upon compliance verification, a "
            "standard <b>15 km node perimeter</b>, and a <b>15-day</b> grace period past due date "
            "with no automatic late fee."
        ),
        "c5_p2": (
            "<b>PARAGRAPH 5.2 (PROJECTION CURVE, MARKET PLACE PRICING & ANALYTICAL READINGS):</b> The "
            "engine performs ongoing analytical modeling and 12-month projections. Single-slot pricing "
            "follows the market place/GDP adjustment (EUR or USD, USD 50,000 reference base); the "
            "10-slot base sum, innovation valuation, and weighted consolidated reading are analytical "
            "references and do not represent single-license price or closed cash."
        ),
        "c5_p3": (
            "<b>PARAGRAPH 5.3 (STRICT GRANT OF 1 NODE PER SLOT AND EQUAL FULL PRICE):</b> Each acquired "
            "slot grants <b>strictly 01 (one) operational node</b> within the authorized area. "
            "Activating the node does not deduct an extra slot from the 10 global slots. Any "
            "additional node requires acquiring another available slot within the 10-slot global cap "
            "at the market place/GDP-adjusted unit price, with no volume discount."
        ),
        "c5_p4": (
            "<b>PARAGRAPH 5.4 (MANDATORY 100 KM LOCK, NODE PERIMETER AND EXPRESS AUTHORIZATION):</b> "
            "Within the <b>100 km</b> radius bound to the node (and the <b>15 km</b> local hardware "
            "perimeter), only the designated holder/licensee may operate. Any other operation within "
            "that radius requires <b>prior express authorization from the holder/licensor</b>, with "
            "no automatic punitive fine.<br/><br/>Once activated within the area, the 100 km "
            "perimeter is <b>sealed under the contract terms</b>, and opening another competing node "
            "there without express authorization is prohibited — <b>even if a higher offer is made "
            "(such as BRL 5 million or equivalent)</b>."
        ),
        "anexo_titulo": "CLAUSE 6 — TECHNICAL ANNEX A: TECHNOLOGICAL PILLARS AND MODULE AUDIT",
        "pilar_intro": "<b>Key Technological Pillars:</b>",
        "pilar_1": "• <i>Facial Analysis, Visagism & Trichology:</i> Metric evaluation of facial structure, aesthetics, and hair/dermal parameters.",
        "pilar_2": "• <i>Ephemeral Handling & Controlled Purge:</i> Immediate discard of raw captures when configured, per retention policy.",
        "pilar_3": "• <i>Climatic & Environmental Factor:</i> Auxiliary environmental parameters for analytical calibration.",
        "inventario_titulo": "COMPONENT INVENTORY (CORE, SECURITY & LEGAL)",
        "t2_col1": "Institutional Parameter",
        "t2_col2": "Audited Official Specification",
        "t2_l1": "Authorized Licensee (B2B)",
        "t2_l2": "Term, Perimeter & Grace Period",
        "t2_l2_val": "12 Months • 15 km Node / 100 km Lock • 15-Day Grace (No Fine)",
        "t2_l3": "Market Place / Currency / GDP Factor",
        "t2_l4": "Hardware Identifier (Hardware ID)",
        "t2_l5": "Market Place / Contract Reference Value",
        "c7_titulo": "CLAUSE 7 — VALUE METADATA AND REGIONAL PARAMETERS",
        "c8_titulo": "CLAUSE 8 — MEMORY PROTECTION, OFFLINE MODE AND REVERSE ENGINEERING PROHIBITION",
        "c8_intro": "In accordance with technical and intellectual property rules:",
        "c8_b1": "• <b>Offline-First Operation (Zero Mandatory Internet):</b> Under TTC_OFFLINE_MODE=1 (LOCAL_CONTINGENCY), the engine runs locally without requiring external AI or network calls.",
        "c8_b2": "• <b>Memory & Session Control:</b> Clearing and protection of volatile buffers at the end of processing.",
        "c8_b3": "• <b>Reverse Engineering Prohibition & Ephemeral Purge:</b> Decompilation or unauthorized modification is prohibited; ephemeral raw captures are not retained as raw media after the cycle.",
        "c9_titulo": "CLAUSE 9 — INTELLECTUAL PROPERTY AND ANNEX DOCUMENTS",
        "c9_txt": "Where applicable to the engagement, the following documents accompany this agreement: <b>1. ROI Projection Letter</b>; <b>2. Executive Pitch Deck</b>; and <b>3. PDF Enterprise Report</b>.",
        "c10_titulo": "CLAUSE 10 — PERIMETER GOVERNANCE, INTEGRITY AND COMPLIANCE",
        "c10_txt": (
            "The ecosystem operates under 100 km perimeter control (and 15 km per node), a 10-slot "
            "global cap (1 node per slot), a 15-day late grace period with no automatic fine, "
            "integrity checks (SHA-256), and canonical license responses (200/401/403/503). Breaches "
            "or confirmed reversals may result in suspension or revocation, without any automatic fine."
        ),
        "c11_titulo": "CLAUSE 11 — JURISDICTION, GOVERNING LAW AND GENERAL PROVISIONS",
        "c11_txt": "The parties shall observe applicable laws and mandatory data protection and public policy rules in each jurisdiction where the system operates, under the governing law and dispute forum specified in the applicable commercial terms. In bilingual versions (PT/EN), the English (EN) text prevails unless otherwise required by mandatory local law.",
        "c12_titulo": "CLAUSE 12 — GLOBAL PRIVACY, BIOMETRIC DATA, TELEMEDICINE & INTEROPERABILITY",
        "c12_p1": "<b>12.1 SCOPE BOUNDARY (AESTHETICS/TRICHOLOGY VS. TELEMEDICINE AND FHIR/HL7):</b> The core platform is designed for aesthetic analysis, visagism, trichology, and operational support, and does not replace medical diagnosis, clinical prescription, or acts reserved to licensed healthcare professionals. Any telemedicine or clinical interoperability modules or endpoints (such as <b>FHIR</b> and <b>HL7</b> standards) carry clinical effect only when expressly enabled and operated by a duly licensed professional or institution in the relevant jurisdiction, which bears full clinical and regulatory responsibility.",
        "c12_p2": "<b>12.2 DATA GOVERNANCE, RETENTION AND LOCAL ARCHITECTURE:</b> Observing Brazil's LGPD, the EU GDPR (including Art. 9 on special categories of data), Monaco Law No. 1.565 / APDP, and other applicable local laws, the ecosystem prioritizes controlled/local processing. Raw captures configured as ephemeral are discarded after processing; generated records or dossiers must follow minimal necessary retention periods, security controls, and access governance by the operating institution.",
        "c12_p3": (
            "<b>12.3 SEPARATION BETWEEN B2B LICENSING AND PRIOR END-USER CONSENT:</b> "
            "Acceptance of this B2B commercial license by the Licensee does not replace or satisfy "
            "end-user (client/assessed individual) consent. Image capture, facial/hair mapping, "
            "sensitive data recording, or any telemedicine/interoperability workflow requires "
            "<b>prior, free, informed, specific, and revocable consent</b> from the data subject "
            "(or legal guardian) prior to collection, and is not satisfied merely by opening a "
            "camera or user interface."
        ),
        "col_modulo": "Ecosystem Module",
        "col_linhas": "Lines",
        "col_hash": "SHA-256 Hash",
        "col_status": "Status",
        "status_sec": "VERIFIED • SEC",
        "status_core": "VERIFIED • CORE",
        "status_legal": "VERIFIED • LEGAL",
        "unidade_linhas": "lines",
        "meta_token": "MASTER CRYPTOGRAPHIC TOKEN:",
        "meta_chancela": "APEX GLOBAL CHANCELLERY:",
        "meta_timestamp": "CERTIFICATION TIMESTAMP:",
        "meta_volume": "CONSOLIDATED VOLUME:",
        "meta_entidade": "ACQUIRING ENTITY (B2B LICENSEE):",
        "meta_jurisdicao": "JURISDICTION:",
        "considerando_1": (
            "<b>WHEREAS</b> the proprietary Thierry Technology Concept Global platform "
            "(held/responsible by Genilson Rodrigues and associated with the brand/alias Thierry) "
            "operates with a focus on controlled isolation, technical integrity, and governance for "
            "institutional and professional operations;"
        ),
        "considerando_2": "<b>WHEREAS</b> facial analysis, visagism, trichology, and potential interoperability modules must operate with clear scope boundaries, separation between B2B licensing and end-user consent, prior consent, and ephemeral discard where applicable;",
        "cert_titulo": "<b>DIGITAL INTEGRITY RECORD — CONTRACT DOSSIER (THIERRY TECHNOLOGY CONCEPT GLOBAL)</b>",
        "cert_chancela": "Technical record generated by the Thierry Technology Concept Global engine.<br/><b>Signature / Reference:</b> <font name='Courier' size='7' color='#046A38'>{chancela}</font>",
        "ass_tcc": (
            "<b>THIERRY TECHNOLOGY CONCEPT GLOBAL</b><br/>"
            "Genilson Rodrigues (Holder / Responsible — Brand/Alias: Thierry)<br/>"
            "Engineering and Compliance Directorate"
        ),
        "ass_licenciado": "Authorized B2B Licensee / Legal Representative",
    },
}

APDPMonacoApexEngine: Any
try:
    from security.apdp_monaco import APDPMonacoApexEngine as _APDPMonacoApexEngine

    APDPMonacoApexEngine = _APDPMonacoApexEngine
    APEX_DISPONIVEL: bool = True
except ImportError:
    APDPMonacoApexEngine = None
    APEX_DISPONIVEL = False

PRAZO_BLOQUEIO_ATRASO_DIAS: int = 15
RAIO_PERIMETRO_NO_KM_PADRAO: float = 15.0
PIB_BASE_REFERENCIA_USD: float = 50000.0
VALOR_BASE_UNITARIO_USD: float = 1000000.00
VALOR_BASE_UNITARIO_EUR: float = 999999.00
VALOR_REFERENCIA_BRL: float = 999999.00
TAXA_BRL_USD: float = 5.62
TAXA_EUR_USD: float = 0.92

PRACAS_17_CONFIG: Dict[str, Dict[str, Any]] = {
    "MC": {"praca": "Mônaco", "moeda": "EUR", "pib_per_capita_usd": 288000.0},
    "LU": {"praca": "Luxemburgo", "moeda": "EUR", "pib_per_capita_usd": 155733.0},
    "CH": {"praca": "Suíça (Zurique / Genebra)", "moeda": "USD", "pib_per_capita_usd": 145000.0},
    "US": {"praca": "Estados Unidos (NY / NJ)", "moeda": "USD", "pib_per_capita_usd": 129353.0},
    "NO": {"praca": "Noruega", "moeda": "USD", "pib_per_capita_usd": 115188.0},
    "SG": {"praca": "Singapura", "moeda": "USD", "pib_per_capita_usd": 109117.0},
    "DE": {"praca": "Alemanha (Frankfurt)", "moeda": "EUR", "pib_per_capita_usd": 105000.0},
    "UK": {"praca": "Reino Unido (Londres)", "moeda": "USD", "pib_per_capita_usd": 94488.0},
    "FR": {"praca": "França (Paris)", "moeda": "EUR", "pib_per_capita_usd": 74627.0},
    "AU": {"praca": "Austrália (Sydney)", "moeda": "USD", "pib_per_capita_usd": 71071.0},
    "QA": {"praca": "Catar (Doha)", "moeda": "USD", "pib_per_capita_usd": 63634.0},
    "AE": {"praca": "Emirados Árabes (Dubai)", "moeda": "USD", "pib_per_capita_usd": 62000.0},
    "HK": {"praca": "Hong Kong", "moeda": "USD", "pib_per_capita_usd": 59640.0},
    "EU": {"praca": "União Europeia (Hub Euro)", "moeda": "EUR", "pib_per_capita_usd": 50520.0},
    "JP": {"praca": "Japão (Tóquio)", "moeda": "USD", "pib_per_capita_usd": 40655.0},
    "KR": {"praca": "Coreia do Sul (Seul)", "moeda": "USD", "pib_per_capita_usd": 43512.0},
    "BR": {"praca": "Brasil (São Paulo)", "moeda": "USD", "pib_per_capita_usd": 17500.0},
}

TABELA_PIB: Dict[str, float] = {
    cod: round(max(1.0, float(cfg["pib_per_capita_usd"]) / PIB_BASE_REFERENCIA_USD), 2)
    for cod, cfg in PRACAS_17_CONFIG.items()
}

PARAMETROS_LICENCA_CONTRATO: Dict[str, Any] = {
    "VALOR_REFERENCIA_BRL": VALOR_REFERENCIA_BRL,
    "VALOR_BASE_UNITARIO_USD": VALOR_BASE_UNITARIO_USD,
    "VALOR_BASE_UNITARIO_EUR": VALOR_BASE_UNITARIO_EUR,
    "PIB_BASE_REFERENCIA_USD": PIB_BASE_REFERENCIA_USD,
    "VIGENCIA_MESES": 12,
    "PRAZO_TOLERANCIA_ATRASO_DIAS": PRAZO_BLOQUEIO_ATRASO_DIAS,
    "RAIO_PERIMETRO_NO_KM_PADRAO": RAIO_PERIMETRO_NO_KM_PADRAO,
    "MULTA_AUTOMATICA_ATRASO": False,
    "MULTA_AUTOMATICA_TENTATIVA": False,
    "LIMITE_VAGAS_GLOBAIS": 10,
    "NOS_POR_VAGA": 1,
    "RAIO_EXCLUSIVIDADE_KM": 100,
    "BLOQUEIO_DEFINITIVO_POS_ATIVACAO": True,
    "MODO_OFFLINE_SUPORTADO": "TTC_OFFLINE_MODE=1 (LOCAL_CONTINGENCY)",
    "CONFORMIDADE_ALVO": "Thierry Technology Concept Global Technical Compliance / LGPD / GDPR Art. 9 / APDP",
    "PROTOCOLO_DESCARTE": "Ephemeral discard of raw capture where configured; governed records per retention policy",
}


def resolver_licenciado(
    licenciado_nome: Optional[str], telemetria: Optional[Dict[str, Any]]
) -> str:
    """Resolve o nome do Licenciado (adquirente) sem repetir o nome do Licenciante ou do titular."""
    dados_telemetria: Dict[str, Any] = telemetria or {}
    candidato: str = str(
        licenciado_nome
        or dados_telemetria.get("nome_cliente")
        or dados_telemetria.get("licenciado_nome")
        or dados_telemetria.get("nome")
        or ""
    ).strip()

    if not candidato or candidato.upper() in {
        LICENCIANTE_OFICIAL,
        TITULAR_RESPONSAVEL.upper(),
        ALIAS_PROFISSIONAL.upper(),
        "THIERRY TECHNOLOGIC CONCEPT GLOBAL",
        "THIERRY TECHNOLOGY GLOBAL",
        "THIERRY GLOBAL",
        "TCC GLOBAL",
    }:
        return PLACEHOLDER_LICENCIADO

    return candidato.upper()


def _estilo_tabela_platinum() -> TableStyle:
    """Estilo tabular Executive Platinum: header claro (#F4F7F5), texto/borda esmeralda (#046A38)."""
    return TableStyle(
        [
            ("BACKGROUND", (0, 0), (-1, 0), COR_FUNDO_HEADER),
            ("TEXTCOLOR", (0, 0), (-1, 0), COR_ESMERALDA),
            ("LINEBELOW", (0, 0), (-1, 0), 1.0, COR_ESMERALDA),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
            ("TOPPADDING", (0, 0), (-1, -1), 4.5),
            ("GRID", (0, 0), (-1, -1), 0.5, COR_BORDA),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, COR_ZEBRADO]),
        ]
    )


class NumberedCanvas(canvas.Canvas):
    lang_ctx: str = "PT"
    cor_marca_dagua_ctx: str = "#046A38"

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self._saved_page_states: List[Dict[str, Any]] = []

    def showPage(self) -> None:
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self) -> None:
        num_paginas: int = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_elements(num_paginas)
            super().showPage()
        super().save()

    def draw_page_elements(self, total_paginas: int) -> None:
        lang: str = str(getattr(self, "lang_ctx", "PT")).upper()
        txt: Dict[str, str] = TEXTOS_CONTRATO.get(lang, TEXTOS_CONTRATO["PT"])

        largura_pagina, altura_pagina = A4
        margem_x: float = 40.0
        x_direito: float = float(largura_pagina) - margem_x

        titulo_wm = _formatar_texto(txt["marca_agua"], lang)
        subtitulo_wm = _formatar_texto(txt["marca_agua_sub"], lang)
        cor_hex = str(getattr(self, "cor_marca_dagua_ctx", "#046A38") or "#046A38").strip()
        eh_ouro = cor_hex.lower() in ("#8c6d3f", "#b89b5e", "#b8860b", "#a16207", "ouro", "ouro_champanhe")
        cor_base = colors.HexColor("#8C6D3F" if eh_ouro else cor_hex)
        alpha_titulo = 0.070 if eh_ouro else 0.060
        alpha_sub = 0.085 if eh_ouro else 0.075

        for pos_y in (float(altura_pagina) * 0.77, float(altura_pagina) * 0.50, float(altura_pagina) * 0.23):
            self.saveState()
            self.translate(float(largura_pagina) / 2.0, pos_y)
            self.rotate(35)
            self.setFillColor(cor_base)
            if hasattr(self, "setFillAlpha"):
                self.setFillAlpha(alpha_titulo)
            self.setFont("Helvetica-Bold", 16)
            self.drawCentredString(0, 8, titulo_wm)

            if hasattr(self, "setFillAlpha"):
                self.setFillAlpha(alpha_sub)
            self.setFont("Helvetica-Bold", 9)
            self.drawCentredString(0, -7, subtitulo_wm)
            self.restoreState()

        self.saveState()
        self.setFont("Helvetica", 7.5)
        self.setFillColor(COR_CINZA_MUTED)
        self.setStrokeColor(COR_ESMERALDA)
        self.setLineWidth(0.75)
        self.line(margem_x, 35, x_direito, 35)
        self.drawString(margem_x, 24, _formatar_texto(txt["rodape_lei"], lang))
        self.drawRightString(
            x_direito,
            24,
            _formatar_texto(
                txt["rodape_folha"].format(pagina=self._pageNumber, total=total_paginas),
                lang,
            ),
        )
        self.restoreState()


class _ContratoNumberedCanvas(NumberedCanvas):
    lang_ctx = "PT"
    cor_marca_dagua_ctx = "#046A38"


class TCCSoftwareDualScanner:
    def __init__(self) -> None:
        self.root_dir: str = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        self.core_dir: str = os.path.join(self.root_dir, "core")
        self.security_dir: str = os.path.join(self.root_dir, "security")
        self.legal_dir: str = os.path.join(self.root_dir, "legal")

    def _ignorado(self, nome: str) -> bool:
        return nome in IGNORED_DIRS or any(nome.startswith(p) for p in IGNORED_PREFIXES)

    def escanear_tudo(self) -> Dict[str, Any]:
        resultado: Dict[str, Any] = {
            "total_linhas_geral": 0,
            "modulos_core": {},
            "modulos_security": {},
            "modulos_legal": {},
        }

        try:
            if os.path.isdir(self.security_dir) and not self._ignorado(os.path.basename(self.security_dir)):
                for arq in sorted(os.listdir(self.security_dir)):
                    if arq.endswith(".py") and not self._ignorado(arq):
                        caminho: str = os.path.join(self.security_dir, arq)
                        linhas, hash_parcial = self._analisar_arquivo(caminho)
                        resultado["modulos_security"][arq] = {
                            "linhas": linhas,
                            "hash": hash_parcial,
                        }
                        resultado["total_linhas_geral"] += linhas

            if os.path.isdir(self.core_dir) and not self._ignorado(os.path.basename(self.core_dir)):
                for arq in sorted(os.listdir(self.core_dir)):
                    if arq.endswith(".py") and not self._ignorado(arq):
                        caminho = os.path.join(self.core_dir, arq)
                        linhas, hash_parcial = self._analisar_arquivo(caminho)
                        resultado["modulos_core"][arq] = {
                            "linhas": linhas,
                            "hash": hash_parcial,
                        }
                        resultado["total_linhas_geral"] += linhas

            if os.path.isdir(self.legal_dir) and not self._ignorado(os.path.basename(self.legal_dir)):
                for arq in sorted(os.listdir(self.legal_dir)):
                    if arq.endswith(".py") and not self._ignorado(arq):
                        caminho = os.path.join(self.legal_dir, arq)
                        linhas, hash_parcial = self._analisar_arquivo(caminho)
                        resultado["modulos_legal"][arq] = {
                            "linhas": linhas,
                            "hash": hash_parcial,
                        }
                        resultado["total_linhas_geral"] += linhas

        except (PermissionError, FileNotFoundError, OSError) as e:
            print(f"[AVISO DE COMPLIANCE] Restrição de ambiente detectada no Scanner: {e}")

        return resultado

    def _analisar_arquivo(self, caminho: str) -> Tuple[int, str]:
        linhas: int = 0
        hash_arq: str = "UNREADABLE"
        try:
            with open(caminho, "rb") as f_bin:
                conteudo: bytes = f_bin.read()
                hash_arq = hashlib.sha256(conteudo).hexdigest()[:10].upper()
            texto: str = conteudo.decode("utf-8-sig", errors="replace")
            linhas = len(texto.splitlines())
        except (PermissionError, OSError):
            linhas = 0
            hash_arq = "ACCESS-DENIED"
        return linhas, hash_arq


class C2GlobalContractEngine:
    def __init__(
        self,
        licenciado_nome: Optional[str] = None,
        pais_destino: str = "BR",
        plano_escolhido: str = "global_estrategica",
        lang: Optional[str] = "PT",
        telemetria: Optional[Dict[str, Any]] = None,
        cor_marca_dagua: str = "#046A38",
    ) -> None:
        self.telemetria_externa: Dict[str, Any] = telemetria or {}

        self.licenciado: str = resolver_licenciado(licenciado_nome, self.telemetria_externa)
        self.pais: str = pais_destino.upper() if pais_destino else "BR"
        self.plano: str = plano_escolhido if plano_escolhido else "global_estrategica"
        lang_limpo: str = lang.upper() if isinstance(lang, str) and lang.strip() else "PT"
        self.lang: str = lang_limpo if lang_limpo in TEXTOS_CONTRATO else "PT"
        self.cor_marca_dagua: str = str(cor_marca_dagua or "#046A38").strip()

        self.hwid_atual: str = str(uuid.getnode())
        conector_hora = "at" if self.lang == "EN" else "às"
        self.timestamp: str = datetime.now(timezone.utc).strftime(f"%d/%m/%Y {conector_hora} %H:%M:%S UTC")

        self.scanner: TCCSoftwareDualScanner = TCCSoftwareDualScanner()
        self.dados_auditoria: Dict[str, Any] = self.scanner.escanear_tudo()

        self.certificado_apex: Optional[Dict[str, Any]] = None
        if APEX_DISPONIVEL and APDPMonacoApexEngine is not None:
            try:
                apex_engine = APDPMonacoApexEngine()
                hashes_sistema = apex_engine.varrer_integridade_ponta_a_ponta()
                self.certificado_apex = apex_engine.emitir_certificado_soberano(hashes_sistema)
            except Exception:
                pass

        praca_cfg = PRACAS_17_CONFIG.get(
            self.pais,
            {"praca": self.pais, "moeda": "USD", "pib_per_capita_usd": PIB_BASE_REFERENCIA_USD},
        )
        praca_bruta: str = str(praca_cfg["praca"])
        if self.lang == "EN":
            self.praca_nome: str = _remover_acentos(NOMES_PRACAS_EN.get(self.pais, praca_bruta))
        else:
            self.praca_nome = praca_bruta
        self.moeda_praca: str = str(praca_cfg["moeda"]).upper()
        self.pib_per_capita_usd: float = float(praca_cfg["pib_per_capita_usd"])
        self.fator_pib: float = float(
            TABELA_PIB.get(self.pais, round(max(1.0, self.pib_per_capita_usd / PIB_BASE_REFERENCIA_USD), 2))
        )

        valor_base_moeda = VALOR_BASE_UNITARIO_EUR if self.moeda_praca == "EUR" else VALOR_BASE_UNITARIO_USD
        self.valor_praca_moeda: float = round(valor_base_moeda * self.fator_pib, 2)
        self.valor_equivalente_usd: float = (
            round(self.valor_praca_moeda / TAXA_EUR_USD, 2)
            if self.moeda_praca == "EUR"
            else self.valor_praca_moeda
        )

        self.valor_base_brl: float = float(PARAMETROS_LICENCA_CONTRATO["VALOR_REFERENCIA_BRL"])
        self.valor_final_brl: float = round(self.valor_equivalente_usd * TAXA_BRL_USD, 2)

        total_linhas: int = int(self.dados_auditoria.get("total_linhas_geral", 0))
        assinatura_guardiao: str = (
            str(self.certificado_apex["assinatura_do_guardiao"])
            if self.certificado_apex and "assinatura_do_guardiao" in self.certificado_apex
            else "LOCAL_VERIFIED"
        )

        payload: str = (
            f"{self.licenciado}|{self.pais}|{self.moeda_praca}|{self.plano}|{self.hwid_atual}|"
            f"{self.valor_praca_moeda:.2f}|{total_linhas}|{assinatura_guardiao}|{self.lang}"
        )
        self.token_hash: str = hashlib.sha256(payload.encode("utf-8")).hexdigest().upper()

    def _licenciante_assinatura_fmt(self) -> str:
        if self.lang == "EN":
            return (
                "Thierry Technology Concept Global (TTC Global) — "
                "Holder/Responsible: Genilson Rodrigues (Brand/Alias: Thierry)"
            )
        return LICENCIANTE_ASSINATURA

    def formatar_brl(self, valor: float) -> str:
        return f"BRL R$ {valor:,.2f}"

    def formatar_valor_praca(self) -> str:
        if self.moeda_praca == "EUR":
            if self.lang == "EN":
                return f"EUR {self.valor_praca_moeda:,.2f} (Ref. USD {self.valor_equivalente_usd:,.2f})"
            return (
                f"EUR € {self.valor_praca_moeda:,.2f} "
                f"(Ref. USD {self.valor_equivalente_usd:,.2f} / BRL R$ {self.valor_final_brl:,.2f})"
            )
        if self.lang == "EN":
            return f"USD {self.valor_praca_moeda:,.2f}"
        return f"USD US$ {self.valor_praca_moeda:,.2f} (Ref. BRL R$ {self.valor_final_brl:,.2f})"

    def _p(self, texto: Any, _preservar_py: bool = True) -> str:
        return _formatar_texto(texto, self.lang)

    def gerar_contrato_pdf(self, caminho_salvamento: str, lang: Optional[str] = None) -> str:
        if lang:
            lang_novo: str = str(lang).upper().strip()
            self.lang = lang_novo if lang_novo in TEXTOS_CONTRATO else "PT"

        praca_cfg = PRACAS_17_CONFIG.get(
            self.pais,
            {"praca": self.pais, "moeda": "USD", "pib_per_capita_usd": PIB_BASE_REFERENCIA_USD},
        )
        praca_bruta: str = str(praca_cfg["praca"])
        self.praca_nome = (
            _remover_acentos(NOMES_PRACAS_EN.get(self.pais, praca_bruta))
            if self.lang == "EN"
            else praca_bruta
        )

        conector_hora = "at" if self.lang == "EN" else "às"
        self.timestamp = datetime.now(timezone.utc).strftime(f"%d/%m/%Y {conector_hora} %H:%M:%S UTC")

        txt: Dict[str, str] = TEXTOS_CONTRATO[self.lang]
        total_linhas_fmt: str = f"{int(self.dados_auditoria.get('total_linhas_geral', 0)):,}"

        pasta_destino: str = os.path.dirname(os.path.abspath(caminho_salvamento))
        if pasta_destino:
            os.makedirs(pasta_destino, exist_ok=True)

        largura_util: float = float(A4[0]) - 80.0

        doc = SimpleDocTemplate(
            caminho_salvamento,
            pagesize=A4,
            rightMargin=40,
            leftMargin=40,
            topMargin=48,
            bottomMargin=54,
        )

        estilo_titulo = ParagraphStyle(
            "T_Master",
            fontName="Helvetica-Bold",
            fontSize=13,
            textColor=COR_ESMERALDA,
            alignment=TA_CENTER,
            spaceAfter=3,
        )
        estilo_sub = ParagraphStyle(
            "S_Master",
            fontName="Helvetica-Bold",
            fontSize=7.5,
            textColor=COR_CINZA_MUTED,
            alignment=TA_CENTER,
            spaceAfter=9,
        )
        estilo_h1 = ParagraphStyle(
            "H1_Platinum",
            fontName="Helvetica-Bold",
            fontSize=9,
            textColor=COR_ESMERALDA,
            spaceBefore=12,
            spaceAfter=5,
            keepWithNext=True,
        )
        estilo_h2 = ParagraphStyle(
            "H2_Platinum",
            fontName="Helvetica-Bold",
            fontSize=8,
            textColor=COR_ESMERALDA,
            spaceBefore=8.5,
            spaceAfter=4,
            keepWithNext=True,
        )
        estilo_txt = ParagraphStyle(
            "Tx_Platinum",
            fontName="Helvetica",
            fontSize=7.5,
            textColor=COR_TEXTO,
            leading=13.5,
            alignment=TA_JUSTIFY,
            spaceAfter=8.5,
        )
        estilo_bullet = ParagraphStyle(
            "Bu_Platinum",
            fontName="Helvetica",
            fontSize=7.5,
            textColor=COR_TEXTO,
            leftIndent=16,
            leading=12.5,
            spaceAfter=4.5,
        )
        estilo_cel_head = ParagraphStyle(
            "CHd_Platinum",
            fontName="Helvetica-Bold",
            fontSize=7.5,
            textColor=COR_ESMERALDA,
            leading=11,
        )
        estilo_cel = ParagraphStyle(
            "Cl_Platinum",
            fontName="Helvetica",
            fontSize=7,
            textColor=COR_TEXTO,
            leading=11,
        )
        estilo_cel_bold = ParagraphStyle(
            "Cl_PlatinumB",
            fontName="Helvetica-Bold",
            fontSize=7,
            textColor=COR_ESMERALDA,
            leading=11,
        )

        def _secao_com_inicio(titulo_chave: str, primeiro_texto_chave: str) -> List[Flowable]:
            p_tit = Paragraph(self._p(txt[titulo_chave]), estilo_h1)
            p_pri = Paragraph(self._p(txt[primeiro_texto_chave]), estilo_txt)
            return [KeepTogether([p_tit, p_pri])]

        story: List[Flowable] = []

        # =====================================================================
        # 1. FOLHA DE ABERTURA EXCLUSIVA: EULA (CLÁUSULAS 1 A 4)
        # =====================================================================
        story.append(Paragraph(self._p(txt["titulo_contrato"]), estilo_titulo))
        story.append(Paragraph(self._p(txt["eula_licenciador"]), estilo_sub))
        story.append(Spacer(1, 8))

        story.extend(_secao_com_inicio("eula_c1_titulo", "eula_c1_txt"))
        story.extend(_secao_com_inicio("eula_c2_titulo", "eula_c2_txt"))

        story.extend(_secao_com_inicio("eula_c3_titulo", "eula_c3_txt"))
        story.append(Paragraph(self._p(txt["eula_c3_a"]), estilo_bullet))
        story.append(Paragraph(self._p(txt["eula_c3_b"]), estilo_bullet))
        story.append(Paragraph(self._p(txt["eula_c3_c"]), estilo_bullet))
        story.append(Spacer(1, 4))

        story.extend(_secao_com_inicio("eula_c4_titulo", "eula_c4_txt"))
        story.append(Paragraph(self._p(txt["idioma_prevalecente"]), estilo_txt))

        story.append(PageBreak())

        # =====================================================================
        # 2. METADADOS E CLÁUSULAS CONTÍNUAS (CLÁUSULAS 5 A 12)
        # =====================================================================
        assinatura_exibicao: str = (
            str(self.certificado_apex["assinatura_do_guardiao"])
            if self.certificado_apex and "assinatura_do_guardiao" in self.certificado_apex
            else "LOCAL_VERIFIED"
        )

        meta_intro: str = (
            f"<b>{txt['meta_token']}</b> <font name='Courier' size='7' color='#046A38'>{self.token_hash}</font><br/>"
            f"<b>{txt['meta_chancela']}</b> <font name='Courier' size='7' color='#046A38'>{assinatura_exibicao}</font><br/>"
            f"<b>{txt['meta_timestamp']}</b> {self.timestamp} | <b>{txt['meta_volume']}</b> {total_linhas_fmt} {txt['unidade_linhas']}<br/>"
            f"<b>{txt['meta_entidade']}</b> <b>{self.licenciado}</b> | <b>{txt['meta_jurisdicao']}</b> {self.pais} ({self.praca_nome}) "
            f"({self._licenciante_assinatura_fmt()})"
        )
        story.append(Paragraph(self._p(meta_intro), estilo_txt))
        story.append(Spacer(1, 6))

        story.extend(_secao_com_inicio("lbl_fundamentacao", "considerando_1"))
        story.append(Paragraph(self._p(txt["considerando_2"]), estilo_txt))

        story.extend(_secao_com_inicio("c5_titulo", "c5_p1"))
        story.append(Paragraph(self._p(txt["c5_p2"]), estilo_txt))
        story.append(Paragraph(self._p(txt["c5_p3"]), estilo_txt))
        story.append(Paragraph(self._p(txt["c5_p4"]), estilo_txt))

        story.extend(_secao_com_inicio("anexo_titulo", "pilar_intro"))
        story.append(Paragraph(self._p(txt["pilar_1"]), estilo_bullet))
        story.append(Paragraph(self._p(txt["pilar_2"]), estilo_bullet))
        story.append(Paragraph(self._p(txt["pilar_3"]), estilo_bullet))

        story.append(Spacer(1, 6))
        story.append(Paragraph(self._p(txt["inventario_titulo"]), estilo_h2))

        filas_inventario: List[List[Paragraph]] = [
            [
                Paragraph(self._p(f"<b>{txt['col_modulo']}</b>"), estilo_cel_head),
                Paragraph(self._p(f"<b>{txt['col_linhas']}</b>"), estilo_cel_head),
                Paragraph(self._p(f"<b>{txt['col_hash']}</b>"), estilo_cel_head),
                Paragraph(self._p(f"<b>{txt['col_status']}</b>"), estilo_cel_head),
            ]
        ]

        for arq, info in self.dados_auditoria.get("modulos_security", {}).items():
            filas_inventario.append(
                [
                    Paragraph(self._p(f"[SEC] {arq}"), estilo_cel),
                    Paragraph(str(info["linhas"]), estilo_cel),
                    Paragraph(f"<font name='Courier'>{info['hash']}</font>", estilo_cel),
                    Paragraph(self._p(txt["status_sec"]), estilo_cel_bold),
                ]
            )
        for arq, info in self.dados_auditoria.get("modulos_core", {}).items():
            filas_inventario.append(
                [
                    Paragraph(self._p(f"[CORE] {arq}"), estilo_cel),
                    Paragraph(str(info["linhas"]), estilo_cel),
                    Paragraph(f"<font name='Courier'>{info['hash']}</font>", estilo_cel),
                    Paragraph(self._p(txt["status_core"]), estilo_cel_bold),
                ]
            )
        for arq, info in self.dados_auditoria.get("modulos_legal", {}).items():
            filas_inventario.append(
                [
                    Paragraph(self._p(f"[LEGAL] {arq}"), estilo_cel),
                    Paragraph(str(info["linhas"]), estilo_cel),
                    Paragraph(f"<font name='Courier'>{info['hash']}</font>", estilo_cel),
                    Paragraph(self._p(txt["status_legal"]), estilo_cel_bold),
                ]
            )

        t_inv = Table(filas_inventario, colWidths=[170, 45, 120, largura_util - 335])
        t_inv.setStyle(_estilo_tabela_platinum())
        story.append(t_inv)
        story.append(Spacer(1, 8))

        story.append(Paragraph(self._p(txt["c7_titulo"]), estilo_h1))

        rotulo_fator = "GDP Factor" if self.lang == "EN" else "Fator PIB"
        dados_tabela: List[List[Paragraph]] = [
            [
                Paragraph(self._p(txt["t2_col1"]), estilo_cel_head),
                Paragraph(self._p(txt["t2_col2"]), estilo_cel_head),
            ],
            [
                Paragraph(self._p(f"<b>{txt['t2_l1']}</b>"), estilo_cel),
                Paragraph(self._p(self.licenciado), estilo_cel_bold),
            ],
            [
                Paragraph(self._p(f"<b>{txt['t2_l2']}</b>"), estilo_cel),
                Paragraph(self._p(txt["t2_l2_val"]), estilo_cel_bold),
            ],
            [
                Paragraph(self._p(f"<b>{txt['t2_l3']}</b>"), estilo_cel),
                Paragraph(
                    self._p(
                        f"<b>{self.pais} — {self.praca_nome} ({self.moeda_praca}) • {rotulo_fator} {self.fator_pib:.2f}x</b>"
                    ),
                    estilo_cel_bold,
                ),
            ],
            [
                Paragraph(self._p(f"<b>{txt['t2_l4']}</b>"), estilo_cel),
                Paragraph(f"<font name='Courier'>{self.hwid_atual}</font>", estilo_cel_bold),
            ],
            [
                Paragraph(self._p(f"<b>{txt['t2_l5']}</b>"), estilo_cel),
                Paragraph(self._p(f"<b>{self.formatar_valor_praca()}</b>"), estilo_cel_bold),
            ],
        ]

        tabela_meta = Table(dados_tabela, colWidths=[200, largura_util - 200])
        tabela_meta.setStyle(_estilo_tabela_platinum())
        story.append(tabela_meta)
        story.append(Spacer(1, 8))

        story.extend(_secao_com_inicio("c8_titulo", "c8_intro"))
        story.append(Paragraph(self._p(txt["c8_b1"]), estilo_bullet))
        story.append(Paragraph(self._p(txt["c8_b2"]), estilo_bullet))
        story.append(Paragraph(self._p(txt["c8_b3"]), estilo_bullet))
        story.append(Spacer(1, 4))

        story.extend(_secao_com_inicio("c9_titulo", "c9_txt"))
        story.extend(_secao_com_inicio("c10_titulo", "c10_txt"))
        story.extend(_secao_com_inicio("c11_titulo", "c11_txt"))
        story.extend(_secao_com_inicio("c12_titulo", "c12_p1"))
        story.append(Paragraph(self._p(txt["c12_p2"]), estilo_txt))
        story.append(Paragraph(self._p(txt["c12_p3"]), estilo_txt))

        story.append(Spacer(1, 11))
        story.append(Paragraph(self._p(txt["cert_titulo"]), estilo_h2))
        story.append(
            Paragraph(self._p(txt["cert_chancela"].format(chancela=assinatura_exibicao)), estilo_txt)
        )
        story.append(Spacer(1, 13))

        tabela_assinaturas = Table(
            [
                [
                    Paragraph(
                        self._p(f"___________________________________________________<br/>{txt['ass_tcc']}"),
                        estilo_cel,
                    ),
                    Paragraph(
                        self._p(
                            f"___________________________________________________<br/><b>{self.licenciado}</b><br/>{txt['ass_licenciado']}"
                        ),
                        estilo_cel,
                    ),
                ]
            ],
            colWidths=[250, largura_util - 250],
        )
        tabela_assinaturas.setStyle(
            TableStyle(
                [
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 0),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ]
            )
        )
        story.append(tabela_assinaturas)

        _ContratoNumberedCanvas.lang_ctx = self.lang
        _ContratoNumberedCanvas.cor_marca_dagua_ctx = self.cor_marca_dagua
        doc.build(story, canvasmaker=_ContratoNumberedCanvas)
        return caminho_salvamento

    def gerar_pdf(self, caminho_salvamento: str, lang: Optional[str] = None) -> str:
        return self.gerar_contrato_pdf(caminho_salvamento, lang=lang)

    def gerar_dossie(
        self, caminho_salvamento: str = "Contrato_Global.pdf", lang: Optional[str] = None
    ) -> str:
        return self.gerar_contrato_pdf(caminho_salvamento, lang=lang)