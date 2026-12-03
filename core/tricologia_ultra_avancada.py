# -*- coding: utf-8 -*-
"""
Motor unificado e auditável de Tricologia Avançada e Longevidade (TTC Global).
Compatível com SovereignSecureCanvas, C2UltraAdvancedTrichologyEngine e gerador_dossies_master.py.
"""

from __future__ import annotations

from datetime import datetime, timezone
import hashlib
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

PASTA_GRAFICOS_PADRAO = Path(ROOT_DIR) / "pdfs_finais" / "tricologia"

# Paleta executiva clara e minimalista para auditoria técnica
COR_PRIMARIA = colors.HexColor("#0F172A")      # Slate escuro para títulos e valores
COR_DESTAQUE = colors.HexColor("#046A38")    # Verde esmeralda sólido para destaques e cabeçalhos
COR_FUNDO_CLARO = colors.HexColor("#F4F7F5") # Cinza-esverdeado ultra-claro para cabeçalhos
COR_FUNDO_ALT = colors.HexColor("#F8FAFC")   # Zebra suave
COR_BORDA = colors.HexColor("#D1DBD5")       # Linha fina clara de acabamento
COR_TEXTO = colors.HexColor("#1E293B")       # Texto principal
COR_MUTED = colors.HexColor("#475569")       # Texto secundário
BRANCO = colors.white

