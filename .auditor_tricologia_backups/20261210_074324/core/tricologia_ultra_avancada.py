# -*- coding: utf-8 -*-
"""
Motor unificado e audit├ível de Tricologia Avan├ºada e Longevidade (TTC Global).
Compat├¡vel com SovereignSecureCanvas, C2UltraAdvancedTrichologyEngine e gerador_dossies_master.py.
"""

from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys
import unicodedata
from typing import Any, Dict, List, Optional

ROOT_DIR = str(Path(__file__).resolve().parent.parent)
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    Flowable,
    Image as RLImage,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

try:
    from padrao_pdf import aplicar_marca_dagua_padrao as _padrao_wm_fn  # type: ignore[import-not-found]
except ImportError:
    try:
        from core.padrao_pdf import aplicar_marca_dagua_padrao as _padrao_wm_fn  # type: ignore[import-not-found]
    except ImportError:
        _padrao_wm_fn = None

from gerar_graficos_tricologia import gerar_pacote_tricologia

try:
    from biogemeos_projecao_trico import (  # type: ignore[import-not-found]
        calcular_projecao_score_anos as _bio_calc_proj,
        obter_projecoes_5_10_15_telemetria as _bio_proj_5_10_15,
        montar_secoes_expansao_100x as _bio_secoes_100x,
    )
except ImportError:
    try:
        from core.biogemeos_projecao_trico import (  # type: ignore[import-not-found]
            calcular_projecao_score_anos as _bio_calc_proj,
            obter_projecoes_5_10_15_telemetria as _bio_proj_5_10_15,
            montar_secoes_expansao_100x as _bio_secoes_100x,
        )
    except ImportError:
        _bio_calc_proj = None
        _bio_proj_5_10_15 = None
        _bio_secoes_100x = None

PASTA_GRAFICOS_PADRAO = Path(ROOT_DIR) / "pdfs_finais" / "tricologia"

# Paleta executiva clara e minimalista para auditoria t├®cnica
COR_PRIMARIA = colors.HexColor("#0F172A")      # Slate escuro para t├¡tulos e valores
COR_DESTAQUE = colors.HexColor("#046A38")    # Verde esmeralda s├│lido para destaques e cabe├ºalhos
COR_FUNDO_CLARO = colors.HexColor("#F4F7F5") # Cinza-esverdeado ultra-claro para cabe├ºalhos
COR_FUNDO_ALT = colors.HexColor("#F8FAFC")   # Zebra suave
COR_BORDA = colors.HexColor("#D1DBD5")       # Linha fina clara de acabamento
COR_TEXTO = colors.HexColor("#1E293B")       # Texto principal
COR_MUTED = colors.HexColor("#475569")       # Texto secund├írio
BRANCO = colors.white

_MAPA_EN_TRICO: List[tuple[str, str]] = [
    (r"\blongevidades\b", "longevities"),
    (r"\blongevidade\b", "longevity"),
    (r"\bhidrata[├ºc][├úa]o\b", "hydration"),
    (r"\bhidratacao\b", "hydration"),
    (r"\brefra[├ºc][├úa]o\b", "refraction"),
    (r"\brefracao\b", "refraction"),
    (r"\bancoragem\b", "anchoring"),
    (r"\bd[├®e]rmica\b", "dermal"),
    (r"\bdermica\b", "dermal"),
    (r"\bd[├®e]rmico\b", "dermal"),
    (r"\bdermico\b", "dermal"),
    (r"\breten[├ºc][├úa]o\b", "retention"),
    (r"\bretencao\b", "retention"),
    (r"\bselamento em ph [├ía]cido\b", "acid pH sealing"),
    (r"\bselamento\b", "sealing"),
    (r"\bperfus[├úa]o\b", "perfusion"),
    (r"\bperfusao\b", "perfusion"),
    (r"\bdiagn[├│o]sticos\b", "assessments"),
    (r"\bdiagn[├│o]stico\b", "assessment"),
    (r"\bproje[├ºc][├úa]o\b", "projection"),
    (r"\bproje[├ºc][├Áo]es\b", "projections"),
    (r"\brecomenda[├ºc][├Áo]es\b", "recommendations"),
    (r"\brecomenda[├ºc][├úa]o\b", "recommendation"),
    (r"\bcouro cabeludo\b", "scalp tissue"),
    (r"\bqueda capilar\b", "hair shedding"),
    (r"\bdensidade capilar\b", "follicular density"),
    (r"\bselamento de fios\b", "cuticle sealing"),
    (r"\bdensidade\b", "density"),
    (r"\bor[├ºc]amento\b", "budget"),
    (r"\bpatrim[├┤o]nio\b", "equity"),
    (r"\brelat[├│o]rio\b", "report"),
    (r"\bt[├¡i]tular\b", "holder"),
    (r"\bemiss[├úa]o\b", "issuance"),
    (r"\bcapilar\b", "hair"),
    (r"\bfios\b", "strands"),
    (r"\befl[├║u]vio\b", "effluvium"),
    (r"\balopecia\b", "alopecia"),
    (r"\btecnologia\b", "technology"),
    (r"\binova[├ºc][├úa]o\b", "innovation"),
    (r"\bexecutivo\b", "executive"),
    (r"\bexecutiva\b", "executive"),
    (r"\bcliente\b", "client"),
    (r"\banos\b", "years"),
    (r"\bano\b", "year"),
]


def _remover_acentos(texto: str) -> str:
    nfkd = unicodedata.normalize("NFKD", texto)
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch))


def _sanitizar_trico(texto: Any, lang: str = "PT") -> str:
    if texto is None:
        return ""
    s = texto if isinstance(texto, str) else str(texto)
    if not s.strip():
        return ""
    if str(lang or "PT").strip().upper().startswith("EN"):
        for padrao, substituto in _MAPA_EN_TRICO:
            def _repl(match: re.Match) -> str:
                orig = match.group(0)
                if orig.isupper():
                    return substituto.upper()
                if orig and orig[0].isupper():
                    return substituto[0].upper() + substituto[1:]
                return substituto
            s = re.sub(padrao, _repl, s, flags=re.IGNORECASE)
        s = _remover_acentos(s)
    return s


