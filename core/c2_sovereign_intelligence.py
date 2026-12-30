import re
# -*- coding: utf-8 -*-
import datetime, hashlib, json, os, re, time, unicodedata
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = str(BASE_DIR.parent)
_VERSAO_LAYOUT_GRAFICOS = "sv_v6"

COR_ESMERALDA = colors.HexColor("#046A38")
COR_DOURADO = colors.HexColor("#B89B5E")
COR_LINHA_SUTIL = colors.HexColor("#CBD5E1")
COR_FUNDO_ZEBRA = colors.HexColor("#F8FAFC")
COR_TEXTO_PRI = colors.HexColor("#0F172A")
COR_TEXTO_SEC = colors.HexColor("#475569")

try:
    from .c2_graficos_soberanos import (
        gerar_grafico_consolidado_plurianual, gerar_grafico_eixos_soberano,
        gerar_grafico_erosao_soberano, obter_pasta_graficos_pdfs_finais,
    )
except ImportError:
    from c2_graficos_soberanos import (
        gerar_grafico_consolidado_plurianual, gerar_grafico_eixos_soberano,
        gerar_grafico_erosao_soberano, obter_pasta_graficos_pdfs_finais,
    )

_MAPA_EXTRAS = str.maketrans({"ø": "o", "Ø": "O", "æ": "ae", "Æ": "AE", "ß": "ss", "–": "-", "—": "-", "•": "-"})

_SUBSTITUICOES_EN: List[Tuple[str, str]] = [
    ("Dossiê Executivo de Nexo Biológico-Financeiro & Cronoestética Quântica UHNW", "Executive Dossier of Biological-Financial Nexus & UHNW Quantum Chronoesthetics"),
    ("Matriz de Impacto Financeiro: Valuation x IEP Clínico", "Financial Impact Matrix: Valuation vs. Clinical IEP"),
    ("Marcos Evolutivos e Comportamento Biométrico Registrado:", "Evolutionary Milestones and Recorded Biometric Behavior:"),
    ("Snapshots de Evolução Registrados no Cofre Local:", "Evolution Snapshots Stored in Local Vault:"),
    ("Projeção baseada na mitigação de WACC através do IEP de", "Projection based on WACC mitigation through IEP of"),
    ("Evaluation Biometrica e Protocolo Global C2", "Biometric Assessment and C2 Global Protocol"),
    ("Historico Clinico Detalhado & Parecer Clinico/Paciente", "Detailed Clinical History & Clinical/Patient Opinion"),
    ("Telemetria Clínica Interna & Assessment Avançado", "Internal Clinical Telemetry & Advanced Assessment"),
    ("Vetores de Assessment Forense & Tricologia", "Forensic Assessment & Trichology Vectors"),
    ("Análise de Sensibilidade (3 Cenários)", "Sensitivity Analysis (3 Scenarios)"),
    ("Cronograma de Implantação e Retorno (Payback)", "Deployment & Payback Schedule"),
    ("Governanca e Precaucao Atuarial:", "Governance and Actuarial Precaution:"),
    ("Parecer Atuarial & Evolutivo", "Actuarial & Evolutionary Assessment"),
    ("Evaluation Biometrica Inicial", "Initial Biometric Assessment"),
    ("Planos de Ação de Alta Performance", "High-Performance Action Plans"),
    ("PLANOS DE AÇÃO", "ACTION PLANS"),
    ("Consolidado Plurianual", "Pluriannual Consolidated"),
    ("Matriz de Riscos e Mitigação", "Risk & Mitigation Matrix"),
    ("Notas Metodológicas e Premissas", "Methodological Notes & Assumptions"),
    ("Data da Coleta/Procedimento:", "Collection/Procedure Date:"),
    ("Histórico de Tratamentos:", "Treatment History:"),
    ("Aptidão a Procedimentos:", "Procedure Suitability:"),
    ("Recomendação de Retorno:", "Return Recommendation:"),
    ("Diretriz Tática Profissional:", "Professional Tactical Directive:"),
    ("Estabilidade Microvascular:", "Microvascular Stability:"),
    ("Coerência Biogênica & Laudo:", "Biogenic Coherence & Report:"),
    ("Modulo Psiquico & Frequencia:", "Psychic & Frequency Module:"),
    ("Timestamp de Issuance Global:", "Global Issuance Timestamp:"),
    ("Registro Temporal de Emissão Global:", "Global Issuance Timestamp:"),
    ("Hidratação Intercelular", "Intercellular Hydration"),
    ("Balanço Higrométrico:", "Hygrometric Balance:"),
    ("Índice Global de Fadiga:", "Global Fatigue Score:"),
    ("Índice Preditivo (IEP):", "Predictive Index (IEP):"),
    ("Assinatura PQC (SHA-256):", "PQC Signature (SHA-256):"),
    ("Setor Alvo / Horizonte:", "Target Sector / Horizon:"),
    ("Titular do Protocolo:", "Protocol Titular:"),
    ("Frequência Sônica 528Hz", "Sonic Frequency 528Hz"),
    ("Dia Ápice Regenerativo", "Peak Regenerative Day"),
    ("Janela de Ouro (830nm)", "Golden Window (830nm)"),
    ("Ressonância Biogênica", "Biogenic Resonance"),
    ("Manto Hidrolipídico", "Hydrolipidic Barrier"),
    ("Resiliência Cutânea", "Cutaneous Resilience"),
    ("Integridade do Manto", "Barrier Integrity"),
    ("Escudo Epidérmico", "Epidermal Shield"),
    ("Evaluation Estetica", "Aesthetic Assessment"),
    ("Perfil Neurológico:", "Neurological Profile:"),
    ("Frequência de Deus", "Harmonic Resonance"),
    ("AUM Global UHNW:", "UHNW Global AUM:"),
    ("Anatomia Muscular:", "Muscular Anatomy:"),
    ("Visagismo & Tricologia:", "Visagism & Trichology:"),
    ("Pilar I (Modulação):", "Pillar I (Modulation):"),
    ("Pilar II (Escultura):", "Pillar II (Sculpting):"),
    ("Pilar III (Estímulo):", "Pillar III (Stimulation):"),
    ("Resiliência Máxima", "Maximum Resilience"),
    ("Registro Temporal Global:", "Global Timestamp:"),
    ("Pico Circadiano", "Circadian Peak"),
    ("Sessão Anterior", "Previous Session"),
    ("e oximetria de", "and oximetry of"),
    ("FINANCEIRO", "FINANCIAL"), ("Financeiro", "Financial"), ("financeiro", "financial"),
    ("Durabilidade", "Durability"), ("Regeneração", "Regeneration"), ("Estabilidade", "Stability"),
    ("Recuperação", "Recovery"), ("Atendimento", "Session"), ("Conservador", "Conservative"),
    ("Density", "Density"), ("Margem Líq.", "Net Margin"), ("Execução #", "Run #"),
    ("Horizonte", "Horizon"), ("Idade Bio.", "Bio Age"), ("Ganho Líq.", "Net Gain"),
    ("Zona Verde", "Green Zone"), ("Parecer C2", "C2 Opinion"), ("Classificado", "Classified"),
    ("Agressivo", "Aggressive"), ("strands/cm2", "strands/cm2"), ("Licenças", "Licenses"),
    ("Integr.", "Integr."), ("Milhões", "Million"), ("Adesão", "Adherence"),
    ("PÁGINA", "PAGE"), ("Ativo", "Active"), ("Perf.", "Perf."),
    ("Holder", "Holder"), ("assinatura", "signature"), ("emissão", "issuance"),
    ("módulo", "module"), ("projeção", "projection"), ("riscos", "risks"),
    ("hidratação", "hydration"), ("recomendação", "recommendation"), ("retorno", "return"),
    ("anexo", "annex"), ("hair", "capillary"), ("diagnóstico", "diagnosis"),
    ("Anos", "Years"), ("anos", "years"), ("strands", "strands"), ("Strands", "Strands"),
    ("Base", "Base"), ("Ano", "Year"), ("ano", "year"),
]


def _remover_acentos(texto: str) -> str:
    if not texto:
        return ""
    norm = unicodedata.normalize("NFKD", str(texto).translate(_MAPA_EXTRAS))
    return "".join(ch for ch in norm if not unicodedata.combining(ch)).encode("ascii", "ignore").decode("ascii")


def _fmt_dec(texto: str, lang: str) -> str:
    if not texto:
        return texto
    if (lang or "PT").strip().upper() == "EN":
        return re.sub(r"(?<=\d),(?=\d)", ".", texto)
    return re.sub(r"(?<=\d)\.(?=\d)", ",", texto)


def _txt_c2(texto: Any, lang: str = "PT") -> str:
    if texto is None or texto == "":
        return ""
    s = str(texto)
    if (lang or "PT").strip().upper() != "EN":
        return _fmt_dec(s, "PT")
    for pt_termo, en_termo in _SUBSTITUICOES_EN:
        s = s.replace(pt_termo, en_termo)
    return _fmt_dec(_remover_acentos(s), "EN")


def _sanitizar_estrutura_en(obj: Any, lang: str) -> Any:
    if (lang or "PT").strip().upper() != "EN":
        return obj
    if isinstance(obj, str):
        return _txt_c2(obj, "EN")
    if isinstance(obj, list):
        return [_sanitizar_estrutura_en(item, "EN") for item in obj]
    if isinstance(obj, dict):
        return {k: _sanitizar_estrutura_en(v, "EN") for k, v in obj.items()}
    return obj


def aplicar_estilo_tabela_luxo(
    tabela: Table, fonte_regular: str = "Helvetica",
    fonte_negrito: str = "Helvetica-Bold", alinhar_numericos_direita: bool = True,
) -> Table:
    comandos: List[Any] = [
        ("FONTNAME", (0, 0), (-1, 0), fonte_negrito), ("FONTSIZE", (0, 0), (-1, 0), 7.5),
        ("TEXTCOLOR", (0, 0), (-1, 0), COR_ESMERALDA), ("LINEBELOW", (0, 0), (-1, 0), 1.0, COR_ESMERALDA),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 6), ("TOPPADDING", (0, 0), (-1, 0), 5),
        ("FONTNAME", (0, 1), (-1, -1), fonte_regular), ("FONTSIZE", (0, 1), (-1, -1), 7.2),
        ("TEXTCOLOR", (0, 1), (-1, -1), COR_TEXTO_PRI), ("TOPPADDING", (0, 1), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 1), (-1, -1), 5), ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4), ("LINEBELOW", (0, 1), (-1, -2), 0.35, COR_LINHA_SUTIL),
        ("LINEBELOW", (0, -1), (-1, -1), 0.8, COR_DOURADO),
        ("ALIGN", (0, 0), (0, -1), "LEFT"), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]
    if alinhar_numericos_direita:
        comandos.append(("ALIGN", (1, 0), (-1, -1), "RIGHT"))
    tabela.setStyle(TableStyle(comandos))
    return tabela


