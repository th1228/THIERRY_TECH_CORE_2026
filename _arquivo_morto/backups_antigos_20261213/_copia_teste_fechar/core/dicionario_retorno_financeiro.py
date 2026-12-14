# -*- coding: utf-8 -*-
import re

# _TTC_HOOK_SANITIZADOR_V2
import re as _ttc_re

def _ttc_limpar_texto(txt, lang="EN"):
    if not isinstance(txt, str):
        return txt
    subs_bloq = [
        (r"cutaneous irritation\s*simplex\s*virale?", "cutaneous sensitivity"),
        (r"simplex\s*virale?", "viral sensitivity"),
        (r"cutaneous irritation", "cutaneous irritation"),
    ]
    for pat, rep in subs_bloq:
        txt = _ttc_re.sub(pat, rep, txt, flags=_ttc_re.IGNORECASE)
    if str(lang).upper().startswith("EN"):
        subs_en = [
            (r"\bsuper financial return\b", "Executive ROI & Capital Valuation"),
            (r"\bselamento\b", "sealing"),
            (r"\brecomendacao\b", "recommendation"),
            (r"\bdiagnostico\b", "assessment"),
            (r"\bhidratacao\b", "hydration"),
            (r"\bprojecao\b", "projection"),
            (r"\blongevidade\b", "longevity"),
            (r"\bdensidade\b", "density"),
            (r"\bcapilar\b", "hair"),
            (r"\bfios\b", "strands"),
            (r"\bcouro cabeludo\b", "scalp tissue"),
            (r"\bqueda hair\b", "hair shedding"),
        ]
        for pat, rep in subs_en:
            txt = _ttc_re.sub(pat, rep, txt, flags=_ttc_re.IGNORECASE)
    txt = _ttc_re.sub(r"\.\s+([A-Z])", r".\n\n\1", txt)
    return txt

"""
Modulo dedicado: core/dicionario_retorno_financeiro.py
Centraliza os dicionarios bilingues (PT / EN) e a estrutura de eixos
do Super Retorno Financeiro para o motor do report e modulos analiticos.
"""

from typing import Dict, Any, Optional