TEXTOS_IDIOMA: Dict[str, Dict[str, str]] = {
    "PT": {
        "divisao": "THIERRY TECHNOLOGY CONCEPT GLOBAL ÔÇó DIVIS├âO DE TRICOLOGIA E LONGEVIDADE",
        "titulo": "Dossi├¬ T├®cnico de Tricologia Avan├ºada, Telemetria Capilar e Matriz de Longevidade",
        "subtitulo": "Relat├│rio Estruturado para Auditoria T├®cnica, Conformidade e Governan├ºa",
        "emissao": "Emiss├úo",
        "titular": "Titular / Cliente",
        "segmento": "Segmento",
        "horizonte": "Horizonte",
        "anos": "anos",
        "operador": "Operador",
        "patrimonio_ref": "Patrim├┤nio Ref.",
        "sec_00": "00 // SUM├üRIO EXECUTIVO E ESCOPO T├ëCNICO",
        "resumo_exec": (
            "Consolida├º├úo t├®cnica de par├ómetros ├│pticos, densidade folicular, proje├º├úo longitudinal, "
            "governan├ºa criptogr├ífica SHA-256, matriz nutrac├¬utica e an├ílise de custo de ina├º├úo (COA) "
            "para suporte decis├│rio audit├ível."
        ),
        "escopo": "Escopo",
        "diretriz_tecnica": "Diretriz T├®cnica",
        "resumo_exec_lbl": "Resumo Executivo",
        "parametros_base": "Par├ómetros Base",
        "sec_01": "01 // TABELA EVOLUTIVA DO CLIENTE: PROJE├ç├âO FOLICULAR E COA",
        "col_horizonte": "Horizonte",
        "col_densidade": "Densidade / Score",
        "col_cenario": "Cen├írio T├®cnico",
        "col_coa": "COA Estimado",
        "unidade_fios": "fios/cm┬▓",
        "sec_02": "02 // ESPECTROMETRIA, TERMOGRAFIA ├ôPTICA E CONDI├ç├òES AMBIENTAIS",
        "col_indicador": "Indicador",
        "col_valor": "Valor",
        "col_obs": "Observa├º├úo de Auditoria",
        "ind_refracao": "├ìndice de Refra├º├úo (n)",
        "obs_refracao": "Leitura ├│ptica padronizada",
        "ind_termo": "Termografia Perifolicular",
        "obs_termo": "Monitoramento t├®rmico de superf├¡cie",
        "ind_hidra_anc": "Hidrata├º├úo / Ancoragem",
        "obs_hidra_anc": "Equil├¡brio de barreira e fixa├º├úo",
        "ind_longevidade": "Longevidade Estrutural",
        "sec_03": "03 // GOVERNAN├çA T├ëCNICA E CADEIA DE CUST├ôDIA SHA-256",
        "col_controle": "Controle",
        "col_evidencia": "Evid├¬ncia / Par├ómetro",
        "hash_lbl": "Hash SHA-256",
        "custodia_lbl": "Cadeia de Cust├│dia",
        "custodia_txt": "Registro determin├¡stico de par├ómetros, data/hora UTC e artefatos gr├íficos",
        "sec_04": "04 // MATRIZ NUTRAC├èUTICA PERSONALIZADA",
        "col_eixo": "Eixo Nutrac├¬utico",
        "col_prioridade": "Prioridade",
        "col_objetivo": "Objetivo Cl├¡nico",
        "nutra_1": "Fatores de Crescimento & Pept├¡deos",
        "prio_alta": "Alta",
        "obj_1": "Suporte ├á fase an├ígena e vitalidade folicular",
        "nutra_2": "Precursores Celulares (NAD+/NMN)",
        "prio_ativa": "Ativa",
        "obj_2": "Suporte metab├│lico e resili├¬ncia oxidativa",
        "nutra_3": "Modula├º├úo Enzim├ítica & Barreira",
        "prio_continua": "Cont├¡nua",
        "obj_3": "Prote├º├úo contra miniaturiza├º├úo progressiva",
        "sec_05": "05 // ENGENHARIA DE ALOCA├ç├âO E M├ôDULOS DO ECOSSISTEMA",
        "col_modulo": "M├│dulo",
        "col_alocacao": "Aloca├º├úo Referencial",
        "col_finalidade": "Finalidade",
        "mod_1": "M├│dulo I ÔÇö Diagn├│stico e Estabiliza├º├úo",
        "fin_1": "Baseline ├│ptico e protocolo inicial",
        "mod_2": "M├│dulo II ÔÇö Blindagem e Manuten├º├úo",
        "fin_2": "Acompanhamento evolutivo e ajustes",
        "mod_3": "M├│dulo III ÔÇö Governan├ºa Cont├¡nua",
        "fin_3": "Auditoria peri├│dica e consolida├º├úo de dados",
        "sec_06": "06 // DEPRECIA├ç├âO REPUTACIONAL E CUSTO DE INA├ç├âO (COA)",
        "col_metrica": "M├®trica Financeira",
        "col_interpretacao": "Interpreta├º├úo",
        "coa_lbl": "Custo de Ina├º├úo (COA)",
        "coa_txt": "Impacto estimado por posterga├º├úo de protocolo",
        "estresse_lbl": "Fator de Estresse Biol├│gico",
        "estresse_txt": "Multiplicador aplicado ao cen├írio base",
        "sec_07": "07 // AVALIA├ç├âO BIOM├ëTRICA E RISCO DE INTERVEN├ç├âO",
        "sec_08": "08 // EQUIL├ìBRIO H├ìDRICO, ACIDEZ CELULAR E BIOCRONOLOGIA",
        "col_dimensao": "Dimens├úo",
        "col_status": "Status",
        "status_avaliado": "Avaliado",
        "dir_07": "Priorizar condutas conservadoras e mensur├íveis antes de interven├º├Áes invasivas",
        "status_monitorado": "Monitorado",
        "dir_08": "Controle de umidade, pH/acidez de superf├¡cie e janela circadiana",
        "sec_09": "09 // GATEWAY DE CONFORMIDADE E SALVAGUARDA",
        "sec_10": "10 // DIRETRIZ EXECUTIVA DE CONTINUIDADE E APROVA├ç├âO",
        "col_governanca": "Governan├ºa",
        "col_deliberacao": "Delibera├º├úo",
        "delib_09": "Valida├º├úo de integridade documental e conformidade de registro habilitada",
        "delib_10": "Aprova├º├úo do plano de acompanhamento e emiss├úo de dossi├¬ consolidado",
        "anexo_titulo": "SE├ç├âO II // ANEXO DE INTELIG├èNCIA DIN├éMICA, PROTOCOLOS E EVID├èNCIAS VISUAIS",
        "anexo_sub": "PAR├éMETRO / ANEXO T├ëCNICO (1 A 10)",
        "col_bloco": "Bloco (1ÔÇô10)",
        "col_parecer": "Parecer T├®cnico Consolidado (1ÔÇô10)",
        "status_homologado": "HOMOLOGADO",
        "graficos_titulo": "05 // EVID├èNCIAS GR├üFICAS (RADAR, CURVA E NUTRAC├èUTICA)",
        "g_radar": "Figura 1 ÔÇö ├ìndice Multidimensional / Radar Capilar",
        "sintese_radar": (
            "<b>S├¡ntese de Telemetria:</b> Os vetores de ancoragem e nutri├º├úo apresentam estabilidade "
            "estrutural acima da linha base, enquanto hidrata├º├úo e longevidade indicam margem de "
            "otimiza├º├úo progressiva conforme o protocolo ativo antes da transi├º├úo para a curva longitudinal."
        ),
        "vet_col_eixo": "Eixo Biom├®trico",
        "vet_col_atual": "Score Atual",
        "vet_col_meta": "Meta Alvo",
        "vet_col_parecer": "Status / Parecer T├®cnico",
        "vet_anc": "Ancoragem",
        "vet_anc_obs": "Estabilidade estrutural preservada",
        "vet_hid": "Hidrata├º├úo",
        "vet_hid_obs": "Margem ativa para reposi├º├úo celular",
        "vet_ref": "Refra├º├úo",
        "vet_ref_obs": "├ìndice ├│ptico dentro do padr├úo ideal",
        "vet_lon": "Longevidade",
        "vet_lon_obs": "Eixo priorit├írio do protocolo cont├¡nuo",
        "g_curva": "Figura 2 ÔÇö Proje├º├úo Longitudinal / Curva Folicular",
        "g_nutra": "Figura 3 ÔÇö Matriz Nutrac├¬utica e Suporte Folicular",
        "rodape_esq": "TTC Global ÔÇó Relat├│rio Audit├ível de Tricologia e Longevidade",
        "pagina_lbl": "P├ígina",
        "badge_topo": "IDIOMA: PT ÔÇó AUDITORIA ATIVA",
        "marca_titulo": "THIERRY TECHNOLOGY CONCEPT GLOBAL",
        "marca_subtitulo": "ÔÇó AN├üLISE DE LIDERAN├çA FACIAL E ELITE TIER-1 ÔÇó",
    },
    "EN": {
        "divisao": "THIERRY TECHNOLOGY CONCEPT GLOBAL ÔÇó TRICHOLOGY & WELLNESS DIVISION",
        "titulo": "Advanced Trichology Technical Dossier, Follicular Telemetry & Vitality Matrix",
        "subtitulo": "Structured Dossier for Technical Audit, Compliance & Governance",
        "emissao": "Issued",
        "titular": "Client / Principal",
        "segmento": "Segment",
        "horizonte": "Horizon",
        "anos": "years",
        "operador": "Operator",
        "patrimonio_ref": "Ref. Net Worth",
        "sec_00": "00 // EXECUTIVE SUMMARY & TECHNICAL SCOPE",
        "resumo_exec": (
            "Technical consolidation of optical parameters, follicular density, longitudinal curve, "
            "SHA-256 cryptographic governance, nutraceutical matrix, and cost-of-inaction (COA) analysis "
            "for auditable decision-making."
        ),
        "escopo": "Scope",
        "diretriz_tecnica": "Technical Directive",
        "resumo_exec_lbl": "Executive Summary",
        "parametros_base": "Baseline Parameters",
        "sec_01": "01 // CLIENT EVOLUTIONARY TABLE: FOLLICULAR PROJECTION & COA",
        "col_horizonte": "Horizon",
        "col_densidade": "Density / Score",
        "col_cenario": "Technical Scenario",
        "col_coa": "Estimated COA",
        "unidade_fios": "strands/cm┬▓",
        "sec_02": "02 // SPECTROMETRY, OPTICAL THERMOGRAPHY & ENVIRONMENTAL CONDITIONS",
        "col_indicador": "Indicator",
        "col_valor": "Value",
        "col_obs": "Audit Observation",
        "ind_refracao": "Refractive Index (n)",
        "obs_refracao": "Standardized optical reading",
        "ind_termo": "Perifollicular Thermography",
        "obs_termo": "Surface thermal monitoring",
        "ind_hidra_anc": "Hydration / Anchoring",
        "obs_hidra_anc": "Barrier and follicle anchoring balance",
        "ind_longevidade": "Structural Vitality",
        "sec_03": "03 // TECHNICAL GOVERNANCE & SHA-256 CHAIN OF CUSTODY",
        "col_controle": "Control",
        "col_evidencia": "Evidence / Parameter",
        "hash_lbl": "SHA-256 Hash",
        "custodia_lbl": "Chain of Custody",
        "custodia_txt": "Deterministic log of parameters, UTC timestamp, and visual artifacts",
        "sec_04": "04 // PERSONALIZED NUTRACEUTICAL MATRIX",
        "col_eixo": "Nutraceutical Axis",
        "col_prioridade": "Priority",
        "col_objetivo": "Clinical Objective",
        "nutra_1": "Growth Factors & Peptides",
        "prio_alta": "High",
        "obj_1": "Support for anagen phase and follicular vitality",
        "nutra_2": "Cellular Precursors (NAD+/NMN)",
        "prio_ativa": "Active",
        "obj_2": "Metabolic support and oxidative resilience",
        "nutra_3": "Enzymatic Modulation & Barrier",
        "prio_continua": "Continuous",
        "obj_3": "Protection against progressive miniaturization",
        "sec_05": "05 // ECOSYSTEM MODULE ALLOCATION ENGINEERING",
        "col_modulo": "Module",
        "col_alocacao": "Reference Allocation",
        "col_finalidade": "Purpose",
        "mod_1": "Module I ÔÇö Assessment & Stabilization",
        "fin_1": "Optical baseline and initial protocol",
        "mod_2": "Module II ÔÇö Shielding & Maintenance",
        "fin_2": "Progressive tracking and adjustments",
        "mod_3": "Module III ÔÇö Continuous Governance",
        "fin_3": "Periodic audit and data consolidation",
        "sec_06": "06 // REPUTATIONAL DEPRECIATION & COST OF INACTION (COA)",
        "col_metrica": "Financial Metric",
        "col_interpretacao": "Interpretation",
        "coa_lbl": "Cost of Inaction (COA)",
        "coa_txt": "Estimated impact from protocol delay",
        "estresse_lbl": "Biological Stress Factor",
        "estresse_txt": "Multiplier applied to baseline scenario",
        "sec_07": "07 // BIOMETRIC ASSESSMENT & INTERVENTION RISK",
        "sec_08": "08 // HYDRATION BALANCE, CELLULAR ACIDITY & BIOCHRONOLOGY",
        "col_dimensao": "Dimension",
        "col_status": "Status",
        "status_avaliado": "Assessed",
        "dir_07": "Prioritize conservative, measurable actions before invasive procedures",
        "status_monitorado": "Monitored",
        "dir_08": "Control of humidity, surface pH/acidity, and circadian window",
        "sec_09": "09 // COMPLIANCE GATEWAY & SAFEGUARD",
        "sec_10": "10 // EXECUTIVE CONTINUITY & APPROVAL DIRECTIVE",
        "col_governanca": "Governance",
        "col_deliberacao": "Resolution",
        "delib_09": "Document integrity validation and registration compliance enabled",
        "delib_10": "Approval of follow-up plan and issuance of consolidated dossier",
        "anexo_titulo": "SECTION II // DYNAMIC INTELLIGENCE ANNEX, PROTOCOLS & VISUAL EVIDENCE",
        "anexo_sub": "PARAMETER / TECHNICAL ANNEX (1 TO 10)",
        "col_bloco": "Block (1ÔÇô10)",
        "col_parecer": "Consolidated Technical Opinion (1ÔÇô10)",
        "status_homologado": "APPROVED",
        "graficos_titulo": "05 // VISUAL EVIDENCE (RADAR, CURVE & NUTRACEUTICAL)",
        "g_radar": "Figure 1 ÔÇö Multidimensional Index / Follicular Radar",
        "sintese_radar": (
            "<b>Telemetry Synthesis:</b> Anchoring and nutritional vectors show structural stability "
            "above baseline, while hydration and vitality indicate room for progressive optimization "
            "under the active protocol ahead of the longitudinal curve."
        ),
        "vet_col_eixo": "Biometric Axis",
        "vet_col_atual": "Current Score",
        "vet_col_meta": "Target Score",
        "vet_col_parecer": "Status / Technical Opinion",
        "vet_anc": "Anchoring",
        "vet_anc_obs": "Structural stability preserved",
        "vet_hid": "Hydration",
        "vet_hid_obs": "Active margin for cellular replenishment",
        "vet_ref": "Refraction",
        "vet_ref_obs": "Optical index within target range",
        "vet_lon": "Vitality",
        "vet_lon_obs": "Priority axis of continuous protocol",
        "g_curva": "Figure 2 ÔÇö Longitudinal Curve / Follicular Curve",
        "g_nutra": "Figure 3 ÔÇö Nutraceutical Matrix & Follicular Support",
        "rodape_esq": "TTC Global ÔÇó Auditable Trichology & Vitality Dossier",
        "pagina_lbl": "Page",
        "badge_topo": "LANG: EN ÔÇó AUDIT ACTIVE",
        "marca_titulo": "THIERRY TECHNOLOGY CONCEPT GLOBAL",
        "marca_subtitulo": "ÔÇó FACIAL LEADERSHIP ANALYSIS & TIER-1 ELITE ÔÇó",
    },
}


