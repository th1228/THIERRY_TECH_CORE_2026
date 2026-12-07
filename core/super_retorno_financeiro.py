# -*- coding: utf-8 -*-
from datetime import datetime
from functools import lru_cache
import hashlib
import io
import os
import re as _ttc_re
from typing import Any, Callable, Dict, List, Optional, Tuple
import unicodedata

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


@lru_cache(maxsize=4096)
def _remover_acentos(texto: str) -> str:
    nfkd = unicodedata.normalize("NFKD", str(texto))
    sem_acento = "".join(ch for ch in nfkd if not unicodedata.combining(ch))
    return sem_acento.replace("°", "")


_RAW_SUBS_BLOQ: Tuple[Tuple[str, str], ...] = (
    (r"cutaneous irritation\s*simplex\s*virale?", "cutaneous sensitivity"),
    (r"simplex\s*virale?", "viral sensitivity"),
    (r"cutaneous irritation", "cutaneous sensitivity"),
)

_RAW_SUBS_EN: Tuple[Tuple[str, str], ...] = (
    (r"an[aá]lise\s+de\s+lideran[cç]a\s+facial\s+e\s+elite(?:\s+tier-?1)?", "FACIAL LEADERSHIP ANALYSIS & TIER-1 ELITE"),
    (r"\bgest[aã]o\s+e\s+super\s+retorno\s+financeiro\b", "Governance & Executive ROI"),
    (r"\bsuper\s+financial\s+return\b", "Executive ROI & Capital Valuation"),
    (r"\bsuper\s+retorno\s+financeiro\b", "Executive ROI & Capital Valuation"),
    (r"\bretorno\s+financeiro\b", "Executive ROI"),
    (r"\bpreserva[cç][aã]o\s+de\s+capital\b", "Capital Preservation"),
    (r"\bcapital\s+de\s+imagem\b", "Image Equity"),
    (r"\blideran[cç]a\s+facial\b", "Facial Leadership"),
    (r"\blideran[cç]a\b", "Leadership"),
    (r"\ban[aá]lise\b", "Analysis"),
    (r"\ban[aá]lises\b", "Analyses"),
    (r"\bselamento\b", "cuticle sealing"),
    (r"\brecomendacao\b", "technical guidance"),
    (r"\bdiagnostico\b", "assessment"),
    (r"\bhidratacao\b", "hydration"),
    (r"\bprojecao\b", "projection"),
    (r"\blongevidade\b", "longevity"),
    (r"\bdensidade\b", "density"),
    (r"\bcouro cabeludo\b", "scalp tissue"),
    (r"\bqueda\s+hair\b", "hair shedding"),
    (r"\bqueda\s+capilar\b", "hair shedding"),
    (r"\bcapilar\b", "hair"),
    (r"\bfios\b", "strands"),
    (r"\btitular\b", "holder"),
    (r"\bemissao\b", "issuance"),
    (r"\bpatrimonio\b", "equity"),
    (r"\brelat[oó]rio\b", "report"),
    (r"\bor[cç]amento\b", "budget"),
    (r"\banos\b", "years"),
    (r"\bano\b", "year"),
    (r"\btecnologia\b", "technology"),
    (r"\binovacao\b", "innovation"),
    (r"\bexecutivo\b", "executive"),
    (r"\bexecutiva\b", "executive"),
    (r"\bcliente\b", "client"),
    (r"\bauditoria\b", "audit"),
    (r"\bgovernanca\b", "governance"),
    (r"\bseguranca\b", "security"),
    (r"\bcen[aá]rio\b", "Scenario"),
    (r"\bcen[aá]rios\b", "Scenarios"),
    (r"\bm[oó]dulo\b", "Module"),
    (r"\bm[oó]dulos\b", "Modules"),
    (r"\bris[cç]o\b", "Risk"),
    (r"\briscos\b", "Risks"),
    (r"\bperda\b", "Loss"),
    (r"\bperdas\b", "Losses"),
    (r"\bevitada\b", "Avoided"),
    (r"\bmitigada\b", "Mitigated"),
    (r"\breten[cç][aã]o\b", "Retention"),
    (r"\bassegurado\b", "Insured"),
    (r"\bdedut[ií]vel\b", "Deductible"),
    (r"\bsegmento\b", "Segment"),
    (r"\bmercado\b", "Market"),
    (r"\btaxa\b", "Rate"),
    (r"\btaxas\b", "Rates"),
    (r"\bvalor\b", "Value"),
    (r"\bvalores\b", "Values"),
    (r"\bcertifica[cç][aã]o\b", "Certification"),
    (r"\bautenticidade\b", "Authenticity"),
    (r"\bchancela\b", "Seal"),
    (r"\bpara\b", "for"),
    (r"\bcom\b", "with"),
    (r"\bsem\b", "without"),
    (r"\bsob\b", "under"),
    (r"\bentre\b", "between"),
    (r"\bcontra\b", "against"),
)