TEXTOS_ROI: Dict[str, Dict[str, str]] = {
    "PT": {
        "marca_agua": "MONACO TIER-1 • EXECUTIVE PLATINUM",
        "doc_titulo": "SUPER RETORNO FINANCEIRO • MANAGEMENT AUDIT DOSSIER MAXIMA",
        "doc_subtitulo": "SOVEREIGN WEALTH & NON-LINEAR BIOMETRIC ASSET PRESERVATION • MONACO TIER-1 COMPLIANCE",
        "meta_emissao": "DATA DE ISSUANCE:",
        "meta_titular": "HOLDER DO ATIVO:",
        "meta_idade": "Idade:",
        "meta_auditor": "AUDITOR LIDER:",
        "block_auth": "SYSTEM BLOCK AUTH:",
        "integrity_hash": "INTEGRITY BLOCK HASH (SHA-256):",
        "public_key": "SOVEREIGN SYSTEM PUBLIC KEY:",
        "audit_metric": "AUDIT METRIC: STOCHASTIC DECAY MODEL",

        "sec1_titulo": "1. INPUTS DE TELEMETRIA FISIOLOGICA E FADIGA (REAL-TIME C2)",
        "t1_l1_nome": "Score de Fadiga CDE (Sensor)",
        "t1_l1_desc": "Indice dinamico acoplado a cronobiologia, temperatura e micro-movimentos faciais.",
        "t1_l2_nome": "Modulador Circadiano / Estresse",
        "t1_l2_desc": "Fator multiplicador exogeno extraido diretamente do motor de fadiga Tier-1.",
        "t1_l3_nome": "Condicoes Ambientais (Temp / UR)",
        "t1_l3_desc": "Telemetria termica e higrometrica recolhida em tempo real pelo ecossistema.",

        "sec2_titulo": "2. MATRIZ DE DEFORMACAO GEOMETRICA E VETOR DE QUEDA (CDE NON-LINEAR)",
        "sec2_desc": "Mapeamento por geometria diferencial de linhas de tensao miofacial profunda e perda de anchoring volumetrica.",
        "t2_l1_nome": "Distancia Euclidiana Malar-Mandibula",
        "t2_l1_desc": "Mapeamento tridimensional absoluto de vetores de sustentacao osteofacial e coxins profundos.",
        "t2_l2_nome": "Coeficiente Estrutural Preditivo (CDE)",
        "t2_l2_desc": "Indice rigoroso de integridade elastica calculado via modelo exponencial nao-linear.",
        "t2_l3_nome": "Deficit de Sustentacao Critico",
        "t2_l3_desc": "Vetor ativo de ptose gravitacional avancada sem governanca preventiva atuarial.",

        "sec3_titulo": "3. ANALYSIS DE DEPRECIACAO E VALUATION DO CAPITAL DE IMAGEM (ASSET DECAY)",
        "sec3_desc": "Quantificacao atuarial da erosao de valor sobre ativos intangiveis e presenca executiva de mercado.",
        "t3_l1_nome": "Taxa de Depreciacao Geometrica Anual",
        "t3_l1_desc": "Velocidade de perda de capital estetico sob fator multiplicador de estresse corporeo.",
        "t3_l2_nome": "Valuation do Capital de Imagem",
        "t3_l2_desc": "Ativo intangivel estimado com base no patrimonio liquido corporativo global sob gestao.",
        "t3_l3_nome": "Risco de Perda Patrimonial (15 Anos)",
        "t3_l3_desc": "Erosao projetada de valor reputacional decorrente do envelhecimento biologico sem blindagem.",

        "sec4_titulo": "4. ENGENHARIA DE VALUATION E RETORNO DE BLINDAGEM ATIVA (ROI)",
        "t4_l1_nome": "Custo de Setup da Estrutura C2",
        "t4_l1_desc": "Alocacao para engenharia celular regenerativa e protocolos de alta performance Tier-1.",
        "t4_l2_nome": "Perda Mitigada e Evitada",
        "t4_l2_desc": "Protecao de ativos intangiveis garantida pelo modelo preditivo soberano em 15 anos.",
        "t4_l3_nome": "Taxa de Retorno Absoluto (ROI)",
        "t4_l3_desc": "Retorno financeiro liquido gerado pela preservacao soberana do capital de imagem.",

        "sec5_titulo": "5. ANALYSIS DE SENSIBILIDADE E TESTE DE ESTRESSE PATRIMONIAL (STOCHASTIC RISK)",
        "sec5_desc": "Simulacao algoritmica em tempo real da volatilidade do capital de imagem sob vetores de estresse circadiano.",
        "t5_l1_nome": "Cenario Amortecido (Blindagem C2)",
        "t5_l1_desc": "Preservacao maxima de ativos intangiveis decorrente da estabilizacao celular imediata.",
        "t5_l2_nome": "Cenario Projetado (Caso Base)",
        "t5_l2_desc": "Erosao patrimonial padrao calculada com base na telemetria atual.",
        "t5_l3_nome": "Estresse Critico (Colapso Biologico)",
        "t5_l3_desc": "Degradacao severa e acelerada por privacao de sono e pico inflamatorio de cortisol.",

        "sec6_titulo": "6. DIRETIVAS DE GOVERNANCA INTEGRADA E CRONOGRAMA DE ALOCACAO TIER-1",
        "sec6_desc": "Valores de ativacao imediata para retencao de valor reputacional e mitigacao de perdas atuarial.",
        "t6_l1_nome": "Modulo I: Calibracao Circadiana Base",
        "t6_l1_desc": "Estabilizacao inicial dos vetores de ptose e fadiga microvascular em tempo real.",
        "t6_l2_nome": "Modulo II: Blindagem Ativa Platinum",
        "t6_l2_desc": "Protocolo Premium de engenharia celular profunda e otimizacao mitocondrial Tier-1.",
        "t6_l3_nome": "Modulo III: Governanca Perpetua C2",
        "t6_l3_desc": "Monitoramento computacional continuo 24/7 com protecao algoritmica de integridade.",

        "sec7_titulo": "7. ANCHORING DE SEGURANCA E GARANTIAS ATUARIAIS (SLAS)",
        "sec7_desc": "Niveis de servico garantidos contratualmente para preservacao da estabilidade biometrica.",
        "t7_l1_nome": "SLA de Retencao Estrutural",
        "t7_l1_desc": "Garantia matematica de anchoring elastica e prevencao de ptose avancada.",
        "t7_l2_nome": "Valor Total Assegurado (15 Anos)",
        "t7_l2_desc": "Montante global sob apolice preditiva soberana Tier-1.",
        "t7_l3_nome": "Indedutivel de Criptografia PQC",
        "t7_l3_desc": "Seguranca de dados e imutabilidade de registros em padrao pos-quantico.",

        "sec8_titulo": "8. PROXIMOS PASSOS E CALL TO ACTION OPERACIONAL",
        "sec8_desc": "Diretrizes imediatas para ativacao do protocolo executivo UHNW.",
        "t8_l1_nome": "Homologacao de Identidade C2",
        "t8_l1_desc": "Confirmacao de credenciais soberanas e liberacao de acesso ao dashboard.",
        "t8_l2_nome": "Setup da Infraestrutura Local",
        "t8_l2_desc": "Instalacao dos modulos offline e calibragem de sensores termicos.",
        "t8_l3_nome": "Ratificacao Executiva",
        "t8_l3_desc": "Assinatura digital e inicio imediato do monitoramento 24/7.",

        "graf_titulo_bloco": "ANALYSIS GRAFICA E MATRIZ CONSOLIDADA",
        "graf_titulo_chart": "Balanco Divergente: Vetores de Sustentacao e Retorno (+) vs. Pressao e Risco (-)",
        "graf_legenda": "Leitura do grafico: valores positivos (ouro) indicam forcas de sustentacao geometrica, retorno de blindagem e anchoring de seguranca; valores negativos (vermelho) indicam deformacao/queda, depreciacao do capital de imagem e sensibilidade ao estresse patrimonial.",
        "graf_col_eixo": "PILAR DA AUDITORIA",
        "graf_col_metrica": "METRICA ATUAL",
        "graf_col_impacto": "IMPACTO FINANCEIRO / RISCO",
    },
    "EN": {
        "marca_agua": "MONACO TIER-1 • EXECUTIVE PLATINUM",
        "doc_titulo": "EXECUTIVE ROI & CAPITAL VALUATION • MANAGEMENT AUDIT DOSSIER MAXIMA",
        "doc_subtitulo": "SOVEREIGN WEALTH & NON-LINEAR BIOMETRIC ASSET PRESERVATION • MONACO TIER-1 COMPLIANCE",
        "meta_emissao": "ISSUANCE DATE:",
        "meta_titular": "ASSET HOLDER:",
        "meta_idade": "Age:",
        "meta_auditor": "LEAD AUDITOR:",
        "block_auth": "SYSTEM BLOCK AUTH:",
        "integrity_hash": "INTEGRITY BLOCK HASH (SHA-256):",
        "public_key": "SOVEREIGN SYSTEM PUBLIC KEY:",
        "audit_metric": "AUDIT METRIC: STOCHASTIC DECAY MODEL",

        "sec1_titulo": "1. PHYSIOLOGICAL TELEMETRY & FATIGUE INPUTS (REAL-TIME C2)",
        "t1_l1_nome": "CDE Fatigue Score (Sensor)",
        "t1_l1_desc": "Dynamic index coupled with chronobiology, temperature, and facial micro-movements.",
        "t1_l2_nome": "Circadian Modulator / Stress",
        "t1_l2_desc": "Exogenous multiplying factor extracted directly from the Tier-1 fatigue engine.",
        "t1_l3_nome": "Environmental Conditions (Temp / RH)",
        "t1_l3_desc": "Thermal and hygrometric telemetry collected in real time by the ecosystem.",

        "sec2_titulo": "2. GEOMETRIC DEFORMATION MATRIX & FALL VECTOR (NON-LINEAR CDE)",
        "sec2_desc": "Differential geometry mapping of deep myofascial tension lines and loss of volumetric anchoring.",
        "t2_l1_nome": "Malar-Mandible Euclidean Distance",
        "t2_l1_desc": "Absolute 3D mapping of osteofacial support vectors and deep fat pads.",
        "t2_l2_nome": "Predictive Structural Coefficient (CDE)",
        "t2_l2_desc": "Rigorous elastic integrity index calculated via a non-linear exponential model.",
        "t2_l3_nome": "Critical Support Deficit",
        "t2_l3_desc": "Active gravitational ptosis vector without preventive actuarial governance.",

        "sec3_titulo": "3. DEPRECIATION ANALYSIS & IMAGE CAPITAL VALUATION (ASSET DECAY)",
        "sec3_desc": "Actuarial quantification of value erosion on intangible assets and executive market presence.",
        "t3_l1_nome": "Annual Geometric Depreciation Rate",
        "t3_l1_desc": "Speed of aesthetic capital loss under a bodily stress multiplying factor.",
        "t3_l2_nome": "Image Capital Valuation",
        "t3_l2_desc": "Estimated intangible asset based on global corporate net worth under management.",
        "t3_l3_nome": "15-Year Asset Loss Risk",
        "t3_l3_desc": "Projected erosion of reputational value resulting from biological aging without shielding.",

        "sec4_titulo": "4. VALUATION ENGINEERING & ACTIVE SHIELDING RETURN (ROI)",
        "t4_l1_nome": "C2 Structure Setup Cost",
        "t4_l1_desc": "Allocation for regenerative cellular engineering and Tier-1 high-performance protocols.",
        "t4_l2_nome": "Mitigated & Avoided Loss",
        "t4_l2_desc": "Intangible asset protection guaranteed by the sovereign predictive model over 15 years.",
        "t4_l3_nome": "Absolute Return Rate (ROI)",
        "t4_l3_desc": "Net financial return generated by the sovereign preservation of image capital.",

        "sec5_titulo": "5. SENSITIVITY ANALYSIS & PATRIMONIAL STRESS TESTING (STOCHASTIC RISK)",
        "sec5_desc": "Real-time algorithmic simulation of image capital volatility under circadian stress vectors.",
        "t5_l1_nome": "Buffered Scenario (C2 Shielding)",
        "t5_l1_desc": "Maximum preservation of intangible assets resulting from immediate cellular stabilization.",
        "t5_l2_nome": "Projected Scenario (Base Case)",
        "t5_l2_desc": "Standard asset erosion computed based on current telemetry data.",
        "t5_l3_nome": "Critical Stress (Biological Collapse)",
        "t5_l3_desc": "Severe accelerated degradation driven by sleep deprivation and cortisol inflammatory peaks.",

        "sec6_titulo": "6. INTEGRATED GOVERNANCE DIRECTIVES & TIER-1 ALLOCATION SCHEDULE",
        "sec6_desc": "Immediate activation values for reputational asset retention and actuarial loss mitigation.",
        "t6_l1_nome": "Module I: Base Circadian Calibration",
        "t6_l1_desc": "Initial stabilization of ptosis vectors and microvascular fatigue in real time.",
        "t6_l2_nome": "Module II: Active Platinum Shielding",
        "t6_l2_desc": "Premium deep cellular engineering protocol and Tier-1 mitochondrial optimization.",
        "t6_l3_nome": "Module III: Perpetual C2 Governance",
        "t6_l3_desc": "Continuous 24/7 computational monitoring with cryptographic integrity protection.",

        "sec7_titulo": "7. SECURITY ANCHORING & ACTUARIAL GUARANTEES (SLAS)",
        "sec7_desc": "Contractually guaranteed service levels for biometric stability preservation.",
        "t7_l1_nome": "Structural Retention SLA",
        "t7_l1_desc": "Mathematical guarantee of elastic anchoring and advanced ptosis prevention.",
        "t7_l2_nome": "Total Insured Value (15 Years)",
        "t7_l2_desc": "Global amount under Tier-1 sovereign predictive policy.",
        "t7_l3_nome": "PQC Cryptography Indeductible",
        "t7_l3_desc": "Data security and record immutability in post-quantum standard.",

        "sec8_titulo": "8. NEXT STEPS & OPERATIONAL CALL TO ACTION",
        "sec8_desc": "Immediate guidelines for activating the UHNW executive protocol.",
        "t8_l1_nome": "C2 Identity Homologation",
        "t8_l1_desc": "Confirmation of sovereign credentials and dashboard access release.",
        "t8_l2_nome": "Local Infrastructure Setup",
        "t8_l2_desc": "Installation of offline modules and thermal sensor calibration.",
        "t8_l3_nome": "Executive Ratification",
        "t8_l3_desc": "Digital signature and immediate start of 24/7 monitoring.",

        "graf_titulo_bloco": "GRAPHIC ANALYSIS & CONSOLIDATED MATRIX",
        "graf_titulo_chart": "Divergent Balance: Support & Return Vectors (+) vs. Pressure & Risk (-)",
        "graf_legenda": "Chart reading: positive values (gold) indicate geometric support, shielding return (ROI), and security anchoring; negative values (red) indicate deformation/fall, image capital depreciation, and patrimonial stress sensitivity.",
        "graf_col_eixo": "AUDIT PILLAR",
        "graf_col_metrica": "CURRENT METRIC",
        "graf_col_impacto": "FINANCIAL / RISK IMPACT",
    },
}