def _ttc_extrair_numero(valor: Any, padrao: float = 0.0) -> float:
    fallback = 0.0 + padrao
    if valor is None or isinstance(valor, bool):
        return fallback
    if isinstance(valor, int):
        return float(valor)
    if isinstance(valor, float):
        return valor
    texto = str(valor).strip()
    if not texto:
        return fallback
    limpo = re.sub(r"[^\d,.-]", "", texto)
    if "," in limpo and "." in limpo:
        limpo = limpo.replace(".", "").replace(",", ".")
    elif "," in limpo:
        limpo = limpo.replace(",", ".")
    if not re.fullmatch(r"[+-]?(?:\d+\.?\d*|\.\d+)", limpo):
        return fallback
    try:
        parsed = json.loads(limpo)
        if isinstance(parsed, (int, float)):
            return float(parsed)
    except Exception:
        pass
    return fallback


def _ttc_buscar_numero(d: Optional[Dict[str, Any]], chaves: List[str], padrao: float = 0.0) -> float:
    fallback = 0.0 + padrao
    if not isinstance(d, dict):
        return fallback
    for chave in chaves:
        if chave in d and d[chave] is not None:
            return _ttc_extrair_numero(d[chave], fallback)
    return fallback


def _calcular_projecao_score_anos(score: float, meta: float, estresse: float, anos: int) -> float:
    """Delega para o m├│dulo de bio-g├¬meos quando dispon├¡vel; caso contr├írio usa fallback local."""
    if callable(_bio_calc_proj):
        return _ttc_extrair_numero(_bio_calc_proj(score, meta, estresse, anos), score)
    gap = round(meta - score, 1)
    fator_est = max(0.75, min(1.85, estresse if estresse else 1.0))
    if gap <= 0.0:
        desgaste = (anos / 5.0) * (1.2 + max(0.0, fator_est - 1.0) * 3.2)
        return round(max(45.0, min(99.0, score - desgaste)), 1)
    ritmo = 1.0 - (0.22 ** (anos / 5.0))
    penalidade = max(0.0, (fator_est - 1.0) * (anos / 15.0) * 6.0)
    return round(max(20.0, min(98.0, score + gap * ritmo - penalidade)), 1)


def _obter_projecoes_5_10_15_telemetria(telemetria: Dict[str, Any], icr_fallback: float, estresse: float) -> Dict[str, float]:
    """Extrai proje├º├Áes de 5, 10 e 15 anos via m├│dulo de bio-g├¬meos ou fallback local."""
    if callable(_bio_proj_5_10_15):
        raw_proj = _bio_proj_5_10_15(telemetria, icr_fallback, estresse)
        if isinstance(raw_proj, dict):
            return {
                "5_anos": _ttc_extrair_numero(raw_proj.get("5_anos"), 68.0),
                "10_anos": _ttc_extrair_numero(raw_proj.get("10_anos"), 68.0),
                "15_anos": _ttc_extrair_numero(raw_proj.get("15_anos"), 68.0),
            }

    exp = telemetria.get("expansao_100x")
    if isinstance(exp, dict) and isinstance(exp.get("projecoes_5_10_15_anos"), dict):
        res = exp["projecoes_5_10_15_anos"]
        if all(k in res for k in ("score_medio_5_anos", "score_medio_10_anos", "score_medio_15_anos")):
            return {
                "5_anos": _ttc_extrair_numero(res["score_medio_5_anos"], 68.0),
                "10_anos": _ttc_extrair_numero(res["score_medio_10_anos"], 68.0),
                "15_anos": _ttc_extrair_numero(res["score_medio_15_anos"], 68.0),
            }

    if isinstance(telemetria.get("projecoes_5_10_15_anos"), dict):
        res = telemetria["projecoes_5_10_15_anos"]
        if all(k in res for k in ("score_medio_5_anos", "score_medio_10_anos", "score_medio_15_anos")):
            return {
                "5_anos": _ttc_extrair_numero(res["score_medio_5_anos"], 68.0),
                "10_anos": _ttc_extrair_numero(res["score_medio_10_anos"], 68.0),
                "15_anos": _ttc_extrair_numero(res["score_medio_15_anos"], 68.0),
            }

    return {
        "5_anos": _calcular_projecao_score_anos(icr_fallback, 80.0, estresse, 5),
        "10_anos": _calcular_projecao_score_anos(icr_fallback, 80.0, estresse, 10),
        "15_anos": _calcular_projecao_score_anos(icr_fallback, 80.0, estresse, 15),
    }