_COMPILED_BLOQ: Tuple[Tuple[_ttc_re.Pattern[str], str], ...] = tuple(
    (_ttc_re.compile(pat, flags=_ttc_re.IGNORECASE), rep) for pat, rep in _RAW_SUBS_BLOQ
)
_COMPILED_EN: Tuple[Tuple[_ttc_re.Pattern[str], str], ...] = tuple(
    (_ttc_re.compile(pat, flags=_ttc_re.IGNORECASE), rep) for pat, rep in _RAW_SUBS_EN
)
_RE_QUEBRA_SENTENCA = _ttc_re.compile(r"\.\s+([A-Z])")


@lru_cache(maxsize=4096)
def _limpar_texto_cacheado(txt: str, is_en: bool) -> str:
    for pat, rep in _COMPILED_BLOQ:
        txt = pat.sub(rep, txt)
    if is_en:
        for pat, rep in _COMPILED_EN:
            txt = pat.sub(rep, txt)
        txt = _remover_acentos(txt)
    return _RE_QUEBRA_SENTENCA.sub(r".\n\n\1", txt)


def _ttc_limpar_texto(txt: Any, lang: str = "EN") -> Any:
    if not isinstance(txt, str):
        return txt
    is_en = str(lang).upper().startswith("EN")
    return _limpar_texto_cacheado(txt, is_en)


try:
    from padrao_pdf import aplicar_marca_dagua_padrao as _padrao_wm_fn  # type: ignore[import-not-found]
except ImportError:
    try:
        from core.padrao_pdf import aplicar_marca_dagua_padrao as _padrao_wm_fn  # type: ignore[import-not-found]
    except ImportError:
        _padrao_wm_fn = None

try:
    from core.dicionario_retorno_financeiro import (
        PILARES_AUDITORIA_ROI,
        TEXTOS_ROI,
        obter_pilar_roi,
        obter_textos_roi,
    )
except ImportError:
    from dicionario_retorno_financeiro import (
        PILARES_AUDITORIA_ROI,
        TEXTOS_ROI,
        obter_pilar_roi,
        obter_textos_roi,
    )

_grafico_fn: Optional[Callable[..., List[Any]]] = None
try:
    from core.retorno_financeiro import gerar_grafico_retorno_financeiro as _imported_grafico
    _grafico_fn = _imported_grafico
except ImportError:
    try:
        from retorno_financeiro import gerar_grafico_retorno_financeiro as _imported_grafico_local
        _grafico_fn = _imported_grafico_local
    except ImportError:
        _grafico_fn = None


A4_LARGURA_PT, A4_ALTURA_PT = A4
MARGEM_ESQUERDA_PT = 55.14
MARGEM_DIREITA_PT = 55.14
MARGEM_SUPERIOR_PT = 42.0
MARGEM_INFERIOR_PT = 42.0
LARGURA_UTIL_A4_PT = round(A4_LARGURA_PT - MARGEM_ESQUERDA_PT - MARGEM_DIREITA_PT, 1)

TITULO_CLARO = colors.HexColor("#0F172A")
TEXTO_CLARO = colors.HexColor("#1E293B")
SUBTEXTO_CLARO = colors.HexColor("#475569")
VERDE_METRICA = colors.HexColor("#065F46")
ARDOSIA_METRICA = colors.HexColor("#475569")
OURO_DETALHE = colors.HexColor("#B8860B")
FUNDO_TABELA_CLARO = colors.HexColor("#F1F5F9")
LINHA_CLARA_1 = colors.HexColor("#FFFFFF")
LINHA_CLARA_2 = colors.HexColor("#F8FAFC")
BORDA_CLARA = colors.HexColor("#CBD5E1")