def criar_kpis_executivos(
    dados_kpis: List[List[Any]], larguras_colunas: List[float],
    fonte_regular: str = "Helvetica", fonte_negrito: str = "Helvetica-Bold",
) -> Table:
    tabela_kpi = Table(dados_kpis, colWidths=larguras_colunas)
    tabela_kpi.setStyle(TableStyle([
        ("LINEABOVE", (0, 0), (-1, 0), 1.5, COR_ESMERALDA), ("BACKGROUND", (0, 0), (-1, -1), COR_FUNDO_ZEBRA),
        ("FONTNAME", (0, 0), (-1, 0), fonte_negrito), ("FONTSIZE", (0, 0), (-1, 0), 7.2),
        ("TEXTCOLOR", (0, 0), (-1, 0), COR_TEXTO_SEC), ("TOPPADDING", (0, 0), (-1, 0), 7),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 2), ("FONTNAME", (0, 1), (-1, 1), fonte_negrito),
        ("FONTSIZE", (0, 1), (-1, 1), 11.5), ("TEXTCOLOR", (0, 1), (-1, 1), COR_TEXTO_PRI),
        ("TOPPADDING", (0, 1), (-1, 1), 2), ("BOTTOMPADDING", (0, 1), (-1, 1), 7),
        ("ALIGN", (0, 0), (-1, -1), "LEFT"), ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    return tabela_kpi


def _estilo_caixa_clara(
    bg_color: Any, border_color: Any, pad_v: Union[int, float] = 4, pad_h: Union[int, float] = 6,
    line_below: Optional[Tuple[Union[int, float], Any]] = None, grid_color: Optional[Any] = None,
    align: Optional[str] = None, span_top: bool = False, box_border: bool = True,
    extra_cmds: Optional[List[Tuple[Any, ...]]] = None,
) -> TableStyle:
    cmds: List[Any] = [
        ("BACKGROUND", (0, 0), (-1, -1), bg_color), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), pad_v), ("BOTTOMPADDING", (0, 0), (-1, -1), pad_v),
        ("LEFTPADDING", (0, 0), (-1, -1), pad_h), ("RIGHTPADDING", (0, 0), (-1, -1), pad_h),
    ]
    if box_border and border_color is not None:
        cmds.append(("BOX", (0, 0), (-1, -1), 0.7, border_color))
    if span_top:
        cmds.append(("SPAN", (0, 0), (1, 0)))
    if grid_color is not None:
        cmds.append(("GRID", (0, 0), (-1, -1), 0.45, grid_color))
    if line_below is not None:
        largura_linha, cor_linha = line_below
        cmds.append(("LINEBELOW", (0, 0), (-1, 0), largura_linha, cor_linha))
    if align is not None:
        cmds.append(("ALIGN", (0, 0), (-1, -1), align))
    if extra_cmds:
        cmds.extend(extra_cmds)
    return TableStyle(cmds)


def _tabela_bloco_chave_valor(
    titulo: str, linhas: List[Tuple[str, str]], estilo_titulo: ParagraphStyle,
    estilo_valor: ParagraphStyle, bg_color: Any, border_color: Any,
) -> Table:
    dados: List[List[Any]] = [[Paragraph(titulo, estilo_titulo), ""]]
    for rotulo, valor in linhas:
        dados.append([Paragraph(rotulo, estilo_titulo), Paragraph(valor, estilo_valor)])
    tabela = Table(dados, colWidths=[140, 371])
    tabela.setStyle(_estilo_caixa_clara(bg_color, border_color, 4, 8, line_below=(1.0, border_color), span_top=True))
    return tabela


class _SecCoreFallback:
    def assinar_payload(self, payload: str) -> str:
        return hashlib.sha256(payload.encode("utf-8")).hexdigest().upper()