_MAPA_EN_TRICO: List[tuple[str, str]] = [
    (r"\blongevidades\b", "longevities"),
    (r"\blongevidade\b", "longevity"),
    (r"\bhidrata[çc][ãa]o\b", "hydration"),
    (r"\bhidratacao\b", "hydration"),
    (r"\brefra[çc][ãa]o\b", "refraction"),
    (r"\brefracao\b", "refraction"),
    (r"\bancoragem\b", "anchoring"),
    (r"\bdiagn[óo]sticos\b", "assessments"),
    (r"\bdiagn[óo]stico\b", "assessment"),
    (r"\bproje[çc][ãa]o\b", "projection"),
    (r"\bproje[çc][õo]es\b", "projections"),
    (r"\brecomenda[çc][õo]es\b", "recommendations"),
    (r"\brecomenda[çc][ãa]o\b", "recommendation"),
    (r"\bcouro cabeludo\b", "scalp tissue"),
    (r"\bqueda capilar\b", "hair shedding"),
    (r"\bdensidade capilar\b", "follicular density"),
    (r"\bselamento de fios\b", "cuticle sealing"),
    (r"\bdensidade\b", "density"),
    (r"\bor[çc]amento\b", "budget"),
    (r"\bpatrim[ôo]nio\b", "equity"),
    (r"\brelat[óo]rio\b", "report"),
    (r"\bt[íi]tular\b", "holder"),
    (r"\bemiss[ãa]o\b", "issuance"),
    (r"\bcapilar\b", "hair"),
    (r"\bfios\b", "strands"),
    (r"\befl[úu]vio\b", "effluvium"),
    (r"\balopecia\b", "alopecia"),
    (r"\btecnologia\b", "technology"),
    (r"\binova[çc][ãa]o\b", "innovation"),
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
        "divisao": "THIERRY TECHNOLOGY CONCEPT GLOBAL • DIVISÃO DE TRICOLOGIA E LONGEVIDADE",
        "titulo": "Dossiê Técnico de Tricologia Avançada, Telemetria Capilar e Matriz de Longevidade",
        "subtitulo": "Relatório Estruturado para Auditoria Técnica, Conformidade e Governança",
        "emissao": "Emissão",
        "titular": "Titular / Cliente",
        "segmento": "Segmento",
        "horizonte": "Horizonte",
        "anos": "anos",
        "operador": "Operador",
        "patrimonio_ref": "Patrimônio Ref.",
        "sec_00": "00 // SUMÁRIO EXECUTIVO E ESCOPO TÉCNICO",
        "resumo_exec": (
            "Consolidação técnica de parâmetros ópticos, densidade folicular, projeção longitudinal, "
            "governança criptográfica SHA-256, matriz nutracêutica e análise de custo de inação (COA) "
            "para suporte decisório auditável."
        ),
        "escopo": "Escopo",
        "diretriz_tecnica": "Diretriz Técnica",
        "resumo_exec_lbl": "Resumo Executivo",
        "parametros_base": "Parâmetros Base",
        "sec_01": "01 // LINHA DO TEMPO: PROJEÇÃO FOLICULAR E ALOCAÇÃO",
        "col_horizonte": "Horizonte",
        "col_densidade": "Densidade Projetada",
        "col_cenario": "Cenário Técnico",
        "col_coa": "COA Estimado",
        "unidade_fios": "fios/cm²",
        "sec_02": "02 // ESPECTROMETRIA, TERMOGRAFIA ÓPTICA E CONDIÇÕES AMBIENTAIS",
        "col_indicador": "Indicador",
        "col_valor": "Valor",
        "col_obs": "Observação de Auditoria",
        "ind_refracao": "Índice de Refração (n)",
        "obs_refracao": "Leitura óptica padronizada",
        "ind_termo": "Termografia Perifolicular",
        "obs_termo": "Monitoramento térmico de superfície",
        "ind_hidra_anc": "Hidratação / Ancoragem",
        "obs_hidra_anc": "Equilíbrio de barreira e fixação",
        "ind_longevidade": "Longevidade Estrutural",
        "sec_03": "03 // GOVERNANÇA TÉCNICA E CADEIA DE CUSTÓDIA SHA-256",
        "col_controle": "Controle",
        "col_evidencia": "Evidência / Parâmetro",
        "hash_lbl": "Hash SHA-256",
        "custodia_lbl": "Cadeia de Custódia",
        "custodia_txt": "Registro determinístico de parâmetros, data/hora UTC e artefatos gráficos",
        "sec_04": "04 // MATRIZ NUTRACÊUTICA PERSONALIZADA",
        "col_eixo": "Eixo Nutracêutico",
        "col_prioridade": "Prioridade",
        "col_objetivo": "Objetivo Clínico",
        "nutra_1": "Fatores de Crescimento & Peptídeos",
        "prio_alta": "Alta",
        "obj_1": "Suporte à fase anágena e vitalidade folicular",
        "nutra_2": "Precursores Celulares (NAD+/NMN)",
        "prio_ativa": "Ativa",
        "obj_2": "Suporte metabólico e resiliência oxidativa",
        "nutra_3": "Modulação Enzimática & Barreira",
        "prio_continua": "Contínua",
        "obj_3": "Proteção contra miniaturização progressiva",
        "sec_05": "05 // ENGENHARIA DE ALOCAÇÃO E MÓDULOS DO ECOSSISTEMA",
        "col_modulo": "Módulo",
        "col_alocacao": "Alocação Referencial",
        "col_finalidade": "Finalidade",
        "mod_1": "Módulo I — Diagnóstico e Estabilização",
        "fin_1": "Baseline óptico e protocolo inicial",
        "mod_2": "Módulo II — Blindagem e Manutenção",
        "fin_2": "Acompanhamento evolutivo e ajustes",
        "mod_3": "Módulo III — Governança Contínua",
        "fin_3": "Auditoria periódica e consolidação de dados",
        "sec_06": "06 // DEPRECIAÇÃO REPUTACIONAL E CUSTO DE INAÇÃO (COA)",
        "col_metrica": "Métrica Financeira",
        "col_interpretacao": "Interpretação",
        "coa_lbl": "Custo de Inação (COA)",
        "coa_txt": "Impacto estimado por postergação de protocolo",
        "estresse_lbl": "Fator de Estresse Biológico",
        "estresse_txt": "Multiplicador aplicado ao cenário base",
        "sec_07": "07 // AVALIAÇÃO BIOMÉTRICA E RISCO DE INTERVENÇÃO",
        "sec_08": "08 // EQUILÍBRIO HÍDRICO, ACIDEZ CELULAR E BIOCRONOLOGIA",
        "col_dimensao": "Dimensão",
        "col_status": "Status",
        "status_avaliado": "Avaliado",
        "dir_07": "Priorizar condutas conservadoras e mensuráveis antes de intervenções invasivas",
        "status_monitorado": "Monitorado",
        "dir_08": "Controle de umidade, pH/acidez de superfície e janela circadiana",
        "sec_09": "09 // GATEWAY DE CONFORMIDADE E SALVAGUARDA",
        "sec_10": "10 // DIRETRIZ EXECUTIVA DE CONTINUIDADE E APROVAÇÃO",
        "col_governanca": "Governança",
        "col_deliberacao": "Deliberação",
        "delib_09": "Validação de integridade documental e conformidade de registro habilitada",
        "delib_10": "Aprovação do plano de acompanhamento e emissão de dossiê consolidado",
        "anexo_titulo": "SEÇÃO II // ANEXO DE INTELIGÊNCIA DINÂMICA, PROTOCOLOS E GRÁFICOS EMBUTIDOS",
        "anexo_sub": "PARÂMETRO / ANEXO TÉCNICO",
        "col_bloco": "Bloco",
        "col_parecer": "Parecer Consolidado",
        "status_homologado": "HOMOLOGADO",
        "anexo_b1": "1. Diagnóstico Estrutural",
        "anexo_p1": "Parâmetros de densidade e miniaturização consolidados para acompanhamento.",
        "anexo_b2": "2. Análise Dérmica e Ambiental",
        "anexo_p2": "Leituras térmicas e ambientais vinculadas ao protocolo de execução.",
        "anexo_b3": "3. Projeção Temporal",
        "anexo_p3": "Curva evolutiva e marcos de revisão definidos para o horizonte selecionado.",
        "graficos_titulo": "05 // EVIDÊNCIAS GRÁFICAS EMBUTIDAS (RADAR, CURVA E NUTRACÊUTICA)",
        "g_radar": "Figura 1 — Índice Multidimensional / Radar Capilar",
        "sintese_radar": (
            "<b>Síntese de Telemetria:</b> Os vetores de ancoragem e nutrição apresentam estabilidade "
            "estrutural acima da linha base, enquanto hidratação e longevidade indicam margem de "
            "otimização progressiva conforme o protocolo ativo antes da transição para a curva longitudinal."
        ),
        "vet_col_eixo": "Eixo Biométrico",
        "vet_col_atual": "Score Atual",
        "vet_col_meta": "Meta Alvo",
        "vet_col_parecer": "Status / Parecer Técnico",
        "vet_anc": "Ancoragem",
        "vet_anc_obs": "Estabilidade estrutural preservada",
        "vet_hid": "Hidratação",
        "vet_hid_obs": "Margem ativa para reposição celular",
        "vet_ref": "Refração",
        "vet_ref_obs": "Índice óptico dentro do padrão ideal",
        "vet_lon": "Longevidade",
        "vet_lon_obs": "Eixo prioritário do protocolo contínuo",
        "g_curva": "Figura 2 — Projeção Longitudinal / Curva Folicular",
        "g_nutra": "Figura 3 — Matriz Nutracêutica e Suporte Folicular",
        "rodape_esq": "TTC Global • Relatório Auditável de Tricologia e Longevidade",
        "pagina_lbl": "Página",
        "badge_topo": "IDIOMA: PT • AUDITORIA ATIVA",
        "marca_titulo": "THIERRY TECHNOLOGY CONCEPT GLOBAL",
        "marca_subtitulo": "• ANÁLISE DE LIDERANÇA FACIAL E ELITE TIER-1 •",
    },
    "EN": {
        "divisao": "THIERRY TECHNOLOGY CONCEPT GLOBAL • TRICHOLOGY & WELLNESS DIVISION",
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
        "sec_01": "01 // TIMELINE: FOLLICULAR CURVE & ALLOCATION",
        "col_horizonte": "Horizon",
        "col_densidade": "Projected Density",
        "col_cenario": "Technical Scenario",
        "col_coa": "Estimated COA",
        "unidade_fios": "strands/cm²",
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
        "mod_1": "Module I — Assessment & Stabilization",
        "fin_1": "Optical baseline and initial protocol",
        "mod_2": "Module II — Shielding & Maintenance",
        "fin_2": "Progressive tracking and adjustments",
        "mod_3": "Module III — Continuous Governance",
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
        "anexo_titulo": "SECTION II // DYNAMIC INTELLIGENCE ANNEX, PROTOCOLS & EMBEDDED CHARTS",
        "anexo_sub": "PARAMETER / TECHNICAL ANNEX",
        "col_bloco": "Block",
        "col_parecer": "Consolidated Opinion",
        "status_homologado": "APPROVED",
        "anexo_b1": "1. Structural Assessment",
        "anexo_p1": "Density and miniaturization parameters consolidated for follow-up.",
        "anexo_b2": "2. Dermal & Environmental Analysis",
        "anexo_p2": "Thermal and environmental readings linked to execution protocol.",
        "anexo_b3": "3. Temporal Curve",
        "anexo_p3": "Evolutionary curve and review milestones set for selected horizon.",
        "graficos_titulo": "05 // EMBEDDED VISUAL EVIDENCE (RADAR, CURVE & NUTRACEUTICAL)",
        "g_radar": "Figure 1 — Multidimensional Index / Follicular Radar",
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
        "g_curva": "Figure 2 — Longitudinal Curve / Follicular Curve",
        "g_nutra": "Figure 3 — Nutraceutical Matrix & Follicular Support",
        "rodape_esq": "TTC Global • Auditable Trichology & Vitality Dossier",
        "pagina_lbl": "Page",
        "badge_topo": "LANG: EN • AUDIT ACTIVE",
        "marca_titulo": "THIERRY TECHNOLOGY CONCEPT GLOBAL",
        "marca_subtitulo": "• FACIAL LEADERSHIP ANALYSIS & TIER-1 ELITE •",
    },
}


