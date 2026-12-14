# -*- coding: utf-8 -*-

"""

Motor unificado e auditavel de Tricologia Avancada e Longevity (TTC Global).

Compativel com SovereignSecureCanvas, C2UltraAdvancedTrichologyEngine e gerador_dossies_master.py.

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



# Paleta executiva clara e minimalista para auditoria tecnica

COR_PRIMARIA = colors.HexColor("#0F172A")      # Slate escuro para titulos e valores

COR_DESTAQUE = colors.HexColor("#046A38")    # Verde esmeralda solido para destaques e cabecalhos

COR_FUNDO_CLARO = colors.HexColor("#F4F7F5") # Cinza-esverdeado ultra-claro para cabecalhos

COR_FUNDO_ALT = colors.HexColor("#F8FAFC")   # Zebra suave

COR_BORDA = colors.HexColor("#D1DBD5")       # Linha fina clara de acabamento

COR_TEXTO = colors.HexColor("#1E293B")       # Texto principal

COR_MUTED = colors.HexColor("#475569")       # Texto secund├irio

BRANCO = colors.white



_MAPA_EN_TRICO: List[tuple[str, str]] = [

    (r"\blongevidades\b", "longevities"),

    (r"\blongevidade\b", "longevity"),

    (r"\bhidrata[cc][aa]o\b", "hydration"),

    (r"\bhidratacao\b", "hydration"),

    (r"\brefra[cc][aa]o\b", "refraction"),

    (r"\brefracao\b", "refraction"),

    (r"\bancoragem\b", "anchoring"),

    (r"\bd[ee]rmica\b", "dermal"),

    (r"\bdermica\b", "dermal"),

    (r"\bd[ee]rmico\b", "dermal"),

    (r"\bdermico\b", "dermal"),

    (r"\breten[cc][aa]o\b", "retention"),

    (r"\bretencao\b", "retention"),

    (r"\bselamento em ph [├ia]cido\b", "acid pH sealing"),

    (r"\bselamento\b", "sealing"),

    (r"\bperfus[aa]o\b", "perfusion"),

    (r"\bperfusao\b", "perfusion"),

    (r"\bdiagn[oo]sticos\b", "assessments"),

    (r"\bdiagn[oo]stico\b", "assessment"),

    (r"\bproje[cc][aa]o\b", "projection"),

    (r"\bproje[cc][Ao]es\b", "projections"),

    (r"\brecomenda[cc][Ao]es\b", "recommendations"),

    (r"\brecomenda[cc][aa]o\b", "recommendation"),

    (r"\bcouro cabeludo\b", "scalp tissue"),

    (r"\bqueda hair\b", "hair shedding"),

    (r"\bdensidade hair\b", "follicular density"),

    (r"\bselamento de strands\b", "cuticle sealing"),

    (r"\bdensidade\b", "density"),

    (r"\bor[cc]amento\b", "budget"),

    (r"\bpatrim[oo]nio\b", "equity"),

    (r"\brelat[oo]rio\b", "report"),

    (r"\bt[ii]tular\b", "holder"),

    (r"\bemiss[aa]o\b", "issuance"),

    (r"\bcapilar\b", "hair"),

    (r"\bfios\b", "strands"),

    (r"\befl[uu]vio\b", "effluvium"),

    (r"\balopecia\b", "alopecia"),

    (r"\btecnologia\b", "technology"),

    (r"\binova[cc][aa]o\b", "innovation"),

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

        "divisao": "THIERRY TECHNOLOGY CONCEPT GLOBAL - DIVISAO DE TRICOLOGIA E LONGEVITY",

        "titulo": "Dossie Tecnico de Tricologia Avancada, Telemetria Hair e Matriz de Longevity",

        "subtitulo": "Report Estruturado para Auditoria Tecnica, Conformidade e Governanca",

        "issuance": "Issuance",

        "holder": "Holder / Cliente",

        "segmento": "Segmento",

        "horizonte": "Horizonte",

        "anos": "anos",

        "operador": "Operador",

        "patrimonio_ref": "Patrimonio Ref.",

        "sec_00": "00 // SUMARIO EXECUTIVO E ESCOPO TECNICO",

        "resumo_exec": (

            "Consolidacao tecnica de parametros opticos, density folicular, projection longitudinal, "

            "governanca criptografica SHA-256, matriz nutraceutica e analysis de custo de inacao (COA) "

            "para suporte decisorio auditavel."

        ),

        "escopo": "Escopo",

        "diretriz_tecnica": "Diretriz Tecnica",

        "resumo_exec_lbl": "Resumo Executivo",

        "parametros_base": "Parametros Base",

        "sec_01": "01 // TABELA EVOLUTIVA DO CLIENTE: PROJECTION FOLICULAR E COA",

        "col_horizonte": "Horizonte",

        "col_densidade": "Density / Score",

        "col_cenario": "Cenario Tecnico",

        "col_coa": "COA Estimado",

        "unidade_fios": "strands/cm2",

        "sec_02": "02 // ESPECTROMETRIA, TERMOGRAFIA OPTICA E CONDICOES AMBIENTAIS",

        "col_indicador": "Indicador",

        "col_valor": "Valor",

        "col_obs": "Observacao de Auditoria",

        "ind_refracao": "Indice de Refracao (n)",

        "obs_refracao": "Leitura optica padronizada",

        "ind_termo": "Termografia Perifolicular",

        "obs_termo": "Monitoramento termico de superficie",

        "ind_hidra_anc": "Hydration / Ancoragem",

        "obs_hidra_anc": "Equilibrio de barreira e fixacao",

        "ind_longevidade": "Longevity Estrutural",

        "sec_03": "03 // GOVERNANCA TECNICA E CADEIA DE CUSTODIA SHA-256",

        "col_controle": "Controle",

        "col_evidencia": "Evidencia / Parametro",

        "hash_lbl": "Hash SHA-256",

        "custodia_lbl": "Cadeia de Custodia",

        "custodia_txt": "Registro deterministico de parametros, data/hora UTC e artefatos graficos",

        "sec_04": "04 // MATRIZ NUTRACEUTICA PERSONALIZADA",

        "col_eixo": "Eixo Nutraceutico",

        "col_prioridade": "Prioridade",

        "col_objetivo": "Objetivo Clinico",

        "nutra_1": "Fatores de Crescimento & Peptideos",

        "prio_alta": "Alta",

        "obj_1": "Suporte a fase anagena e vitalidade folicular",

        "nutra_2": "Precursores Celulares (NAD+/NMN)",

        "prio_ativa": "Ativa",

        "obj_2": "Suporte metabolico e resiliencia oxidativa",

        "nutra_3": "Modulacao Enzimatica & Barreira",

        "prio_continua": "Continua",

        "obj_3": "Protecao contra miniaturizacao progressiva",

        "sec_05": "05 // ENGENHARIA DE ALOCACAO E MODULOS DO ECOSSISTEMA",

        "col_modulo": "Modulo",

        "col_alocacao": "Alocacao Referencial",

        "col_finalidade": "Finalidade",

        "mod_1": "Modulo I - Assessment e Estabilizacao",

        "fin_1": "Baseline optico e protocolo inicial",

        "mod_2": "Modulo II - Blindagem e Manutencao",

        "fin_2": "Acompanhamento evolutivo e ajustes",

        "mod_3": "Modulo III - Governanca Continua",

        "fin_3": "Auditoria periodica e consolidacao de dados",

        "sec_06": "06 // DEPRECIACAO REPUTACIONAL E CUSTO DE INACAO (COA)",

        "col_metrica": "Metrica Financeira",

        "col_interpretacao": "Interpretacao",

        "coa_lbl": "Custo de Inacao (COA)",

        "coa_txt": "Impacto estimado por postergacao de protocolo",

        "estresse_lbl": "Fator de Estresse Biologico",

        "estresse_txt": "Multiplicador aplicado ao cenario base",

        "sec_07": "07 // EVALUATION BIOMETRICA E RISCO DE INTERVENCAO",

        "sec_08": "08 // EQUILIBRIO HIDRICO, ACIDEZ CELULAR E BIOCRONOLOGIA",

        "col_dimensao": "Dimensao",

        "col_status": "Status",

        "status_avaliado": "Avaliado",

        "dir_07": "Priorizar condutas conservadoras e mensuraveis antes de intervencAes invasivas",

        "status_monitorado": "Monitorado",

        "dir_08": "Controle de umidade, pH/acidez de superficie e janela circadiana",

        "sec_09": "09 // GATEWAY DE CONFORMIDADE E SALVAGUARDA",

        "sec_10": "10 // DIRETRIZ EXECUTIVA DE CONTINUIDADE E APROVACAO",

        "col_governanca": "Governanca",

        "col_deliberacao": "Deliberacao",

        "delib_09": "Validacao de integridade documental e conformidade de registro habilitada",

        "delib_10": "Aprovacao do plano de acompanhamento e issuance de dossie consolidado",

        "anexo_titulo": "SECAO II // ANEXO DE INTELIGENCIA DINAMICA, PROTOCOLOS E EVIDENCIAS VISUAIS",

        "anexo_sub": "PARAMETRO / ANEXO TECNICO (1 A 10)",

        "col_bloco": "Bloco (1-10)",

        "col_parecer": "Parecer Tecnico Consolidado (1-10)",

        "status_homologado": "HOMOLOGADO",

        "graficos_titulo": "05 // EVIDENCIAS GRAFICAS (RADAR, CURVA E NUTRACEUTICA)",

        "g_radar": "Figura 1 - Indice Multidimensional / Radar Hair",

        "sintese_radar": (

            "<b>Sintese de Telemetria:</b> Os vetores de ancoragem e nutricao apresentam estabilidade "

            "estrutural acima da linha base, enquanto hydration e longevity indicam margem de "

            "otimizacao progressiva conforme o protocolo ativo antes da transicao para a curva longitudinal."

        ),

        "vet_col_eixo": "Eixo Biometrico",

        "vet_col_atual": "Score Atual",

        "vet_col_meta": "Meta Alvo",

        "vet_col_parecer": "Status / Parecer Tecnico",

        "vet_anc": "Ancoragem",

        "vet_anc_obs": "Estabilidade estrutural preservada",

        "vet_hid": "Hydration",

        "vet_hid_obs": "Margem ativa para reposicao celular",

        "vet_ref": "Refracao",

        "vet_ref_obs": "Indice optico dentro do padrao ideal",

        "vet_lon": "Longevity",

        "vet_lon_obs": "Eixo prioritario do protocolo continuo",

        "g_curva": "Figura 2 - Projection Longitudinal / Curva Folicular",

        "g_nutra": "Figura 3 - Matriz Nutraceutica e Suporte Folicular",

        "rodape_esq": "TTC Global - Report Auditavel de Tricologia e Longevity",

        "pagina_lbl": "Pagina",

        "badge_topo": "IDIOMA: PT - AUDITORIA ATIVA",

        "marca_titulo": "THIERRY TECHNOLOGY CONCEPT GLOBAL",

        "marca_subtitulo": "- ANALYSIS DE LIDERANCA FACIAL E ELITE TIER-1 -",

    },

    "EN": {

        "divisao": "THIERRY TECHNOLOGY CONCEPT GLOBAL - TRICHOLOGY & WELLNESS DIVISION",

        "titulo": "Advanced Trichology Technical Dossier, Follicular Telemetry & Vitality Matrix",

        "subtitulo": "Structured Dossier for Technical Audit, Compliance & Governance",

        "issuance": "Issued",

        "holder": "Client / Principal",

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

        "unidade_fios": "strands/cm2",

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

        "mod_1": "Module I - Assessment & Stabilization",

        "fin_1": "Optical baseline and initial protocol",

        "mod_2": "Module II - Shielding & Maintenance",

        "fin_2": "Progressive tracking and adjustments",

        "mod_3": "Module III - Continuous Governance",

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

        "col_bloco": "Block (1-10)",

        "col_parecer": "Consolidated Technical Opinion (1-10)",

        "status_homologado": "APPROVED",

        "graficos_titulo": "05 // VISUAL EVIDENCE (RADAR, CURVE & NUTRACEUTICAL)",

        "g_radar": "Figure 1 - Multidimensional Index / Follicular Radar",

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

        "g_curva": "Figure 2 - Longitudinal Curve / Follicular Curve",

        "g_nutra": "Figure 3 - Nutraceutical Matrix & Follicular Support",

        "rodape_esq": "TTC Global - Auditable Trichology & Vitality Dossier",

        "pagina_lbl": "Page",

        "badge_topo": "LANG: EN - AUDIT ACTIVE",

        "marca_titulo": "THIERRY TECHNOLOGY CONCEPT GLOBAL",

        "marca_subtitulo": "- FACIAL LEADERSHIP ANALYSIS & TIER-1 ELITE -",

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

    """Delega para o modulo de bio-gemeos quando disponivel; caso contrario usa fallback local."""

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

    """Extrai projecoes de 5, 10 e 15 anos via modulo de bio-gemeos ou fallback local."""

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



    base.setdefault("hydration", _ttc_buscar_numero(base, ["hydration", "hidratacao_pct"], 74.0))

    base.setdefault("refracao", _ttc_buscar_numero(base, ["refracao", "indice_refracao"], 82.0))

    base.setdefault("longevity", _ttc_buscar_numero(base, ["longevity", "indice_longevidade"], 68.0))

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

            "Hydration": _ttc_buscar_numero(dados, ["hydration"], 74.0),

            "Refraction": _ttc_buscar_numero(dados, ["refracao"], 82.0),

            "Vitality": _ttc_buscar_numero(dados, ["longevity"], 68.0),

            "Anchoring": _ttc_buscar_numero(dados, ["ancoragem"], 79.0),

        }

    else:

        radar = {

            "Hydration": _ttc_buscar_numero(dados, ["hydration"], 74.0),

            "Refracao": _ttc_buscar_numero(dados, ["refracao"], 82.0),

            "Longevity": _ttc_buscar_numero(dados, ["longevity"], 68.0),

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

        fontSize=7.8, leading=10.2, textColor=COR_DESTAQUE,

    )

    estilo_cel_vet = ParagraphStyle(

        "CelVetoresTrico", parent=estilos["Normal"], fontName="Helvetica",

        fontSize=7.8, leading=10.5, textColor=COR_TEXTO,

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

        ("vet_hid", "hydration", 74.0, "vet_hid_obs"),

        ("vet_ref", "refracao", 82.0, "vet_ref_obs"),

        ("vet_lon", "longevity", 68.0, "vet_lon_obs"),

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

    """Canvas com marca d'├igua em 3 faixas, cabecalho/rodape executivos e numeracao de p├iginas."""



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



        # Marca d'├igua em 3 faixas diagonais (77%, 50% e 23% da altura, 35o)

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



        # Cabecalho

        self.setStrokeColor(COR_BORDA)

        self.setLineWidth(0.6)

        self.line(margem, altura - 12 * mm, largura - margem, altura - 12 * mm)



        self.setFont("Helvetica-Bold", 7.5)

        self.setFillColor(COR_PRIMARIA)

        self.drawString(margem, altura - 10 * mm, _sanitizar_trico(txt["divisao"], idioma))



        self.setFont("Helvetica", 7.5)

        self.setFillColor(COR_MUTED)

        self.drawRightString(largura - margem, altura - 10 * mm, _sanitizar_trico(txt["badge_topo"], idioma))



        # Rodape

        self.line(margem, 12 * mm, largura - margem, 12 * mm)

        self.setFont("Helvetica", 7.5)

        self.setFillColor(COR_MUTED)

        self.drawString(

            margem,

            8 * mm,

            _sanitizar_trico(f"{txt['rodape_esq']} - Hash: {self._trico_hash[:16]}...", idioma),

        )

        self.drawRightString(

            largura - margem,

            8 * mm,

            _sanitizar_trico(f"{txt['pagina_lbl']} {pagina_atual} / {total_paginas}", idioma),

        )

        self.restoreState()