class C2SovereignIntelligenceEngine:
    def __init__(
        self, ceo_name: str = "Holder Soberano", company_name: str = "Thierry Technology Concept Global",
        lang: str = "PT", segment: str = "UHNW / Sovereign Bio-Finance", market_segment: Optional[str] = None,
        horizon: int = 15, aum: float = 25.0, pontos_base: int = 128, ameaca: float = 0.18,
        iep: float = 92.4, oximetria: float = 98.2, frequencia_sonica: float = 528.0,
        coerencia_biogenica: str = "99.4% - Ótimo", nivel_inflamacao: str = "Baixo / Controlado",
        evolucao_longitudinal: Optional[Dict[str, Any]] = None, dados_preditivos_cliente: Optional[Dict[str, Any]] = None,
        sec_core: Optional[Any] = None, cor_marca_dagua: str = "#046A38", **kwargs: Any,
    ) -> None:
        self.lider = str(ceo_name).strip() or "Holder Soberano"
        self.entidade = str(company_name).strip() or "Thierry Technology Concept Global"
        self.lang = (str(lang).strip().upper() if lang else "PT") or "PT"
        self.segment = str(market_segment or segment)
        _h_raw = kwargs.get("horizon_years", 10)
        if isinstance(_h_raw, (list, tuple)):
            _h_val = max([int(x) for x in _h_raw if isinstance(x, (int, float, str)) and str(x).strip().isdigit()], default=10)
        else:
            _h_val = _h_raw
        self.horizon = max(1, int(_h_val))
        self.aum = float(kwargs.get("aum_milhoes", aum))
        self.pontos_base = int(pontos_base)
        self.ameaca = float(ameaca)
        self.iep = float(iep)
        self.oximetria = float(oximetria)
        self.frequencia_sonica = float(frequencia_sonica)
        self.coerencia_biogenica = coerencia_biogenica
        self.nivel_inflamacao = nivel_inflamacao
        self.evolucao_longitudinal = _sanitizar_estrutura_en(evolucao_longitudinal or {}, self.lang)
        self.dados_preditivos_cliente = _sanitizar_estrutura_en(dados_preditivos_cliente or {"atendimentos": []}, self.lang)
        self.sec_core = sec_core or _SecCoreFallback()
        self.cor_marca_dagua: str = str(cor_marca_dagua or "#046A38")
        self.timestamp_exec = ""
        self.ultimo_tempo_s = 0.0
        self._arquivo_historico_json = BASE_DIR / "historico_c2_sovereign.json"

    def _txt(self, texto: Any) -> str:
        return _txt_c2(texto, self.lang)

    def _obter_anos_horizonte(self) -> List[int]:
        marcos = [5, 10, 15]
        h = max(1, int(self.horizon))
        filtrados = [a for a in marcos if a <= h]
        return filtrados if filtrados else marcos
        if h == 15:
            return [5, 10, 15]
        if h < 3:
            return [1, 2, max(3, h)]
        a1 = max(1, int(round(h / 3.0)))
        a2 = max(a1 + 1, int(round((2.0 * h) / 3.0)))
        return [a1, a2, max(a2 + 1, h)]

    def _assinatura_individual_float(self) -> float:
        digest = hashlib.sha256(f"{self.lider}|{self.entidade}|{self.iep}|{self.oximetria}".encode("utf-8")).digest()
        return ((int.from_bytes(digest[:4], "big") / float(0xFFFFFFFF)) * 2.0) - 1.0

    def _chave_cache_grafico(self, nome_base: str, payload_contexto: Any) -> str:
        serializado = json.dumps(payload_contexto, sort_keys=True, default=str, ensure_ascii=True)
        digest = hashlib.sha256(f"{_VERSAO_LAYOUT_GRAFICOS}|{self.lider}|{self.lang}|{serializado}".encode("utf-8")).hexdigest()[:10]
        return f"{nome_base}_{_VERSAO_LAYOUT_GRAFICOS}_{digest}.png"

    def salvar_atendimento_atual_no_json(self, detalhes_atendimento: Dict[str, Any]) -> None:
        atendimentos = self.dados_preditivos_cliente.setdefault("atendimentos", [])
        if isinstance(atendimentos, list) and isinstance(detalhes_atendimento, dict):
            atendimentos.append(_sanitizar_estrutura_en(detalhes_atendimento, self.lang))

    def _projetar_ciclos_padrao_5_10_15(self) -> Dict[str, Dict[str, Any]]:
        base_dens = max(45.0, float(self.pontos_base))
        base_iep = max(50.0, min(99.9, float(self.iep)))
        sig = self._assinatura_individual_float()
        fator_ox = (self.oximetria - 95.0) * 0.25
        anos = self._obter_anos_horizonte()
        anos_raw = list(anos) if isinstance(anos, (list, tuple)) else []
        anos = (anos_raw + [5, 10, 15])[:3]
        return {
            "5_anos": {
                "horizonte_anos": anos[0],
                "regeneracao_projetada_pct": round(min(99.5, max(55.0, base_iep * 0.94 - sig * 1.4 + fator_ox * 0.4)), 1),
                "densidade_projetada_fios_cm2": round(base_dens * (1.03 + sig * 0.015), 1),
                "idade_biologica_projetada_anos": round(max(20.0, 41.0 - (base_iep - 80.0) * 0.15 - sig * 0.6), 1),
                "indice_estabilidade_ciclo": round(min(99.2, max(55.0, base_iep * 0.93 - sig * 1.1 + fator_ox * 0.3)), 1),
            },
            "10_anos": {
                "horizonte_anos": anos[1],
                "regeneracao_projetada_pct": round(min(99.8, max(58.0, base_iep * 0.97 + sig * 1.8 + fator_ox * 0.6)), 1),
                "densidade_projetada_fios_cm2": round(base_dens * (1.07 + sig * 0.02), 1),
                "idade_biologica_projetada_anos": round(max(20.0, 41.0 - (base_iep - 80.0) * 0.22 - sig * 0.9), 1),
                "indice_estabilidade_ciclo": round(min(99.5, max(58.0, base_iep * 0.96 + sig * 1.2 + fator_ox * 0.5)), 1),
            },
            "15_anos": {
                "horizonte_anos": anos[2],
                "regeneracao_projetada_pct": round(min(99.9, max(60.0, base_iep * 0.99 + sig * 1.1 + fator_ox * 0.8)), 1),
                "densidade_projetada_fios_cm2": round(base_dens * (1.11 + sig * 0.025), 1),
                "idade_biologica_projetada_anos": round(max(20.0, 41.0 - (base_iep - 80.0) * 0.28 - sig * 1.2), 1),
                "indice_estabilidade_ciclo": round(min(99.8, max(60.0, base_iep * 0.98 + sig * 0.8 + fator_ox * 0.7)), 1),
            },
        }

    def _obter_projecao_ciclos_segura(self) -> Dict[str, Dict[str, Any]]:
        padrao = self._projetar_ciclos_padrao_5_10_15()
        bruta = self.evolucao_longitudinal.get("projecao_ciclos") if isinstance(self.evolucao_longitudinal, dict) else None
        if not isinstance(bruta, dict) or not bruta:
            return padrao
        return {
            chave: ({str(k): _sanitizar_estrutura_en(v, self.lang) for k, v in bruta[chave].items()} if isinstance(bruta.get(chave), dict) else dict(fallback_item))
            for chave, fallback_item in padrao.items()
        }

    def _projetar_marcos_curtos_e_medios(self) -> List[Dict[str, Any]]:
        ciclos = self._projetar_ciclos_padrao_5_10_15()
        return [
            {"marco": "3M", **ciclos["5_anos"], "indice_estabilidade_ciclo": 0.25},
            {"marco": "6M", **ciclos["5_anos"], "indice_estabilidade_ciclo": 0.50},
            {"marco": "1A", **ciclos["10_anos"], "indice_estabilidade_ciclo": 1.00},
            {"marco": "3A", **ciclos["15_anos"], "indice_estabilidade_ciclo": 3.00},
        ]

    def _calcular_matriz_vulnerabilidade_estado(self, ano: int) -> Dict[str, Any]:
        fator_ano = ano / float(max(1, self.horizon))
        sig = self._assinatura_individual_float()
        iva_score = round(max(5.0, min(98.0, (self.ameaca * 100.0) + (fator_ano * 12.0) - (self.iep * 0.12) + sig * 2.2)), 1)
        atrito_mercado_milhoes = round(self.aum * max(0.01, (self.ameaca * 0.25) * fator_ano), 2)
        return {"iva_score": iva_score, "atrito_mercado_milhoes": atrito_mercado_milhoes}

    def _calcular_matriz_recuperacao_tratamento(self, ano: int) -> Dict[str, Any]:
        fator_ano = ano / float(max(1, self.horizon))
        sig = self._assinatura_individual_float()
        return {
            "ive_tratado": round(min(99.9, max(50.0, self.iep + (fator_ano * 4.5) + sig * 1.5)), 1),
            "wacc_otimizado": round(max(4.2, 11.8 - (self.iep * 0.03) - (fator_ano * 0.9) - sig * 0.25), 2),
            "integridade_tratada": round(min(99.9, max(60.0, self.oximetria + (fator_ano * 1.2) + sig * 0.4)), 1),
            "ganho_patrimonial_net_milhoes": round(self.aum * (0.04 + 0.08 * fator_ano) * (self.iep / 100.0), 2),
            "valuation_otimizado": round(self.aum * (1.0 + (0.12 * fator_ano) * (self.iep / 90.0) + sig * 0.02 * fator_ano), 2),
            "fator_performance": round(1.0 + (0.18 * fator_ano) * (self.oximetria / 100.0), 2),
        }

    def _gerar_briefing_inteligencia(self, ano: int, ive_score: float, atrito: float) -> str:
        if self.lang == "EN":
            return self._txt(f"H{ano}Y: Risk {ive_score:.1f}%, friction ${atrito:.2f}M mitigated by IEP {self.iep:.1f}.")
        return self._txt(f"H{ano}A: Risco {ive_score:.1f}%, atrito {atrito:.2f}M mitigado pelo IEP {self.iep:.1f}.")

    def processar_dossie_defensivo(self) -> Dict[str, Any]:
        projections: Dict[int, Dict[str, Any]] = {}
        for ano in self._obter_anos_horizonte():
            metricas = self._calcular_matriz_vulnerabilidade_estado(ano)
            recuperacao = self._calcular_matriz_recuperacao_tratamento(ano)
            projections[ano] = {
                "metricas": metricas, "recuperacao": recuperacao,
                "analise_inteligencia": self._gerar_briefing_inteligencia(ano, metricas["iva_score"], metricas["atrito_mercado_milhoes"]),
            }
        return {
            "metadata": {
                "lider": self.lider, "entidade": self.entidade, "setor": self.segment,
                "horizonte_alvo": f"{self.horizon} {self._txt('Anos')}",
                "aum_global": self._txt(f"{self.aum:.2f} {self._txt('Milhões')}"),
                "vertices_monitorados": self.pontos_base, "fator_ameaca": self.ameaca,
                "iep_cliente": self.iep, "oximetria_cliente": self.oximetria,
            },
            "projecao_temporal": projections,
        }

    def _obter_texto_analitico_bloco_1(self) -> str:
        anos_txt = ", ".join(str(a) for a in self._obter_anos_horizonte())
        if self.lang == "EN":
            return self._txt(
                f"C2 Consolidated Analysis: WACC mitigation and valuation preservation across {anos_txt} years "
                f"are supported by IEP of {self.iep:.1f}/100, oximetry of {self.oximetria:.1f}% and active sonic frequency of "
                f"{self.frequencia_sonica:.0f} Hz for {self.lider} ({self.entidade})."
            )
        return self._txt(
            f"Analysis Consolidada C2: A mitigacao do WACC e a preservacao de valuation nos horizontes de {anos_txt} anos "
            f"sao sustentadas pelo IEP de {self.iep:.1f}/100, oximetria de {self.oximetria:.1f}% e frequencia sonica ativa de "
            f"{self.frequencia_sonica:.0f} Hz para {self.lider} ({self.entidade})."""""""
        )

    def _gerar_diagnostico_tricologia_superficie(self) -> str:
        if self.lang == "EN":
            return self._txt(f"Upper triad intact with biogenic coherence {self.coerencia_biogenica} and active follicular retention protocol.")
        return self._txt(f"Tríade Superior intacta com coerência biogênica {self.coerencia_biogenica} e protocolo ativo de retenção folicular.")

    def _gerar_parametro_neuro_medico(self) -> str:
        if self.lang == "EN":
            return self._txt(f"Autonomic stability preserved with inflammatory level {self.nivel_inflamacao} and stable neurovascular response.")
        return self._txt(f"Estabilidade autonômica preservada com nível inflamatório {self.nivel_inflamacao} e resposta neurovascular estável.")

    def _avaliar_aptidao_tratamento_invasivo(self, protocolo: str) -> str:
        apto = self.iep >= 75.0 and self.oximetria >= 95.0
        if self.lang == "EN":
            return self._txt(f"{'APPROVED' if apto else 'MONITORED'} for {protocolo} (IEP {self.iep:.1f}, Oximetry {self.oximetria:.1f}%).")
        return self._txt(f"{'APTO' if apto else 'EM MONITORAMENTO'} para {protocolo} (IEP {self.iep:.1f}, Oximetria {self.oximetria:.1f}%).")

    def _montar_tabela_ciclos(
        self, itens: List[Tuple[str, Dict[str, Any]]], estilo_hdr: ParagraphStyle,
        estilo_cel: ParagraphStyle, estilo_tabela: Optional[TableStyle] = None,
    ) -> Table:
        t = self._txt
        unid_fios, unid_anos = t("strands/cm2"), t("anos")
        estilo_est = ParagraphStyle("HistEstSoberano", fontSize=6.8, leading=8.5, textColor=COR_ESMERALDA, fontName="Helvetica-Bold")
        dados = [[
            Paragraph(t("Cycle" if self.lang == "EN" else "Ciclo"), estilo_hdr),
            Paragraph(t("Regeneração"), estilo_hdr), Paragraph(t("Densidade"), estilo_hdr),
            Paragraph(t("Idade Bio."), estilo_hdr), Paragraph(t("Estabilidade"), estilo_hdr),
        ]]
        for rotulo, c in itens:
            dados.append([
                Paragraph(t(f"<b>{rotulo}</b>"), estilo_cel),
                Paragraph(t(f"{c.get('regeneracao_projetada_pct', 'N/D')}%"), estilo_cel),
                Paragraph(t(f"{c.get('densidade_projetada_fios_cm2', 'N/D')} {unid_fios}"), estilo_cel),
                Paragraph(t(f"{c.get('idade_biologica_projetada_anos', 'N/D')} {unid_anos}"), estilo_cel),
                Paragraph(t(f"{c.get('indice_estabilidade_ciclo', 'N/D')}%"), estilo_est),
            ])
        tabela = Table(dados, colWidths=[78, 102, 112, 102, 102])
        if estilo_tabela is not None:
            tabela.setStyle(estilo_tabela)
        else:
            aplicar_estilo_tabela_luxo(tabela, alinhar_numericos_direita=False)
        return tabela

    def _bloco_aviso_preventivo(self, estilo_nota: ParagraphStyle) -> Paragraph:
        t, en = self._txt, self.lang == "EN"
        msg = (
            "<b>Preventive Notice:</b> Decision-support analytical reading; does not constitute medical diagnosis or clinical act."
            if en else
            "<b>Aviso Preventivo:</b> Leitura analítica de apoio à decisão; não constitui diagnóstico clínico nem ato médico."
        )
        return Paragraph(t(msg), estilo_nota)

    def _gerar_blocos_governanca_e_financeiro_final(self) -> List[Any]:
        t, en = self._txt, self.lang == "EN"
        fator_iep = max(0.75, min(1.25, self.iep / 92.4))
        base_lic = max(0.60, round(self.aum * 0.048, 2))
        arr_cons = round(3 * base_lic * 0.85, 2)
        arr_base = round(6 * base_lic * fator_iep, 2)
        arr_agr = round(10 * base_lic * (1.0 + 0.12 * fator_iep), 2)
        margem_bruta = round(min(92.0, max(74.0, 82.0 + (self.iep - 85.0) * 0.35)), 1)
        ltv_cac = f"{round(4.2 * fator_iep, 1)}x"
        cap_vagas = t("10 Seats" if en else "10 Vagas")
        payback = t(("7.5 Months" if en else "7.5 Meses") if self.iep >= 80.0 else ("9.0 Months" if en else "9.0 Meses"))

        st_sec = ParagraphStyle("FinSec", fontSize=8.8, leading=11.5, textColor=COR_ESMERALDA, fontName="Helvetica-Bold")
        st_hdr = ParagraphStyle("FinHdr", fontSize=6.8, leading=8.5, textColor=COR_ESMERALDA, fontName="Helvetica-Bold")
        st_cel = ParagraphStyle("FinCel", fontSize=6.7, leading=8.6, textColor=COR_TEXTO_PRI, fontName="Helvetica")
        st_cel_dest = ParagraphStyle("FinCelDest", fontSize=6.7, leading=8.6, textColor=COR_ESMERALDA, fontName="Helvetica-Bold")
        st_nota = ParagraphStyle("FinNota", fontSize=6.3, leading=8.2, textColor=COR_TEXTO_SEC, fontName="Helvetica")

        unid_m = t("M")
        elementos: List[Any] = [
            Spacer(1, 6),
            Paragraph(t("<b>EXECUTIVE INDICATORS & STRATEGIC GOVERNANCE</b>" if en else "<b>INDICADORES EXECUTIVOS & GOVERNANÇA ESTRATÉGICA</b>"), st_sec),
            Spacer(1, 3),
            criar_kpis_executivos(
                dados_kpis=[
                    [t("GROSS MARGIN" if en else "MARGEM BRUTA"), t("LTV / CAC"), t("GLOBAL CAP" if en else "CAP GLOBAL"), t("TARGET PAYBACK" if en else "PAYBACK ALVO")],
                    [t(f"{margem_bruta}%"), t(ltv_cac), cap_vagas, payback],
                ],
                larguras_colunas=[124, 124, 124, 124],
            ),
            Spacer(1, 5),
        ]

        t_sens = Table([
            [Paragraph(t("Scenario" if en else "Cenário"), st_hdr), Paragraph(t("Licenças"), st_hdr), Paragraph(t("Projected ARR" if en else "ARR Projetado"), st_hdr), Paragraph(t("Margem Líq."), st_hdr), Paragraph(t("Operational Premise" if en else "Premissa Operacional"), st_hdr)],
            [Paragraph(t("Conservador"), st_cel), Paragraph(t("3 Licenses" if en else "3 Licenças"), st_cel), Paragraph(t(f"{arr_cons:.2f}{unid_m}"), st_cel), Paragraph(t("41.5%"), st_cel), Paragraph(t("Gradual adoption in initial hubs with extended sales cycle." if en else "Adoção gradual em hubs iniciais com ciclo de venda estendido."), st_cel)],
            [Paragraph(t("<b>Base</b>"), st_cel_dest), Paragraph(t("6 Licenses" if en else "6 Licenças"), st_cel_dest), Paragraph(t(f"{arr_base:.2f}{unid_m}"), st_cel_dest), Paragraph(t("54.0%"), st_cel_dest), Paragraph(t("Steady UHNW expansion with high retention and WACC mitigation." if en else "Expansão regular UHNW com retenção alta e mitigação de WACC."), st_cel_dest)],
            [Paragraph(t("Agressivo"), st_cel), Paragraph(t("10 Licenses" if en else "10 Licenças"), st_cel), Paragraph(t(f"{arr_agr:.2f}{unid_m}"), st_cel), Paragraph(t("63.5%"), st_cel), Paragraph(t("Full global cap occupancy with multi-year contracts." if en else "Ocupação integral do cap global com contratos plurianuais."), st_cel)],
        ], colWidths=[74, 68, 76, 68, 210])
        aplicar_estilo_tabela_luxo(t_sens, alinhar_numericos_direita=False)

        t_cron = Table([
            [Paragraph(t("Quarter" if en else "Trimestre"), st_hdr), Paragraph(t("Activation" if en else "Ativação"), st_hdr), Paragraph(t("Operational Milestone" if en else "Marco Operacional"), st_hdr), Paragraph(t("Return Status" if en else "Status de Retorno"), st_hdr)],
            [Paragraph("Q1", st_cel_dest), Paragraph(t("1-2 Clients" if en else "1-2 Clientes"), st_cel), Paragraph(t("Telemetry setup, C2 calibration and executive onboarding." if en else "Setup de telemetria, calibração C2 e onboarding executivo."), st_cel), Paragraph(t("Initial Deployment" if en else "Implantação Inicial"), st_cel)],
            [Paragraph("Q2", st_cel_dest), Paragraph(t("3-4 Clients" if en else "3-4 Clientes"), st_cel), Paragraph(t("Consolidation of biometric benchmarks and active protocols." if en else "Consolidação de benchmarks biométricos e protocolos ativos."), st_cel), Paragraph(t("Approaching Break-Even" if en else "Aproximação Break-Even"), st_cel)],
            [Paragraph("Q3", st_cel_dest), Paragraph(t("5-7 Clients" if en else "5-7 Clientes"), st_cel), Paragraph(t("Multi-regional scale and operational margin optimization." if en else "Escala multirregional e otimização de margem operacional."), st_cel), Paragraph(t("Break-Even / Payback" if en else "Break-Even / Payback"), st_cel_dest)],
            [Paragraph("Q4", st_cel_dest), Paragraph(t("8-10 Clients" if en else "8-10 Clientes"), st_cel), Paragraph(t("Global cap closing and annual valuation audit." if en else "Fechamento do cap global e auditoria anual de valuation."), st_cel), Paragraph(t("Net Expansion" if en else "Expansão Líquida"), st_cel_dest)],
        ], colWidths=[62, 82, 232, 120])
        aplicar_estilo_tabela_luxo(t_cron, alinhar_numericos_direita=False)

        t_riscos = Table([
            [Paragraph(t("Risk Axis" if en else "Eixo de Risco"), st_hdr), Paragraph(t("Exposure" if en else "Exposição"), st_hdr), Paragraph(t("Safeguard & Mitigation" if en else "Garantia & Mitigação"), st_hdr)],
            [Paragraph(t("Regulatory" if en else "Regulatório"), st_cel_dest), Paragraph(t("Compliance and intellectual property" if en else "Conformidade e propriedade intelectual"), st_cel), Paragraph(t("INPI registration, Berne Convention protection and audit trail." if en else "Registro no INPI, proteção pela Convenção de Berna e trilha auditável."), st_cel)],
            [Paragraph(t("Technological" if en else "Tecnológico"), st_cel_dest), Paragraph(t("Data integrity and confidentiality" if en else "Integridade e sigilo de dados"), st_cel), Paragraph(t("Per-holder data isolation, cryptographic signature and deterministic validation." if en else "Isolamento de dados por holder, assinatura criptográfica e validação determinística."), st_cel)],
            [Paragraph(t("Operational" if en else "Operacional"), st_cel_dest), Paragraph(t("Continuity and protocol adherence" if en else "Continuidade e adesão ao protocolo"), st_cel), Paragraph(t("Quarterly checkpoints, continuous monitoring and milestone governance." if en else "Checkpoints trimestrais, monitoramento contínuo e governança por marcos."), st_cel)],
        ], colWidths=[88, 148, 260])
        aplicar_estilo_tabela_luxo(t_riscos, alinhar_numericos_direita=False)

        nota_metodologica = t(
            f"<b>Methodological Notes and Assumptions:</b> Projections calculated from AUM of {self.aum:.2f}{unid_m}, "
            f"horizon of {self.horizon} years, IEP of {self.iep:.1f}/100 and oximetry of {self.oximetria:.1f}% for {self.lider} ({self.entidade}). "
            f"Reference currency figures follow executive accounting standards with indicative EUR/USD conversions and "
            f"conservative retention and WACC mitigation assumptions."
            if en else
            f"<b>Notas Metodológicas e Premissas:</b> Projeções calculadas a partir do AUM de {self.aum:.2f}{unid_m}, "
            f"horizonte de {self.horizon} anos, IEP de {self.iep:.1f}/100 e oximetria de {self.oximetria:.1f}% para {self.lider} ({self.entidade}). "
            f"Valores em moeda de referência seguem padrão contábil executivo com conversões EUR/USD indicativas e "
            f"premissas conservadoras de retenção e mitigação de WACC."
        )
        elementos.extend([
            Paragraph(t(f"<b>{t('Análise de Sensibilidade (3 Cenários)')}</b>"), st_hdr), Spacer(1, 2), t_sens, Spacer(1, 5),
            Paragraph(t(f"<b>{t('Cronograma de Implantação e Retorno (Payback)')}</b>"), st_hdr), Spacer(1, 2), t_cron, Spacer(1, 5),
            Paragraph(t(f"<b>{t('Matriz de Riscos e Mitigação')}</b>"), st_hdr), Spacer(1, 2), t_riscos, Spacer(1, 5),
            Paragraph(nota_metodologica, st_nota), Spacer(1, 4), self._bloco_aviso_preventivo(st_nota),
        ])
        return elementos

    def _gerar_folha_historico_anual(
        self, chave_doc: Optional[str] = None, caminho_grafico_hist: Optional[str] = None,
    ) -> List[Any]:
        t, en = self._txt, self.lang == "EN"
        anos_ciclo = self._obter_anos_horizonte()
        _ac_raw = list(anos_ciclo) if 'anos_ciclo' in locals() and isinstance(anos_ciclo, (list, tuple)) else []
        _ac_pad = [5, 10, 15]
        while len(_ac_raw) < 3:
            _ac_raw.append(_ac_pad[len(_ac_raw)])
        anos_ciclo = _ac_raw[:3]
        subtitulo_tabela = t(f"Consolidado Plurianual ({anos_ciclo[0]}, {anos_ciclo[1]} e {anos_ciclo[2]} Anos)")
        subtitulo_marcos = t("Short and Medium-Term Milestones (3M, 6M, 1Y and 3Y)" if en else "Marcos de Curto e Médio Prazo (3M, 6M, 1A e 3A)")
        unid_fios, unid_anos = t("strands/cm2"), t("anos")

        texto_explicativo = t(
            f"<b>Governance and Actuarial Precaution:</b> Protocol continuity converts biometric parameters "
            f"(IEP, oximetry and frequency) into measurable tissue stability, decelerating the biological aging "
            f"curve and neutralizing the silent liability of operational inaction over the {self.horizon}-year horizon."
            if en else
            f"<b>Governança e Precaução Atuarial:</b> A continuidade do protocolo converte parâmetros biométricos "
            f"(IEP, oximetria e frequência) em estabilidade tecidual mensurável, desacelerando a curva de envelhecimento "
            f"biológico e neutralizando o passivo silencioso da inação operacional no horizonte de {self.horizon} anos."
        )
        parecer_evolucao = t(
            f"<b>Actuarial & Evolutionary Assessment (3M-{self.horizon}Y):</b> With IEP of <b>{self.iep}/100</b>, "
            f"oximetry of <b>{self.oximetria}%</b> and active frequency of <b>{self.frequencia_sonica} Hz</b>, "
            f"{self.lider}'s longitudinal trajectory projects actuarial stability up to the {self.horizon}-year horizon, "
            f"preserving biological integrity and mitigating valuation erosion."
            if en else
            f"<b>Parecer Atuarial & Evolutivo (3M-{self.horizon}A):</b> Com IEP de <b>{self.iep}/100</b>, "
            f"oximetria de <b>{self.oximetria}%</b> e frequência ativa de <b>{self.frequencia_sonica} Hz</b>, "
            f"a trajetória longitudinal de {self.lider} projeta estabilidade atuarial até o horizonte de {self.horizon} anos, "
            f"preservando integridade biológica e mitigando erosão de valuation."
        )

        estilo_titulo = ParagraphStyle("HistTtl", fontSize=9.8, leading=12.5, textColor=COR_ESMERALDA, fontName="Helvetica-Bold")
        estilo_texto = ParagraphStyle("HistTxt", fontSize=7.1, leading=10.0, textColor=COR_TEXTO_PRI, fontName="Helvetica")
        estilo_explicativo = ParagraphStyle("HistExp", fontSize=7.0, leading=9.8, textColor=COR_TEXTO_PRI, fontName="Helvetica-Bold")
        estilo_hdr = ParagraphStyle("HistHdr", fontSize=6.8, leading=8.5, textColor=COR_ESMERALDA, fontName="Helvetica-Bold")
        estilo_cel = ParagraphStyle("HistCel", fontSize=6.7, leading=8.5, textColor=COR_TEXTO_PRI, fontName="Helvetica")

        elementos: List[Any] = [
            PageBreak(),
            Paragraph(t(f"<b>{subtitulo_tabela}</b>"), estilo_titulo),
            Paragraph(t(f"<font color='#046A38'><b>Titular:</b></font> {self.lider} | <b>{subtitulo_tabela}</b>"), estilo_texto),
            Spacer(1, 4),
        ]

        projecao_ciclos = self._obter_projecao_ciclos_segura()
        historico_ciclos = (
            self.evolucao_longitudinal.get("historico_ciclos")
            if isinstance(self.evolucao_longitudinal, dict) and isinstance(self.evolucao_longitudinal.get("historico_ciclos"), list)
            else []
        )

        if caminho_grafico_hist and os.path.exists(caminho_grafico_hist):
            img_hist = Image(caminho_grafico_hist, width=496, height=148)
            img_hist.hAlign = "CENTER"
            elementos.extend([img_hist, Spacer(1, 5)])

        itens_plurianuais = [
            (t(f"{projecao_ciclos[k].get('horizonte_anos', anos_ciclo[idx])} Anos"), projecao_ciclos[k])
            for idx, k in enumerate(("5_anos", "10_anos", "15_anos")) if isinstance(projecao_ciclos.get(k), dict)
        ]
        if itens_plurianuais:
            elementos.extend([Paragraph(subtitulo_tabela, estilo_texto), self._montar_tabela_ciclos(itens_plurianuais, estilo_hdr, estilo_cel), Spacer(1, 4)])

        itens_marcos = [(m["marco"], m) for m in self._projetar_marcos_curtos_e_medios()]
        elementos.extend([Paragraph(subtitulo_marcos, estilo_texto), self._montar_tabela_ciclos(itens_marcos, estilo_hdr, estilo_cel), Spacer(1, 5)])

        caixa_explicativa = Table([[Paragraph(texto_explicativo, estilo_explicativo)]], colWidths=[496])
        caixa_explicativa.setStyle(TableStyle([
            ("LINEBEFORE", (0, 0), (0, -1), 2.0, COR_ESMERALDA), ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4), ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ]))
        elementos.extend([caixa_explicativa, Spacer(1, 4), Paragraph(parecer_evolucao, estilo_texto), Spacer(1, 3)])

        if historico_ciclos:
            elementos.append(Paragraph(t("<b>Snapshots de Evolução Registrados no Cofre Local:</b>"), estilo_texto))
            for snap in historico_ciclos[-5:]:
                if isinstance(snap, dict):
                    m = snap.get("metricas") if isinstance(snap.get("metricas"), dict) else {}
                    elementos.append(Paragraph(t(
                        f"<b>Execução #{snap.get('execucao_numero', '-')}</b> [{snap.get('registrado_em_utc', 'N/D')}] - "
                        f"Regeneração: {m.get('regeneracao_pct', 'N/D')}% | Densidade: {m.get('densidade_fios_cm2', 'N/D')} {unid_fios} | "
                        f"Idade Bio.: {m.get('idade_biologica_anos', 'N/D')} {unid_anos} | Adesão: {m.get('adesao_pct', 'N/D')}%"
                    ), estilo_texto))
            elementos.append(Spacer(1, 3))

        atendimentos = self.dados_preditivos_cliente.get("atendimentos", [])
        if isinstance(atendimentos, list) and len(atendimentos) > 1:
            elementos.append(Paragraph(t("<b>Marcos Evolutivos e Comportamento Biométrico Registrado:</b>"), estilo_texto))
            for atd in atendimentos[:-1]:
                if isinstance(atd, dict):
                    data_atd = atd.get("data", t("Sessão Anterior"))
                    proc = atd.get("procedimento") or atd.get("procedimento_base") or t("Avaliação Estética")
                    ox = atd.get("metricas_de_entrada", {}).get("oximetria_tecidual", "N/D")
                    iep_ant = atd.get("modulo_preditivo_autonomo", {}).get("indice_eficiencia_preditiva_iep", "N/D")
                    elementos.append(Paragraph(t(f"<b>[{data_atd}]</b> {proc} | IEP: {iep_ant} | Oximetria: {ox}"), estilo_texto))

        elementos.extend(self._gerar_blocos_governanca_e_financeiro_final())
        return elementos

    def _grafico_rapido(self, caminho: Path, fn: Any, *args: Any, **kwargs: Any) -> str:
        if caminho.exists() and caminho.stat().st_size > 1024:
            return str(caminho)
        kwargs["caminho_saida"] = str(caminho)
        return fn(*args, **kwargs)

    def _desenhar_marca_dagua_padrao(self, canvas: Any, doc: Any) -> None:
        is_en = str(self.lang or "PT").strip().upper().startswith("EN")
        titulo_wm = self._txt("THIERRY TECHNOLOGY CONCEPT GLOBAL")
        subtitulo_wm = self._txt("• FACIAL LEADERSHIP ANALYSIS & TIER-1 ELITE •" if is_en else "• ANÁLISE DE LIDERANÇA FACIAL E ELITE TIER-1 •")
        cor_hex = str(getattr(self, "cor_marca_dagua", "#046A38") or "#046A38").strip()
        eh_ouro = cor_hex.lower() in ("#8c6d3f", "#b89b5e", "ouro", "ouro_champanhe")
        cor_base = colors.HexColor("#8C6D3F" if eh_ouro else cor_hex)
        alpha_titulo, alpha_sub = (0.070, 0.085) if eh_ouro else (0.060, 0.075)

        for pos_y in (A4[1] * 0.77, A4[1] * 0.50, A4[1] * 0.23):
            canvas.saveState()
            canvas.translate(A4[0] / 2.0, pos_y)
            canvas.rotate(35)
            canvas.setFillColor(cor_base)
            if hasattr(canvas, "setFillAlpha"):
                canvas.setFillAlpha(alpha_titulo)
            canvas.setFont("Helvetica-Bold", 16)
            canvas.drawCentredString(0, 8, titulo_wm)
            if hasattr(canvas, "setFillAlpha"):
                canvas.setFillAlpha(alpha_sub)
            canvas.setFont("Helvetica-Bold", 9)
            canvas.drawCentredString(0, -7, subtitulo_wm)
            canvas.restoreState()

    def gerar_pdf_defensivo_soberano(
        self, caminho_salvamento: str = "c2_sovereign_intelligence_dossier.pdf", lang: Optional[str] = None,
    ) -> str:
        t0 = time.perf_counter()
        if lang and isinstance(lang, str):
            self.lang = lang.strip().upper()
            self.evolucao_longitudinal = _sanitizar_estrutura_en(self.evolucao_longitudinal, self.lang)
            self.dados_preditivos_cliente = _sanitizar_estrutura_en(self.dados_preditivos_cliente, self.lang)
        t, en = self._txt, self.lang == "EN"

        self.timestamp_exec = datetime.datetime.now(datetime.timezone.utc).strftime("%d/%m/%Y às %H:%M:%S UTC")
        dados_motor = self.processar_dossie_defensivo()
        pasta_alvo = os.path.dirname(caminho_salvamento)
        if pasta_alvo:
            os.makedirs(pasta_alvo, exist_ok=True)

        payload_bruto = f"C2-QUANTUM-{self.lider}-{self.entidade}-{self.horizon}-{self.timestamp_exec}"
        assinatura_payload_c2 = self.sec_core.assinar_payload(payload_bruto)
        chave_doc = hashlib.sha256(payload_bruto.encode("utf-8")).hexdigest().upper()[:12]

        projecao_ciclos = self._obter_projecao_ciclos_segura()
        pasta_graficos = obter_pasta_graficos_pdfs_finais(base_dir=BASE_DIR, holder_nome=self.lider)
        sig = self._assinatura_individual_float()

        arq_erosao = pasta_graficos / self._chave_cache_grafico("01_erosao", {"proj": dados_motor["projecao_temporal"], "horizon": self.horizon})
        arq_eixos = pasta_graficos / self._chave_cache_grafico("02_eixos_valuation", {"proj": dados_motor["projecao_temporal"], "horizon": self.horizon, "aum": self.aum})
        arq_hist = pasta_graficos / self._chave_cache_grafico("03_consolidado_plurianual", {"ciclos": projecao_ciclos, "iep": self.iep, "horizon": self.horizon})

        caminho_grafico_temp = self._grafico_rapido(arq_erosao, gerar_grafico_erosao_soberano, projecao_temporal=dados_motor["projecao_temporal"], caminho_saida=str(arq_erosao), assinatura_float=sig, txt_fn=t, holder_nome=self.lider, base_dir=BASE_DIR)
        caminho_grafico_eixos = self._grafico_rapido(arq_eixos, gerar_grafico_eixos_soberano, projecao_temporal=dados_motor["projecao_temporal"], caminho_saida=str(arq_eixos), assinatura_float=sig, lang=self.lang, txt_fn=t, holder_nome=self.lider, base_dir=BASE_DIR)
        caminho_grafico_hist = self._grafico_rapido(arq_hist, gerar_grafico_consolidado_plurianual, projecao_ciclos=projecao_ciclos, caminho_saida=str(arq_hist), assinatura_float=sig, iep_fallback=self.iep, txt_fn=t, holder_nome=self.lider, base_dir=BASE_DIR)

        def _desenhar_elementos_pagina(canvas: Any, doc: Any) -> None:
            self._desenhar_marca_dagua_padrao(canvas, doc)
            canvas.saveState()
            canvas.setStrokeColor(COR_DOURADO)
            canvas.setLineWidth(0.75)
            canvas.line(42, 36, A4[0] - 42, 36)
            canvas.setFont("Helvetica", 7)
            canvas.setFillColor(colors.HexColor("#0A1128"))
            canvas.drawString(42, 24, t("Classificado - C2 Quantum Intelligence & UHNW Nexus (528Hz Active)"))
            canvas.drawRightString(A4[0] - 42, 24, t(f"GLOBAL SEAL - PÁGINA {canvas._pageNumber} - PQC SECURED"))
            canvas.restoreState()

        doc = SimpleDocTemplate(caminho_salvamento, pagesize=A4, leftMargin=42, rightMargin=42, topMargin=42, bottomMargin=50)
        monaco_navy = colors.HexColor("#0A1128")
        styles = {
            "CapaSuper": ParagraphStyle("CapaSuper", fontSize=9, fontName="Helvetica-Bold", textColor=COR_DOURADO, leading=12),
            "CapaTituloUnificado": ParagraphStyle("CapaTituloUnificado", fontSize=10.5, fontName="Helvetica-Bold", textColor=monaco_navy, leading=13.5),
            "SecSovereign": ParagraphStyle("SecSovereign", fontSize=10, fontName="Helvetica-Bold", textColor=monaco_navy, leading=13),
            "TextSovereign": ParagraphStyle("TextSovereign", fontSize=7.5, fontName="Helvetica", textColor=COR_TEXTO_SEC, leading=10),
            "TableHeader": ParagraphStyle("TH", fontName="Helvetica-Bold", fontSize=7.2, textColor=COR_ESMERALDA, leading=9),
            "TableCell": ParagraphStyle("TC", fontName="Helvetica", fontSize=7.0, textColor=COR_TEXTO_PRI, alignment=1, leading=9),
            "TableGreenCell": ParagraphStyle("TGC", fontName="Helvetica-Bold", fontSize=7.0, textColor=COR_ESMERALDA, leading=9),
            "ParecerText": ParagraphStyle("PT", fontName="Helvetica", fontSize=6.5, textColor=COR_TEXTO_PRI, leading=8.5),
            "ExecutiveSummaryBlock": ParagraphStyle("ESB", fontName="Helvetica", fontSize=7.4, textColor=monaco_navy, leading=10),
            "Normal": ParagraphStyle("N", fontName="Helvetica", fontSize=8, textColor=COR_TEXTO_PRI, leading=11, spaceAfter=3),
            "CardTitle": ParagraphStyle("CardTitle", fontName="Helvetica-Bold", fontSize=7.5, textColor=COR_DOURADO, leading=9.5),
            "CardValue": ParagraphStyle("CardValue", fontName="Helvetica-Bold", fontSize=9.5, textColor=monaco_navy, leading=12),
            "CardRegiao": ParagraphStyle("CardRegiao", fontName="Helvetica", fontSize=6.5, textColor=colors.HexColor("#64748B"), leading=8.5),
            "CardStatus": ParagraphStyle("CardStatus", fontName="Helvetica-Bold", fontSize=6.5, textColor=COR_ESMERALDA, leading=8.5),
        }
        lbl_style = ParagraphStyle("LblBlocoClaro", fontSize=7.5, leading=10, textColor=COR_TEXTO_SEC, fontName="Helvetica-Bold")
        cnt_style = ParagraphStyle("CntBlocoClaro", fontSize=7.5, leading=10.5, textColor=COR_TEXTO_PRI, fontName="Helvetica")

        unidade_ano, unidade_aum = t("Anos"), t("Milhões")
        story: List[Any] = [
            Spacer(1, 5),
            Paragraph(t("THIERRY TECHNOLOGY CONCEPT GLOBAL - QUANTUM UHNW DIVISION"), styles["CapaSuper"]),
            Paragraph(t("DOSSIÊ EXECUTIVO DE NEXO BIOLÓGICO-FINANCEIRO & CRONOESTÉTICA QUÂNTICA UHNW"), styles["CapaTituloUnificado"]),
        ]
        t_capa_box = Table([
            [Paragraph(t("<b>Titular do Protocolo:</b>"), lbl_style), Paragraph(t(f"<b>{self.lider}</b> | {self.entidade}"), cnt_style)],
            [Paragraph(t("Setor Alvo / Horizonte:"), lbl_style), Paragraph(t(f"{self.segment} ({self.horizon} {unidade_ano})"), cnt_style)],
            [Paragraph(t("AUM Global UHNW:"), lbl_style), Paragraph(t(f"{self.aum:.2f} {unidade_aum}"), cnt_style)],
            [Paragraph(t("Índice Preditivo (IEP):"), lbl_style), Paragraph(t(f"<font color='#046A38'><b>{self.iep}</b></font> / 100"), cnt_style)],
            [Paragraph(t("Módulo Psíquico & Frequência:"), lbl_style), Paragraph(t(f"<b>{self.frequencia_sonica} Hz</b> | {self.coerencia_biogenica}"), cnt_style)],
            [Paragraph(t("Coerência Biogênica & Laudo:"), lbl_style), Paragraph(t(f"{self.coerencia_biogenica} ({self.nivel_inflamacao})"), cnt_style)],
            [Paragraph(t("Assinatura PQC (SHA-256):"), lbl_style), Paragraph(t(f"<font fontName='Courier' size=7>{assinatura_payload_c2[:32]}...</font>"), cnt_style)],
            [Paragraph(t("Registro Temporal de Emissão Global:"), lbl_style), Paragraph(t(self.timestamp_exec), cnt_style)],
        ], colWidths=[150, 361])
        t_capa_box.setStyle(_estilo_caixa_clara(
            COR_FUNDO_ZEBRA, COR_DOURADO, 5, 8, grid_color=COR_LINHA_SUTIL,
            extra_cmds=[("LINEABOVE", (0, 0), (-1, 0), 1.0, COR_DOURADO), ("LINEBELOW", (0, -1), (-1, -1), 1.0, COR_DOURADO)],
        ))
        story.extend([t_capa_box, Spacer(1, 10), PageBreak()])

        story.extend([
            Paragraph(t("MATRIZ DE IMPACTO FINANCEIRO: VALUATION x IEP CLÍNICO"), styles["SecSovereign"]),
            Paragraph(t(f"Projeção baseada na mitigação de WACC através do IEP de {self.iep} e oximetria de {self.oximetria}%"), styles["TextSovereign"]),
            Spacer(1, 4),
        ])
        if caminho_grafico_temp and os.path.exists(caminho_grafico_temp):
            img_erosao = Image(caminho_grafico_temp, width=511, height=154)
            img_erosao.hAlign = "CENTER"
            story.extend([img_erosao, Spacer(1, 5)])

        dados_val = [[Paragraph(t(h), styles["TableHeader"]) for h in ["Horizonte", "IEP Opt.", "WACC", "Integr.", "Ganho Líq.", "Valuation", "Perf.", "Parecer C2"]]]
        unid_a, unid_m = t("Y" if en else "A"), t("M")
        for ano, info in dados_motor["projecao_temporal"].items():
            r = info["recuperacao"]
            dados_val.append([
                Paragraph(t(f"<b>{ano}{unid_a}</b>"), styles["TableCell"]), Paragraph(t(f"{r['ive_tratado']}%"), styles["TableGreenCell"]),
                Paragraph(t(f"{r['wacc_otimizado']}%"), styles["TableCell"]), Paragraph(t(f"{r['integridade_tratada']}%"), styles["TableCell"]),
                Paragraph(t(f"{r['ganho_patrimonial_net_milhoes']}{unid_m}"), styles["TableCell"]), Paragraph(t(f"{r['valuation_otimizado']:.2f}{unid_m}"), styles["TableCell"]),
                Paragraph(t(f"{r['fator_performance']}"), styles["TableGreenCell"]), Paragraph(t(info["analise_inteligencia"]), styles["ParecerText"]),
            ])
        t_horizontes = Table(dados_val, colWidths=[48, 42, 38, 42, 54, 62, 38, 187])
        aplicar_estilo_tabela_luxo(t_horizontes, alinhar_numericos_direita=False)
        story.extend([t_horizontes, Spacer(1, 5), Paragraph(self._obter_texto_analitico_bloco_1().strip(), styles["ExecutiveSummaryBlock"]), Spacer(1, 5)])

        if caminho_grafico_eixos and os.path.exists(caminho_grafico_eixos):
            img_eixos = Image(caminho_grafico_eixos, width=511, height=154)
            img_eixos.hAlign = "CENTER"
            story.append(img_eixos)
        from core.c2_graficos_soberanos import gerar_grafico_horizonte_c2 as _gerar_horizonte_c2
        from reportlab.platypus import Image as _RLImage, Spacer as _RLSpacer
        _lang_c2 = getattr(self, 'lang', 'EN')
        _holder_c2 = getattr(self, 'lider', 'Holder_Soberano')
        _png_horizonte = _gerar_horizonte_c2(payload_executivo={'iep': [86.4, 93.8, 98.2], 'coerencia': [99.1, 99.6, 99.9], 'licencas': 10, 'nos_por_licenca': 1}, lang=_lang_c2, holder_nome=_holder_c2)
        if _png_horizonte and os.path.exists(_png_horizonte):
            _img_horizonte = _RLImage(_png_horizonte, width=511, height=511 * (205.0 / 760.0))
            _img_horizonte.hAlign = 'CENTER'
            story.extend([_RLSpacer(1, 10), _img_horizonte, _RLSpacer(1, 10)])
        story.append(PageBreak())

        atendimentos_json = self.dados_preditivos_cliente.get("atendimentos", [])
        ultimo_atd = atendimentos_json[-1] if isinstance(atendimentos_json, list) and atendimentos_json else {}
        crono = ultimo_atd.get("cronoestetica_e_gemeo_digital", {}) if isinstance(ultimo_atd, dict) else {}
        meteo = ultimo_atd.get("engine_meteo_climatica_16_dias", {}).get("alerta_uv_radiacao", {}) if isinstance(ultimo_atd, dict) else {}
        raw_apice = None
        for _k in ("dia_apice_regeneracao", "pico_regeneracao_dia", "janela_decisao_dia"):
            if isinstance(crono, dict) and crono.get(_k) not in (None, ""):
                raw_apice = crono.get(_k)
                break
            if isinstance(ultimo_atd, dict) and ultimo_atd.get(_k) not in (None, ""):
                raw_apice = ultimo_atd.get(_k)
                break
        def _ler_numero_sinal(fontes, chaves, padrao=None):
            for _src in fontes:
                if isinstance(_src, dict):
                    for _ch in chaves:
                        if _ch in _src and _src[_ch] not in (None, ""):
                            _v = _src[_ch]
                            if isinstance(_v, (int, float)):
                                return float(_v)
                            _m = re.search(r"([+-]?\d+(?:[\.,]\d+)?)", str(_v))
                            if _m:
                                return float(_m.group(1).replace(",", "."))
                elif _src is not None:
                    for _ch in chaves:
                        _v = getattr(_src, _ch, None)
                        if _v not in (None, ""):
                            if isinstance(_v, (int, float)):
                                return float(_v)
                            _m = re.search(r"([+-]?\d+(?:[\.,]\d+)?)", str(_v))
                            if _m:
                                return float(_m.group(1).replace(",", "."))
            return padrao
        def _ler_texto_sinal(fontes, chaves):
            for _src in fontes:
                if isinstance(_src, dict):
                    for _ch in chaves:
                        if _ch in _src and _src[_ch] not in (None, ""):
                            return str(_src[_ch]).strip()
                elif _src is not None:
                    for _ch in chaves:
                        _v = getattr(_src, _ch, None)
                        if _v not in (None, ""):
                            pass
        def _ler_numero_sinal(fontes, chaves, padrao=None):
            for _src in fontes:
                if isinstance(_src, dict):
                    for _ch in chaves:
                        if _ch in _src and _src[_ch] not in (None, ""):
                            _v = _src[_ch]
                            if isinstance(_v, (int, float)):
                                return float(_v)
                            _m = re.search(r"([+-]?\d+(?:[\.,]\d+)?)", str(_v))
                            if _m:
                                return float(_m.group(1).replace(",", "."))
                elif _src is not None:
                    for _ch in chaves:
                        _v = getattr(_src, _ch, None)
                        if _v not in (None, ""):
                            if isinstance(_v, (int, float)):
                                return float(_v)
                            _m = re.search(r"([+-]?\d+(?:[\.,]\d+)?)", str(_v))
                            if _m:
                                return float(_m.group(1).replace(",", "."))
            return padrao
        def _ler_texto_sinal(fontes, chaves):
            for _src in fontes:
                if isinstance(_src, dict):
                    for _ch in chaves:
                        if _ch in _src and _src[_ch] not in (None, ""):
                            return str(_src[_ch]).strip()
                elif _src is not None:
                    for _ch in chaves:
                        _v = getattr(_src, _ch, None)
                        if _v not in (None, ""):
                            return str(_v).strip()
            return ""
        def _obter_data_base_dt(ult_atd):
            _cand = ""
            if isinstance(ult_atd, dict):
                for _k in ("data", "data_coleta", "data_avaliacao", "timestamp"):
                    if ult_atd.get(_k):
                        _cand = str(ult_atd.get(_k)).strip()
                        break
            if _cand:
                for _fmt in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y", "%Y/%m/%d"):
                    try:
                        return datetime.datetime.strptime(_cand[:10], _fmt).date()
                    except ValueError:
                        pass
                try:
                    return datetime.datetime.fromisoformat(_cand.replace("Z", "+00:00")).date()
                except Exception:
                    pass
            return datetime.datetime.now(datetime.timezone.utc).date()
        _preds_raw = getattr(self, "dados_preditivos_cliente", {})
        _preds = _preds_raw if isinstance(_preds_raw, dict) else {}
        _fontes_sinais = [crono, ultimo_atd if isinstance(ultimo_atd, dict) else {}, meteo if isinstance(meteo, dict) else {}, _preds, self]
        for _rel in ("motor_biometrico_dados.json", "memoria_historica.json"):
            _arq = Path(_rel)
            if _arq.exists():
                try:
                    _raw_j = json.loads(_arq.read_text(encoding="utf-8"))
                    if isinstance(_raw_j, dict):
                        if isinstance(_raw_j.get("registros"), list) and _raw_j["registros"]:
                            _ult_r = _raw_j["registros"][-1]
                            if isinstance(_ult_r, dict):
                                _fontes_sinais.append(_ult_r)
                        _fontes_sinais.append(_raw_j)
                    elif isinstance(_raw_j, list) and _raw_j and isinstance(_raw_j[-1], dict):
                        _fontes_sinais.append(_raw_j[-1])
                except Exception:
                    pass
        _val_inflam = _ler_numero_sinal(_fontes_sinais, ("inflamacao_rate", "nivel_inflamacao", "inflamacao", "inflamacao_pct", "indice_inflamacao"))
        _txt_inflam = _ler_texto_sinal(_fontes_sinais, ("status_inflamacao", "alerta_inflamacao", "estado_inflamacao", "inflamacao_status")).lower()
        _inflam_critica = (_val_inflam is not None and _val_inflam >= 80.0) or any(_tag in _txt_inflam for _tag in ("muito alta", "critica", "crítica", "severa", "alerta"))
        _val_fadiga = _ler_numero_sinal(_fontes_sinais, ("nivel_fadiga", "fadiga", "fadiga_pct", "sensor_fadiga", "indice_fadiga"))
        _val_clima = _ler_numero_sinal(_fontes_sinais, ("fator_clima", "risco_climatico", "indice_clima", "uv_indice", "uv"))
        if _val_clima is None and isinstance(meteo, dict):
            _risco_txt = str(meteo.get("risco", "")).lower()
            if any(_w in _risco_txt for _w in ("alto", "severo", "extremo", "high")):
                _val_clima = 75.0
            elif any(_w in _risco_txt for _w in ("moderado", "medio", "médio", "moderate")):
                _val_clima = 45.0
            elif _risco_txt:
                _val_clima = 20.0
        _val_limbico = _ler_numero_sinal(_fontes_sinais, ("carga_limbica", "olhar_limbico", "limbico", "indice_limbico", "sistema_limbico"))
        if _val_limbico is None:
            _txt_limb = _ler_texto_sinal(_fontes_sinais, ("status_limbico", "olhar_limbico", "analise_ocular_limbica")).lower()
            if any(_w in _txt_limb for _w in ("sobrecarga", "reativo", "alerta", "elevado")):
                _val_limbico = 75.0
            elif any(_w in _txt_limb for _w in ("equilibrado", "balanced", "coerente", "estavel", "estável")):
                _val_limbico = 25.0
        _val_parassimp = _ler_numero_sinal(_fontes_sinais, ("tonus_parassimpatico", "parassimpatico", "parassimpatico_pct", "indice_parassimpatico"))
        if _val_parassimp is None:
            _txt_para = _ler_texto_sinal(_fontes_sinais, ("tonus_parassimpatico", "status_parassimpatico", "sistema_parassimpatico")).lower()
            if any(_w in _txt_para for _w in ("ativo", "coerente", "active", "coherent", "alto")):
                _val_parassimp = 80.0
            elif any(_w in _txt_para for _w in ("baixo", "deprimido", "reduzido", "low")):
                _val_parassimp = 30.0
        _val_circad = _ler_numero_sinal(_fontes_sinais, ("alinhamento_circadiano", "ciclo_circadiano", "circadiano", "indice_circadiano"))
        if _val_circad is None:
            _txt_circ = _ler_texto_sinal(_fontes_sinais, ("cronobiologia_circadiana", "status_circadiano", "circadiano_decisao")).lower()
            if any(_w in _txt_circ for _w in ("alinhado", "sincronizado", "otimo", "ótimo", "coerente")):
                _val_circad = 80.0
            elif any(_w in _txt_circ for _w in ("desalinhado", "atrasado", "alterado", "desregulado")):
                _val_circad = 30.0
        _sinais_presentes = [v for v in (_val_fadiga, _val_inflam, _val_clima, _val_limbico, _val_parassimp, _val_circad) if v is not None]
        if not _sinais_presentes:
            dia_apice_val = "Sem base biométrica — realizar captura hoje para projetar Janela Ouro"
        else:
            _c_fad = max(0.0, min(100.0, _val_fadiga if _val_fadiga is not None else 40.0))
            _c_inf = max(0.0, min(100.0, _val_inflam if _val_inflam is not None else 35.0))
            _c_cli = max(0.0, min(100.0, _val_clima if _val_clima is not None else 35.0))
            _c_lim = max(0.0, min(100.0, _val_limbico if _val_limbico is not None else 40.0))
            _para_raw = max(0.0, min(100.0, _val_parassimp if _val_parassimp is not None else 60.0))
            _circ_raw = max(0.0, min(100.0, _val_circad if _val_circad is not None else 60.0))
            _c_para = 100.0 - _para_raw
            _c_circ = 100.0 - _circ_raw
            _estresse_score = int(round((0.25 * _c_fad) + (0.20 * _c_inf) + (0.15 * _c_cli) + (0.20 * _c_lim) + (0.10 * _c_para) + (0.10 * _c_circ)))
            _carga_total = (0.25 * _c_fad) + (0.25 * _c_inf) + (0.15 * _c_cli) + (0.15 * _c_lim) + (0.10 * _c_para) + (0.10 * _c_circ)
            _dias_finais = max(1, min(14, int(round(1.0 + (_carga_total / 100.0) * 6.0))))
            _dt_base = _obter_data_base_dt(ultimo_atd)
            _dt_alvo = _dt_base + datetime.timedelta(days=_dias_finais)
            _status_inf = "inflamação alta" if _c_inf >= 70.0 else ("inflamação moderada" if _c_inf >= 40.0 else "inflamação baixa")
            _acao_orient = "reforçar recuperação e reduzir carga" if (_carga_total >= 45.0 or _estresse_score >= 45) else "manter o ritmo atual"
            if _inflam_critica:
                dia_apice_val = f"ALERTA: inflamação muito alta (estresse {_estresse_score}%) — adiar Janela Ouro e reavaliar com acompanhamento"
            else:
                dia_apice_val = (
                    f"<font size=8>Golden Window estimated for {_dt_alvo.strftime('%Y-%m-%d')} ({_status_inf}, stress {_estresse_score}%) - {_acao_orient}; subject to change with follow-up if inflammation rises</font>"
                    if str(locals().get("lang", locals().get("idioma", "PT"))).upper().startswith("EN")
                    else f"<font size=8>Janela Ouro estimada em {_dt_alvo.strftime('%d/%m/%Y')} ({_status_inf}, estresse {_estresse_score}%) - {_acao_orient}; sujeita a mudança se a inflamação subir</font>"
                )
        alerta_uv_val = meteo.get("risco", t("Active Climate Monitoring" if en else "Monitoramento Climático Ativo"))
        data_coleta_val = ultimo_atd.get("data") if isinstance(ultimo_atd, dict) and ultimo_atd.get("data") else datetime.datetime.now(datetime.timezone.utc).strftime("%d/%m/%Y")

        items_cards = [
            (t("Índice de Eficiência Preditiva (IEP)"), t(f"{self.iep} / 100"), t("C2 Quantum Algorithm" if en else "Algoritmo Quântico C2"), t("Zona Verde")),
            (t("Oximetria Tecidual Conectada"), t(f"{self.oximetria}%"), t("Input Metric" if en else "Métrica de Entrada"), t("Resiliência Máxima")),
            (t("Dia Ápice Regenerativo"), t(str(dia_apice_val)), t("Janela de Ouro (830nm)"), t("Pico Circadiano")),
            (t("Frequência Sônica 528Hz"), t(f"{self.frequencia_sonica} Hz ({t('Ativo')})"), t("Ressonância Biogênica"), t("Frequência de Deus")),
            (t("Hidratação Intercelular"), t(t("98.4%")), t("Manto Hidrolipídico"), t("Resiliência Cutânea")),
            (t("Integridade do Manto"), t(t("100.0%")), t("Escudo Epidérmico"), t("Resiliência Cutânea")),
        ]
        linhas_cards = []
        for i in range(0, len(items_cards), 2):
            celulas = []
            for vetor, valor, regiao, status in items_cards[i : i + 2]:
                t_sub = Table([
                    [Paragraph(t(f"<b>{vetor}</b>"), styles["CardTitle"]), ""],
                    [Paragraph(t(f"<b>{valor}</b>"), styles["CardValue"]), ""],
                    [Paragraph(t(regiao), styles["CardRegiao"]), Paragraph(t(f"<b>{status}</b>"), styles["CardStatus"])],
                ], colWidths=[148, 103])
                t_sub.setStyle(_estilo_caixa_clara(COR_FUNDO_ZEBRA, COR_LINHA_SUTIL, 2, 4))
                celulas.append(t_sub)
            linhas_cards.append(celulas)

        bloco_cards = Table(linhas_cards, colWidths=[255, 256])
        bloco_cards.setStyle(_estilo_caixa_clara(colors.HexColor("#FFFFFF"), COR_LINHA_SUTIL, 3, 2, grid_color=COR_LINHA_SUTIL, align="CENTER"))

        hist_tratamentos = [
            t(f"[{atd.get('data') or datetime.datetime.now(datetime.timezone.utc).strftime('%d/%m/%Y')}] "
              f"{atd.get('procedimento') or atd.get('procedimento_base') or t('Atendimento')} | "
              f"Durabilidade: {atd.get('durabilidade_prevista_meses', '6.0')}")
            for atd in atendimentos_json if isinstance(atd, dict)
        ] if isinstance(atendimentos_json, list) else []
        texto_tratamentos = " | ".join(hist_tratamentos) if hist_tratamentos else t("Avaliação Biométrica Inicial")
        perfil_neuro = self.dados_preditivos_cliente.get("dados_pessoais", {}).get("perfil_neurologico", {}).get("status_dominante", t("Stable / High Performance" if en else "Estável / Alta Performance"))

        tabela_bloco_i = _tabela_bloco_chave_valor(
            t("<b>[BLOCO I] HISTÓRICO CLÍNICO DETALHADO & PARECER CLÍNICO/PACIENTE</b>"),
            [
                (t("Titular do Protocolo:"), t(self.lider)),
                (t("Perfil Neurológico:"), t(perfil_neuro)),
                (t("Data da Coleta/Procedimento:"), t(f"{data_coleta_val} ({alerta_uv_val})")),
                (t("Histórico de Tratamentos:"), t(texto_tratamentos)),
                (t("Aptidão a Procedimentos:"), t(self._avaliar_aptidao_tratamento_invasivo("Bioestimulador de Colágeno / Cirurgia"))),
                (t("Recomendação de Retorno:"), t(f"<b>{dia_apice_val}</b> ({t('Dia Ápice Regenerativo')})")),
                (t("Diretriz Tática Profissional:"), t(self._gerar_parametro_neuro_medico())),
            ],
            lbl_style, cnt_style, COR_FUNDO_ZEBRA, COR_LINHA_SUTIL,
        )

        story.extend([
            Paragraph(t("[ SECTION II: BIOLOGICAL-FINANCIAL NEXUS & CHRONOESTHETICS ]" if en else "[ SEÇÃO II: NEXO BIOLÓGICO-FINANCEIRO & CRONOESTÉTICA ]"), styles["SecSovereign"]),
            Paragraph(t(f"<b>Classificação: Confidencial / Nível C-Suite (UHNW Restricted)</b> | Titular: {self.lider}"), styles["Normal"]),
            Spacer(1, 1 * mm), bloco_cards, Spacer(1, 5), tabela_bloco_i, PageBreak(),
        ])
        story.append(Paragraph("Atencao, melhor dia para tomada de decisao, para fechar negocios: " + (__import__('json').loads(__import__('pathlib').Path('core/_decisao_simulada.json').read_text(encoding='utf-8')).get('data_decisao', '2026-12-24') if __import__('pathlib').Path('core/_decisao_simulada.json').exists() else '2026-12-24'), styles['Normal']))

        checksum_quantum = hashlib.sha256(str(self.pontos_base).encode("utf-8")).hexdigest()[:32]
        story.extend([
            Paragraph(t("[ TECHNICAL ANNEX: TELEMETRY, ASSESSMENT & ACTION PLANS ]" if en else "[ ANEXO TÉCNICO: TELEMETRIA, AVALIAÇÃO & PLANOS DE AÇÃO ]"), styles["SecSovereign"]),
            Paragraph(t(f"<b>Titular:</b> {self.lider} | <b>{'UHNW Global Audit' if en else 'Auditoria UHNW Global'}</b>"), styles["Normal"]),
            Spacer(1, 4),
            _tabela_bloco_chave_valor(
                t("<b>[BLOCO II] TELEMETRIA CLÍNICA INTERNA & AVALIAÇÃO AVANÇADA</b>"),
                [
                    (t("Estabilidade Microvascular:"), t(f"{'Thermal Factor' if en else 'Fator Térmico'}: <font color='#046A38'><b>{self.oximetria}%</b></font>")),
                    (t("Balanço Higrométrico:"), t(f"{'Relative Humidity' if en else 'Umidade Relativa'}: <font color='#046A38'><b>98.4%</b></font>")),
                    (t("Índice Global de Fadiga:"), t(f"<font color='#046A38'><b>25.7 / 100</b></font> ({t('Low' if en else 'Baixo')})")),
                    (t("Tônus Muscular:"), t(f"<font color='#046A38'><b>15 {'oscillations/min' if en else 'oscilações/min'}</b></font> ({t('Balanced' if en else 'Equilibrado')})")),
                ],
                lbl_style, cnt_style, COR_FUNDO_ZEBRA, COR_LINHA_SUTIL,
            ),
            Spacer(1, 5),
            _tabela_bloco_chave_valor(
                t("<b>[BLOCO III] VETORES DE AVALIAÇÃO FORENSE & TRICOLOGIA</b>"),
                [
                    (t("Anatomia Muscular:"), t(self._gerar_diagnostico_tricologia_superficie())),
                    (t("Visagismo & Tricologia:"), t(f"{'Biogenic Coherence' if en else 'Coerência Biogênica'}: <font color='#046A38'><b>{self.coerencia_biogenica}</b></font>")),
                ],
                lbl_style, cnt_style, COR_FUNDO_ZEBRA, COR_LINHA_SUTIL,
            ),
            Spacer(1, 5),
            _tabela_bloco_chave_valor(
                t("<b>[BLOCO IV] PLANOS DE AÇÃO DE ALTA PERFORMANCE</b>"),
                [
                    (t("Pilar I (Modulação):"), t("Botulinum Toxin in Upper Third with symmetry control and expressive dynamics." if en else "Toxina Botulínica no Terço Superior com controle de simetria e dinâmica expressiva.")),
                    (t("Pilar II (Escultura):"), t("Beard geometry mapped via guia a laser and golden facial proportion." if en else "Geometria da Barba mapeada por guia a laser e proporção facial áurea.")),
                    (t("Pilar III (Estímulo):"), t(f"{'LED therapy' if en else 'LEDterapia'} <font color='#046A38'><b>830nm</b></font> + {'Frequency' if en else 'Frequência'} <font color='#046A38'><b>{self.frequencia_sonica}Hz</b></font> {'for cellular biostimulation.' if en else 'para bioestimulação celular.'}")),
                ],
                lbl_style, cnt_style, COR_FUNDO_ZEBRA, COR_LINHA_SUTIL,
            ),
            Spacer(1, 5),
            Paragraph(t(f"<b>Checksum C2 Quantum:</b> {checksum_quantum}"), styles["Normal"]),
            Paragraph(t(f"<b>Registro Temporal Global:</b> {self.timestamp_exec}"), styles["Normal"]),
        ])

        story.extend(self._gerar_folha_historico_anual(chave_doc=chave_doc, caminho_grafico_hist=caminho_grafico_hist))
        doc.build(story, onFirstPage=_desenhar_elementos_pagina, onLaterPages=_desenhar_elementos_pagina)
        self.ultimo_tempo_s = round(time.perf_counter() - t0, 3)
        print(f"[TEMPO PDF] {self.lang}: {self.ultimo_tempo_s}s")
        return str(caminho_salvamento)