def puxar_dados_tricologia_memoria(
    cliente: Optional[Dict[str, Any]] = None,
    dados_iniciais: Optional[Dict[str, Any]] = None,
    memoria_instancia: Any = None,
) -> Dict[str, Any]:
    base: Dict[str, Any] = {}
    if isinstance(cliente, dict):
        base.update(cliente)
    if isinstance(dados_iniciais, dict):
        base.update(dados_iniciais)

    if memoria_instancia is not None:
        for attr in ("dados_tricologia", "tricologia", "telemetria_tricologia", "estado"):
            cand = getattr(memoria_instancia, attr, None)
            if isinstance(cand, dict):
                for k, v in cand.items():
                    base.setdefault(k, v)

    base.setdefault("hidratacao", _ttc_buscar_numero(base, ["hidratacao", "hidratacao_pct"], 74.0))
    base.setdefault("refracao", _ttc_buscar_numero(base, ["refracao", "indice_refracao"], 82.0))
    base.setdefault("longevidade", _ttc_buscar_numero(base, ["longevidade", "indice_longevidade"], 68.0))
    base.setdefault("ancoragem", _ttc_buscar_numero(base, ["ancoragem", "ancoragem_folicular"], 79.0))
    base.setdefault("horizontes", base.get("horizontes") or ["M0", "M3", "M6", "M9"])
    base.setdefault("curva", base.get("curva") or [124.0, 119.5, 115.0, 112.0])
    return base


def _chamar_gerador_graficos_com_idioma(
    destino: Path,
    radar: Dict[str, float],
    horizontes: List[str],
    curva: List[float],
    nutraceutica: Optional[Dict[str, float]],
    lang: str,
) -> Dict[str, str]:
    try:
        raw = gerar_pacote_tricologia(
            pasta_saida=destino,
            radar=radar,
            horizontes=horizontes,
            curva=curva,
            nutraceutica=nutraceutica,
            lang=lang,
        )
    except TypeError:
        raw = gerar_pacote_tricologia(
            pasta_saida=destino,
            radar=radar,
            horizontes=horizontes,
            curva=curva,
            nutraceutica=nutraceutica,
        )
    if isinstance(raw, dict):
        return {str(k): str(v) for k, v in raw.items() if v is not None}
    return {}


def _garantir_pngs_tricologia(
    telemetria: Optional[Dict[str, Any]] = None,
    pasta_saida: Optional[Path] = None,
    lang: str = "PT",
) -> Dict[str, str]:
    idioma = "EN" if str(lang).upper() == "EN" else "PT"
    base_dir = Path(pasta_saida) if pasta_saida is not None else PASTA_GRAFICOS_PADRAO
    destino = base_dir if idioma == "PT" else (base_dir / "en")
    destino.mkdir(parents=True, exist_ok=True)

    dados = telemetria if isinstance(telemetria, dict) else {}
    if idioma == "EN":
        radar: Dict[str, float] = {
            "Hydration": _ttc_buscar_numero(dados, ["hidratacao"], 74.0),
            "Refraction": _ttc_buscar_numero(dados, ["refracao"], 82.0),
            "Vitality": _ttc_buscar_numero(dados, ["longevidade"], 68.0),
            "Anchoring": _ttc_buscar_numero(dados, ["ancoragem"], 79.0),
        }
    else:
        radar = {
            "Hidratacao": _ttc_buscar_numero(dados, ["hidratacao"], 74.0),
            "Refracao": _ttc_buscar_numero(dados, ["refracao"], 82.0),
            "Longevidade": _ttc_buscar_numero(dados, ["longevidade"], 68.0),
            "Ancoragem": _ttc_buscar_numero(dados, ["ancoragem"], 79.0),
        }
    horizontes: List[str] = [str(h) for h in (dados.get("horizontes") or ["M0", "M3", "M6", "M9"])]
    curva: List[float] = [_ttc_extrair_numero(v, 115.0) for v in (dados.get("curva") or [124.0, 119.5, 115.0, 112.0])]
    nutraceutica_raw = dados.get("nutraceutica")
    nutraceutica: Optional[Dict[str, float]] = (
        {str(k): _ttc_extrair_numero(v, 0.0) for k, v in nutraceutica_raw.items()}
        if isinstance(nutraceutica_raw, dict)
        else None
    )

    gerados = _chamar_gerador_graficos_com_idioma(
        destino=destino,
        radar=radar,
        horizontes=horizontes,
        curva=curva,
        nutraceutica=nutraceutica,
        lang=idioma,
    )
    return {str(k): str(v) for k, v in gerados.items()}


def anexar_graficos_tricologia(
    dados_tricologia: Optional[Dict[str, Any]] = None,
    pasta_saida: Optional[Any] = None,
    lang: str = "PT",
) -> Dict[str, Any]:
    base_dados: Dict[str, Any] = dict(dados_tricologia) if isinstance(dados_tricologia, dict) else {}
    destino = Path(pasta_saida) if pasta_saida is not None else PASTA_GRAFICOS_PADRAO
    caminhos = _garantir_pngs_tricologia(base_dados, destino, lang=lang)
    resultado = dict(base_dados)
    resultado["graficos_tricologia"] = caminhos
    return resultado


def _elementos_graficos_tricologia_pdf(
    telemetria: Optional[Dict[str, Any]] = None,
    largura_util: float = 470.0,
    lang: str = "PT",
) -> List[Flowable]:
    idioma = "EN" if str(lang).upper() == "EN" else "PT"
    txt = TEXTOS_IDIOMA[idioma]
    dados = telemetria if isinstance(telemetria, dict) else {}
    elementos: List[Flowable] = []

    estilos = getSampleStyleSheet()
    estilo_sec = ParagraphStyle(
        "SecGraficosTrico", parent=estilos["Heading2"], fontName="Helvetica-Bold",
        fontSize=9.6, leading=13.0, textColor=COR_DESTAQUE, spaceBefore=4.0, spaceAfter=3.5, keepWithNext=True,
    )
    estilo_leg = ParagraphStyle(
        "LegGraficosTrico", parent=estilos["Normal"], fontName="Helvetica-Bold",
        fontSize=8.0, leading=11.0, textColor=COR_MUTED, spaceBefore=3.0, spaceAfter=2.5, keepWithNext=True,
    )
    estilo_sintese = ParagraphStyle(
        "SinteseRadarTrico", parent=estilos["Normal"], fontName="Helvetica",
        fontSize=8.0, leading=11.5, textColor=COR_TEXTO, spaceBefore=3.5, spaceAfter=4.0,
    )
    estilo_cab_vet = ParagraphStyle(
        "CabVetoresTrico", parent=estilos["Normal"], fontName="Helvetica-Bold",
        fontSize=7.8, leading=13.0, textColor=COR_DESTAQUE,
    )
    estilo_cel_vet = ParagraphStyle(
        "CelVetoresTrico", parent=estilos["Normal"], fontName="Helvetica",
        fontSize=7.8, leading=13.0, textColor=COR_TEXTO,
    )

    try:
        caminhos = _garantir_pngs_tricologia(dados, lang=idioma)
    except Exception as exc:
        elementos.append(Paragraph(_sanitizar_trico(f"{exc}", idioma), estilo_leg))
        return elementos

    elementos.append(Spacer(1, 3.0 * mm))
    elementos.append(Paragraph(_sanitizar_trico(txt["graficos_titulo"], idioma), estilo_sec))

    caminho_radar = caminhos.get("radar")
    if caminho_radar and Path(caminho_radar).is_file():
        img_radar = RLImage(str(caminho_radar), width=largura_util * 0.78, height=largura_util * 0.27)
        img_radar.hAlign = "CENTER"
        elementos.append(Paragraph(_sanitizar_trico(txt["g_radar"], idioma), estilo_leg))
        elementos.append(img_radar)
        elementos.append(Spacer(1, 2.0 * mm))
        elementos.append(Paragraph(_sanitizar_trico(txt["sintese_radar"], idioma), estilo_sintese))

    vetores = [
        ("vet_anc", "ancoragem", 79.0, "vet_anc_obs"),
        ("vet_hid", "hidratacao", 74.0, "vet_hid_obs"),
        ("vet_ref", "refracao", 82.0, "vet_ref_obs"),
        ("vet_lon", "longevidade", 68.0, "vet_lon_obs"),
    ]
    dados_vet = [[
        Paragraph(f"<b>{_sanitizar_trico(txt[c], idioma)}</b>", estilo_cab_vet)
        for c in ("vet_col_eixo", "vet_col_atual", "vet_col_meta", "vet_col_parecer")
    ]]
    for k_eixo, k_val, padrao, k_obs in vetores:
        score = _ttc_buscar_numero(dados, [k_val], padrao)
        dados_vet.append([
            Paragraph(_sanitizar_trico(txt[k_eixo], idioma), estilo_cel_vet),
            Paragraph(_sanitizar_trico(f"{score:.0f} pts", idioma), estilo_cel_vet),
            Paragraph(_sanitizar_trico("80 pts", idioma), estilo_cel_vet),
            Paragraph(_sanitizar_trico(txt[k_obs], idioma), estilo_cel_vet),
        ])

    tab_vet = Table(
        dados_vet,
        colWidths=[largura_util * 0.23, largura_util * 0.17, largura_util * 0.15, largura_util * 0.45],
        repeatRows=1,
    )
    tab_vet.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, COR_BORDA),
        ("BACKGROUND", (0, 0), (-1, 0), COR_FUNDO_CLARO),
        ("LINEBELOW", (0, 0), (-1, 0), 1.0, COR_DESTAQUE),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [BRANCO, COR_FUNDO_ALT]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    elementos.append(tab_vet)
    elementos.append(PageBreak())

    for chave, legenda in [("curva", txt["g_curva"]), ("nutraceutica", txt["g_nutra"])]:
        caminho = caminhos.get(chave)
        if caminho and Path(caminho).is_file():
            img = RLImage(str(caminho), width=largura_util, height=largura_util * 0.37)
            img.hAlign = "CENTER"
            elementos.append(Spacer(1, 3.0 * mm))
            elementos.append(Paragraph(_sanitizar_trico(legenda, idioma), estilo_leg))
            elementos.append(img)
            elementos.append(Spacer(1, 5.5 * mm))

    return elementos