class C2UltraAdvancedTrichologyEngine:

    """Motor consolidado de analysis hair, projection longitudinal e geracao de PDF auditavel."""



    def __init__(

        self,

        ceo_name: str = "Holder Executivo",

        company_name: str = "Thierry Technology Concept Global",

        market_segment: str = "Tecnologia, Inovacao e Longevity",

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

            return f"EUR {valor:,.2f}"

        formatado = f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

        return f"EUR {formatado}"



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

            "hydration": max(35.0, min(98.0, round(100.0 - abs(65.0 - self.umidade_ar_pct) * 0.6, 1))),

            "refracao": 82.0,

            "longevity": max(40.0, min(96.0, round(86.0 - (self.miniaturizacao_pct * 0.6), 1))),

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

                float(dados.get("longevity") or 68.0),

                self.fator_estresse_biologico,

            ),

        )

        self.telemetria = dados

        return dados



    def _calcular_linha_tempo_medo(self) -> List[List[str]]:

        """Tabela evolutiva do cliente: horizontes de density, scores 5/10/15 anos e bio-gemeos reais."""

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

            _ttc_buscar_numero(self.telemetria, ["longevity"], 68.0),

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

                ["M+12", f"{d0 * 0.93:.1f} {unid}", "Miniaturizacao Progressiva", self.formatar_moeda_eur(coa_base * 1.0)],

                [

                    "5 Anos",

                    f"{d_5a:.1f} {unid} (Score: {proj_5_10_15['5_anos']:.1f})",

                    "Horizonte Estrutural de 5 Anos",

                    self.formatar_moeda_eur(coa_base * 3.0 * fator_est),

                ],

                [

                    "10 Anos",

                    f"{d_10a:.1f} {unid} (Score: {proj_5_10_15['10_anos']:.1f})",

                    "Horizonte de Longevity de 10 Anos",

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

                rotulo = f"{item.get('id', '')} {item.get('nome', '')}".strip() or ("Bio-Twin" if self.lang == "EN" else "Bio-Gemeo")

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

                    cenario_txt = f"{rotulo} - {impacto_bg} ({detalhe_anos})".strip()

                else:

                    cenario_txt = f"{rotulo} - {impacto_bg}".strip()

                linhas.append([

                    "Bio-Twin" if self.lang == "EN" else "Bio-Gemeo",

                    f"{score_bg:.1f}/100",

                    cenario_txt,

                    estado_bg,

                ])



        return linhas



    def _montar_anexo_1_a_10(self, telemetria: Dict[str, Any]) -> List[List[str]]:

        """Monta os 10 blocos detalhados do Anexo com leitura real e sintese de conduta."""

        d0 = self.densidade_fios_estimada

        mini = self.miniaturizacao_pct

        umid = self.umidade_ar_pct

        temp = self.temp_externa_c

        estresse = self.fator_estresse_biologico

        hidra = _ttc_buscar_numero(telemetria, ["hydration"], 74.0)

        anc = _ttc_buscar_numero(telemetria, ["ancoragem"], 79.0)

        ref = _ttc_buscar_numero(telemetria, ["refracao"], 82.0)

        long_score = _ttc_buscar_numero(telemetria, ["longevity"], 68.0)

        coa_val = _ttc_buscar_numero(telemetria, ["coa_eur"], self.net_worth_eur * 0.0018 * estresse)

        bio = telemetria.get("biometria") if isinstance(telemetria.get("biometria"), dict) else {}

        n_indice = bio.get("indice_refracao", 1.54)

        termo_c = bio.get("termografia_perifolicular_c", round(min(37.5, temp + 5.7), 1))

        proj_5_10_15 = _obter_projecoes_5_10_15_telemetria(telemetria, long_score, estresse)



        if self.lang == "EN":

            return [

                [

                    "1. Follicular Density & Curve",

                    f"Base density {d0:.1f} strands/cm2 ({self.horizon_years}y horizon). Actionable summary: monitor periodic density checkpoints to sustain structural retention.",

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

                    f"Surface temp {termo_c} oC vs. ambient {temp:.1f} oC. Actionable summary: control scalp thermal load and monitor microclimate exposure.",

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

                "1. Density Folicular e Curva",

                f"Density base de {d0:.1f} strands/cm2 (horizonte de {self.horizon_years} anos). Sintese pratica: acompanhar curvas periodicas para sustentar a retencao folicular.",

            ],

            [

                "2. Miniaturizacao e Calibre",

                f"Miniaturizacao em {mini:.1f}%. Sintese pratica: priorizar suporte folicular e anti-miniaturizacao para conter perda de calibre no longo prazo.",

            ],

            [

                "3. Ancoragem Folicular",

                f"Ancoragem em {anc:.0f} pts sob estresse {estresse:.2f}x. Sintese pratica: preservar firmeza da raiz e reduzir tracao mecanica ou sobrecarga.",

            ],

            [

                "4. Hydration e Barreira",

                f"Hydration em {hidra:.1f}% com umidade do ar em {umid:.1f}%. Sintese pratica: ajustar reposicao hidrica e protecao de barreira conforme o clima.",

            ],

            [

                "5. Espectrometria e Refracao",

                f"Score de refracao em {ref:.0f} pts (n={n_indice}). Sintese pratica: manter alinhamento cuticular e evitar agressoes termicas excessivas.",

            ],

            [

                "6. Termografia Perifolicular",

                f"Temperatura superficial em {termo_c} oC ante {temp:.1f} oC externos. Sintese pratica: controlar carga termica local e monitorar o microclima.",

            ],

            [

                "7. Longevity Estrutural",

                f"Longevity em {long_score:.1f} pts. Sintese pratica: sustentar manutencao continua em vez de acoes pontuais.",

            ],

            [

                "8. Projecoes de 5, 10 e 15 Anos",

                f"Projecoes: 5a {proj_5_10_15['5_anos']:.1f} | 10a {proj_5_10_15['10_anos']:.1f} | 15a {proj_5_10_15['15_anos']:.1f}. Sintese pratica: revisar marcos precocemente para conter deriva de longo prazo.",

            ],

            [

                "9. Matriz Nutraceutica",

                "Fatores de crescimento/peptideos, precursores NAD+/NMN e modulacao enzimatica/barreira. Sintese pratica: alinhar suplementacao ao acompanhamento clinico.",

            ],

            [

                "10. Custo de Inacao e Governanca",

                f"COA estimado em {self.formatar_moeda_eur(coa_val)} (estresse {estresse:.2f}x) com hash SHA-256. Sintese pratica: antecipar execucao para conter o COA e manter rastreabilidade.",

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

                leading=10.5,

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

                    Paragraph(self._s(f"<b>{txt['holder']}:</b> {self.ceo_name}"), estilos_par["cel"]),

                    Paragraph(self._s(f"<b>{txt['segmento']}:</b> {self.segment}"), estilos_par["cel"]),

                    Paragraph(self._s(f"<b>{txt['issuance']}:</b> {emissao_utc}"), estilos_par["cel"]),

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

                f"Humidity: {self.umidade_ar_pct:.1f}% | Temp.: {self.temp_externa_c:.1f}oC"

            )

        else:

            params_base_txt = (

                f"Density: {self.densidade_fios_estimada:.1f} {unid_fios} | "

                f"Miniaturizacao: {self.miniaturizacao_pct:.1f}% | "

                f"Umidade: {self.umidade_ar_pct:.1f}% | Temp.: {self.temp_externa_c:.1f}oC"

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

                    [txt["ind_termo"], f"{bio.get('termografia_perifolicular_c', 34.0)} oC", txt["obs_termo"]],

                    [

                        txt["ind_hidra_anc"],

                        f"{telemetria_com_graficos['hydration']}% / {telemetria_com_graficos['ancoragem']}%",

                        txt["obs_hidra_anc"],

                    ],

                    [txt["ind_longevidade"], f"{telemetria_com_graficos['longevity']}%", str(bio.get("status_optico", txt["status_homologado"]))],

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

        market_segment="Tecnologia, Inovacao e Longevity",

        net_worth_eur=4500000.0,

        lang="PT",

    )

    saida = motor.gerar_pdf_tricologia_avancada(str(caminho_teste))

    print(f"Gerador executado! Salvo em: {saida}")

# === TTC_INTEGRACAO_LIMBICO_VOZ_DIA_X_INICIO ===
def ttc_consolidar_limbico_voz_dia_x(
    memoria_instancia=None,
    dados_biometricos=None,
    idioma: str = "PT",
) -> dict:
    """
    Consolida estado limbico, tonus parassimpatico/vagal, tom de voz
    e Dia X / decisao estrategica para o motor de tricologia, com fallback seguro.
    """
    lang_up = (idioma or "PT").strip().upper()
    is_en = lang_up.startswith("EN")
    status_limbico = "MONITORED / BALANCED" if is_en else "MONITORADO / EQUILIBRADO"
    tonus_parassimpatico = "COHERENT / PARASYMPATHETIC ACTIVE" if is_en else "COERENTE / PARASSIMPATICO ATIVO"
    tom_voz = "NEUTRAL / UNRECORDED" if is_en else "NEUTRO / SEM LEITURA ATIVA"
    dia_x = "NEXT OPTIMAL WINDOW (48-72H)" if is_en else "PROXIMA JANELA OTIMA (48-72H)"
    decisao_estrategica = (
        "Progressive follicular stabilization with stress-modulated protocol."
        if is_en
        else "Estabilizacao folicular progressiva com protocolo ajustado ao estresse."
    )
    def _ler_mem(chave):
        if memoria_instancia is None:
            return None
        for metodo in ("obter_dados", "ler_dados", "get"):
            fn = getattr(memoria_instancia, metodo, None)
            if callable(fn):
                try:
                    val = fn(chave)
                    if val is not None:
                        return val
                except Exception:
                    pass
        if isinstance(memoria_instancia, dict):
            return memoria_instancia.get(chave)
        return None
    analise_olhar = _ler_mem("ANALISE_OCULAR_LIMBICA")
    if isinstance(analise_olhar, dict):
        status_limbico = (
            analise_olhar.get("status_limbico")
            or analise_olhar.get("estado_limbico")
            or status_limbico
        )
        tonus_parassimpatico = (
            analise_olhar.get("tonus_parassimpatico")
            or analise_olhar.get("tonus_vagal")
            or tonus_parassimpatico
        )
    motor_bio = _ler_mem("motor_biometrico_atual")
    if isinstance(motor_bio, dict):
        status_limbico = motor_bio.get("status_limbico") or status_limbico
        tonus_parassimpatico = (
            motor_bio.get("tonus_parassimpatico")
            or motor_bio.get("tonus_vagal")
            or tonus_parassimpatico
        )
        tom_voz = motor_bio.get("tom_voz") or motor_bio.get("TOM_VOZ") or tom_voz
        dia_x = (
            motor_bio.get("dia_x")
            or motor_bio.get("melhor_dia")
            or motor_bio.get("data_neurogenese")
            or dia_x
        )
        decisao_estrategica = (
            motor_bio.get("decisao_estrategica")
            or motor_bio.get("DECISAO_ESTRATEGICA")
            or decisao_estrategica
        )
    evento_voz = _ler_mem("voz_motor_ultimo_evento")
    if isinstance(evento_voz, dict):
        if evento_voz.get("desativado") or evento_voz.get("status") == "desativado":
            tom_voz = "VOICE ENGINE STANDBY (OPERATOR)" if is_en else "MOTOR DE VOZ EM ESPERA (OPERADOR)"
        else:
            tom_voz = evento_voz.get("tom_voz") or evento_voz.get("tom") or tom_voz
    if isinstance(dados_biometricos, dict):
        status_limbico = dados_biometricos.get("status_limbico") or status_limbico
        tonus_parassimpatico = (
            dados_biometricos.get("tonus_parassimpatico")
            or dados_biometricos.get("tonus_vagal")
            or tonus_parassimpatico
        )
        tom_voz = dados_biometricos.get("tom_voz") or dados_biometricos.get("TOM_VOZ") or tom_voz
        dados_fadiga = _ler_mem("dados_fadiga")
        if not isinstance(dados_fadiga, dict):
            operador_mem = (
                _ler_mem("nome_cliente")
                or _ler_mem("holder")
                or _ler_mem("operador_ativo")
            )
            if operador_mem:
                cand_hist = _ler_mem(f"historico_fadiga_{str(operador_mem).strip().upper()}")
                if isinstance(cand_hist, dict):
                    dados_fadiga = cand_hist
        dados_fadiga = dados_fadiga if isinstance(dados_fadiga, dict) else {}

        score_fadiga = dados_fadiga.get("score_fadiga")
        fator_circadiano = dados_fadiga.get("fator_circadiano")
        ritmo_circadiano = (
            dados_fadiga.get("ritmo_circadiano")
            or dados_fadiga.get("fase_circadiana")
            or dados_fadiga.get("janela_circadiana")
        )
        if not ritmo_circadiano and isinstance(fator_circadiano, (int, float)):
            if fator_circadiano >= 1.25:
                ritmo_circadiano = (
                    f"NOCTURNAL CRITICAL WINDOW ({fator_circadiano:.2f}x)"
                    if is_en
                    else f"JANELA CRITICA NOTURNA ({fator_circadiano:.2f}x)"
                )
            elif fator_circadiano >= 1.10:
                ritmo_circadiano = (
                    f"LATE AFTERNOON PEAK ({fator_circadiano:.2f}x)"
                    if is_en
                    else f"PICO FINAL DA TARDE ({fator_circadiano:.2f}x)"
                )
            elif fator_circadiano <= 0.90:
                ritmo_circadiano = (
                    f"MORNING HIGH PERFORMANCE ({fator_circadiano:.2f}x)"
                    if is_en
                    else f"ALTA PERFORMANCE MATINAL ({fator_circadiano:.2f}x)"
                )
            else:
                ritmo_circadiano = (
                    f"CIRCADIAN BASELINE ({fator_circadiano:.2f}x)"
                    if is_en
                    else f"PLATO CIRCADIANO BASE ({fator_circadiano:.2f}x)"
                )
        if isinstance(score_fadiga, (int, float)) and score_fadiga >= 65.0:
            decisao_estrategica = (
                f"High fatigue ({score_fadiga:.1f}%) with circadian modulation: prioritize autonomic recovery before critical decisions."
                if is_en
                else f"Fadiga elevada ({score_fadiga:.1f}%) com modulacao circadiana: priorizar recuperacao autonomica antes de decisoes criticas."
            )
            if not dados_fadiga.get("dia_x"):
                dia_x = (
                    "RECOVERY / RECALIBRATION WINDOW"
                    if is_en
                    else "JANELA DE RECUPERACAO / RECALIBRACAO"
                )
        elif isinstance(score_fadiga, (int, float)) and score_fadiga >= 35.0:
            decisao_estrategica = (
                f"Moderate fatigue ({score_fadiga:.1f}%) aligned with circadian rhythm: paced protocol without abrupt cutoff."
                if is_en
                else f"Fadiga moderada ({score_fadiga:.1f}%) alinhada ao ritmo circadiano: protocolo gradual sem corte abrupto."
            )
        dia_x = (
            dados_biometricos.get("dia_x")
            or dados_biometricos.get("melhor_dia")
            or dados_biometricos.get("data_neurogenese")
            or dia_x
        )
        decisao_estrategica = (
            dados_biometricos.get("decisao_estrategica")
            or dados_biometricos.get("DECISAO_ESTRATEGICA")
            or decisao_estrategica
        )
        return {
            "status_limbico": status_limbico,
            "tonus_parassimpatico": tonus_parassimpatico,
            "tom_voz": tom_voz,
            "dia_x": dia_x,
            "decisao_estrategica": decisao_estrategica,
            "score_fadiga": score_fadiga,
            "fator_circadiano": fator_circadiano,
            "ritmo_circadiano": ritmo_circadiano,
        }
# === TTC_INTEGRACAO_LIMBICO_VOZ_DIA_X_FIM ===
def ttc_bloco_sumario_executivo_lvx(engine_obj=None, lang="PT"):
    is_en = str(lang or getattr(engine_obj, "lang", "PT")).strip().upper().startswith("EN")
    tel = getattr(engine_obj, "telemetria", {}) if isinstance(getattr(engine_obj, "telemetria", None), dict) else {}
    dados = {}
    if "ttc_consolidar_limbico_voz_dia_x" in globals() and callable(globals()["ttc_consolidar_limbico_voz_dia_x"]):
        try:
            dados = globals()["ttc_consolidar_limbico_voz_dia_x"](getattr(engine_obj, "memoria", None), tel, "EN" if is_en else "PT")
        except Exception:
            dados = {}
    limbico = tel.get("status_limbico") or dados.get("status_limbico") or ("MONITORED" if is_en else "MONITORADO")
    vagal = tel.get("tonus_parassimpatico") or dados.get("tonus_parassimpatico") or ("COHERENT" if is_en else "COERENTE")
    voz = tel.get("tom_voz") or dados.get("tom_voz") or ("STANDBY" if is_en else "EM ESPERA")
    fadiga_val = tel.get("score_fadiga") if tel.get("score_fadiga") is not None else dados.get("score_fadiga")
    circ_val = tel.get("ritmo_circadiano") or dados.get("ritmo_circadiano") or ("CIRCADIAN ACTIVE" if is_en else "RITMO CIRCADIANO ATIVO")
    fadiga_txt = f"{float(fadiga_val):.1f}%" if isinstance(fadiga_val, (int, float)) else ("N/A" if is_en else "N/D")
    dia_x = tel.get("dia_x") or dados.get("dia_x") or ("OPTIMAL WINDOW (48-72H)" if is_en else "PROXIMA JANELA OTIMA (48-72H)")
    decisao = tel.get("decisao_estrategica") or dados.get("decisao_estrategica") or ("Follicular protocol aligned with telemetry." if is_en else "Protocolo folicular alinhado a telemetria.")
    titulo = "EXECUTIVE SUMMARY - LIMBIC, VAGAL, VOICE & CIRCADIAN" if is_en else "SUMARIO EXECUTIVO - LIMBICO, VAGAL, VOZ & CIRCADIANO"
    linhas = [f"Limbic: {limbico}", f"Vagal: {vagal}", f"Voice: {voz}", f"Fatigue: {fadiga_txt}", f"Circadian: {circ_val}", f"Dia X: {dia_x}", f"Decision: {decisao}"] if is_en else [f"Estado Limbico: {limbico}", f"Tonus Parassimpatico: {vagal}", f"Tom de Voz: {voz}", f"Fadiga: {fadiga_txt}", f"Ritmo Circadiano: {circ_val}", f"Dia X: {dia_x}", f"Decisao Estrategica: {decisao}"]
    payload = {"titulo": titulo, "linhas": linhas, "html": f"<b>{titulo}</b><br/>" + "<br/>".join(linhas), "texto": titulo + " | " + " | ".join(linhas)}
    return payload

def ttc_anexar_no_sumario_executivo(engine_obj, story_obj, lang="PT"):
    payload = ttc_bloco_sumario_executivo_lvx(engine_obj=engine_obj, lang=lang)
    if isinstance(story_obj, list):
        try:
            from reportlab.platypus import Paragraph, Spacer
            from reportlab.lib.styles import getSampleStyleSheet
            estilos = getSampleStyleSheet()
            story_obj.append(Spacer(1, 10))
            story_obj.append(Paragraph(payload["html"], estilos["BodyText"]))
            story_obj.append(Spacer(1, 10))
        except Exception:
            story_obj.append(payload["texto"])
    return payload

def _ttc_avaliar_parassimpatico_circadiano(raw_dados, lang="PT"):
    is_en = str(lang or "PT").strip().upper().startswith("EN")
    d = raw_dados if isinstance(raw_dados, dict) else {}

    par_raw = str(d.get("tonus_parassimpatico") or d.get("tonus_vagal") or "").strip()
    circ_raw = str(
        d.get("ritmo_circadiano")
        or d.get("fase_circadiana")
        or d.get("janela_circadiana")
        or d.get("fadiga")
        or d.get("fadiga_sensor")
        or ""
    ).strip()

    texto_base = f"{par_raw} {circ_raw}".upper()

    if any(k in texto_base for k in ("ALTA RECUPERACAO", "HIGH RECOVERY", "COERENTE", "COHERENT", "ALINHADO", "ALIGNED")):
        if any(k in texto_base for k in ("DESALINH", "MISALIGN", "FADIGA", "FATIGUE", "SOBRECARGA", "OVERLOAD")):
            if is_en:
                return (
                    "Parasympathetic active with circadian/fatigue friction: "
                    "wait for circadian alignment before key decisions rather than forcing an early cutoff."
                )
            return (
                "Parassimpático ativo com atrito circadiano/fadiga: "
                "aguardar alinhamento circadiano antes de decisões críticas em vez de forçar um dia fixo."
            )
        if is_en:
            return (
                "Parasympathetic coherent with aligned circadian phase: "
                "favorable autonomic-circadian window for decision-making without acute friction."
            )
        return (
            "Parassimpático coerente com fase circadiana alinhada: "
            "janela autonômica e circadiana favorável para decisão sem atrito agudo."
        )

    if any(k in texto_base for k in ("BAIXO", "LOW", "REDUZIDO", "SUPPRESSED", "TRANSICAO", "TRANSITION", "NOTURNO", "NOCTURNAL")):
        if is_en:
            return (
                "Reduced parasympathetic tone or circadian transition: "
                "prioritize autonomic recovery and circadian stabilization before major decisions."
            )
        return (
            "Tônus parassimpático reduzido ou transição circadiana: "
            "priorizar recuperação autonômica e estabilização circadiana antes de decisões relevantes."
        )

    if is_en:
        return (
            "Guided by parasympathetic tone and circadian rhythm: "
            "decision timing follows autonomic recovery and circadian phase rather than a fixed day."
        )
    return (
        "Orientado pelo tônus parassimpático e ritmo circadiano: "
        "o momento da decisão segue a recuperação autonômica e a fase circadiana, sem dia fixo."
    )


def _ttc_formatar_campos_sec00(raw_dados, lang="PT"):
    is_en = str(lang or "PT").strip().upper().startswith("EN")
    d = raw_dados if isinstance(raw_dados, dict) else {}

    lim_raw = str(d.get("status_limbico") or "").strip()
    par_raw = str(d.get("tonus_parassimpatico") or d.get("tonus_vagal") or "").strip()
    voz_raw = str(d.get("tom_voz") or "").strip()

    lim_u = lim_raw.upper()
    if not lim_raw or any(k in lim_u for k in ("MONITORED", "MONITORADO", "EQUILIBR", "BALANCED")):
        if is_en:
            lim_txt = (
                f"Balanced and monitored baseline ({lim_raw or 'Monitored / Balanced'}): "
                "limbic reactivity is within a regulated range for technical evaluation."
            )
        else:
            lim_txt = (
                f"Em equilíbrio e sob monitoramento ({lim_raw or 'Monitorado / Equilibrado'}): "
                "a reatividade límbica encontra-se dentro de uma faixa regulada para avaliação técnica."
            )
    else:
        lim_txt = (
            f"{lim_raw} - "
            f"{'limbic status recorded in current telemetry.' if is_en else 'estado límbico registrado na leitura atual do sistema.'}"
        )

    par_u = par_raw.upper()
    if not par_raw or any(k in par_u for k in ("COHERENT", "COERENTE", "PARASYMPATHETIC", "PARASSIMPATICO")):
        if is_en:
            par_txt = (
                f"Coherent vagal recovery ({par_raw or 'Coherent / Parasympathetic Active'}): "
                "parasympathetic response supports steady physiological adaptation."
            )
        else:
            par_txt = (
                f"Resposta vagal coerente ({par_raw or 'Coerente / Parassimpático Ativo'}): "
                "o tônus parassimpático favorece recuperação e estabilidade na leitura atual."
            )
    else:
        par_txt = (
            f"{par_raw} - "
            f"{'parasympathetic tone recorded in current session.' if is_en else 'tônus parassimpático registrado na sessão atual.'}"
        )

    voz_u = voz_raw.upper()
    if not voz_raw or any(k in voz_u for k in ("STANDBY", "ESPERA", "UNRECORDED", "SEM LEITURA", "NEUTRO")):
        if is_en:
            voz_txt = (
                f"No active voice capture ({voz_raw or 'Neutral / Standby'}): "
                "vocal telemetry is on standby without acoustic deviations detected."
            )
        else:
            voz_txt = (
                f"Sem captura vocal ativa ({voz_raw or 'Neutro / Em Espera'}): "
                "o módulo de voz está em espera, sem alteração acústica registrada."
            )
    else:
        voz_txt = (
            f"{voz_raw} - "
            f"{'vocal pattern recorded in current session.' if is_en else 'padrão vocal registrado na leitura atual.'}"
        )

    dia_txt = _ttc_avaliar_parassimpatico_circadiano(d, lang)
    return lim_txt, par_txt, voz_txt, dia_txt


def _ttc_linhas_extras_sec00(engine_obj, telemetria_dados, txt_map):
    lang_atual = getattr(engine_obj, "lang", getattr(engine_obj, "_trico_lang", "PT"))
    d = telemetria_dados if isinstance(telemetria_dados, dict) else {}
    consolidar = globals().get("ttc_consolidar_limbico_voz_dia_x")
    if callable(consolidar):
        try:
            d = consolidar(getattr(engine_obj, "memoria", None), d, lang_atual) or d
        except Exception:
            pass
    lim_txt, par_txt, voz_txt, dia_txt = _ttc_formatar_campos_sec00(d, lang_atual)
    t = txt_map if isinstance(txt_map, dict) else {}
    return [
        [t.get("limbico_lbl", "Estado Límbico"), lim_txt],
        [t.get("parassimpatico_lbl", "Tônus Parassimpático"), par_txt],
        [t.get("tom_voz_lbl", "Tom de Voz"), voz_txt],
        [t.get("dia_x_lbl", "Dia X (Decisão)"), dia_txt],
    ]