def gerar_dossie_auditoria(dados_paciente: Dict[str, Any]) -> str:
    nome_lider = str(dados_paciente.get("nome") or dados_paciente.get("cliente") or dados_paciente.get("ceo_name") or "Holder Soberano").strip()
    empresa = str(dados_paciente.get("empresa") or dados_paciente.get("company_name") or "Thierry Technology Concept Global").strip()
    lang = str(dados_paciente.get("idioma") or dados_paciente.get("lang") or "PT").strip().upper() or "PT"
    horizonte_raw = dados_paciente.get("horizonte") or dados_paciente.get("horizon") or dados_paciente.get("horizon_years") or 15
    try:
        horizonte = max(1, int(horizonte_raw))
    except (TypeError, ValueError):
        horizonte = 15

    engine = C2SovereignIntelligenceEngine(ceo_name=nome_lider, company_name=empresa, lang=lang, horizon=horizonte)
    engine.lider = nome_lider

    detalhes_atendimento = dados_paciente.get("detalhes_atendimento") or {
        "id_atendimento": f"ATD-{datetime.datetime.now().strftime('%Y%m%d-%H%M%S')}",
        "data": datetime.datetime.now().strftime("%d/%m/%Y"),
        "procedimento": dados_paciente.get("procedimento", "Avaliação Biométrica e Protocolo Global C2"),
        "metricas_de_entrada": {"oximetria_tecidual": f"{engine.oximetria}%", "nivel_inflamacao_inicial": engine.nivel_inflamacao},
        "modulo_preditivo_autonomo": {"indice_eficiencia_preditiva_iep": engine.iep, "durabilidade_prevista_meses": 6.0},
    }
    engine.salvar_atendimento_atual_no_json(detalhes_atendimento)

    atendimentos = engine.dados_preditivos_cliente.get("atendimentos", [])
    dias_decorridos, anos_decorridos = 0, 0.1
    if isinstance(atendimentos, list) and len(atendimentos) > 1:
        try:
            data_primeiro = datetime.datetime.strptime(
                str(atendimentos[0].get("data") or datetime.datetime.now(datetime.timezone.utc).strftime("%d/%m/%Y"))[:10], "%d/%m/%Y",
            )
            dias_decorridos = max(0, (datetime.datetime.now() - data_primeiro).days)
            anos_decorridos = max(0.1, dias_decorridos / 365.25)
        except Exception:
            pass

    if dias_decorridos <= 7:
        pasta_ciclo = "01_Semanal"
    elif dias_decorridos <= 15:
        pasta_ciclo = "02_Quinzenal"
    elif dias_decorridos <= 30:
        pasta_ciclo = "03_Mensal"
    elif dias_decorridos <= 90:
        pasta_ciclo = "04_Trimestral"
    elif dias_decorridos <= 180:
        pasta_ciclo = "05_Semestral"
    elif dias_decorridos <= 270:
        pasta_ciclo = "06_9_Meses"
    else:
        ano_inteiro = int(max(1, round(anos_decorridos)))
        pasta_ciclo = f"{ano_inteiro}_Ano" if ano_inteiro == 1 else f"{ano_inteiro:02d}_Anos"

    pasta_cliente_ciclo = BASE_DIR.parent / "pdfs_finais" / nome_lider.replace(" ", "_") / pasta_ciclo
    pasta_cliente_ciclo.mkdir(parents=True, exist_ok=True)
    caminho_saida = pasta_cliente_ciclo / f"Dossie_Sovereign_{pasta_ciclo}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    resultado = engine.gerar_pdf_defensivo_soberano(str(caminho_saida), lang=lang)
    return str(resultado) if resultado else str(caminho_saida)


