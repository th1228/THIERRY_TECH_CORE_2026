# -*- coding: utf-8 -*-
import re as _ttc_re
import unicodedata
from typing import Any, Dict, Optional


def _remover_acentos(texto: str) -> str:
    nfkd = unicodedata.normalize("NFKD", str(texto))
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch))


def _ttc_limpar_texto(txt: Any, lang: str = "EN") -> Any:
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
            (r"\bsuper retorno financeiro\b", "Executive ROI & Capital Valuation"),
            (r"\blideran[cç]a\b", "Leadership"),
            (r"\ban[aá]lise\b", "Analysis"),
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
        txt = _remover_acentos(txt)
    txt = _ttc_re.sub(r"\.\s+([A-Z])", r".\n\n\1", txt)
    return txt


TEXTOS_ROI: Dict[str, Dict[str, str]] = {
    "PT": {
        "marca_agua": "MONACO TIER-1 • EXECUTIVE PLATINUM",
        "doc_titulo": "SUPER RETORNO FINANCEIRO • DOSSIÊ DE AUDITORIA EXECUTIVA MAXIMA",
        "doc_subtitulo": "SOVEREIGN WEALTH & NON-LINEAR BIOMETRIC ASSET PRESERVATION • MONACO TIER-1 COMPLIANCE",
        "meta_emissao": "DATA DE EMISSÃO:",
        "meta_titular": "TITULAR DO ATIVO:",
        "meta_idade": "Idade:",
        "meta_auditor": "AUDITOR LÍDER:",
        "block_auth": "SYSTEM BLOCK AUTH:",
        "integrity_hash": "INTEGRITY BLOCK HASH (SHA-256):",
        "public_key": "SOVEREIGN SYSTEM PUBLIC KEY:",
        "audit_metric": "AUDIT METRIC: STOCHASTIC DECAY MODEL",
        "sec1_titulo": "1. INPUTS DE TELEMETRIA FISIOLÓGICA E FADIGA (TEMPO REAL C2)",
        "t1_l1_nome": "Índice de Fadiga CDE (Sensor)",
        "t1_l1_desc": "Índice dinâmico acoplado a cronobiologia, temperatura e micro-movimentos faciais.",
        "t1_l2_nome": "Modulador Circadiano / Estresse",
        "t1_l2_desc": "Fator multiplicador exógeno extraído diretamente do motor de fadiga Tier-1.",
        "t1_l3_nome": "Condições Ambientais (Temp / UR)",
        "t1_l3_desc": "Telemetria térmica e higrométrica recolhida em tempo real pelo ecossistema.",
        "sec2_titulo": "2. MATRIZ DE DEFORMAÇÃO GEOMÉTRICA E VETOR DE QUEDA (CDE NON-LINEAR)",
        "sec2_desc": "Mapeamento por geometria diferencial de linhas de tensão miofacial profunda e perda de ancoragem volumétrica.",
        "t2_l1_nome": "Distância Euclidiana Malar-Mandíbula",
        "t2_l1_desc": "Mapeamento tridimensional absoluto de vetores de sustentação osteofacial e coxins profundos.",
        "t2_l2_nome": "Coeficiente Estrutural Preditivo (CDE)",
        "t2_l2_desc": "Índice rigoroso de integridade elástica calculado via modelo exponencial não-linear.",
        "t2_l3_nome": "Déficit de Sustentação Crítico",
        "t2_l3_desc": "Vetor ativo de ptose gravitacional avançada sem governança preventiva atuarial.",
        "sec3_titulo": "3. ANÁLISE DE DEPRECIAÇÃO E VALUATION DO CAPITAL DE IMAGEM (DEGRADAÇÃO DO ATIVO)",
        "sec3_desc": "Quantificação atuarial da erosão de valor sobre ativos intangíveis e presença executiva de mercado.",
        "t3_l1_nome": "Taxa de Depreciação Geométrica Anual",
        "t3_l1_desc": "Velocidade de perda de capital estético sob fator multiplicador de estresse corpóreo.",
        "t3_l2_nome": "Valuation do Capital de Imagem",
        "t3_l2_desc": "Ativo intangível estimado com base no patrimônio líquido corporativo global sob gestão.",
        "t3_l3_nome": "Risco de Perda Patrimonial (15 Anos)",
        "t3_l3_desc": "Erosão projetada de valor reputacional decorrente do envelhecimento biológico sem blindagem.",
        "sec4_titulo": "4. ENGENHARIA DE VALUATION E RETORNO DE BLINDAGEM ATIVA (ROI)",
        "t4_l1_nome": "Custo de Setup da Estrutura C2",
        "t4_l1_desc": "Alocação para engenharia celular regenerativa e protocolos de alta performance Tier-1.",
        "t4_l2_nome": "Perda Mitigada e Evitada",
        "t4_l2_desc": "Proteção de ativos intangíveis garantida pelo modelo preditivo soberano em 15 anos.",
        "t4_l3_nome": "Taxa de Retorno Absoluto (ROI)",
        "t4_l3_desc": "Retorno financeiro líquido gerado pela preservação soberana do capital de imagem.",
        "sec5_titulo": "5. ANÁLISE DE SENSIBILIDADE E TESTE DE ESTRESSE PATRIMONIAL (RISCO ESTOCÁSTICO)",
        "sec5_desc": "Simulação algorítmica em tempo real da volatilidade do capital de imagem sob vetores de estresse circadiano.",
        "t5_l1_nome": "Cenário Amortecido (Blindagem C2)",
        "t5_l1_desc": "Preservação máxima de ativos intangíveis decorrente da estabilização celular imediata.",
        "t5_l2_nome": "Cenário Projetado (Caso Base)",
        "t5_l2_desc": "Erosão patrimonial padrão calculada com base na telemetria atual.",
        "t5_l3_nome": "Estresse Crítico (Colapso Biológico)",
        "t5_l3_desc": "Degradação severa e acelerada por privação de sono e pico inflamatório de cortisol.",
        "sec6_titulo": "6. DIRETIVAS DE GOVERNANÇA INTEGRADA E CRONOGRAMA DE ALOCAÇÃO TIER-1",
        "sec6_desc": "Valores de ativação imediata para retenção de valor reputacional e mitigação de perdas atuarial.",
        "t6_l1_nome": "Módulo I: Calibração Circadiana Base",
        "t6_l1_desc": "Estabilização inicial dos vetores de ptose e fadiga microvascular em tempo real.",
        "t6_l2_nome": "Módulo II: Blindagem Ativa Platinum",
        "t6_l2_desc": "Protocolo Premium de engenharia celular profunda e otimização mitocondrial Tier-1.",
        "t6_l3_nome": "Módulo III: Governança Perpétua C2",
        "t6_l3_desc": "Monitoramento computacional contínuo 24/7 com proteção algorítmica de integridade.",
        "sec7_titulo": "7. ANCORAGEM DE SEGURANÇA E GARANTIAS ATUARIAIS (SLAS)",
        "sec7_desc": "Níveis de serviço garantidos contratualmente para preservação da estabilidade biométrica.",
        "t7_l1_nome": "SLA de Retenção Estrutural",
        "t7_l1_desc": "Garantia matemática de ancoragem elástica e prevenção de ptose avançada.",
        "t7_l2_nome": "Valor Total Assegurado (15 Anos)",
        "t7_l2_desc": "Montante global sob apólice preditiva soberana Tier-1.",
        "t7_l3_nome": "Indedutível de Criptografia PQC",
        "t7_l3_desc": "Segurança de dados e imutabilidade de registros em padrão pós-quântico.",
        "sec8_titulo": "8. PRÓXIMOS PASSOS E PLANO DE AÇÃO OPERACIONAL",
        "sec8_desc": "Diretrizes imediatas para ativação do protocolo executivo UHNW.",
        "t8_l1_nome": "Homologação de Identidade C2",
        "t8_l1_desc": "Confirmação de credenciais soberanas e liberação de acesso ao painel.",
        "t8_l2_nome": "Configuração da Infraestrutura Local",
        "t8_l2_desc": "Instalação dos módulos offline e calibragem de sensores térmicos.",
        "t8_l3_nome": "Ratificação Executiva",
        "t8_l3_desc": "Assinatura digital e início imediato do monitoramento 24/7.",
        "graf_titulo_bloco": "ANÁLISE GRÁFICA E MATRIZ CONSOLIDADA",
        "graf_titulo_chart": "Balanço Divergente: Vetores de Sustentação e Retorno (+) vs. Pressão e Risco (-)",
        "graf_legenda": "Leitura do gráfico: valores positivos (ouro) indicam forças de sustentação geométrica, retorno de blindagem e ancoragem de segurança; valores negativos (vermelho) indicam deformação/queda, depreciação do capital de imagem e sensibilidade ao estresse patrimonial.",
        "graf_col_eixo": "PILAR DA AUDITORIA",
        "graf_col_metrica": "MÉTRICA ATUAL",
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
        "sec1_titulo": "1. PHYSIOLOGICAL TELEMETRY & FATIGUE INPUTS (TEMPO REAL C2)",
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
        "sec3_titulo": "3. DEPRECIATION ANALYSIS & IMAGE CAPITAL VALUATION (DEGRADAÇÃO DO ATIVO)",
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
        "sec5_titulo": "5. SENSITIVITY ANALYSIS & PATRIMONIAL STRESS TESTING (RISCO ESTOCÁSTICO)",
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
        "PT": "Deformação Geométrica e Vetor de Queda",
        "EN": "Geometric Deformation & Fall Vector",
        "polaridade": "negativo",
    },
    "capital_imagem_depreciacao": {
        "PT": "Depreciação e Valuation do Capital de Imagem",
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
        "PT": "Ancoragem de Segurança e Garantias (SLAs)",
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
    """Retorna o dicionário de textos no idioma solicitado (PT ou EN), com fallback para PT."""
    codigo = _normalizar_idioma(lang)
    base = TEXTOS_ROI["PT"]
    escolhido = TEXTOS_ROI.get(codigo, base)
    mesclado = dict(base)
    mesclado.update(escolhido)
    if codigo == "EN":
        return {k: _ttc_limpar_texto(v, lang="EN") for k, v in mesclado.items()}
    return mesclado


def obter_pilar_roi(chave: str, lang: Optional[str] = "PT") -> str:
    """Retorna o nome traduzido de um pilar da auditoria."""
    codigo = _normalizar_idioma(lang)
    pilar = PILARES_AUDITORIA_ROI.get(chave, {})
    texto = pilar.get(codigo) or pilar.get("PT") or chave
    if codigo == "EN":
        return _ttc_limpar_texto(texto, lang="EN")
    return texto