def _ttc_extrair_numero(valor: Any, padrao: float = 0.0) -> float:
    if valor is None or isinstance(valor, bool):
        return padrao
    if isinstance(valor, (int, float)):
        return float(valor)
    texto = str(valor).strip()
    if not texto:
        return padrao
    limpo = re.sub(r"[^\d,.-]", "", texto)
    if "," in limpo and "." in limpo:
        limpo = limpo.replace(".", "").replace(",", ".")
    elif "," in limpo:
        limpo = limpo.replace(",", ".")
    try:
        return float(limpo)
    except ValueError:
        return padrao


def _ttc_buscar_numero(d: Optional[Dict[str, Any]], chaves: List[str], padrao: float = 0.0) -> float:
    if not isinstance(d, dict):
        return padrao
    for chave in chaves:
        if chave in d and d[chave] is not None:
            return _ttc_extrair_numero(d[chave], padrao)
    return padrao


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
        return gerar_pacote_tricologia(
            pasta_saida=destino,
            radar=radar,
            horizontes=horizontes,
            curva=curva,
            nutraceutica=nutraceutica,
            lang=lang,
        )
    except TypeError:
        return gerar_pacote_tricologia(
            pasta_saida=destino,
            radar=radar,
            horizontes=horizontes,
            curva=curva,
            nutraceutica=nutraceutica,
        )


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
        radar = {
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
    horizontes = list(dados.get("horizontes") or ["M0", "M3", "M6", "M9"])
    curva = [_ttc_extrair_numero(v, 115.0) for v in (dados.get("curva") or [124.0, 119.5, 115.0, 112.0])]
    nutraceutica = dados.get("nutraceutica") if isinstance(dados.get("nutraceutica"), dict) else None

    gerados = _chamar_gerador_graficos_com_idioma(
        destino=destino,
        radar=radar,
        horizontes=horizontes,
        curva=curva,
        nutraceutica=nutraceutica,
        lang=idioma,
    )
    return {k: str(v) for k, v in gerados.items()}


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
    """Distribui Figura 1 + síntese + tabela de vetores após o Anexo e Figuras 2 e 3 na folha seguinte."""
    idioma = "EN" if str(lang).upper() == "EN" else "PT"
    txt = TEXTOS_IDIOMA[idioma]
    dados = telemetria if isinstance(telemetria, dict) else {}
    elementos: List[Flowable] = []

    estilos = getSampleStyleSheet()
    estilo_sec = ParagraphStyle(
        "SecGraficosTrico", parent=estilos["Heading2"], fontName="Helvetica-Bold",
        fontSize=9.4, leading=12.0, textColor=COR_DESTAQUE, spaceBefore=2.5, spaceAfter=2.5, keepWithNext=True,
    )
    estilo_leg = ParagraphStyle(
        "LegGraficosTrico", parent=estilos["Normal"], fontName="Helvetica-Bold",
        fontSize=7.8, leading=10.0, textColor=COR_MUTED, spaceBefore=1.5, spaceAfter=1.5, keepWithNext=True,
    )
    estilo_sintese = ParagraphStyle(
        "SinteseRadarTrico", parent=estilos["Normal"], fontName="Helvetica",
        fontSize=7.8, leading=10.4, textColor=COR_TEXTO, spaceBefore=2.0, spaceAfter=2.5,
    )
    estilo_cab_vet = ParagraphStyle(
        "CabVetoresTrico", parent=estilos["Normal"], fontName="Helvetica-Bold",
        fontSize=7.5, leading=9.4, textColor=COR_DESTAQUE,
    )
    estilo_cel_vet = ParagraphStyle(
        "CelVetoresTrico", parent=estilos["Normal"], fontName="Helvetica",
        fontSize=7.5, leading=9.6, textColor=COR_TEXTO,
    )

    try:
        caminhos = _garantir_pngs_tricologia(dados, lang=idioma)
    except Exception as exc:
        elementos.append(Paragraph(_sanitizar_trico(f"{exc}", idioma), estilo_leg))
        return elementos

    elementos.append(Spacer(1, 2.0 * mm))
    elementos.append(Paragraph(_sanitizar_trico(txt["graficos_titulo"], idioma), estilo_sec))

    caminho_radar = caminhos.get("radar")
    if caminho_radar and Path(caminho_radar).is_file():
        img_radar = RLImage(str(caminho_radar), width=largura_util * 0.78, height=largura_util * 0.27)
        img_radar.hAlign = "CENTER"
        elementos.append(Paragraph(_sanitizar_trico(txt["g_radar"], idioma), estilo_leg))
        elementos.append(img_radar)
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
        ("TOPPADDING", (0, 0), (-1, -1), 3.0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.0),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]))
    elementos.append(tab_vet)
    elementos.append(PageBreak())

    for chave, legenda in [("curva", txt["g_curva"]), ("nutraceutica", txt["g_nutra"])]:
        caminho = caminhos.get(chave)
        if caminho and Path(caminho).is_file():
            img = RLImage(str(caminho), width=largura_util, height=largura_util * 0.37)
            img.hAlign = "CENTER"
            elementos.append(Paragraph(_sanitizar_trico(legenda, idioma), estilo_leg))
            elementos.append(img)
            elementos.append(Spacer(1, 4.0 * mm))

    return elementos


