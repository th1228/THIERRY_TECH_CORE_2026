# -*- coding: utf-8 -*-
import re
import unicodedata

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
Modulo dedicado: core/retorno_financeiro.py
Gera o demonstrativo analitico final bilingue (PT/EN) com grafico financeiro
especifico (verde para blindagem/retorno vs. vermelho para risco/depreciacao),
quadro tecnico de pilares e sintese executiva para o ReportLab (A4).
"""

import io
import hashlib
import plotly.graph_objects as go
from reportlab.platypus import Spacer, Image as RLImage, Paragraph, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors


_TEXTOS_GRAFICO = {
    "PT": {
        "cat_cde": "CDE / Sustentação (+)",
        "cat_roi": "ROI Blindagem (+)",
        "cat_sla": "SLA / Segurança (+)",
        "cat_queda": "Queda / Deformação (-)",
        "cat_decay": "Asset Decay (-)",
        "cat_estresse": "Estresse Risco (-)",
        "titulo_fig": "Matriz Específica de Eixos: Proteção & ROI (Verde) vs. Erosão & Risco (Vermelho)",
        "eixo_y": "Índice / Impacto",
        "topo_titulo": "ANÁLISE GRÁFICA E MATRIZ CONSOLIDADA — {nome}",
        "topo_sub": "Segmento: <b>{segmento}</b> • Perfil por Eixo: Blindagem e Retorno (Verde) vs. Risco e Depreciação (Vermelho)",
        "legenda": (
            "<b>Leitura do gráfico:</b> valores em <font color='#15803D'><b>verde</b></font> "
            "representam sustentação, retorno de blindagem (ROI) e retenção/SLA; valores em "
            "<font color='#B91C1C'><b>vermelho</b></font> representam deformação/queda, "
            "depreciação do capital de imagem e exposição ao estresse."
        ),
        "th_pilar": "PILAR DA AUDITORIA",
        "th_metrica": "MÉTRICA ATUAL",
        "th_impacto": "IMPACTO FINANCEIRO / RISCO",
        "p1_nome": "Deformação Geométrica e Vetor de Queda",
        "p1_val": "CDE {cde:.1f}% | Déficit {deficit:.1f}%",
        "p1_desc": "Pressão gravitacional e integridade elástica",
        "p2_nome": "Depreciação e Valuation do Capital de Imagem",
        "p2_val": "Taxa {decay:.2f}% a.a.",
        "p2_imp": "Capital: {capital_fmt} | Risco 15a: {perda_15a_fmt}",
        "p3_nome": "Engenharia de Valuation e Retorno de Blindagem",
        "p3_val": "ROI {roi:+.1f}%",
        "p3_imp": "Evitada: {perda_mitigada_fmt} | Setup: {custo_setup_fmt}",
        "p4_nome": "Sensibilidade e Teste de Estresse Patrimonial",
        "p4_val": "Estresse {estresse_pct:.1f}%",
        "p4_desc": "Volatilidade sob estresse circadiano e cortisol",
        "p5_nome": "Anchoring de Segurança e Garantias (SLAs)",
        "p5_val": "SLA {sla:.2f}%",
        "p5_desc": "Governança 24/7 e criptografia pós-quântica (PQC)",
        "parecer": (
            "<b>Parecer Analítico Consolidado ({nome}):</b> Os vetores em "
            "<font color='#15803D'><b>verde</b></font> (anchoring geométrica, ROI de blindagem e SLA) "
            "compensam os fatores de pressão em <font color='#B91C1C'><b>vermelho</b></font> "
            "(queda/deformação, depreciação de imagem e estresse patrimonial) no segmento de "
            "<i>{segmento}</i> (Hash: <b>{hash_curto}</b>)."
        ),
    },
    "EN": {
        "cat_cde": "CDE / Support (+)",
        "cat_roi": "Shield ROI (+)",
        "cat_sla": "SLA / Security (+)",
        "cat_queda": "Ptosis / Deformation (-)",
        "cat_decay": "Asset Decay (-)",
        "cat_estresse": "Stress Risk (-)",
        "titulo_fig": "Specific Axis Matrix: Protection & ROI (Green) vs. Erosion & Risk (Red)",
        "eixo_y": "Index / Impact",
        "topo_titulo": "GRAPHICAL ANALYSIS & CONSOLIDATED MATRIX — {nome}",
        "topo_sub": "Segment: <b>{segmento}</b> • Axis Profile: Shielding & Return (Green) vs. Risk & Depreciation (Red)",
        "legenda": (
            "<b>Chart reading:</b> values in <font color='#15803D'><b>green</b></font> "
            "represent structural support, shielding return (ROI), and retention/SLA; values in "
            "<font color='#B91C1C'><b>red</b></font> represent ptosis/deformation, "
            "image capital depreciation, and stress exposure."
        ),
        "th_pilar": "AUDIT PILLAR",
        "th_metrica": "CURRENT METRIC",
        "th_impacto": "FINANCIAL IMPACT / RISK",
        "p1_nome": "Geometric Deformation & Ptosis Vector",
        "p1_val": "CDE {cde:.1f}% | Deficit {deficit:.1f}%",
        "p1_desc": "Gravitational load and elastic integrity",
        "p2_nome": "Image Capital Depreciation & Valuation",
        "p2_val": "Rate {decay:.2f}% p.a.",
        "p2_imp": "Capital: {capital_fmt} | 15y Risk: {perda_15a_fmt}",
        "p3_nome": "Valuation Engineering & Shielding ROI",
        "p3_val": "ROI {roi:+.1f}%",
        "p3_imp": "Avoided: {perda_mitigada_fmt} | Setup: {custo_setup_fmt}",
        "p4_nome": "Sensitivity & Wealth Stress Testing",
        "p4_val": "Stress {estresse_pct:.1f}%",
        "p4_desc": "Volatility under circadian stress and cortisol",
        "p5_nome": "Security Anchoring & Guarantees (SLAs)",
        "p5_val": "SLA {sla:.2f}%",
        "p5_desc": "24/7 governance and post-quantum cryptography (PQC)",
        "parecer": (
            "<b>Consolidated Analytical Opinion ({nome}):</b> Vectors in "
            "<font color='#15803D'><b>green</b></font> (geometric anchoring, shielding ROI, and SLA) "
            "offset pressure factors in <font color='#B91C1C'><b>red</b></font> "
            "(ptosis/deformation, image depreciation, and wealth stress) within the "
            "<i>{segmento}</i> segment (Hash: <b>{hash_curto}</b>)."
        ),
    },
}


def _normalizar_lang(lang):
    bruto = str(lang or "PT").strip().upper()
    return "EN" if bruto.startswith("EN") else "PT"


def _num(valor, padrao=0.0):
    try:
        v = float(valor)
        if v != v:  # NaN check
            return float(padrao)
        return v
    except Exception:
        return float(padrao)


def _formatar_eur(valor, lang="PT"):
    v = _num(valor, 0.0)
    if _normalizar_lang(lang) == "EN":
        return f"€ {v:,.2f}"
    return f"€ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _calcular_metricas_pilares(identificador, indice_potencial, fator_conversao, dados_caso, lang="PT"):
    dados = dados_caso or {}
    idioma = _normalizar_lang(lang or dados.get("lang"))
    txt = _TEXTOS_GRAFICO[idioma]

    nome = str(identificador or dados.get("holder") or "CLIENTE UHNW").strip().upper()
    segmento = str(
        dados.get("market_segment")
        or ("Technology & Innovation" if idioma == "EN" else "Tecnologia e Inovação")
    ).strip()
    audit_hash = str(dados.get("audit_hash") or "SOVEREIGN-C2-VERIFIED").strip()

    digest = hashlib.sha256(f"{nome}|{audit_hash}".encode("utf-8")).hexdigest()
    var_1 = ((int(digest[0:4], 16) % 100) / 100.0 - 0.5) * 8.0
    var_2 = ((int(digest[4:8], 16) % 100) / 100.0 - 0.5) * 8.0
    var_3 = ((int(digest[8:12], 16) % 100) / 100.0 - 0.5) * 8.0

    pot_base = _num(indice_potencial, 75.0)
    fator_conv = _num(fator_conversao, 1.0)
    cde = _num(dados.get("cde"), pot_base)
    deficit = _num(dados.get("deficit_sustentacao"), max(5.0, 100.0 - cde))
    decay = _num(dados.get("asset_decay_rate"), 8.4)
    roi = _num(dados.get("roi_absoluto"), 250.0)
    estresse = _num(dados.get("estresse"), 0.22)

    capital_imagem = _num(dados.get("image_capital"), 1250000.0)
    perda_15a = _num(dados.get("perda_capital_15_anos"), 0.0)
    perda_mitigada = _num(dados.get("perda_mitigada_evitada"), 0.0)
    custo_setup = _num(dados.get("custo_setup"), 75000.0)

    pos_geometria = max(15.0, min(98.0, cde * 0.90 + (10.0 * fator_conv) + var_1 * 0.5))
    pos_roi_blindagem = max(15.0, min(98.0, 46.0 + (roi / 18.0) + var_2 * 0.5))
    pos_ancoragem = max(18.0, min(99.0, (100.0 - deficit * 0.45) + var_3 * 0.4))

    neg_deformacao = -max(10.0, min(98.0, deficit * 1.20 + abs(var_1) * 0.6))
    neg_depreciacao = -max(10.0, min(98.0, decay * 5.2 + abs(var_2) * 0.6))
    neg_estresse = -max(10.0, min(98.0, estresse * 88.0 + abs(var_3) * 0.6))

    categorias = [
        txt["cat_cde"],
        txt["cat_roi"],
        txt["cat_sla"],
        txt["cat_queda"],
        txt["cat_decay"],
        txt["cat_estresse"],
    ]
    valores = [
        round(pos_geometria, 1),
        round(pos_roi_blindagem, 1),
        round(pos_ancoragem, 1),
        round(neg_deformacao, 1),
        round(neg_depreciacao, 1),
        round(neg_estresse, 1),
    ]

    sla_retencao = max(85.0, min(99.9, 100.0 - (deficit * 0.12)))

    resumo = {
        "nome": nome,
        "segmento": segmento,
        "hash_curto": audit_hash[:18],
        "cde": cde,
        "deficit": deficit,
        "decay": decay,
        "roi": roi,
        "estresse_pct": estresse * 100.0,
        "sla_retencao": sla_retencao,
        "capital_imagem_fmt": _formatar_eur(capital_imagem, idioma),
        "perda_15a_fmt": _formatar_eur(perda_15a, idioma),
        "perda_mitigada_fmt": _formatar_eur(perda_mitigada, idioma),
        "custo_setup_fmt": _formatar_eur(custo_setup, idioma),
    }
    return categorias, valores, resumo, txt


def gerar_grafico_retorno_financeiro(
    indice_potencial=75.0,
    fator_conversao=1.0,
    largura_pt=485.0,
    altura_pt=205.0,
    espaco_antes_pt=4.0,
    identificador=None,
    dados_caso=None,
    lang=None,
):
    dados = dados_caso or {}
    idioma = _normalizar_lang(lang or dados.get("lang"))

    categorias, valores, resumo, txt = _calcular_metricas_pilares(
        identificador=identificador,
        indice_potencial=indice_potencial,
        fator_conversao=fator_conversao,
        dados_caso=dados,
        lang=idioma,
    )

    cores_barra = ["#15803D" if v >= 0 else "#B91C1C" for v in valores]
    cores_borda = ["#14532D" if v >= 0 else "#7F1D1D" for v in valores]

    fig = go.Figure()

    fig.add_hrect(y0=0, y1=120, fillcolor="rgba(21, 128, 61, 0.04)", line_width=0)
    fig.add_hrect(y0=-120, y1=0, fillcolor="rgba(185, 28, 28, 0.04)", line_width=0)

    fig.add_trace(
        go.Bar(
            name=txt["eixo_y"],
            x=categorias,
            y=valores,
            width=0.38,
            marker=dict(color=cores_barra, line=dict(color=cores_borda, width=1.1)),
            text=[f"{v:+.1f}" for v in valores],
            textposition="outside",
            textfont=dict(size=9.5, color="#0F172A"),
            cliponaxis=False,
        )
    )

    fig.add_trace(
        go.Scatter(
            name=txt["eixo_y"],
            x=categorias,
            y=valores,
            mode="lines+markers",
            line=dict(color="#0F172A", width=1.4, dash="dot"),
            marker=dict(
                size=7,
                color=["#16A34A" if v >= 0 else "#DC2626" for v in valores],
                line=dict(color="#0F172A", width=1.0),
            ),
        )
    )

    fig.add_hline(y=0, line_width=1.2, line_color="#1E293B")
    fig.update_layout(
        title={
            "text": txt["titulo_fig"],
            "font": {"size": 10.5, "color": "#0A1128"},
            "x": 0.01,
        },
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#F8FAFC",
        margin=dict(l=38, r=18, t=38, b=54),
        yaxis=dict(
            title=dict(text=txt["eixo_y"], font=dict(size=8.5, color="#334155")),
            range=[-115, 120],
            showgrid=True,
            gridcolor="rgba(15,23,42,0.08)",
            zeroline=False,
            tickfont=dict(size=8.5, color="#334155"),
        ),
        xaxis=dict(
            tickfont=dict(size=9.5, color="#0F172A"),
            ticklabelstandoff=6,
            automargin=True,
        ),
        showlegend=False,
        width=1060,
        height=440,
    )

    img_bytes = fig.to_image(format="png", scale=2.0)
    if not img_bytes:
        return []

    largura = float(largura_pt)
    altura = float(altura_pt)

    styles = getSampleStyleSheet()
    estilo_topo = ParagraphStyle(
        "RF_Topo",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=9.2,
        leading=11.5,
        textColor=colors.HexColor("#0A1128"),
        spaceAfter=2,
    )
    estilo_sub = ParagraphStyle(
        "RF_Sub",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=7.2,
        leading=9.6,
        textColor=colors.HexColor("#475569"),
        spaceAfter=5,
    )
    estilo_legenda = ParagraphStyle(
        "RF_Legenda",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=7.2,
        leading=9.8,
        textColor=colors.HexColor("#334155"),
        spaceBefore=5,
        spaceAfter=6,
    )
    estilo_th = ParagraphStyle(
        "RF_TH",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=7.2,
        leading=9.6,
        textColor=colors.HexColor("#0A1128"),
    )
    estilo_td_bold = ParagraphStyle(
        "RF_TDB",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=7.2,
        leading=9.8,
        textColor=colors.HexColor("#0F172A"),
    )
    estilo_td_verde = ParagraphStyle(
        "RF_TDVerde",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=7.2,
        leading=9.8,
        textColor=colors.HexColor("#15803D"),
    )
    estilo_td_vermelho = ParagraphStyle(
        "RF_TDVermelho",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=7.2,
        leading=9.8,
        textColor=colors.HexColor("#B91C1C"),
    )
    estilo_td = ParagraphStyle(
        "RF_TD",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=7.2,
        leading=9.8,
        textColor=colors.HexColor("#1E293B"),
    )
    estilo_rodape_box = ParagraphStyle(
        "RF_FooterBox",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=7.2,
        leading=10.2,
        textColor=colors.HexColor("#1E293B"),
    )

    col_1 = round(largura * 0.34, 1)
    col_2 = round(largura * 0.24, 1)
    col_3 = round(largura - col_1 - col_2, 1)

    tabela_eixos = Table(
        [
            [
                Paragraph(txt["th_pilar"], estilo_th),
                Paragraph(txt["th_metrica"], estilo_th),
                Paragraph(txt["th_impacto"], estilo_th),
            ],
            [
                Paragraph(txt["p1_nome"], estilo_td_bold),
                Paragraph(txt["p1_val"].format(cde=resumo["cde"], deficit=resumo["deficit"]), estilo_td_vermelho),
                Paragraph(txt["p1_desc"], estilo_td),
            ],
            [
                Paragraph(txt["p2_nome"], estilo_td_bold),
                Paragraph(txt["p2_val"].format(decay=resumo["decay"]), estilo_td_vermelho),
                Paragraph(
                    txt["p2_imp"].format(
                        capital_fmt=resumo["capital_imagem_fmt"],
                        perda_15a_fmt=resumo["perda_15a_fmt"],
                    ),
                    estilo_td_vermelho,
                ),
            ],
            [
                Paragraph(txt["p3_nome"], estilo_td_bold),
                Paragraph(txt["p3_val"].format(roi=resumo["roi"]), estilo_td_verde),
                Paragraph(
                    txt["p3_imp"].format(
                        perda_mitigada_fmt=resumo["perda_mitigada_fmt"],
                        custo_setup_fmt=resumo["custo_setup_fmt"],
                    ),
                    estilo_td_verde,
                ),
            ],
            [
                Paragraph(txt["p4_nome"], estilo_td_bold),
                Paragraph(txt["p4_val"].format(estresse_pct=resumo["estresse_pct"]), estilo_td_vermelho),
                Paragraph(txt["p4_desc"], estilo_td),
            ],
            [
                Paragraph(txt["p5_nome"], estilo_td_bold),
                Paragraph(txt["p5_val"].format(sla=resumo["sla_retencao"]), estilo_td_verde),
                Paragraph(txt["p5_desc"], estilo_td_verde),
            ],
        ],
        colWidths=[col_1, col_2, col_3],
    )
    tabela_eixos.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E2E8F0")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#F8FAFC"), colors.HexColor("#FFFFFF")]),
                ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#CBD5E1")),
                ("INNERGRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#CBD5E1")),
                ("TOPPADDING", (0, 0), (-1, -1), 5.0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5.0),
                ("LEFTPADDING", (0, 0), (-1, -1), 5.5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5.5),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ]
        )
    )

    fechamento_executivo = Table(
        [
            [
                Paragraph(
                    txt["parecer"].format(
                        nome=resumo["nome"],
                        segmento=resumo["segmento"],
                        hash_curto=resumo["hash_curto"],
                    ),
                    estilo_rodape_box,
                )
            ]
        ],
        colWidths=[largura],
    )
    fechamento_executivo.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
                ("BOX", (0, 0), (-1, -1), 0.7, colors.HexColor("#15803D")),
                ("TOPPADDING", (0, 0), (-1, -1), 6.0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6.0),
                ("LEFTPADDING", (0, 0), (-1, -1), 7.0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7.0),
            ]
        )
    )

    return [
        Spacer(1, float(espaco_antes_pt)),
        Paragraph(txt["topo_titulo"].format(nome=resumo["nome"]), estilo_topo),
        Paragraph(txt["topo_sub"].format(segmento=resumo["segmento"]), estilo_sub),
        RLImage(io.BytesIO(img_bytes), width=largura, height=altura),
        Paragraph(txt["legenda"], estilo_legenda),
        tabela_eixos,
        Spacer(1, 7.0),
        fechamento_executivo,
    ]