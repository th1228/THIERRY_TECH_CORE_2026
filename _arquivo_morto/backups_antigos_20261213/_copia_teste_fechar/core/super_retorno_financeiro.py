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
Motor 2 (Completo - Formato A4): core/super_retorno_financeiro.py
C2SovereignROIEngine — Dossie de Gestao e Super Retorno Financeiro (Thierry Technology Concept Global).

Integra dicionario bilingue (PT/EN), auditoria completa de 8 secoes,
metricas em verde/vermelho, traducao completa de rotulos/status,
marca d'agua real em todas as paginas e grafico financeiro especifico final em pagina A4.
"""

import io
import os
import hashlib
from datetime import datetime
from typing import Dict, Any, Optional, List, Callable

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
)

try:
    from core.dicionario_retorno_financeiro import (
        TEXTOS_ROI,
        PILARES_AUDITORIA_ROI,
        obter_textos_roi,
        obter_pilar_roi,
    )
except ImportError:
    from dicionario_retorno_financeiro import (
        TEXTOS_ROI,
        PILARES_AUDITORIA_ROI,
        obter_textos_roi,
        obter_pilar_roi,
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
LARGURA_UTIL_A4_PT = round(A4_LARGURA_PT - MARGEM_ESQUERDA_PT - MARGEM_DIREITA_PT, 1)  # 485.0 pt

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

CHAVES_VERMELHO = {
    "t1_l2_nome",
    "t2_l3_nome",
    "t3_l1_nome",
    "t3_l3_nome",
    "t5_l2_nome",
    "t5_l3_nome",
}

_TEXTOS_MOTOR = {
    "PT": {
        "th_indicador": "INDICADOR / PARAMETRO",
        "th_valor": "VALOR / STATUS",
        "th_analise": "ANALYSIS TECNICA",
        "sufixo_aa": "a.a.",
        "status_ativo": "ATIVO / C2",
        "status_pronto": "PRONTO",
        "status_aprovado": "APROVADO",
        "doc_titulo_pdf": "Super Retorno Financeiro (A4)",
        "marca_dagua_padrao": "Global Thierry",
    },
    "EN": {
        "th_indicador": "INDICATOR / PARAMETER",
        "th_valor": "VALUE / STATUS",
        "th_analise": "TECHNICAL ANALYSIS",
        "sufixo_aa": "p.a.",
        "status_ativo": "ACTIVE / C2",
        "status_pronto": "READY",
        "status_aprovado": "APPROVED",
        "doc_titulo_pdf": "Executive ROI & Capital Valuation (A4)",
        "marca_dagua_padrao": "Global Thierry",
    },
}


def _num(valor: Any, padrao: float = 0.0) -> float:
    try:
        v = float(valor)
        if v != v:  # NaN
            return float(padrao)
        return v
    except Exception:
        return float(padrao)


def _formatar_eur(valor: Any, lang: str = "PT") -> str:
    v = _num(valor, 0.0)
    if lang == "EN":
        return f"€ {v:,.2f}"
    return f"€ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


class C2SovereignROIEngine:
    """Motor de auditoria financeira e preservacao de capital de imagem (Motor 2 - A4)."""

    def __init__(
        self,
        holder: str = "CLIENTE UHNW",
        idade: int = 45,
        lang: str = "PT",
        dados_caso: Optional[Dict[str, Any]] = None,
        market_segment: Optional[str] = None,
        **kwargs: Any,
    ):
        dados: Dict[str, Any] = dict(dados_caso or {})
        if market_segment is not None and "market_segment" not in dados:
            dados["market_segment"] = market_segment
        for chave, valor in kwargs.items():
            if valor is not None and chave not in dados:
                dados[chave] = valor

        self.holder: str = str(dados.get("holder") or holder or "CLIENTE UHNW").strip()
        self.idade: int = int(_num(dados.get("idade", idade), 45))
        idioma_raw: str = str(lang or dados.get("lang") or "PT").strip().upper()
        self.lang: str = "EN" if idioma_raw.startswith("EN") else "PT"
        self.t: Dict[str, str] = obter_textos_roi(self.lang)
        self.ui: Dict[str, str] = _TEXTOS_MOTOR[self.lang]

        segmento_padrao = "Technology & Innovation" if self.lang == "EN" else "Tecnologia e Inovacao"
        self.market_segment: str = str(dados.get("market_segment") or segmento_padrao).strip()
        self.auditor: str = str(
            dados.get("auditor") or "Thierry Technology Concept Global"
        ).strip()

        # Secao 1: Telemetria fisiologica e fadiga
        self.cde: float = _num(dados.get("cde"), 78.5)
        self.estresse: float = _num(dados.get("estresse"), 0.22)
        self.temperatura: float = _num(dados.get("temperatura"), 24.5)
        self.umidade: float = _num(dados.get("umidade"), 58.0)

        # Secao 2: Matriz de deformacao geometrica e vetor de queda
        self.distancia_malar_mandibula: float = _num(dados.get("distancia_malar_mandibula"), 46.8)
        self.deficit_sustentacao: float = _num(
            dados.get("deficit_sustentacao"),
            max(4.0, round(100.0 - self.cde, 1)),
        )

        # Secao 3: Depreciacao e valuation do capital de imagem
        self.asset_decay_rate: float = _num(dados.get("asset_decay_rate"), 8.4)
        self.image_capital: float = _num(dados.get("image_capital"), 1250000.0)
        self.perda_capital_15_anos: float = _num(
            dados.get("perda_capital_15_anos"),
            self.image_capital * min(0.85, (self.asset_decay_rate / 100.0) * 6.5),
        )

        # Secao 4: Engenharia de valuation e retorno de blindagem (ROI)
        self.custo_setup: float = _num(dados.get("custo_setup"), 75000.0)
        self.perda_mitigada_evitada: float = _num(
            dados.get("perda_mitigada_evitada"),
            max(self.custo_setup * 2.5, self.perda_capital_15_anos * 0.72),
        )
        self.roi_absoluto: float = _num(
            dados.get("roi_absoluto"),
            ((self.perda_mitigada_evitada - self.custo_setup) / max(1.0, self.custo_setup)) * 100.0,
        )

        # Secao 5: Analysis de sensibilidade e teste de estresse patrimonial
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

        # Secao 6: Diretivas de governanca e alocacao Tier-1
        self.modulo_1: float = _num(dados.get("modulo_1"), 18000.0)
        self.modulo_2: float = _num(dados.get("modulo_2"), 32000.0)
        self.modulo_3: float = _num(dados.get("modulo_3"), 25000.0)

        # Secao 7: Anchoring de seguranca e garantias (SLAs)
        self.sla_retencao: float = _num(
            dados.get("sla_retencao"),
            max(90.0, 100.0 - self.deficit_sustentacao * 0.12),
        )
        self.valor_assegurado_15a: float = _num(
            dados.get("valor_assegurado_15a"),
            self.perda_mitigada_evitada,
        )
        self.dedutivel_pqc: float = _num(dados.get("dedutivel_pqc"), 0.0)

        # Assinatura criptografica de referencia
        base_hash: str = f"{self.holder}|{self.idade}|{self.cde}|{self.roi_absoluto}|{self.market_segment}"
        self.audit_hash: str = str(
            dados.get("audit_hash") or hashlib.sha256(base_hash.encode("utf-8")).hexdigest()
        )
        self.public_key: str = str(
            dados.get("public_key") or f"PUB-C2-{self.audit_hash[:16].upper()}"
        )
        self.block_auth: str = str(
            dados.get("block_auth") or f"AUTH-GLOBAL-{self.audit_hash[16:28].upper()}"
        )

    def _texto_marca_dagua(self) -> str:
        bruto = str(self.t.get("marca_agua") or "").strip()
        if not bruto or bruto.startswith("t") or bruto.startswith("sec"):
            return self.ui["marca_dagua_padrao"]
        return bruto

    def _desenhar_marca_dagua(self, canvas: Canvas, doc: SimpleDocTemplate) -> None:
        texto = self._texto_marca_dagua()
        canvas.saveState()
        canvas.setFont("Helvetica-Bold", 34)
        canvas.setFillColor(colors.Color(0.08, 0.49, 0.24, alpha=0.07))
        canvas.translate(A4_LARGURA_PT / 2.0, A4_ALTURA_PT / 2.0)
        canvas.rotate(35)
        canvas.drawCentredString(0, 0, texto)
        canvas.restoreState()

    def _estilos(self) -> Dict[str, ParagraphStyle]:
        base = getSampleStyleSheet()
        return {
            "marca_agua": ParagraphStyle(
                "ROI_A4_MarcaAgua",
                parent=base["Normal"],
                fontName="Helvetica-Bold",
                fontSize=7.2,
                leading=9.5,
                textColor=colors.HexColor("#15803D"),
                spaceAfter=2,
            ),
            "titulo": ParagraphStyle(
                "ROI_A4_Titulo",
                parent=base["Heading1"],
                fontName="Helvetica-Bold",
                fontSize=12.5,
                leading=15.5,
                textColor=colors.HexColor("#0A1128"),
                spaceAfter=2,
            ),
            "subtitulo": ParagraphStyle(
                "ROI_A4_Subtitulo",
                parent=base["Normal"],
                fontName="Helvetica",
                fontSize=7.2,
                leading=9.8,
                textColor=colors.HexColor("#475569"),
                spaceAfter=6,
            ),
            "meta": ParagraphStyle(
                "ROI_A4_Meta",
                parent=base["Normal"],
                fontName="Helvetica",
                fontSize=7.2,
                leading=9.8,
                textColor=colors.HexColor("#1E293B"),
                spaceAfter=3,
            ),
            "secao": ParagraphStyle(
                "ROI_A4_Secao",
                parent=base["Heading2"],
                fontName="Helvetica-Bold",
                fontSize=8.8,
                leading=11.5,
                textColor=colors.HexColor("#0A1128"),
                spaceBefore=8,
                spaceAfter=2,
            ),
            "desc": ParagraphStyle(
                "ROI_A4_Desc",
                parent=base["Normal"],
                fontName="Helvetica",
                fontSize=7.2,
                leading=9.6,
                textColor=colors.HexColor("#334155"),
                spaceAfter=4,
            ),
            "th": ParagraphStyle(
                "ROI_A4_TH",
                parent=base["Normal"],
                fontName="Helvetica-Bold",
                fontSize=7.1,
                leading=9.2,
                textColor=colors.HexColor("#0A1128"),
            ),
            "td_b": ParagraphStyle(
                "ROI_A4_TDB",
                parent=base["Normal"],
                fontName="Helvetica-Bold",
                fontSize=7.0,
                leading=9.2,
                textColor=colors.HexColor("#0F172A"),
            ),
            "td_verde": ParagraphStyle(
                "ROI_A4_TDVerde",
                parent=base["Normal"],
                fontName="Helvetica-Bold",
                fontSize=7.0,
                leading=9.2,
                textColor=colors.HexColor("#15803D"),
            ),
            "td_vermelho": ParagraphStyle(
                "ROI_A4_TDVermelho",
                parent=base["Normal"],
                fontName="Helvetica-Bold",
                fontSize=7.0,
                leading=9.2,
                textColor=colors.HexColor("#B91C1C"),
            ),
            "td": ParagraphStyle(
                "ROI_A4_TD",
                parent=base["Normal"],
                fontName="Helvetica",
                fontSize=7.0,
                leading=9.2,
                textColor=colors.HexColor("#1E293B"),
            ),
        }

    def _estilo_valor(self, chave_metrica: str, est: Dict[str, ParagraphStyle]) -> ParagraphStyle:
        if chave_metrica in CHAVES_VERDE:
            return est["td_verde"]
        if chave_metrica in CHAVES_VERMELHO:
            return est["td_vermelho"]
        return est["td_b"]

    def _tabela_secao(
        self,
        titulo_key: str,
        desc_key: Optional[str],
        linhas: List[tuple],
        est: Dict[str, ParagraphStyle],
    ) -> List[Any]:
        blocos: List[Any] = [Paragraph(self.t[titulo_key], est["secao"])]
        if desc_key and self.t.get(desc_key):
            blocos.append(Paragraph(self.t[desc_key], est["desc"]))

        col_indicador: float = round(LARGURA_UTIL_A4_PT * 0.34, 1)
        col_valor: float = round(LARGURA_UTIL_A4_PT * 0.20, 1)
        col_analise: float = round(LARGURA_UTIL_A4_PT - col_indicador - col_valor, 1)

        dados_tab: List[List[Any]] = [
            [
                Paragraph(self.ui["th_indicador"], est["th"]),
                Paragraph(self.ui["th_valor"], est["th"]),
                Paragraph(self.ui["th_analise"], est["th"]),
            ]
        ]
        for nome_k, valor_txt, desc_k in linhas:
            estilo_val = self._estilo_valor(nome_k, est)
            dados_tab.append(
                [
                    Paragraph(self.t[nome_k], est["td_b"]),
                    Paragraph(str(valor_txt), estilo_val),
                    Paragraph(self.t[desc_k], est["td"]),
                ]
            )

        tabela = Table(dados_tab, colWidths=[col_indicador, col_valor, col_analise])
        tabela.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E2E8F0")),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#F8FAFC"), colors.HexColor("#FFFFFF")]),
                    ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                    ("INNERGRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#CBD5E1")),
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

        story: List[Any] = [
            Paragraph(self._texto_marca_dagua(), est["marca_agua"]),
            Paragraph(self.t["doc_titulo"], est["titulo"]),
            Paragraph(self.t["doc_subtitulo"], est["subtitulo"]),
            Paragraph(
                f"<b>{self.t['meta_titular']}</b> {self.holder.upper()} • "
                f"<b>{self.t['meta_idade']}</b> {self.idade} • "
                f"<b>{self.t['meta_emissao']}</b> {data_emissao} • "
                f"<b>{self.t['meta_auditor']}</b> {self.auditor}",
                est["meta"],
            ),
            Paragraph(
                f"<b>{self.t['block_auth']}</b> {self.block_auth} • "
                f"<b>{self.t['integrity_hash']}</b> {self.audit_hash[:24]}... • "
                f"<b>{self.t['public_key']}</b> {self.public_key}",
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
                    ("t1_l3_nome", f"{self.temperatura:.1f}°C / {self.umidade:.0f}%", "t1_l3_desc"),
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
                    ("t3_l1_nome", f"{self.asset_decay_rate:.2f}% {self.ui['sufixo_aa']}", "t3_l1_desc"),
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
                    ("t4_l3_nome", f"{self.roi_absoluto:+.1f}%", "t4_l3_desc"),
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
                    ("t8_l1_nome", self.ui["status_ativo"], "t8_l1_desc"),
                    ("t8_l2_nome", self.ui["status_pronto"], "t8_l2_desc"),
                    ("t8_l3_nome", self.ui["status_aprovado"], "t8_l3_desc"),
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
                    "roi_absoluto": self.roi_absoluto,
                    "estresse": self.estresse,
                    "audit_hash": self.audit_hash,
                }
                blocos_grafico: List[Any] = _grafico_fn(
                    indice_potencial=min(100.0, max(20.0, self.cde)),
                    fator_conversao=max(0.8, min(1.5, 1.0 + (self.roi_absoluto / 1000.0))),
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
            title=f"{self.ui['doc_titulo_pdf']} - {self.holder}",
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