class SovereignSecureCanvas(canvas.Canvas):
    """Canvas com marca d'água em 3 faixas, cabeçalho/rodapé executivos e numeração de páginas."""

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

        # Marca d'água em 3 faixas diagonais (77%, 50% e 23% da altura, 35°)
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

        # Cabeçalho
        self.setStrokeColor(COR_BORDA)
        self.setLineWidth(0.6)
        self.line(margem, altura - 12 * mm, largura - margem, altura - 12 * mm)

        self.setFont("Helvetica-Bold", 7.5)
        self.setFillColor(COR_PRIMARIA)
        self.drawString(margem, altura - 10 * mm, _sanitizar_trico(txt["divisao"], idioma))

        self.setFont("Helvetica", 7.5)
        self.setFillColor(COR_MUTED)
        self.drawRightString(largura - margem, altura - 10 * mm, _sanitizar_trico(txt["badge_topo"], idioma))

        # Rodapé
        self.line(margem, 12 * mm, largura - margem, 12 * mm)
        self.setFont("Helvetica", 7.5)
        self.setFillColor(COR_MUTED)
        self.drawString(
            margem,
            8 * mm,
            _sanitizar_trico(f"{txt['rodape_esq']} • Hash: {self._trico_hash[:16]}...", idioma),
        )
        self.drawRightString(
            largura - margem,
            8 * mm,
            _sanitizar_trico(f"{txt['pagina_lbl']} {pagina_atual} / {total_paginas}", idioma),
        )
        self.restoreState()