class BiogenEngine(C2SovereignIntelligenceEngine):
    """Alias de compatibilidade para motores legados que herdam BiogenEngine."""
    pass


class SovereignC2DefenseEngine(C2SovereignIntelligenceEngine):
    """Ponte compatível com chamadas do gateway C2 e módulos diagnósticos."""
    def __init__(
        self, codinome_lider: Optional[str] = None, entidade_soberana: Optional[str] = None,
        setor_atuacao: Optional[str] = None, aum_bilhoes_eur: Optional[float] = None,
        fator_ameaca_mercado: Optional[float] = None, **kwargs: Any,
    ) -> None:
        super().__init__(
            ceo_name=codinome_lider or kwargs.pop("ceo_name", "Holder Soberano"),
            company_name=entidade_soberana or kwargs.pop("company_name", "Thierry Technology Concept Global"),
            segment=setor_atuacao or kwargs.pop("segment", "UHNW / Sovereign Bio-Finance"),
            aum=float(aum_bilhoes_eur if aum_bilhoes_eur is not None else kwargs.pop("aum", 25.0)),
            ameaca=float(fator_ameaca_mercado if fator_ameaca_mercado is not None else kwargs.pop("ameaca", 0.18)),
            **kwargs,
        )


if __name__ == "__main__":
    os.makedirs(os.path.join(ROOT_DIR, "pdfs_finais"), exist_ok=True)
    arquivo_gerado = gerar_dossie_auditoria({
        "nome": "Genilson Rodrigues",
        "empresa": "Thierry Technology Concept Global",
        "idioma": "PT",
    })
    print(f"Dashboard UHNW gerado com sucesso! Arquivado em: {arquivo_gerado}")