CHAVES_VERDE = {
    "t1_l1_nome",
    "t2_l2_nome",
    "t4_l2_nome",
    "t4_l3_nome",
    "t5_l1_nome",
    "t7_l1_nome",
    "t7_l2_nome",
    "t8_l1_nome",
    "t8_l2_nome",
    "t8_l3_nome",
}

CHAVES_ARDOSIA = {
    "t1_l2_nome",
    "t2_l3_nome",
    "t3_l1_nome",
    "t3_l3_nome",
    "t5_l2_nome",
    "t5_l3_nome",
}

_TEXTOS_MOTOR = {
    "PT": {
        "th_indicador": "INDICADOR / PARÂMETRO",
        "th_valor": "VALOR / REFERÊNCIA",
        "th_analise": "LEITURA TÉCNICA",
        "sufixo_aa": "a.a.",
        "status_ativo": "ATIVO / C2",
        "status_pronto": "CONSOLIDADO",
        "status_aprovado": "VALIDADO",
        "doc_titulo_pdf": "Auditoria Executiva e Preservação de Capital (A4)",
        "marca_principal": "THIERRY TECHNOLOGY CONCEPT GLOBAL",
        "marca_subtitulo": "• ANÁLISE DE LIDERANÇA FACIAL E ELITE TIER-1 •",
    },
    "EN": {
        "th_indicador": "INDICATOR / PARAMETER",
        "th_valor": "VALUE / BENCHMARK",
        "th_analise": "TECHNICAL ASSESSMENT",
        "sufixo_aa": "p.a.",
        "status_ativo": "ACTIVE / C2",
        "status_pronto": "CONSOLIDATED",
        "status_aprovado": "VALIDATED",
        "doc_titulo_pdf": "Executive ROI & Capital Valuation (A4)",
        "marca_principal": "THIERRY TECHNOLOGY CONCEPT GLOBAL",
        "marca_subtitulo": "• FACIAL LEADERSHIP ANALYSIS & TIER-1 ELITE •",
    },
}


def _num(valor: Any, padrao: float = 0.0) -> float:
    try:
        v = float(valor)
        if v != v:
            return float(padrao)
        return v
    except Exception:
        return float(padrao)


def _formatar_eur(valor: Any, lang: str = "PT") -> str:
    v = _num(valor, 0.0)
    if str(lang).upper().startswith("EN"):
        return f"€ {v:,.2f}"
    return f"€ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