class C2UltraAdvancedTrichologyEngine:
    """Motor consolidado de análise capilar, projeção longitudinal e geração de PDF auditável."""

    def __init__(
        self,
        ceo_name: str = "Titular Executivo",
        company_name: str = "Thierry Technology Concept Global",
        market_segment: str = "Tecnologia, Inovação e Longevidade",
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
            return f"€ {valor:,.2f}"
        formatado = f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        return f"€ {formatado}"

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

        dados = {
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
        self.telemetria = dados
        return dados

    def _calcular_linha_tempo_medo(self) -> List[List[str]]:
        txt = TEXTOS_IDIOMA[self.lang]
        d0 = self.densidade_fios_estimada
        coa_base = self.net_worth_eur * 0.0015
        unid = self._s(txt["unidade_fios"])
        if self.lang == "EN":
            return [
                ["M+06", f"{d0 * 0.97:.1f} {unid}", "Initial Drift", self.formatar_moeda_eur(coa_base * 0.5)],
                ["M+12", f"{d0 * 0.93:.1f} {unid}", "Progressive Miniaturization", self.formatar_moeda_eur(coa_base * 1.0)],
                ["M+24", f"{d0 * 0.86:.1f} {unid}", "Structural Compression", self.formatar_moeda_eur(coa_base * 1.8)],
                ["M+36", f"{d0 * 0.79:.1f} {unid}", "Critical Intervention Threshold", self.formatar_moeda_eur(coa_base * 2.6)],
            ]
        return [
            ["M+06", f"{d0 * 0.97:.1f} {unid}", "Deriva Inicial", self.formatar_moeda_eur(coa_base * 0.5)],
            ["M+12", f"{d0 * 0.93:.1f} {unid}", "Miniaturização Progressiva", self.formatar_moeda_eur(coa_base * 1.0)],
            ["M+24", f"{d0 * 0.86:.1f} {unid}", "Compressão Estrutural", self.formatar_moeda_eur(coa_base * 1.8)],
            ["M+36", f"{d0 * 0.79:.1f} {unid}", "Limiar Crítico de Intervenção", self.formatar_moeda_eur(coa_base * 2.6)],
        ]

    def _estilo_tabela_limpa(self, tem_cabecalho: bool = True) -> TableStyle:
        comandos = [
            ("GRID", (0, 0), (-1, -1), 0.5, COR_BORDA),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("TOPPADDING", (0, 0), (-1, -1), 4.0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4.0),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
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
            Spacer(1, 3.2 * mm),
        ]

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
            topMargin=16 * mm,
            bottomMargin=16 * mm,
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
                leading=17,
                textColor=COR_PRIMARIA,
                spaceAfter=2.5,
            ),
            "sub": ParagraphStyle(
                "SubDossie",
                parent=base_styles["Normal"],
                fontName="Helvetica",
                fontSize=8.8,
                leading=11.5,
                textColor=COR_DESTAQUE,
                spaceAfter=4,
            ),
            "sec": ParagraphStyle(
                "SecaoDossie",
                parent=base_styles["Heading2"],
                fontName="Helvetica-Bold",
                fontSize=9.2,
                leading=12.0,
                textColor=COR_PRIMARIA,
                spaceBefore=1.5,
                spaceAfter=2.5,
                keepWithNext=True,
            ),
            "cab": ParagraphStyle(
                "CabTabela",
                parent=base_styles["Normal"],
                fontName="Helvetica-Bold",
                fontSize=7.8,
                leading=9.8,
                textColor=COR_DESTAQUE,
            ),
            "cel": ParagraphStyle(
                "CelTabela",
                parent=base_styles["Normal"],
                fontName="Helvetica",
                fontSize=7.8,
                leading=10.0,
                textColor=COR_TEXTO,
            ),
        }

        story: List[Flowable] = [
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
        story.extend([meta_tab, Spacer(1, 3.0 * mm)])

        unid_fios = self._s(txt["unidade_fios"])
        if self.lang == "EN":
            params_base_txt = (
                f"Density: {self.densidade_fios_estimada:.1f} {unid_fios} | "
                f"Miniaturization: {self.miniaturizacao_pct:.1f}% | "
                f"Humidity: {self.umidade_ar_pct:.1f}% | Temp.: {self.temp_externa_c:.1f}°C"
            )
        else:
            params_base_txt = (
                f"Densidade: {self.densidade_fios_estimada:.1f} {unid_fios} | "
                f"Miniaturização: {self.miniaturizacao_pct:.1f}% | "
                f"Umidade: {self.umidade_ar_pct:.1f}% | Temp.: {self.temp_externa_c:.1f}°C"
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
                [largura_util * 0.15, largura_util * 0.23, largura_util * 0.37, largura_util * 0.25],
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
                    [txt["ind_termo"], f"{bio.get('termografia_perifolicular_c', 34.0)} °C", txt["obs_termo"]],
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

        # Fluxo contínuo: preenche o restante da folha sem deixar metade em branco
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
        story.append(Paragraph(self._s(txt["anexo_titulo"]), estilos_par["titulo"]))
        story.extend(
            self._secao_tabela(
                txt["anexo_sub"],
                [txt["col_bloco"], txt["col_status"], txt["col_parecer"]],
                [
                    [txt["anexo_b1"], txt["status_homologado"], txt["anexo_p1"]],
                    [txt["anexo_b2"], txt["status_homologado"], txt["anexo_p2"]],
                    [txt["anexo_b3"], txt["status_homologado"], txt["anexo_p3"]],
                ],
                [largura_util * 0.28, largura_util * 0.20, largura_util * 0.52],
                estilos_par,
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
        market_segment="Tecnologia, Inovação e Longevidade",
        net_worth_eur=4500000.0,
        lang="PT",
    )
    saida = motor.gerar_pdf_tricologia_avancada(str(caminho_teste))
    print(f"Gerador executado! Salvo em: {saida}")