class SovereignSecureCanvas(canvas.Canvas):
    """Canvas com marca d'├ígua em 3 faixas, cabe├ºalho/rodap├® executivos e numera├º├úo de p├íginas."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states: List[Dict[str, Any]] = []
        self._trico_lang: str = "PT"
        self._trico_hash: str = "SHA256-PENDING"
        self._trico_cor_wm: str = "#046A38"

    def showPage(self) -> None:
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self) -> None:
        total = len(self._saved_page_states)
        for idx, state in enumerate(self._saved_page_states, start=1):
            self.__dict__.update(state)
            self.draw_security_infrastructure(idx, total)
            super().showPage()
        super().save()

    def draw_security_infrastructure(self, pagina_atual: int, total_paginas: int) -> None:
        largura, altura = self._pagesize
        margem = 15 * mm
        idioma = "EN" if str(self._trico_lang).upper() == "EN" else "PT"
        txt = TEXTOS_IDIOMA[idioma]

        self.saveState()

        # Marca d'├ígua em 3 faixas diagonais (77%, 50% e 23% da altura, 35┬░)
        titulo_wm = _sanitizar_trico(txt["marca_titulo"], idioma)
        subtitulo_wm = _sanitizar_trico(txt["marca_subtitulo"], idioma)
        usou_padrao = False

        if callable(_padrao_wm_fn):
            try:
                _padrao_wm_fn(
                    self,
                    None,
                    titulo=titulo_wm,
                    subtitulo=subtitulo_wm,
                    cor_hex=self._trico_cor_wm,
                )
                usou_padrao = True
            except Exception:
                usou_padrao = False

        if not usou_padrao:
            cor_base = colors.HexColor(self._trico_cor_wm or "#046A38")
            eh_ouro = str(self._trico_cor_wm or "").strip().lower() in ("#8c6d3f", "ouro", "ouro_champanhe")
            alpha_titulo = 0.070 if eh_ouro else 0.060
            alpha_sub = 0.085 if eh_ouro else 0.075

            for pos_y in (altura * 0.77, altura * 0.50, altura * 0.23):
                self.saveState()
                self.translate(largura / 2.0, pos_y)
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

        # Cabe├ºalho
        self.setStrokeColor(COR_BORDA)
        self.setLineWidth(0.6)
        self.line(margem, altura - 12 * mm, largura - margem, altura - 12 * mm)

        self.setFont("Helvetica-Bold", 7.5)
        self.setFillColor(COR_PRIMARIA)
        self.drawString(margem, altura - 10 * mm, _sanitizar_trico(txt["divisao"], idioma))

        self.setFont("Helvetica", 7.5)
        self.setFillColor(COR_MUTED)
        self.drawRightString(largura - margem, altura - 10 * mm, _sanitizar_trico(txt["badge_topo"], idioma))

        # Rodap├®
        self.line(margem, 12 * mm, largura - margem, 12 * mm)
        self.setFont("Helvetica", 7.5)
        self.setFillColor(COR_MUTED)
        self.drawString(
            margem,
            8 * mm,
            _sanitizar_trico(f"{txt['rodape_esq']} ÔÇó Hash: {self._trico_hash[:16]}...", idioma),
        )
        self.drawRightString(
            largura - margem,
            8 * mm,
            _sanitizar_trico(f"{txt['pagina_lbl']} {pagina_atual} / {total_paginas}", idioma),
        )
        self.restoreState()


class C2UltraAdvancedTrichologyEngine:
    """Motor consolidado de an├ílise capilar, proje├º├úo longitudinal e gera├º├úo de PDF audit├ível."""

    def __init__(
        self,
        ceo_name: str = "Titular Executivo",
        company_name: str = "Thierry Technology Concept Global",
        market_segment: str = "Tecnologia, Inova├º├úo e Longevidade",
        horizon_years: int = 10,
        operador: str = "GENILSON RODRIGUES",
        frame_capturado_rgb: Any = None,
        densidade_fios_estimada: float = 128.0,
        miniaturizacao_pct: float = 18.5,
        umidade_ar_pct: float = 65.0,
        temp_externa_c: float = 28.5,
        net_worth_eur: float = 2500000.0,
        fator_estresse_biologico: float = 1.18,
        telemetria: Optional[Dict[str, Any]] = None,
        lang: str = "PT",
        cor_marca_dagua: str = "#046A38",
    ):
        self.ceo_name = ceo_name
        self.company = company_name
        self.segment = market_segment
        self.horizon_years = int(horizon_years)
        self.operador = operador
        self.frame_capturado_rgb = frame_capturado_rgb
        self.densidade_fios_estimada = float(densidade_fios_estimada)
        self.miniaturizacao_pct = float(miniaturizacao_pct)
        self.umidade_ar_pct = float(umidade_ar_pct)
        self.temp_externa_c = float(temp_externa_c)
        self.net_worth_eur = float(net_worth_eur)
        self.fator_estresse_biologico = float(fator_estresse_biologico)
        self.lang = "EN" if str(lang).upper() == "EN" else "PT"
        self.telemetria: Dict[str, Any] = dict(telemetria) if isinstance(telemetria, dict) else {}
        self.cor_marca_dagua: str = str(cor_marca_dagua or "#046A38")

    def _s(self, texto: Any) -> str:
        return _sanitizar_trico(texto, self.lang)

    def formatar_moeda_eur(self, valor: float) -> str:
        if self.lang == "EN":
            return f"Ôé¼ {valor:,.2f}"
        formatado = f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        return f"Ôé¼ {formatado}"

    def _analisar_biometria_optica(self, frame: Any = None) -> Dict[str, Any]:
        ativo = frame is not None or self.frame_capturado_rgb is not None
        status_txt = (
            ("APPROVED" if ativo else "SIMULATED_TELEMETRY")
            if self.lang == "EN"
            else ("HOMOLOGADO" if ativo else "TELEMETRIA_SIMULADA")
        )
        return {
            "captura_ativa": ativo,
            "indice_refracao": round(1.54 + (0.02 if ativo else 0.0), 3),
            "termografia_perifolicular_c": round(min(37.5, self.temp_externa_c + 5.7), 1),
            "status_optico": status_txt,
        }

    def calcular_telemetria_capilar(self) -> Dict[str, Any]:
        biometria = self._analisar_biometria_optica()
        densidade_base = self.densidade_fios_estimada
        curva = [
            round(densidade_base, 1),
            round(densidade_base * 0.96, 1),
            round(densidade_base * 0.92, 1),
            round(densidade_base * 0.89, 1),
        ]
        coa_estimado = round(self.net_worth_eur * 0.0018 * self.fator_estresse_biologico, 2)

        dados: Dict[str, Any] = {
            "densidade_atual": densidade_base,
            "miniaturizacao_pct": self.miniaturizacao_pct,
            "hidratacao": max(35.0, min(98.0, round(100.0 - abs(65.0 - self.umidade_ar_pct) * 0.6, 1))),
            "refracao": 82.0,
            "longevidade": max(40.0, min(96.0, round(86.0 - (self.miniaturizacao_pct * 0.6), 1))),
            "ancoragem": max(45.0, min(97.0, round(88.0 - (self.fator_estresse_biologico * 5.0), 1))),
            "horizontes": ["M0", "M3", "M6", "M9"],
            "curva": curva,
            "coa_eur": coa_estimado,
            "biometria": biometria,
        }
        dados.update(self.telemetria)
        dados.setdefault(
            "projecoes_5_10_15_anos",
            _obter_projecoes_5_10_15_telemetria(
                dados,
                float(dados.get("longevidade") or 68.0),
                self.fator_estresse_biologico,
            ),
        )
        self.telemetria = dados
        return dados

    def _calcular_linha_tempo_medo(self) -> List[List[str]]:
        """Tabela evolutiva do cliente: horizontes de densidade, scores 5/10/15 anos e bio-g├¬meos reais."""
        txt = TEXTOS_IDIOMA[self.lang]
        d0 = self.densidade_fios_estimada
        coa_base = self.net_worth_eur * 0.0015
        fator_est = max(0.75, min(1.85, self.fator_estresse_biologico))
        unid = self._s(txt["unidade_fios"])

        queda_anual = max(0.004, min(0.025, (self.miniaturizacao_pct / 1000.0) + (fator_est - 1.0) * 0.008))
        d_5a = round(d0 * ((1.0 - queda_anual) ** 5), 1)
        d_10a = round(d0 * ((1.0 - queda_anual) ** 10), 1)
        d_15a = round(d0 * ((1.0 - queda_anual) ** 15), 1)

        proj_5_10_15 = _obter_projecoes_5_10_15_telemetria(
            self.telemetria,
            _ttc_buscar_numero(self.telemetria, ["longevidade"], 68.0),
            fator_est,
        )

        if self.lang == "EN":
            linhas: List[List[str]] = [
                ["M+12", f"{d0 * 0.93:.1f} {unid}", "Progressive Miniaturization", self.formatar_moeda_eur(coa_base * 1.0)],
                [
                    "5 Years",
                    f"{d_5a:.1f} {unid} (Score: {proj_5_10_15['5_anos']:.1f})",
                    "5-Year Structural Horizon",
                    self.formatar_moeda_eur(coa_base * 3.0 * fator_est),
                ],
                [
                    "10 Years",
                    f"{d_10a:.1f} {unid} (Score: {proj_5_10_15['10_anos']:.1f})",
                    "10-Year Longevity Horizon",
                    self.formatar_moeda_eur(coa_base * 5.5 * fator_est),
                ],
                [
                    "15 Years",
                    f"{d_15a:.1f} {unid} (Score: {proj_5_10_15['15_anos']:.1f})",
                    "15-Year Long-Term Horizon",
                    self.formatar_moeda_eur(coa_base * 8.0 * fator_est),
                ],
            ]
        else:
            linhas = [
                ["M+12", f"{d0 * 0.93:.1f} {unid}", "Miniaturiza├º├úo Progressiva", self.formatar_moeda_eur(coa_base * 1.0)],
                [
                    "5 Anos",
                    f"{d_5a:.1f} {unid} (Score: {proj_5_10_15['5_anos']:.1f})",
                    "Horizonte Estrutural de 5 Anos",
                    self.formatar_moeda_eur(coa_base * 3.0 * fator_est),
                ],
                [
                    "10 Anos",
                    f"{d_10a:.1f} {unid} (Score: {proj_5_10_15['10_anos']:.1f})",
                    "Horizonte de Longevidade de 10 Anos",
                    self.formatar_moeda_eur(coa_base * 5.5 * fator_est),
                ],
                [
                    "15 Anos",
                    f"{d_15a:.1f} {unid} (Score: {proj_5_10_15['15_anos']:.1f})",
                    "Horizonte de Longo Prazo de 15 Anos",
                    self.formatar_moeda_eur(coa_base * 8.0 * fator_est),
                ],
            ]

        exp = self.telemetria.get("expansao_100x")
        bio_lista = exp.get("bio_gemeos_10") if isinstance(exp, dict) else None
        if isinstance(bio_lista, list):
            for item in bio_lista:
                if not isinstance(item, dict):
                    continue
                rotulo = f"{item.get('id', '')} {item.get('nome', '')}".strip() or ("Bio-Twin" if self.lang == "EN" else "Bio-G├¬meo")
                score_bg = _ttc_extrair_numero(item.get("score"), 0.0)
                estado_bg = str(item.get("estado") or "-")
                impacto_bg = str(item.get("impacto_plano") or "-")
                p_anos = item.get("projecoes_anos")
                if isinstance(p_anos, dict):
                    v5 = _ttc_extrair_numero(p_anos.get("5_anos"), score_bg)
                    v10 = _ttc_extrair_numero(p_anos.get("10_anos"), score_bg)
                    v15 = _ttc_extrair_numero(p_anos.get("15_anos"), score_bg)
                    if self.lang == "EN":
                        detalhe_anos = f"5y: {v5:.1f} | 10y: {v10:.1f} | 15y: {v15:.1f}"
                    else:
                        detalhe_anos = f"5a: {v5:.1f} | 10a: {v10:.1f} | 15a: {v15:.1f}"
                    cenario_txt = f"{rotulo} ÔÇö {impacto_bg} ({detalhe_anos})".strip()
                else:
                    cenario_txt = f"{rotulo} ÔÇö {impacto_bg}".strip()
                linhas.append([
                    "Bio-Twin" if self.lang == "EN" else "Bio-G├¬meo",
                    f"{score_bg:.1f}/100",
                    cenario_txt,
                    estado_bg,
                ])

        return linhas

    def _montar_anexo_1_a_10(self, telemetria: Dict[str, Any]) -> List[List[str]]:
        """Monta os 10 blocos detalhados do Anexo com leitura real e s├¡ntese de conduta."""
        d0 = self.densidade_fios_estimada
        mini = self.miniaturizacao_pct
        umid = self.umidade_ar_pct
        temp = self.temp_externa_c
        estresse = self.fator_estresse_biologico
        hidra = _ttc_buscar_numero(telemetria, ["hidratacao"], 74.0)
        anc = _ttc_buscar_numero(telemetria, ["ancoragem"], 79.0)
        ref = _ttc_buscar_numero(telemetria, ["refracao"], 82.0)
        long_score = _ttc_buscar_numero(telemetria, ["longevidade"], 68.0)
        coa_val = _ttc_buscar_numero(telemetria, ["coa_eur"], self.net_worth_eur * 0.0018 * estresse)
        bio = telemetria.get("biometria") if isinstance(telemetria.get("biometria"), dict) else {}
        n_indice = bio.get("indice_refracao", 1.54)
        termo_c = bio.get("termografia_perifolicular_c", round(min(37.5, temp + 5.7), 1))
        proj_5_10_15 = _obter_projecoes_5_10_15_telemetria(telemetria, long_score, estresse)

        if self.lang == "EN":
            return [
                [
                    "1. Follicular Density & Curve",
                    f"Base density {d0:.1f} strands/cm┬▓ ({self.horizon_years}y horizon). Actionable summary: monitor periodic density checkpoints to sustain structural retention.",
                ],
                [
                    "2. Miniaturization & Caliber",
                    f"Miniaturization at {mini:.1f}%. Actionable summary: prioritize anti-miniaturization and follicle support to limit long-term caliber loss.",
                ],
                [
                    "3. Follicular Anchoring",
                    f"Anchoring at {anc:.0f} pts under stress {estresse:.2f}x. Actionable summary: maintain root stability and reduce mechanical or physiological traction.",
                ],
                [
                    "4. Fiber Hydration & Barrier",
                    f"Hydration at {hidra:.1f}% at {umid:.1f}% ambient humidity. Actionable summary: calibrate barrier moisture replenishment to local humidity.",
                ],
                [
                    "5. Spectrometry & Refraction",
                    f"Refraction score {ref:.0f} pts (n={n_indice}). Actionable summary: preserve cuticle smoothness and limit thermal stress.",
                ],
                [
                    "6. Perifollicular Thermography",
                    f"Surface temp {termo_c} ┬░C vs. ambient {temp:.1f} ┬░C. Actionable summary: control scalp thermal load and monitor microclimate exposure.",
                ],
                [
                    "7. Structural Vitality",
                    f"Vitality index at {long_score:.1f} pts. Actionable summary: reinforce continuous maintenance cycles over isolated interventions.",
                ],
                [
                    "8. 5 / 10 / 15-Year Projections",
                    f"Projected scores: 5y {proj_5_10_15['5_anos']:.1f} | 10y {proj_5_10_15['10_anos']:.1f} | 15y {proj_5_10_15['15_anos']:.1f}. Actionable summary: review long-term milestones early to contain trajectory drift.",
                ],
                [
                    "9. Nutraceutical Matrix",
                    "Peptides/growth factors, NAD+/NMN precursors, and barrier/enzymatic modulation. Actionable summary: align targeted supplementation with clinical tracking.",
                ],
                [
                    "10. Cost of Inaction & Governance",
                    f"Estimated COA {self.formatar_moeda_eur(coa_val)} (stress {estresse:.2f}x) with SHA-256 trail. Actionable summary: execute early to contain cumulative COA and preserve auditability.",
                ],
            ]

        return [
            [
                "1. Densidade Folicular e Curva",
                f"Densidade base de {d0:.1f} fios/cm┬▓ (horizonte de {self.horizon_years} anos). S├¡ntese pr├ítica: acompanhar curvas peri├│dicas para sustentar a reten├º├úo folicular.",
            ],
            [
                "2. Miniaturiza├º├úo e Calibre",
                f"Miniaturiza├º├úo em {mini:.1f}%. S├¡ntese pr├ítica: priorizar suporte folicular e anti-miniaturiza├º├úo para conter perda de calibre no longo prazo.",
            ],
            [
                "3. Ancoragem Folicular",
                f"Ancoragem em {anc:.0f} pts sob estresse {estresse:.2f}x. S├¡ntese pr├ítica: preservar firmeza da raiz e reduzir tra├º├úo mec├ónica ou sobrecarga.",
            ],
            [
                "4. Hidrata├º├úo e Barreira",
                f"Hidrata├º├úo em {hidra:.1f}% com umidade do ar em {umid:.1f}%. S├¡ntese pr├ítica: ajustar reposi├º├úo h├¡drica e prote├º├úo de barreira conforme o clima.",
            ],
            [
                "5. Espectrometria e Refra├º├úo",
                f"Score de refra├º├úo em {ref:.0f} pts (n={n_indice}). S├¡ntese pr├ítica: manter alinhamento cuticular e evitar agress├Áes t├®rmicas excessivas.",
            ],
            [
                "6. Termografia Perifolicular",
                f"Temperatura superficial em {termo_c} ┬░C ante {temp:.1f} ┬░C externos. S├¡ntese pr├ítica: controlar carga t├®rmica local e monitorar o microclima.",
            ],
            [
                "7. Longevidade Estrutural",
                f"Longevidade em {long_score:.1f} pts. S├¡ntese pr├ítica: sustentar manuten├º├úo cont├¡nua em vez de a├º├Áes pontuais.",
            ],
            [
                "8. Proje├º├Áes de 5, 10 e 15 Anos",
                f"Proje├º├Áes: 5a {proj_5_10_15['5_anos']:.1f} | 10a {proj_5_10_15['10_anos']:.1f} | 15a {proj_5_10_15['15_anos']:.1f}. S├¡ntese pr├ítica: revisar marcos precocemente para conter deriva de longo prazo.",
            ],
            [
                "9. Matriz Nutrac├¬utica",
                "Fatores de crescimento/pept├¡deos, precursores NAD+/NMN e modula├º├úo enzim├ítica/barreira. S├¡ntese pr├ítica: alinhar suplementa├º├úo ao acompanhamento cl├¡nico.",
            ],
            [
                "10. Custo de Ina├º├úo e Governan├ºa",
                f"COA estimado em {self.formatar_moeda_eur(coa_val)} (estresse {estresse:.2f}x) com hash SHA-256. S├¡ntese pr├ítica: antecipar execu├º├úo para conter o COA e manter rastreabilidade.",
            ],
        ]

    def _estilo_tabela_limpa(self, tem_cabecalho: bool = True) -> TableStyle:
        comandos = [
            ("GRID", (0, 0), (-1, -1), 0.5, COR_BORDA),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("TOPPADDING", (0, 0), (-1, -1), 5.5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5.5),
            ("LEFTPADDING", (0, 0), (-1, -1), 7),
            ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ]
        if tem_cabecalho:
            comandos.extend([
                ("BACKGROUND", (0, 0), (-1, 0), COR_FUNDO_CLARO),
                ("TEXTCOLOR", (0, 0), (-1, 0), COR_DESTAQUE),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("LINEBELOW", (0, 0), (-1, 0), 1.0, COR_DESTAQUE),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [BRANCO, COR_FUNDO_ALT]),
            ])
        else:
            comandos.append(("ROWBACKGROUNDS", (0, 0), (-1, -1), [BRANCO, COR_FUNDO_ALT]))
        return TableStyle(comandos)

    def _secao_tabela(
        self,
        titulo: str,
        cabecalhos: List[str],
        linhas: List[List[str]],
        larguras: List[float],
        estilos_par: Dict[str, ParagraphStyle],
    ) -> List[Flowable]:
        dados_tab: List[List[Any]] = []
        if cabecalhos:
            dados_tab.append([Paragraph(f"<b>{self._s(c)}</b>", estilos_par["cab"]) for c in cabecalhos])
        for linha in linhas:
            dados_tab.append([Paragraph(self._s(celula), estilos_par["cel"]) for celula in linha])

        tabela = Table(dados_tab, colWidths=larguras, repeatRows=1 if cabecalhos else 0)
        tabela.setStyle(self._estilo_tabela_limpa(tem_cabecalho=bool(cabecalhos)))
        return [
            Paragraph(self._s(titulo), estilos_par["sec"]),
            tabela,
            Spacer(1, 5.0 * mm),
        ]

    def _secoes_expansao_100x(
        self,
        telemetria: Dict[str, Any],
        largura_util: float,
        estilos_par: Dict[str, ParagraphStyle],
    ) -> List[Flowable]:
        if callable(_bio_secoes_100x):
            blocos_raw = _bio_secoes_100x(
                engine=self,
                telemetria=telemetria,
                largura_util=largura_util,
                estilos_par=estilos_par,
            )
            if isinstance(blocos_raw, list):
                return [b for b in blocos_raw if isinstance(b, Flowable)]
        return []

    def gerar_pdf_tricologia_avancada(
        self,
        caminho_salvamento: str = "03_Dossie_Tricologia_Avancada.pdf",
        lang: Optional[str] = None,
    ) -> str:
        if lang is not None:
            self.lang = "EN" if str(lang).upper() == "EN" else "PT"

        txt = TEXTOS_IDIOMA[self.lang]
        telemetria = self.calcular_telemetria_capilar()
        telemetria_com_graficos = anexar_graficos_tricologia(telemetria, lang=self.lang)
        self.telemetria = telemetria_com_graficos

        destino = Path(caminho_salvamento)
        destino.parent.mkdir(parents=True, exist_ok=True)

        emissao_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        payload_hash = f"{self.ceo_name}|{self.company}|{self.segment}|{emissao_utc}|{telemetria_com_graficos.get('curva')}"
        hash_sha256 = hashlib.sha256(payload_hash.encode("utf-8")).hexdigest()

        margem = 15 * mm
        largura_util = A4[0] - (2 * margem)

        doc = SimpleDocTemplate(
            str(destino),
            pagesize=A4,
            leftMargin=margem,
            rightMargin=margem,
            topMargin=19 * mm,
            bottomMargin=18 * mm,
            title=self._s(txt["titulo"]),
            author=self._s(self.operador),
        )

        base_styles = getSampleStyleSheet()
        estilos_par: Dict[str, ParagraphStyle] = {
            "titulo": ParagraphStyle(
                "TituloDossie",
                parent=base_styles["Heading1"],
                fontName="Helvetica-Bold",
                fontSize=13.5,
                leading=17.5,
                textColor=COR_PRIMARIA,
                spaceBefore=2.0,
                spaceAfter=3.5,
            ),
            "sub": ParagraphStyle(
                "SubDossie",
                parent=base_styles["Normal"],
                fontName="Helvetica",
                fontSize=8.8,
                leading=12.0,
                textColor=COR_DESTAQUE,
                spaceAfter=6.0,
            ),
            "sec": ParagraphStyle(
                "SecaoDossie",
                parent=base_styles["Heading2"],
                fontName="Helvetica-Bold",
                fontSize=9.4,
                leading=13.0,
                textColor=COR_PRIMARIA,
                spaceBefore=4.5,
                spaceAfter=4.0,
                keepWithNext=True,
            ),
            "cab": ParagraphStyle(
                "CabTabela",
                parent=base_styles["Normal"],
                fontName="Helvetica-Bold",
                fontSize=7.9,
                leading=13.0,
                textColor=COR_DESTAQUE,
            ),
            "cel": ParagraphStyle(
                "CelTabela",
                parent=base_styles["Normal"],
                fontName="Helvetica",
                fontSize=7.9,
                leading=11.0,
                textColor=COR_TEXTO,
            ),
        }

        story: List[Flowable] = [
            Spacer(1, 5.0 * mm),
            Paragraph(self._s(txt["titulo"]), estilos_par["titulo"]),
            Paragraph(self._s(txt["subtitulo"]), estilos_par["sub"]),
        ]

        meta_tab = Table(
            [
                [
                    Paragraph(self._s(f"<b>{txt['titular']}:</b> {self.ceo_name}"), estilos_par["cel"]),
                    Paragraph(self._s(f"<b>{txt['segmento']}:</b> {self.segment}"), estilos_par["cel"]),
                    Paragraph(self._s(f"<b>{txt['emissao']}:</b> {emissao_utc}"), estilos_par["cel"]),
                ],
                [
                    Paragraph(self._s(f"<b>{txt['horizonte']}:</b> {self.horizon_years} {txt['anos']}"), estilos_par["cel"]),
                    Paragraph(self._s(f"<b>{txt['operador']}:</b> {self.operador}"), estilos_par["cel"]),
                    Paragraph(self._s(f"<b>{txt['patrimonio_ref']}:</b> {self.formatar_moeda_eur(self.net_worth_eur)}"), estilos_par["cel"]),
                ],
            ],
            colWidths=[largura_util * 0.34, largura_util * 0.33, largura_util * 0.33],
        )
        meta_tab.setStyle(self._estilo_tabela_limpa(tem_cabecalho=False))
        story.extend([meta_tab, Spacer(1, 5.5 * mm)])

        unid_fios = self._s(txt["unidade_fios"])
        if self.lang == "EN":
            params_base_txt = (
                f"Density: {self.densidade_fios_estimada:.1f} {unid_fios} | "
                f"Miniaturization: {self.miniaturizacao_pct:.1f}% | "
                f"Humidity: {self.umidade_ar_pct:.1f}% | Temp.: {self.temp_externa_c:.1f}┬░C"
            )
        else:
            params_base_txt = (
                f"Densidade: {self.densidade_fios_estimada:.1f} {unid_fios} | "
                f"Miniaturiza├º├úo: {self.miniaturizacao_pct:.1f}% | "
                f"Umidade: {self.umidade_ar_pct:.1f}% | Temp.: {self.temp_externa_c:.1f}┬░C"
            )

        story.extend(
            self._secao_tabela(
                txt["sec_00"],
                [txt["escopo"], txt["diretriz_tecnica"]],
                [
                    [txt["resumo_exec_lbl"], txt["resumo_exec"]],
                    [txt["parametros_base"], params_base_txt],
                ],
                [largura_util * 0.28, largura_util * 0.72],
                estilos_par,
            )
        )

        story.extend(
            self._secao_tabela(
                txt["sec_01"],
                [txt["col_horizonte"], txt["col_densidade"], txt["col_cenario"], txt["col_coa"]],
                self._calcular_linha_tempo_medo(),
                [largura_util * 0.14, largura_util * 0.24, largura_util * 0.42, largura_util * 0.20],
                estilos_par,
            )
        )

        bio = telemetria_com_graficos.get("biometria", {})
        story.extend(
            self._secao_tabela(
                txt["sec_02"],
                [txt["col_indicador"], txt["col_valor"], txt["col_obs"]],
                [
                    [txt["ind_refracao"], str(bio.get("indice_refracao", 1.54)), txt["obs_refracao"]],
                    [txt["ind_termo"], f"{bio.get('termografia_perifolicular_c', 34.0)} ┬░C", txt["obs_termo"]],
                    [
                        txt["ind_hidra_anc"],
                        f"{telemetria_com_graficos['hidratacao']}% / {telemetria_com_graficos['ancoragem']}%",
                        txt["obs_hidra_anc"],
                    ],
                    [txt["ind_longevidade"], f"{telemetria_com_graficos['longevidade']}%", str(bio.get("status_optico", txt["status_homologado"]))],
                ],
                [largura_util * 0.30, largura_util * 0.24, largura_util * 0.46],
                estilos_par,
            )
        )

        story.extend(
            self._secao_tabela(
                txt["sec_03"],
                [txt["col_controle"], txt["col_evidencia"]],
                [
                    [txt["hash_lbl"], hash_sha256],
                    [txt["custodia_lbl"], txt["custodia_txt"]],
                ],
                [largura_util * 0.28, largura_util * 0.72],
                estilos_par,
            )
        )

        story.extend(
            self._secao_tabela(
                txt["sec_04"],
                [txt["col_eixo"], txt["col_prioridade"], txt["col_objetivo"]],
                [
                    [txt["nutra_1"], txt["prio_alta"], txt["obj_1"]],
                    [txt["nutra_2"], txt["prio_ativa"], txt["obj_2"]],
                    [txt["nutra_3"], txt["prio_continua"], txt["obj_3"]],
                ],
                [largura_util * 0.34, largura_util * 0.18, largura_util * 0.48],
                estilos_par,
            )
        )

        story.extend(
            self._secao_tabela(
                txt["sec_05"],
                [txt["col_modulo"], txt["col_alocacao"], txt["col_finalidade"]],
                [
                    [txt["mod_1"], self.formatar_moeda_eur(self.net_worth_eur * 0.002), txt["fin_1"]],
                    [txt["mod_2"], self.formatar_moeda_eur(self.net_worth_eur * 0.004), txt["fin_2"]],
                    [txt["mod_3"], self.formatar_moeda_eur(self.net_worth_eur * 0.006), txt["fin_3"]],
                ],
                [largura_util * 0.36, largura_util * 0.24, largura_util * 0.40],
                estilos_par,
            )
        )

        coa_total = telemetria_com_graficos.get("coa_eur", 0.0)
        story.extend(
            self._secao_tabela(
                txt["sec_06"],
                [txt["col_metrica"], txt["col_valor"], txt["col_interpretacao"]],
                [
                    [txt["coa_lbl"], self.formatar_moeda_eur(float(coa_total)), txt["coa_txt"]],
                    [txt["estresse_lbl"], f"{self.fator_estresse_biologico:.2f}x", txt["estresse_txt"]],
                ],
                [largura_util * 0.32, largura_util * 0.24, largura_util * 0.44],
                estilos_par,
            )
        )

        story.extend(
            self._secao_tabela(
                txt["sec_07"] + " / " + txt["sec_08"],
                [txt["col_dimensao"], txt["col_status"], txt["diretriz_tecnica"]],
                [
                    [txt["sec_07"], txt["status_avaliado"], txt["dir_07"]],
                    [txt["sec_08"], txt["status_monitorado"], txt["dir_08"]],
                ],
                [largura_util * 0.34, largura_util * 0.18, largura_util * 0.48],
                estilos_par,
            )
        )

        story.extend(
            self._secao_tabela(
                txt["sec_09"] + " / " + txt["sec_10"],
                [txt["col_governanca"], txt["col_deliberacao"]],
                [
                    [txt["sec_09"], txt["delib_09"]],
                    [txt["sec_10"], txt["delib_10"]],
                ],
                [largura_util * 0.34, largura_util * 0.66],
                estilos_par,
            )
        )

        story.append(PageBreak())
        story.append(Spacer(1, 5.0 * mm))
        story.append(Paragraph(self._s(txt["anexo_titulo"]), estilos_par["titulo"]))
        story.extend(
            self._secao_tabela(
                txt["anexo_sub"],
                [txt["col_bloco"], txt["col_parecer"]],
                self._montar_anexo_1_a_10(telemetria_com_graficos),
                [largura_util * 0.28, largura_util * 0.72],
                estilos_par,
            )
        )

        story.extend(
            self._secoes_expansao_100x(
                telemetria=telemetria_com_graficos,
                largura_util=largura_util,
                estilos_par=estilos_par,
            )
        )

        story.extend(
            _elementos_graficos_tricologia_pdf(
                telemetria=telemetria_com_graficos,
                largura_util=largura_util * 0.90,
                lang=self.lang,
            )
        )

        idioma_canvas = self.lang
        hash_canvas = hash_sha256
        cor_wm_canvas = self.cor_marca_dagua

        class _CanvasAudit(SovereignSecureCanvas):
            def __init__(self, *c_args, **c_kwargs):
                super().__init__(*c_args, **c_kwargs)
                self._trico_lang = idioma_canvas
                self._trico_hash = hash_canvas
                self._trico_cor_wm = cor_wm_canvas

        doc.build(story, canvasmaker=_CanvasAudit)
        print(f"[TRICOLOGIA ENGINE] PDF gerado com sucesso em: {destino} [SHA-256: {hash_sha256}]")
        return str(destino)

    def gerar_dossie(
        self,
        caminho_salvamento: str = "03_Dossie_Tricologia_Avancada.pdf",
        lang: Optional[str] = None,
        *args,
        **kwargs,
    ) -> str:
        return self.gerar_pdf_tricologia_avancada(caminho_salvamento=caminho_salvamento, lang=lang)

    def gerar_pdf(
        self,
        caminho_salvamento: str = "03_Dossie_Tricologia_Avancada.pdf",
        lang: Optional[str] = None,
        *args,
        **kwargs,
    ) -> str:
        return self.gerar_pdf_tricologia_avancada(caminho_salvamento=caminho_salvamento, lang=lang)


if __name__ == "__main__":
    pasta_finais = Path(ROOT_DIR) / "pdfs_finais"
    pasta_finais.mkdir(parents=True, exist_ok=True)
    caminho_teste = pasta_finais / "03_Dossie_Tricologia_Avancada.pdf"

    motor = C2UltraAdvancedTrichologyEngine(
        ceo_name="Cliente Executivo",
        market_segment="Tecnologia, Inova├º├úo e Longevidade",
        net_worth_eur=4500000.0,
        lang="PT",
    )
    saida = motor.gerar_pdf_tricologia_avancada(str(caminho_teste))
    print(f"Gerador executado! Salvo em: {saida}")

# === INICIO QUEBRA MAXIMA TRICOLOGIA ULTRA (REPARAR_TRICOLOGIA_ULTRA_AVANCADA) ===
import re as _re_trico_ultra
from typing import List as _List_trico_ultra


def _quebrar_maximo_tricologia_ultra(
    texto: object,
    max_chars: int = 85,
    respiro_duplo: bool = True,
) -> str:
    """
    Fragmenta ao máximo textos densos de tricologia em blocos curtos com respiro
    visual para eliminar alertas de densidade textual e melhorar Visual/Espaco.
    """
    if texto is None:
        return ""
    raw = str(texto).strip()
    if not raw:
        return ""

    normalizado = _re_trico_ultra.sub(r"[ \t]+", " ", raw)

    segmentos = _re_trico_ultra.split(
        r"(?<=[.!?;:])\s+|\s+(?=[•\-–—|])\s*|,\s+(?=.{25,})",
        normalizado,
    )

    pedacos: _List_trico_ultra[str] = []
    for seg in segmentos:
        trecho = seg.strip()
        if not trecho:
            continue

        while len(trecho) > max_chars:
            corte = trecho.rfind(" ", 18, max_chars)
            if corte == -1:
                corte = max_chars
            parte = trecho[:corte].strip()
            if parte:
                pedacos.append(parte)
            trecho = trecho[corte:].strip()

        if trecho:
            pedacos.append(trecho)

    if not pedacos:
        return raw

    sep = "<br/><br/>" if respiro_duplo else "<br/>"
    return sep.join(pedacos)


# === FIM QUEBRA MAXIMA TRICOLOGIA ULTRA (REPARAR_TRICOLOGIA_ULTRA_AVANCADA) ===