PILARES_AUDITORIA_ROI: Dict[str, Dict[str, Any]] = {
    "deformacao_queda": {
        "PT": "Deformacao Geometrica e Vetor de Queda",
        "EN": "Geometric Deformation & Fall Vector",
        "polaridade": "negativo",
    },
    "capital_imagem_depreciacao": {
        "PT": "Depreciacao e Valuation do Capital de Imagem",
        "EN": "Image Capital Depreciation & Valuation",
        "polaridade": "negativo",
    },
    "engenharia_roi": {
        "PT": "Engenharia de Valuation e Retorno de Blindagem (ROI)",
        "EN": "Valuation Engineering & Shielding Return (ROI)",
        "polaridade": "positivo",
    },
    "estresse_patrimonial": {
        "PT": "Sensibilidade e Teste de Estresse Patrimonial",
        "EN": "Sensitivity & Patrimonial Stress Testing",
        "polaridade": "negativo",
    },
    "ancoragem_seguranca": {
        "PT": "Anchoring de Seguranca e Garantias (SLAs)",
        "EN": "Security Anchoring & Guarantees (SLAs)",
        "polaridade": "positivo",
    },
}


def _normalizar_idioma(lang: Optional[str]) -> str:
    valor = (lang or "PT").strip().upper()
    if valor.startswith("EN"):
        return "EN"
    return "PT"


def obter_textos_roi(lang: Optional[str] = "PT") -> Dict[str, str]:
    """Retorna o dicionario de textos no idioma solicitado (PT ou EN), com fallback para PT."""
    codigo = _normalizar_idioma(lang)
    base = TEXTOS_ROI["PT"]
    escolhido = TEXTOS_ROI.get(codigo, base)
    mesclado = dict(base)
    mesclado.update(escolhido)
    return mesclado


def obter_pilar_roi(chave: str, lang: Optional[str] = "PT") -> str:
    """Retorna o nome traduzido de um pilar da auditoria."""
    codigo = _normalizar_idioma(lang)
    pilar = PILARES_AUDITORIA_ROI.get(chave, {})
    return pilar.get(codigo) or pilar.get("PT") or chave