class C2SovereignROIEngine:
    """Motor de auditoria financeira e preservação patrimonial de imagem (Motor 2 - A4 - Fundo Claro)."""

    def __init__(
        self,
        holder: str = "CLIENTE UHNW",
        idade: int = 45,
        lang: str = "PT",
        dados_caso: Optional[Dict[str, Any]] = None,
        market_segment: Optional[str] = None,
        cor_marca_dagua: str = "#046A38",
        **kwargs: Any,
    ):
        dados: Dict[str, Any] = dict(dados_caso or {})
        if market_segment is not None and "market_segment" not in dados:
            dados["market_segment"] = market_segment
        for chave, valor in kwargs.items():
            if valor is not None and chave not in dados:
                dados[chave] = valor

        idioma_raw: str = str(lang or dados.get("lang") or "PT").strip().upper()
        self.lang: str = "EN" if idioma_raw.startswith("EN") else "PT"
        self.t: Dict[str, str] = obter_textos_roi(self.lang)
        self.ui: Dict[str, str] = _TEXTOS_MOTOR[self.lang]
        self.cor_marca_dagua: str = str(dados.get("cor_marca_dagua") or cor_marca_dagua or "#046A38")

        titular_bruto = str(dados.get("holder") or holder or ("UHNW CLIENT" if self.lang == "EN" else "CLIENTE UHNW")).strip()
        self.holder: str = self._txt(titular_bruto)
        self.idade: int = int(_num(dados.get("idade", idade), 45))

        segmento_padrao = "Technology & Innovation" if self.lang == "EN" else "Tecnologia e Inovação"
        self.market_segment: str = self._txt(str(dados.get("market_segment") or segmento_padrao).strip())
        self.auditor: str = self._txt(str(dados.get("auditor") or "Thierry Technology Concept Global").strip())

        self.cde: float = _num(dados.get("cde"), 78.5)
        self.estresse: float = _num(dados.get("estresse"), 0.22)
        self.temperatura: float = _num(dados.get("temperatura"), 24.5)
        self.umidade: float = _num(dados.get("umidade"), 58.0)

        self.distancia_malar_mandibula: float = _num(dados.get("distancia_malar_mandibula"), 46.8)
        self.deficit_sustentacao: float = _num(
            dados.get("deficit_sustentacao"),
            max(4.0, round(100.0 - self.cde, 1)),
        )

        self.asset_decay_rate: float = _num(dados.get("asset_decay_rate"), 8.4)
        self.image_capital: float = _num(dados.get("image_capital"), 1250000.0)
        self.perda_capital_15_anos: float = _num(
            dados.get("perda_capital_15_anos"),
            self.image_capital * min(0.85, (self.asset_decay_rate / 100.0) * 6.5),
        )

        self.custo_setup: float = _num(dados.get("custo_setup"), 75000.0)
        self.perda_mitigada_evitada: float = _num(
            dados.get("perda_mitigada_evitada"),
            max(self.custo_setup * 2.5, self.perda_capital_15_anos * 0.72),
        )
        roi_informado = dados.get("roi_acumulado", dados.get("roi_absoluto"))
        self.roi_acumulado: float = _num(
            roi_informado,
            ((self.perda_mitigada_evitada - self.custo_setup) / max(1.0, self.custo_setup)) * 100.0,
        )
        self.roi_absoluto: float = self.roi_acumulado

        self.cenario_amortecido: float = _num(
            dados.get("cenario_amortecido"),
            self.perda_capital_15_anos * 0.25,
        )
        self.cenario_base: float = _num(
            dados.get("cenario_base"),
            self.perda_capital_15_anos * 0.65,
        )
        self.cenario_critico: float = _num(
            dados.get("cenario_critico"),
            self.perda_capital_15_anos * (1.0 + self.estresse),
        )

        self.modulo_1: float = _num(dados.get("modulo_1"), 18000.0)
        self.modulo_2: float = _num(dados.get("modulo_2"), 32000.0)
        self.modulo_3: float = _num(dados.get("modulo_3"), 25000.0)

        self.sla_retencao: float = _num(
            dados.get("sla_retencao"),
            max(90.0, 100.0 - self.deficit_sustentacao * 0.12),
        )
        self.valor_assegurado_15a: float = _num(
            dados.get("valor_assegurado_15a"),
            self.perda_mitigada_evitada,
        )
        self.dedutivel_pqc: float = _num(dados.get("dedutivel_pqc"), 0.0)

        base_hash: str = f"{self.holder}|{self.idade}|{self.cde}|{self.roi_acumulado}|{self.market_segment}"
        self.audit_hash: str = str(
            dados.get("audit_hash") or hashlib.sha256(base_hash.encode("utf-8")).hexdigest()
        )
        self.public_key: str = str(
            dados.get("public_key") or f"PUB-C2-{self.audit_hash[:16].upper()}"
        )
        self.block_auth: str = str(
            dados.get("block_auth") or f"AUTH-GLOBAL-{self.audit_hash[16:28].upper()}"
        )

    def _txt(self, valor: Any) -> str:
        if valor is None:
            return ""
        s = str(valor)
        if self.lang == "EN":
            return _limpar_texto_cacheado(s, True)
        return s

    def _get_t(self, chave: str) -> str:
        return self._txt(self.t.get(chave, chave))

    def _desenhar_marca_dagua(self, canvas: Canvas, doc: SimpleDocTemplate) -> None:
        titulo_principal = self._txt(self.ui["marca_principal"])
        subtitulo = self._txt(self.ui["marca_subtitulo"])

        if callable(_padrao_wm_fn):
            try:
                _padrao_wm_fn(
                    canvas,
                    doc,
                    titulo=titulo_principal,
                    subtitulo=subtitulo,
                    cor_hex=self.cor_marca_dagua,
                )
                return
            except TypeError:
                try:
                    _padrao_wm_fn(canvas, doc)
                    return
                except Exception:
                    pass
            except Exception:
                pass

        cor_base = colors.HexColor(self.cor_marca_dagua or "#046A38")
        eh_ouro = str(self.cor_marca_dagua or "").strip().lower() in ("#8c6d3f", "ouro", "ouro_champanhe")
        alpha_titulo = 0.070 if eh_ouro else 0.060
        alpha_sub = 0.085 if eh_ouro else 0.075

        for pos_y in (A4_ALTURA_PT * 0.77, A4_ALTURA_PT * 0.50, A4_ALTURA_PT * 0.23):
            canvas.saveState()
            canvas.translate(A4_LARGURA_PT / 2.0, pos_y)
            canvas.rotate(35)
            canvas.setFillColor(cor_base)
            if hasattr(canvas, "setFillAlpha"):
                canvas.setFillAlpha(alpha_titulo)
            canvas.setFont("Helvetica-Bold", 16)
            canvas.drawCentredString(0, 8, titulo_principal)
            if hasattr(canvas, "setFillAlpha"):
                canvas.setFillAlpha(alpha_sub)
            canvas.setFont("Helvetica-Bold", 9)
            canvas.drawCentredString(0, -7, subtitulo)
            canvas.restoreState()

    def _estilos(self) -> Dict[str, ParagraphStyle]:
        base = getSampleStyleSheet()
        return {
            "titulo": ParagraphStyle(
                "ROI_A4_Titulo",
                parent=base["Heading1"],
                fontName="Helvetica-Bold",
                fontSize=12.5,
                leading=15.5,
                textColor=TITULO_CLARO,
                spaceAfter=2,
            ),
            "subtitulo": ParagraphStyle(
                "ROI_A4_Subtitulo",
                parent=base["Normal"],
                fontName="Helvetica",
                fontSize=7.2,
                leading=9.8,
                textColor=SUBTEXTO_CLARO,
                spaceAfter=6,
            ),
            "meta": ParagraphStyle(
                "ROI_A4_Meta",
                parent=base["Normal"],
                fontName="Helvetica",
                fontSize=7.2,
                leading=9.8,
                textColor=TEXTO_CLARO,
                spaceAfter=3,
            ),
            "secao": ParagraphStyle(
                "ROI_A4_Secao",
                parent=base["Heading2"],
                fontName="Helvetica-Bold",
                fontSize=8.8,
                leading=11.5,
                textColor=TITULO_CLARO,
                spaceBefore=8,
                spaceAfter=2,
            ),
            "desc": ParagraphStyle(
                "ROI_A4_Desc",
                parent=base["Normal"],
                fontName="Helvetica",
                fontSize=7.2,
                leading=9.6,
                textColor=SUBTEXTO_CLARO,
                spaceAfter=4,
            ),
            "th": ParagraphStyle(
                "ROI_A4_TH",
                parent=base["Normal"],
                fontName="Helvetica-Bold",
                fontSize=7.1,
                leading=9.2,
                textColor=TITULO_CLARO,
            ),
            "td_b": ParagraphStyle(
                "ROI_A4_TDB",
                parent=base["Normal"],
                fontName="Helvetica-Bold",
                fontSize=7.0,
                leading=9.2,
                textColor=TITULO_CLARO,
            ),
            "td_verde": ParagraphStyle(
                "ROI_A4_TDVerde",
                parent=base["Normal"],
                fontName="Helvetica-Bold",
                fontSize=7.0,
                leading=9.2,
                textColor=VERDE_METRICA,
            ),
            "td_ardosia": ParagraphStyle(
                "ROI_A4_TDArdosia",
                parent=base["Normal"],
                fontName="Helvetica-Bold",
                fontSize=7.0,
                leading=9.2,
                textColor=ARDOSIA_METRICA,
            ),
            "td": ParagraphStyle(
                "ROI_A4_TD",
                parent=base["Normal"],
                fontName="Helvetica",
                fontSize=7.0,
                leading=9.2,
                textColor=TEXTO_CLARO,
            ),
        }

    def _estilo_valor(self, chave_metrica: str, est: Dict[str, ParagraphStyle]) -> ParagraphStyle:
        if chave_metrica in CHAVES_VERDE:
            return est["td_verde"]
        if chave_metrica in CHAVES_ARDOSIA:
            return est["td_ardosia"]
        return est["td_b"]

    def _tabela_secao(
        self,
        titulo_key: str,
        desc_key: Optional[str],
        linhas: List[tuple],
        est: Dict[str, ParagraphStyle],
    ) -> List[Any]:
        blocos: List[Any] = [Paragraph(self._get_t(titulo_key), est["secao"])]
        if desc_key and self.t.get(desc_key):
            blocos.append(Paragraph(self._get_t(desc_key), est["desc"]))

        col_indicador: float = round(LARGURA_UTIL_A4_PT * 0.34, 1)
        col_valor: float = round(LARGURA_UTIL_A4_PT * 0.20, 1)
        col_analise: float = round(LARGURA_UTIL_A4_PT - col_indicador - col_valor, 1)

        dados_tab: List[List[Any]] = [
            [
                Paragraph(self._txt(self.ui["th_indicador"]), est["th"]),
                Paragraph(self._txt(self.ui["th_valor"]), est["th"]),
                Paragraph(self._txt(self.ui["th_analise"]), est["th"]),
            ]
        ]
        for nome_k, valor_txt, desc_k in linhas:
            estilo_val = self._estilo_valor(nome_k, est)
            dados_tab.append(
                [
                    Paragraph(self._get_t(nome_k), est["td_b"]),
                    Paragraph(self._txt(valor_txt), estilo_val),
                    Paragraph(self._get_t(desc_k), est["td"]),
                ]
            )

        tabela = Table(dados_tab, colWidths=[col_indicador, col_valor, col_analise])
        tabela.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), FUNDO_TABELA_CLARO),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [LINHA_CLARA_1, LINHA_CLARA_2]),
                    ("BOX", (0, 0), (-1, -1), 0.5, BORDA_CLARA),
                    ("INNERGRID", (0, 0), (-1, -1), 0.35, BORDA_CLARA),
                    ("LINEBELOW", (0, 0), (-1, 0), 1.0, OURO_DETALHE),
                    ("TOPPADDING", (0, 0), (-1, -1), 3.5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
                    ("LEFTPADDING", (0, 0), (-1, -1), 5.0),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 5.0),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ]
            )
        )
        blocos.append(tabela)
        return blocos

    def construir_story(self) -> List[Any]:
        est = self._estilos()
        data_emissao: str = datetime.now().strftime("%d/%m/%Y %H:%M")
        fmt = lambda v: _formatar_eur(v, self.lang)
        temp_str = f"{self.temperatura:.1f}C" if self.lang == "EN" else f"{self.temperatura:.1f}°C"

        story: List[Any] = [
            Paragraph(self._get_t("doc_titulo"), est["titulo"]),
            Paragraph(self._get_t("doc_subtitulo"), est["subtitulo"]),
            Paragraph(
                self._txt(
                    f"<b>{self._get_t('meta_titular')}</b> <font color='#065F46'><b>{self.holder.upper()}</b></font> • "
                    f"<b>{self._get_t('meta_idade')}</b> {self.idade} • "
                    f"<b>{self._get_t('meta_emissao')}</b> {data_emissao} • "
                    f"<b>{self._get_t('meta_auditor')}</b> {self.auditor}"
                ),
                est["meta"],
            ),
            Paragraph(
                self._txt(
                    f"<b>{self._get_t('block_auth')}</b> {self.block_auth} • "
                    f"<b>{self._get_t('integrity_hash')}</b> {self.audit_hash[:24]}... • "
                    f"<b>{self._get_t('public_key')}</b> {self.public_key}"
                ),
                est["desc"],
            ),
        ]

        secoes: List[tuple] = [
            (
                "sec1_titulo",
                None,
                [
                    ("t1_l1_nome", f"{self.cde:.1f} pts", "t1_l1_desc"),
                    ("t1_l2_nome", f"{self.estresse * 100:.1f}%", "t1_l2_desc"),
                    ("t1_l3_nome", f"{temp_str} / {self.umidade:.0f}%", "t1_l3_desc"),
                ],
            ),
            (
                "sec2_titulo",
                "sec2_desc",
                [
                    ("t2_l1_nome", f"{self.distancia_malar_mandibula:.1f} mm", "t2_l1_desc"),
                    ("t2_l2_nome", f"{self.cde:.1f}%", "t2_l2_desc"),
                    ("t2_l3_nome", f"{self.deficit_sustentacao:.1f}%", "t2_l3_desc"),
                ],
            ),
            (
                "sec3_titulo",
                "sec3_desc",
                [
                    ("t3_l1_nome", f"{self.asset_decay_rate:.2f}% {self._txt(self.ui['sufixo_aa'])}", "t3_l1_desc"),
                    ("t3_l2_nome", fmt(self.image_capital), "t3_l2_desc"),
                    ("t3_l3_nome", fmt(self.perda_capital_15_anos), "t3_l3_desc"),
                ],
            ),
            (
                "sec4_titulo",
                None,
                [
                    ("t4_l1_nome", fmt(self.custo_setup), "t4_l1_desc"),
                    ("t4_l2_nome", fmt(self.perda_mitigada_evitada), "t4_l2_desc"),
                    ("t4_l3_nome", f"{self.roi_acumulado:+.1f}%", "t4_l3_desc"),
                ],
            ),
            (
                "sec5_titulo",
                "sec5_desc",
                [
                    ("t5_l1_nome", fmt(self.cenario_amortecido), "t5_l1_desc"),
                    ("t5_l2_nome", fmt(self.cenario_base), "t5_l2_desc"),
                    ("t5_l3_nome", fmt(self.cenario_critico), "t5_l3_desc"),
                ],
            ),
            (
                "sec6_titulo",
                "sec6_desc",
                [
                    ("t6_l1_nome", fmt(self.modulo_1), "t6_l1_desc"),
                    ("t6_l2_nome", fmt(self.modulo_2), "t6_l2_desc"),
                    ("t6_l3_nome", fmt(self.modulo_3), "t6_l3_desc"),
                ],
            ),
            (
                "sec7_titulo",
                "sec7_desc",
                [
                    ("t7_l1_nome", f"{self.sla_retencao:.2f}%", "t7_l1_desc"),
                    ("t7_l2_nome", fmt(self.valor_assegurado_15a), "t7_l2_desc"),
                    ("t7_l3_nome", fmt(self.dedutivel_pqc), "t7_l3_desc"),
                ],
            ),
            (
                "sec8_titulo",
                "sec8_desc",
                [
                    ("t8_l1_nome", self._txt(self.ui["status_ativo"]), "t8_l1_desc"),
                    ("t8_l2_nome", self._txt(self.ui["status_pronto"]), "t8_l2_desc"),
                    ("t8_l3_nome", self._txt(self.ui["status_aprovado"]), "t8_l3_desc"),
                ],
            ),
        ]

        for sec_k, desc_k, linhas in secoes:
            story.extend(self._tabela_secao(sec_k, desc_k, linhas, est))

        if _grafico_fn is not None:
            try:
                payload_caso: Dict[str, Any] = {
                    "holder": self.holder,
                    "idade": self.idade,
                    "lang": self.lang,
                    "market_segment": self.market_segment,
                    "cde": self.cde,
                    "deficit_sustentacao": self.deficit_sustentacao,
                    "asset_decay_rate": self.asset_decay_rate,
                    "image_capital": self.image_capital,
                    "perda_capital_15_anos": self.perda_capital_15_anos,
                    "perda_mitigada_evitada": self.perda_mitigada_evitada,
                    "custo_setup": self.custo_setup,
                    "roi_acumulado": self.roi_acumulado,
                    "roi_absoluto": self.roi_acumulado,
                    "estresse": self.estresse,
                    "audit_hash": self.audit_hash,
                }
                blocos_grafico: List[Any] = _grafico_fn(
                    indice_potencial=min(100.0, max(20.0, self.cde)),
                    fator_conversao=max(0.8, min(1.5, 1.0 + (self.roi_acumulado / 1000.0))),
                    largura_pt=LARGURA_UTIL_A4_PT,
                    altura_pt=205.0,
                    espaco_antes_pt=4.0,
                    identificador=self.holder,
                    dados_caso=payload_caso,
                    lang=self.lang,
                )
                if blocos_grafico:
                    story.append(PageBreak())
                    story.extend(blocos_grafico)
            except Exception:
                pass

        return story

    def gerar_pdf_bytes(self) -> bytes:
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            leftMargin=MARGEM_ESQUERDA_PT,
            rightMargin=MARGEM_DIREITA_PT,
            topMargin=MARGEM_SUPERIOR_PT,
            bottomMargin=MARGEM_INFERIOR_PT,
            title=self._txt(f"{self.ui['doc_titulo_pdf']} - {self.holder}"),
        )
        doc.build(
            self.construir_story(),
            onFirstPage=self._desenhar_marca_dagua,
            onLaterPages=self._desenhar_marca_dagua,
        )
        return buffer.getvalue()

    def gerar_pdf(self, caminho_saida: str) -> str:
        os.makedirs(os.path.dirname(os.path.abspath(caminho_saida)), exist_ok=True)
        pdf_bytes = self.gerar_pdf_bytes()
        with open(caminho_saida, "wb") as f:
            f.write(pdf_bytes)
        return caminho_saida