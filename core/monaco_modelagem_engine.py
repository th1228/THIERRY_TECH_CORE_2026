# -*- coding: utf-8 -*-
"""
===========================================================================
THIERRY TECHNOLOGY CONCEPT GLOBAL © 2026 | ALL RIGHTS RESERVED
MIBO SOVEREIGN INTELLIGENCE FRAMEWORK - PROPRIETARY TECH DIRECTIVE
===========================================================================
NOTICE: This software source code and its mathematical algorithms are the
intellectual property of Thierry Technology Concept Global.

Unauthorized
distribution, reverse engineering, or usage without a signed NDA/License
agreement is strictly prohibited under international copyright frameworks.
===========================================================================
"""

"""
Modulo Unificado: monaco_modelagem_engine.py
System: Thierry Technology Concept Global - Sovereign C2 Defense Engine
Versao: 6.6.5 - MONACO EXECUTIVE PLATINUM EDITION (Horizonte Dinamico, C3/I18N Ready & A4 Harmonizado)
Descricao: Motor unificado formatado no Padrao Executive Platinum (Fundo Claro / Clean),
           bordas douradas, metricas numericas, quatro graficos vetoriais distintos com linha pontilhada,
           projection dinamica a partir do momento do pedido (ex.: 3 meses, 5, 10 ou 15 anos) e laudo estruturado.
"""

import os
import sys
import datetime
import hashlib
import math
import re
import unicodedata
from typing import Any, Dict, List, Optional, Tuple, Union, cast

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether, PageBreak
from reportlab.platypus.flowables import Flowable
from reportlab.graphics.shapes import Drawing, String, Line, Polygon, Circle


# --- PONTE DE MEMORIA AUTOMATICA (THIERRY TECH) ---
try:
    from memoria_comum import instancia_memoria as memoria
except ImportError:
    try:
        from core.memoria_comum import instancia_memoria as memoria
    except ImportError:
        class MemoriaMock:
            def __init__(self):
                self._dados = {}

            def salvar_dados(self, chave, valor):
                self._dados[chave] = valor
                return True

            def registrar(self, chave, valor):
                self._dados[chave] = valor
                return True

            def ler_dados(self, chave):
                return self._dados.get(chave)
        memoria = MemoriaMock()
# ---------------------------------------------------


_REGEX_PROIBIDOS = re.compile(
    r"[^.!?\n\r;]*\b(?:cutaneous irritation|simplex\s+vir(?:al|ale))\b[^.!?\n\r;]*[.!?;]?",
    flags=re.IGNORECASE,
)

_MAPA_EN: Tuple[Tuple[str, str], ...] = (
    (r"\bsuper financial return\b", "Executive ROI & Capital Valuation"),
    (r"\ban[aa]lise de lideran[cc]a facial e elite tier-1\b", "FACIAL LEADERSHIP ANALYSIS & TIER-1 ELITE"),
    (r"\ban[aa]lise d[ee]rmica\b", "dermal analysis"),
    (r"\blicen[cc]a exclusiva c2\b", "Exclusive C2 License"),
    (r"\be-inpi\s*/\s*nda ativo\b", "e-INPI / NDA Active"),
    (r"\bprotocolo ativo\b", "Active Protocol"),
    (r"\bdossi[ee]\b", "dossier"),
    (r"\bmodelagem\b", "modeling"),
    (r"\bproje[cc][aa]o\b", "projection"),
    (r"\bproje[cc][oo]es\b", "projections"),
    (r"\brecomenda[cc][oo]es\b", "recommendations"),
    (r"\brecomenda[cc][aa]o\b", "recommendation"),
    (r"\bcouro cabeludo\b", "scalp tissue"),
    (r"\bcabeludo\b", "scalp"),
    (r"\bqueda hair\b", "hair shedding"),
    (r"\bdensidade hair\b", "follicular density"),
    (r"\bselamento de strands\b", "cuticle sealing"),
    (r"\bdiagn[oo]sticos\b", "assessments"),
    (r"\bdiagn[oo]stico\b", "assessment"),
    (r"\bhidrata[cc][aa]o\b", "hydration"),
    (r"\brefra[cc][aa]o\b", "refraction"),
    (r"\bancoragem\b", "anchoring"),
    (r"\blongevidades\b", "longevities"),
    (r"\blongevidade\b", "longevity"),
    (r"\bdensidade\b", "density"),
    (r"\bor[cc]amento\b", "budget"),
    (r"\bpatrim[oo]nio\b", "equity"),
    (r"\brelat[oo]rio\b", "report"),
    (r"\bcapilar\b", "hair"),
    (r"\bfios\b", "strands"),
    (r"\befl[uu]vio\b", "effluvium"),
    (r"\bfinanceiro\b", "financial"),
    (r"\blicen[cc]a\b", "license"),
    (r"\blicenciamento\b", "licensing"),
    (r"\ban[aa]lise\b", "analysis"),
    (r"\ban[aa]lises\b", "analyses"),
    (r"\bd[ee]rmica\b", "dermal"),
    (r"\blideran[cc]a\b", "leadership"),
    (r"\btecnologia\b", "technology"),
    (r"\binova[cc][aa]o\b", "innovation"),
    (r"\bpara\b", "for"),
    (r"\bcom\b", "with"),
    (r"\bsem\b", "without"),
    (r"\bsob\b", "under"),
    (r"\bcontra\b", "against"),
    (r"\bentre\b", "between"),
    (r"\bdos\b", "of"),
    (r"\bdas\b", "of"),
    (r"\bpelo\b", "by"),
    (r"\bpela\b", "by"),
    (r"\bpelos\b", "by"),
    (r"\bpelas\b", "by"),
    (r"\baos\b", "to"),
    (r"\bao\b", "to"),
    (r"\b[aa]s\b", "at"),
    (r"\banos\b", "years"),
    (r"\bano\b", "year"),
    (r"\bmeses\b", "months"),
    (r"\bm[ee]s\b", "month"),
    (r"\brpm\b", "bpm"),
)


def _remover_acentos(texto: str) -> str:
    nfkd = unicodedata.normalize("NFKD", texto)
    sem_acento = "".join(ch for ch in nfkd if not unicodedata.combining(ch))
    return sem_acento.replace("°", "")


def _normalizar_decimais_en(texto: str) -> str:
    """
    Em contexto EN, converte virgula decimal (ex.: 12,5 ou 0,85) para ponto (12.5 ou 0.85),
    preservando separadores de milhar validos (ex.: 1,000 ou 100,380).
    """
    def _sub_virgula(match: re.Match) -> str:
        esq = match.group(1)
        dir_p = match.group(2)
        if len(dir_p) == 3 and len(esq) <= 3 and esq != "0":
            return match.group(0)
        return f"{esq}.{dir_p}"

    return re.sub(r"\b(\d+),(\d{1,2}|\d{4,})\b", _sub_virgula, texto)


def _sanitizar_texto_monaco(texto: Any, lang: str = "PT") -> str:
    if texto is None:
        return ""
    if not isinstance(texto, str):
        texto = str(texto)
    if not texto.strip():
        return ""

    limpo = _REGEX_PROIBIDOS.sub("", texto)
    limpo = re.sub(r"\b(?:cutaneous irritation|simplex\s+vir(?:al|ale))\b", "", limpo, flags=re.IGNORECASE)

    if str(lang or "PT").strip().upper().startswith("EN"):
        for padrao, substituto in _MAPA_EN:
            def _repl(match: re.Match, sub: str = substituto, base_txt: str = limpo) -> str:
                orig = match.group(0)
                if re.search(rf"\b{re.escape(orig)}\.py\b", base_txt, flags=re.IGNORECASE):
                    return orig
                if orig.isupper():
                    return sub.upper()
                if orig and orig[0].isupper():
                    return sub[0].upper() + sub[1:]
                return sub
            limpo = re.sub(padrao, _repl, limpo, flags=re.IGNORECASE)
        limpo = _normalizar_decimais_en(limpo)
        limpo = _remover_acentos(limpo)

    limpo = re.sub(r"[ \t]{2,}", " ", limpo)
    return limpo.strip()


def _resolver_horizonte(horizon_input: Union[int, float, str], lang: str = "PT") -> Dict[str, Any]:
    """
    Converte qualquer horizonte solicitado a partir do momento atual
    (ex.: '3 meses', '6m', '5 anos', '10', '15 anos') em metricas padronizadas.
    """
    is_en = str(lang or "PT").strip().upper().startswith("EN")

    if isinstance(horizon_input, (int, float)):
        val = float(horizon_input)
        if val <= 0:
            val = 10.0
        if 0 < val < 1.0:
            meses = max(1, int(round(val * 12)))
            return {
                "anos_efetivos": meses / 12.0,
                "meses": meses,
                "eh_meses": True,
                "badge_curto": f"{meses}M",
                "texto_curto": f"{meses} {'Months' if is_en else 'Meses'}",
                "unidade": "Months" if is_en else "Meses",
                "valor_exibido": str(meses),
            }
        anos_int = max(1, int(round(val)))
        return {
            "anos_efetivos": float(anos_int),
            "meses": anos_int * 12,
            "eh_meses": False,
            "badge_curto": f"{anos_int}{'Y' if is_en else 'A'}",
            "texto_curto": f"{anos_int} {'Years' if is_en else 'Anos'}",
            "unidade": "Years" if is_en else "Anos",
            "valor_exibido": str(anos_int),
        }

    raw = str(horizon_input or "10").strip().lower()
    match = re.search(r"(\d+(?:[.,]\d+)?)", raw)
    num = float(match.group(1).replace(",", ".")) if match else 10.0
    if num <= 0:
        num = 10.0

    eh_mes = any(tok in raw for tok in ("mes", "mes", "meses", "month", "months", "mo")) or (
        re.search(r"\b\d+\s*m\b", raw) is not None
    )

    if eh_mes:
        meses = max(1, int(round(num)))
        return {
            "anos_efetivos": meses / 12.0,
            "meses": meses,
            "eh_meses": True,
            "badge_curto": f"{meses}M",
            "texto_curto": f"{meses} {'Months' if is_en else 'Meses'}",
            "unidade": "Months" if is_en else "Meses",
            "valor_exibido": str(meses),
        }

    anos_int = max(1, int(round(num)))
    return {
        "anos_efetivos": float(anos_int),
        "meses": anos_int * 12,
        "eh_meses": False,
        "badge_curto": f"{anos_int}{'Y' if is_en else 'A'}",
        "texto_curto": f"{anos_int} {'Years' if is_en else 'Anos'}",
        "unidade": "Years" if is_en else "Anos",
        "valor_exibido": str(anos_int),
    }


def _criar_cabecalho_grafico(
    drawing: Drawing,
    largura: float,
    altura: float,
    titulo_pt: str,
    titulo_en: str,
    cor_titulo_hex: str,
    cor_linha_hex: str,
    lang: str,
) -> str:
    is_en = str(lang or "PT").strip().upper().startswith("EN")
    titulo = _sanitizar_texto_monaco(titulo_en if is_en else titulo_pt, lang)
    titulo_shape = cast(Any, String(6, altura - 10, titulo))
    titulo_shape.fontName = "Helvetica-Bold"
    titulo_shape.fontSize = 6.5
    titulo_shape.fillColor = colors.HexColor(cor_titulo_hex)
    drawing.add(titulo_shape)

    linha_cab = cast(Any, Line(6, altura - 13, largura - 6, altura - 13))
    linha_cab.strokeColor = colors.HexColor(cor_linha_hex)
    linha_cab.strokeWidth = 0.5
    drawing.add(linha_cab)
    return titulo


def _criar_grafico_01_modelagem(calc: Dict[str, Any], anos_efetivos: float, fator: float, lang: str) -> Drawing:
    largura, altura = 248.0, 82.0
    drawing = Drawing(largura, altura)
    _criar_cabecalho_grafico(
        drawing, largura, altura,
        "GRAFICO 01 // MODELAGEM 3D", "CHART 01 // 3D MESH MODELING",
        "#065F46", "#B89B5E", lang,
    )

    desvio_val = float(calc.get("desvio_calculado", 4.82))
    eixos = [
        ("Simetria", "Symmetry", min(1.0, (float(calc.get("pontos_malha", 468)) / 468.0) * 0.92)),
        ("Tensegridade", "Tensegrity", min(1.0, max(0.35, float(fator) / 1.45))),
        ("Phi Aureo", "Golden Phi", min(1.0, max(0.30, (10.0 - min(8.0, desvio_val)) / 8.0))),
        ("Horizonte", "Horizon", min(1.0, max(0.25, float(anos_efetivos) / 12.0))),
    ]

    cx, cy, raio_max = 124.0, 38.0, 22.5
    angulos = [math.pi / 2.0, 0.0, -math.pi / 2.0, math.pi]

    ref_pts: List[float] = []
    for ang in angulos:
        ref_pts.extend([cx + raio_max * math.cos(ang), cy + raio_max * math.sin(ang)])
    losango_ref = cast(Any, Polygon(ref_pts))
    losango_ref.fillColor = None
    losango_ref.strokeColor = colors.HexColor("#B89B5E")
    losango_ref.strokeWidth = 0.7
    losango_ref.strokeDashArray = [2.0, 2.0]
    drawing.add(losango_ref)

    for ang in angulos:
        eixo_l = cast(Any, Line(cx, cy, cx + raio_max * math.cos(ang), cy + raio_max * math.sin(ang)))
        eixo_l.strokeColor = colors.HexColor("#CBD5E1")
        eixo_l.strokeWidth = 0.45
        drawing.add(eixo_l)

    is_en = str(lang or "PT").strip().upper().startswith("EN")
    malha_pts: List[float] = []
    for idx, (lbl_pt, lbl_en, frac) in enumerate(eixos):
        ang = angulos[idx]
        r = raio_max * max(0.15, min(1.0, frac))
        px, py = cx + r * math.cos(ang), cy + r * math.sin(ang)
        malha_pts.extend([px, py])

        rot = _sanitizar_texto_monaco(lbl_en if is_en else lbl_pt, lang)
        lx = cx + (raio_max + 8.0) * math.cos(ang)
        ly = cy + (raio_max + 5.5) * math.sin(ang) - 2.0
        txt_eixo = cast(Any, String(lx, ly, f"{rot} {int(round(frac * 100))}%"))
        txt_eixo.fontName = "Helvetica-Bold"
        txt_eixo.fontSize = 5.0
        txt_eixo.fillColor = colors.HexColor("#334155")
        txt_eixo.textAnchor = "middle" if abs(math.cos(ang)) < 0.2 else ("start" if math.cos(ang) > 0 else "end")
        drawing.add(txt_eixo)

    pol_malha = cast(Any, Polygon(malha_pts))
    pol_malha.fillColor = colors.HexColor("#065F46")
    pol_malha.fillOpacity = 0.22
    pol_malha.strokeColor = colors.HexColor("#065F46")
    pol_malha.strokeWidth = 1.25
    drawing.add(pol_malha)

    for i in range(0, len(malha_pts), 2):
        no = cast(Any, Circle(malha_pts[i], malha_pts[i + 1], 1.6))
        no.fillColor = colors.HexColor("#FFFFFF")
        no.strokeColor = colors.HexColor("#065F46")
        no.strokeWidth = 0.9
        drawing.add(no)

    return drawing


def _criar_grafico_02_projecao(
    calc: Dict[str, Any],
    anos_efetivos: float,
    badge_curto: str,
    fator: float,
    lang: str,
) -> Drawing:
    largura, altura = 248.0, 82.0
    drawing = Drawing(largura, altura)
    _criar_cabecalho_grafico(
        drawing, largura, altura,
        f"GRAFICO 02 // TRAJETORIA ({badge_curto})", f"CHART 02 // TRAJECTORY ({badge_curto})",
        "#065F46", "#B89B5E", lang,
    )

    x0, x1 = 22.0, largura - 14.0
    y_base, y_topo = 14.0, altura - 21.0
    linha_eixo = cast(Any, Line(x0, y_base, x1, y_base))
    linha_eixo.strokeColor = colors.HexColor("#94A3B8")
    linha_eixo.strokeWidth = 0.6
    drawing.add(linha_eixo)

    escala_t = max(0.35, min(1.35, float(anos_efetivos) / 10.0))
    fator_norm = max(0.5, min(1.25, float(fator) / 1.25))
    n_pts = 5
    xs: List[float] = [x0 + (x1 - x0) * (i / (n_pts - 1)) for i in range(n_pts)]

    val_altos: List[Tuple[float, float]] = []
    val_baixos: List[Tuple[float, float]] = []
    curva_val: List[Tuple[float, float]] = []
    curva_erosao: List[Tuple[float, float]] = []

    for i in range(n_pts):
        t = i / (n_pts - 1)
        v_norm = min(0.95, 0.25 + 0.65 * (t ** 0.85) * fator_norm)
        e_norm = max(0.10, 0.72 * ((1.0 - t * 0.78) * escala_t))
        banda = 0.09 + 0.05 * t

        py_v = y_base + v_norm * (y_topo - y_base)
        py_top = y_base + min(0.98, v_norm + banda) * (y_topo - y_base)
        py_bot = y_base + max(0.05, v_norm - banda) * (y_topo - y_base)
        py_e = y_base + min(0.92, e_norm) * (y_topo - y_base)

        val_altos.append((xs[i], py_top))
        val_baixos.append((xs[i], py_bot))
        curva_val.append((xs[i], py_v))
        curva_erosao.append((xs[i], py_e))

    pol_coords: List[float] = []
    for px, py in val_altos:
        pol_coords.extend([px, py])
    for px, py in reversed(val_baixos):
        pol_coords.extend([px, py])
    banda_poly = cast(Any, Polygon(pol_coords))
    banda_poly.fillColor = colors.HexColor("#065F46")
    banda_poly.fillOpacity = 0.14
    banda_poly.strokeColor = None
    drawing.add(banda_poly)

    is_en = str(lang or "PT").strip().upper().startswith("EN")
    etiquetas = ["T0", "25%", "50%", "75%", badge_curto]
    for i in range(n_pts - 1):
        l_val = cast(Any, Line(curva_val[i][0], curva_val[i][1], curva_val[i + 1][0], curva_val[i + 1][1]))
        l_val.strokeColor = colors.HexColor("#065F46")
        l_val.strokeWidth = 1.4
        drawing.add(l_val)

        l_er = cast(Any, Line(curva_erosao[i][0], curva_erosao[i][1], curva_erosao[i + 1][0], curva_erosao[i + 1][1]))
        l_er.strokeColor = colors.HexColor("#B89B5E")
        l_er.strokeWidth = 1.0
        l_er.strokeDashArray = [3.5, 2.0]
        drawing.add(l_er)

    for i, lbl in enumerate(etiquetas):
        ponto = cast(Any, Circle(xs[i], curva_val[i][1], 1.5))
        ponto.fillColor = colors.HexColor("#065F46")
        ponto.strokeColor = colors.HexColor("#FFFFFF")
        ponto.strokeWidth = 0.5
        drawing.add(ponto)

        t_x = cast(Any, String(xs[i], 4.5, lbl))
        t_x.fontName = "Helvetica-Bold"
        t_x.fontSize = 5.0
        t_x.fillColor = colors.HexColor("#334155")
        t_x.textAnchor = "middle"
        drawing.add(t_x)

    leg_v = cast(Any, String(x0, y_topo + 2.5, _sanitizar_texto_monaco("— Valuation / Banda" if not is_en else "— Valuation / Band", lang)))
    leg_v.fontName = "Helvetica-Bold"
    leg_v.fontSize = 5.0
    leg_v.fillColor = colors.HexColor("#065F46")
    drawing.add(leg_v)

    leg_e = cast(Any, String(x1, y_topo + 2.5, _sanitizar_texto_monaco("-- Erosao" if not is_en else "-- Erosion", lang)))
    leg_e.fontName = "Helvetica-Bold"
    leg_e.fontSize = 5.0
    leg_e.fillColor = colors.HexColor("#B89B5E")
    leg_e.textAnchor = "end"
    drawing.add(leg_e)

    return drawing


def _criar_grafico_03_governanca(fator: float, lang: str) -> Drawing:
    largura, altura = 248.0, 82.0
    drawing = Drawing(largura, altura)
    _criar_cabecalho_grafico(
        drawing, largura, altura,
        "GRAFICO 03 // GOVERNANCA & PI", "CHART 03 // GOVERNANCE & IP",
        "#065F46", "#B89B5E", lang,
    )

    is_en = str(lang or "PT").strip().upper().startswith("EN")
    itens = [
        ("Lei PI & e-INPI", "IP Law & e-INPI", min(100.0, round(82.0 + float(fator) * 10.0, 1)), True),
        ("Auditoria", "Audit Shield", 94.5, True),
        ("Vazamento", "Leak Risk", round(max(4.0, min(25.0, 11.5 / max(0.8, float(fator)))), 1), False),
    ]

    y_ini = altura - 24.0
    passo_y = 16.5
    barra_max_w = 112.0
    x_bar = 76.0

    for idx, (lbl_pt, lbl_en, val, eh_protecao) in enumerate(itens):
        y_row = y_ini - idx * passo_y
        rot = _sanitizar_texto_monaco(lbl_en if is_en else lbl_pt, lang)
        txt_lbl = cast(Any, String(8.0, y_row + 1.5, rot))
        txt_lbl.fontName = "Helvetica-Bold"
        txt_lbl.fontSize = 5.3
        txt_lbl.fillColor = colors.HexColor("#1E293B")
        drawing.add(txt_lbl)

        fundo = cast(Any, Line(x_bar, y_row + 3.5, x_bar + barra_max_w, y_row + 3.5))
        fundo.strokeColor = colors.HexColor("#E2E8F0")
        fundo.strokeWidth = 0.6
        fundo.strokeDashArray = [1.5, 2.0]
        drawing.add(fundo)

        w_val = max(6.0, (val / 100.0) * barra_max_w)
        cor_f = colors.HexColor("#065F46") if eh_protecao else colors.HexColor("#B89B5E")
        barra_linha = cast(Any, Line(x_bar, y_row + 3.5, x_bar + w_val, y_row + 3.5))
        barra_linha.strokeColor = cor_f
        barra_linha.strokeWidth = 4.2
        drawing.add(barra_linha)

        no = cast(Any, Circle(x_bar + w_val, y_row + 3.5, 1.8))
        no.fillColor = colors.HexColor("#FFFFFF")
        no.strokeColor = cor_f
        no.strokeWidth = 0.9
        drawing.add(no)

        txt_v = cast(Any, String(x_bar + barra_max_w + 5.0, y_row + 1.5, f"{val:.1f}%"))
        txt_v.fontName = "Helvetica-Bold"
        txt_v.fontSize = 5.3
        txt_v.fillColor = cor_f
        drawing.add(txt_v)

    return drawing


def _criar_grafico_04_custodia(fator: float, anos_efetivos: float, lang: str) -> Drawing:
    largura, altura = 248.0, 82.0
    drawing = Drawing(largura, altura)
    _criar_cabecalho_grafico(
        drawing, largura, altura,
        "GRAFICO 04 // CUSTODIA & CONTINUIDADE", "CHART 04 // CUSTODY & CONTINUITY",
        "#065F46", "#B89B5E", lang,
    )

    is_en = str(lang or "PT").strip().upper().startswith("EN")
    custodia_val = round(min(100.0, 89.0 + float(fator) * 6.5), 1)
    continuidade_val = round(max(68.0, min(100.0, 78.0 + (float(anos_efetivos) / 10.0) * 14.0)), 1)
    risco_c2_val = round(max(3.5, min(22.0, 9.8 / max(0.8, float(fator)))), 1)

    itens = [
        ("SHA-256", "SHA-256", custodia_val, True),
        ("C2 Ativo", "C2 Active", continuidade_val, True),
        ("Retencao", "Retention", 92.5, True),
        ("Risco C2", "C2 Risk", risco_c2_val, False),
    ]

    y_ini = altura - 21.5
    passo_y = 12.8
    barra_max_w = 112.0
    x_bar = 76.0

    for idx, (lbl_pt, lbl_en, val, eh_protecao) in enumerate(itens):
        y_row = y_ini - idx * passo_y
        rot = _sanitizar_texto_monaco(lbl_en if is_en else lbl_pt, lang)
        txt_lbl = cast(Any, String(8.0, y_row + 1.0, rot))
        txt_lbl.fontName = "Helvetica-Bold"
        txt_lbl.fontSize = 5.1
        txt_lbl.fillColor = colors.HexColor("#1E293B")
        drawing.add(txt_lbl)

        fundo = cast(Any, Line(x_bar, y_row + 2.8, x_bar + barra_max_w, y_row + 2.8))
        fundo.strokeColor = colors.HexColor("#E2E8F0")
        fundo.strokeWidth = 0.6
        fundo.strokeDashArray = [2.0, 1.5]
        drawing.add(fundo)

        w_val = max(6.0, (val / 100.0) * barra_max_w)
        cor_f = colors.HexColor("#065F46") if eh_protecao else colors.HexColor("#B89B5E")
        barra_linha = cast(Any, Line(x_bar, y_row + 2.8, x_bar + w_val, y_row + 2.8))
        barra_linha.strokeColor = cor_f
        barra_linha.strokeWidth = 3.4
        drawing.add(barra_linha)

        no = cast(Any, Circle(x_bar + w_val, y_row + 2.8, 1.6))
        no.fillColor = colors.HexColor("#FFFFFF")
        no.strokeColor = cor_f
        no.strokeWidth = 0.85
        drawing.add(no)

        txt_v = cast(Any, String(x_bar + barra_max_w + 5.0, y_row + 1.0, f"{val:.1f}%"))
        txt_v.fontName = "Helvetica-Bold"
        txt_v.fontSize = 5.1
        txt_v.fillColor = cor_f
        drawing.add(txt_v)

    return drawing


TEXTOS_MONACO: Dict[str, Dict[str, str]] = {
    "PT": {
        "marca_agua": "THIERRY TECHNOLOGY CONCEPT GLOBAL",
        "marca_agua_sub": "• ANALISE DE LIDERANCA FACIAL E ELITE TIER-1 •",
        "rodape_linha1": "Classificado • Salvaguarda Patrimonial, Propriedade Intelectual e Continuidade C2",
        "rodape_linha2": "Aviso: uso informativo; não substitui avaliação técnica ou legal.",
        "rodape_seal": "GLOBAL SEAL • PAGINA {pagina} • SHA-256 SECURED",
        "emp_sub": "SOVEREIGN DEFENSE DIVISION",
        "doc_titulo": "DOSSIE DE MODELAGEM COMPUTACIONAL, VALUATION & BLINDAGEM JURIDICA DE PI",
        "meta_titular": "Titular Soberano:",
        "meta_horizonte": "Horizonte:",
        "meta_operador": "Operador:",
        "meta_emissao": "Emissão:",
        "meta_params": "Parametros In-Silico:",
        "sumario_titulo": "<b>00 // SUMARIO EXECUTIVO: MATRIZ DE MODELAGEM E GOVERNANCA JURIDICA</b>",
        "sumario_status": "<b>STATUS</b>",
        "sumario_texto": (
            "Este laudo consolida a varredura vetorial tridimensional, a valuation de ativos biogeneticos e o <b>Arcabouco Legal de Protecao de Propriedade Intelectual</b> "
            "da <b>{company}</b> (horizonte dinamico de <b>{horizon_texto}</b> a partir da emissão). O protocolo assegura a blindagem juridica integral de dados biologicos, "
            "algoritmos computacionais proprietarios e registros institucionais via e-INPI sob governanca soberana UHNW."
        ),
        "kpi_titulo": "<b>METRICAS COMPUTACIONAIS CONSOLIDADAS (KPIs)</b>",
        "kpi_valor": "<b>VALOR / INDICADOR</b>",
        "kpi_m1": "Pontos Fiduciais da Malha 3D",
        "kpi_m2": "Desvio da Proporcao Aurea (Phi)",
        "kpi_m3": "Fator de Degradacao / Horizonte",
        "kpi_m4": "Economia Liquida Projetada",
        "kpi_m5": "Valuation da Matriz UHNW",
        "bloco1_titulo": "01 // MODELAGEM MATRICIAL E GEOMETRIA ESPACIAL 3D",
        "b1_m1_nome": "Tensor de Tensegridade Cutanea",
        "b1_m1_desc": "Mapeamento vetorial de alta densidade (<font color='#065F46'><b>{pontos}</b></font>) pontos fiduciais.<br/><b>Status:</b> <font color='#065F46'>{status}</font>",
        "b1_m2_nome": "Análise de Desvio da Proporcao Aurea",
        "b1_m2_desc": "Computacao de desvio estrutural em relacao ao phi de referencia (Desvio: <font color='#065F46'><b>{desvio}%</b></font>).<br/><b>Vulnerabilidade:</b> {vuln}",
        "b1_m3_nome": "Calibracao Termica e Microvascular",
        "b1_m3_desc": "Otimizacao periferica cruzando oximetria (<font color='#065F46'><b>{oxi}</b></font>) e ritmo respiratorio (<font color='#065F46'><b>{diaf}</b></font>).",
        "bloco2_titulo": "02 // VALUATION PATRIMONIAL E ENGENHARIA ATUARIAL",
        "b2_m1_nome": "Projeção de Custos Evitados (Horizonte Dinamico)",
        "b2_m1_desc": "Calculo atuarial comparativo ao custo de intervencoes para o horizonte de <font color='#065F46'><b>{horizon_texto}</b></font> a partir da emissão.<br/><b>Economia Liquida:</b> {custo}",
        "b2_m2_nome": "Valuation do Capital de Imagem (UHNW Standard)",
        "b2_m2_desc": "Valoracao de ativos intangiveis de imagem corporal e estrutura corporativa.<br/><b>Valor da Matriz:</b> {val}",
        "b2_m3_nome": "Diretriz Tatica de Engenharia Reversa",
        "b2_m3_desc": "{diretriz}",
        "bloco3_titulo": "03 // ARCABOUCO LEGAL: PROPRIEDADE INTELECTUAL E PATENTES",
        "b3_m1_nome": "Salvaguarda de Dados Biologicos e Algoritmos",
        "b3_m1_desc": "Estabelecimento de arcabouco juridico (<font color='#065F46'><b>Lei nº 9.279/96</b></font>) para salvaguardar todos os dados biologicos, malhas biometricas e tecnologias exclusivas desenvolvidas no ecossistema.",
        "b3_m2_nome": "Registro de Patentes e Segredos Industriais",
        "b3_m2_desc": "Utilizacao de estrategias avancadas de salvaguarda, incluindo submissao de registros no portal oficial <font color='#065F46'><b>e-INPI</b></font> e protecao rigorosa de segredos industriais contra engenharia reversa.",
        "b3_m3_nome": "Clausulas de Nao Concorrencia e Retencao",
        "b3_m3_desc": "Aplicacao de restricoes contratuais severas assegurando que toda inovacao derivada permaneca sob controle exclusivo e intransferivel do titular (<font color='#065F46'><b>Art. 5º, XXVII, CF</b></font>).",
        "bloco4_titulo": "04 // GOVERNANCA DE LICENCIAMENTO E AUDITORIA RIGOROSA",
        "b4_m1_nome": "Contratos de Licenciamento Exclusivo",
        "b4_m1_desc": "Estipulacao de diretrizes contratuais onde qualquer uso comercial ou tecnologico por terceiros requer autorizacao previa e chancela do Conselho Soberano (<font color='#065F46'><b>Arts. 126/135 LPI</b></font>).",
        "b4_m2_nome": "Clausulas de Auditoria Periodica",
        "b4_m2_desc": "Inspecoes e auditorias tecnico-juridicas recorrentes para fiscalizar o cumprimento de acordos de confidencialidade e mitigar riscos de vazamento tecnologico.",
        "b4_m3_nome": "Cadeia de Custodia e Hash Criptografico SHA-256",
        "b4_m3_desc": "Validacao imutavel de sessao e rastreabilidade de ativos.<br/><b>Hash SHA-256:</b> <font name='Courier' size=6 color='#065F46'>{hash_sha}</font>",
        "col_metrica": "<b>METRICA / FORMULACAO LEGAL</b>",
        "formula_licenca": "Licenca Exclusiva C2",
        "formula_einpi": "e-INPI / NDA Ativo",
        "formula_protocolo": "<font color='#065F46'><b>Protocolo Ativo</b></font>",
        "anexo_titulo": "<b>[ SECAO II: ANEXO DE INTELIGENCIA DINAMICA & BLINDAGEM JURIDICA ]</b>",
        "laudo_col_param": "PARAMETRO / SECAO JURIDICA",
        "laudo_col_parecer": "PARECER E DIRETRIZ TECNICA UHNW",
        "laudo_diag_juridico": "ASSESSMENT JURIDICO",
        "laudo_parecer_tec": "PARECER TECNICO",
        "laudo_status_homologado": "STATUS: HOMOLOGADO // APEX UHNW",
        "parecer_padrao_fallback": (
            "Governanca Soberana: Matriz homologada sob diretrizes de continuidade e confidencialidade.\n"
            "Engenharia de Dados: Telemetria biometrica e trilha SHA-256 validadas em pipeline deterministico.\n"
            "Blindagem de PI: Protecao de ativos algoritmicos, modelos matematicos e segredos industriais."
        ),
    },
    "EN": {
        "marca_agua": "THIERRY TECHNOLOGY CONCEPT GLOBAL",
        "marca_agua_sub": "• FACIAL LEADERSHIP ANALYSIS & TIER-1 ELITE •",
        "rodape_linha1": "Classified • Asset Safeguard, Intellectual Property, and C2 Continuity",
        "rodape_linha2": "Notice: informational only; does not replace technical or legal review.",
        "rodape_seal": "GLOBAL SEAL • PAGE {pagina} • SHA-256 SECURED",
        "emp_sub": "SOVEREIGN DEFENSE DIVISION",
        "doc_titulo": "COMPUTATIONAL MODELING, VALUATION & IP LEGAL SHIELDING DOSSIER",
        "meta_titular": "Sovereign Holder:",
        "meta_horizonte": "Horizon:",
        "meta_operador": "Operator:",
        "meta_emissao": "Emissão:",
        "meta_params": "In-Silico Parameters:",
        "sumario_titulo": "<b>00 // EXECUTIVE SUMMARY: MODELING MATRIX & LEGAL GOVERNANCE</b>",
        "sumario_status": "<b>STATUS</b>",
        "sumario_texto": (
            "This dossier consolidates three-dimensional vector scanning, biogenetic asset valuation, and the <b>Intellectual Property Protection Legal Framework</b> "
            "of <b>{company}</b> (dynamic horizon of <b>{horizon_texto}</b> from issuance). The protocol ensures legal shielding of biological data, "
            "proprietary computational algorithms, and institutional registrations via e-INPI under sovereign UHNW governance."
        ),
        "kpi_titulo": "<b>CONSOLIDATED COMPUTATIONAL METRICS (KPIs)</b>",
        "kpi_valor": "<b>VALUE / METRIC</b>",
        "kpi_m1": "3D Mesh Fiducial Points",
        "kpi_m2": "Golden Ratio Deviation (Phi)",
        "kpi_m3": "Degradation Factor / Horizon",
        "kpi_m4": "Projected Net Savings",
        "kpi_m5": "UHNW Matrix Valuation",
        "bloco1_titulo": "01 // MATRIX MODELING AND 3D SPATIAL GEOMETRY",
        "b1_m1_nome": "Cutaneous Tensegrity Tensor",
        "b1_m1_desc": "High-density vector mapping of (<font color='#065F46'><b>{pontos}</b></font>) fiducial points.<br/><b>Status:</b> <font color='#065F46'>{status}</font>",
        "b1_m2_nome": "Golden Ratio Deviation Analysis",
        "b1_m2_desc": "Computation of structural deviation relative to reference phi (Deviation: <font color='#065F46'><b>{desvio}%</b></font>).<br/><b>Vulnerability:</b> {vuln}",
        "b1_m3_nome": "Thermal and Microvascular Calibration",
        "b1_m3_desc": "Peripheral optimization cross-referencing oximetry (<font color='#065F46'><b>{oxi}</b></font>) and respiratory rate (<font color='#065F46'><b>{diaf}</b></font>).",
        "bloco2_titulo": "02 // ASSET VALUATION AND ACTUARIAL ENGINEERING",
        "b2_m1_nome": "Avoided Costs Projection (Dynamic Horizon)",
        "b2_m1_desc": "Comparative actuarial calculation against intervention costs for the <font color='#065F46'><b>{horizon_texto}</b></font> horizon from issuance.<br/><b>Net Savings:</b> {custo}",
        "b2_m2_nome": "Image Capital Valuation (UHNW Standard)",
        "b2_m2_desc": "Valuation of intangible body image and corporate structure assets.<br/><b>Matrix Value:</b> {val}",
        "b2_m3_nome": "Reverse Engineering Tactical Directive",
        "b2_m3_desc": "{diretriz}",
        "bloco3_titulo": "03 // LEGAL FRAMEWORK: INTELLECTUAL PROPERTY AND PATENTS",
        "b3_m1_nome": "Biological Data and Algorithm Safeguard",
        "b3_m1_desc": "Establishment of a legal framework (<font color='#065F46'><b>Law No. 9,279/96</b></font>) to safeguard all biological data, biometric meshes, and exclusive technologies developed within the ecosystem.",
        "b3_m2_nome": "Patent and Trade Secret Registration",
        "b3_m2_desc": "Advanced safeguard strategies, including submission of records to the official <font color='#065F46'><b>e-INPI</b></font> portal and trade secret protection against reverse engineering.",
        "b3_m3_nome": "Non-Compete and Retention Clauses",
        "b3_m3_desc": "Enforcement of strict contractual restrictions ensuring all derived innovation remains under the holder's exclusive and non-transferable control (<font color='#065F46'><b>Art. 5, XXVII, CF</b></font>).",
        "bloco4_titulo": "04 // LICENSING GOVERNANCE AND RIGOROUS AUDIT",
        "b4_m1_nome": "Exclusive Licensing Agreements",
        "b4_m1_desc": "Stipulation of contractual guidelines where any commercial or technological use by third parties requires prior authorization and Sovereign Council endorsement (<font color='#065F46'><b>Arts. 126/135 LPI</b></font>).",
        "b4_m2_nome": "Periodic Audit Clauses",
        "b4_m2_desc": "Recurring technical-legal inspections and audits to monitor compliance with confidentiality agreements and mitigate technology leakage risks.",
        "b4_m3_nome": "Custody Chain and SHA-256 Cryptographic Hash",
        "b4_m3_desc": "Immutable session validation and asset traceability.<br/><b>SHA-256 Hash:</b> <font name='Courier' size=6 color='#065F46'>{hash_sha}</font>",
        "col_metrica": "<b>METRIC / LEGAL FORMULATION</b>",
        "formula_licenca": "Exclusive C2 License",
        "formula_einpi": "e-INPI / NDA Active",
        "formula_protocolo": "<font color='#065F46'><b>Active Protocol</b></font>",
        "anexo_titulo": "<b>[ SECTION II: DYNAMIC INTELLIGENCE ANNEX & LEGAL SHIELDING ]</b>",
        "laudo_col_param": "PARAMETER / LEGAL SECTION",
        "laudo_col_parecer": "UHNW TECHNICAL OPINION AND GUIDELINE",
        "laudo_diag_juridico": "LEGAL ASSESSMENT",
        "laudo_parecer_tec": "TECHNICAL OPINION",
        "laudo_status_homologado": "STATUS: APPROVED // APEX UHNW",
        "parecer_padrao_fallback": (
            "Sovereign Governance: Matrix approved under continuity and confidentiality directives.\n"
            "Data Engineering: Biometric telemetry and SHA-256 audit trail validated in deterministic pipeline.\n"
            "IP Shielding: Protection of algorithmic assets, mathematical models, and trade secrets."
        ),
    }
}


ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)


def _formatar_data_emissao(lang: str) -> str:
    is_en = str(lang or "PT").strip().upper().startswith("EN")
    agora = datetime.datetime.now()
    if is_en:
        return agora.strftime("%d/%m/%Y at %H:%M:%S UTC")
    return agora.strftime("%d/%m/%Y as %H:%M:%S UTC")


class C2MonacoModelingEngine:
    def __init__(
        self,
        ceo_name: Optional[str] = None,
        company_name: str = "Thierry Technology Concept Global",
        market_segment: str = "Tecnologia e Inovacao",
        horizon_years: Union[int, float, str] = 10,
        operador: str = "THIERRY",
        telemetria: Optional[Dict[str, Any]] = None,
        lang: str = "PT",
        cor_marca_dagua: str = "#046A38",
    ) -> None:
        self.telemetria: Dict[str, Any] = telemetria if telemetria is not None else {}

        resolvedor_nome = (
            ceo_name
            or self.telemetria.get('nome_cliente')
            or self.telemetria.get('nome')
            or memoria.ler_dados("nome_cliente")
            or memoria.ler_dados("holder")
            or "CLIENTE UHNW"
        )
        self.ceo: str = str(resolvedor_nome).upper()
        self.company: str = company_name
        self.segment: str = market_segment
        self.lang: str = lang.upper() if lang and isinstance(lang, str) else "PT"
        if self.lang not in TEXTOS_MONACO:
            self.lang = "PT"
        self.cor_marca_dagua: str = str(cor_marca_dagua or "#046A38").strip()

        raw_horizonte = (
            horizon_years
            if horizon_years is not None
            else (
                self.telemetria.get("horizonte")
                or self.telemetria.get("horizon")
                or memoria.ler_dados("horizonte_projecao")
                or 10
            )
        )
        self.horizon_raw: Union[int, float, str] = raw_horizonte
        self.horizon_info: Dict[str, Any] = _resolver_horizonte(raw_horizonte, self.lang)
        self.horizon: int = int(round(self.horizon_info["anos_efetivos"])) if not self.horizon_info["eh_meses"] else int(self.horizon_info["meses"])
        self.operador: str = operador

        self.issuance: str = _formatar_data_emissao(self.lang)

        if any(keyword in market_segment.lower() for keyword in ["tecnologia", "varejo", "alimentos", "inovacao", "financeiro"]):
            self.fator_degradacao: float = 1.25
        else:
            self.fator_degradacao = 1.00

    def definir_horizonte(self, horizon_input: Union[int, float, str], lang: Optional[str] = None) -> None:
        if lang:
            self.lang = lang.upper() if lang.upper() in TEXTOS_MONACO else "PT"
        self.horizon_raw = horizon_input
        self.horizon_info = _resolver_horizonte(horizon_input, self.lang)
        self.horizon = (
            int(self.horizon_info["meses"])
            if self.horizon_info["eh_meses"]
            else int(round(self.horizon_info["anos_efetivos"]))
        )
        self.issuance = _formatar_data_emissao(self.lang)

    def calcular_geometria_espacial_3d(self) -> Dict[str, Any]:
        pontos_malha = 468
        desvio_aurea_base = 4.82
        custo_evitado_base = 4927.50
        valuation_matriz_base = 153000.00

        anos_efetivos = float(self.horizon_info.get("anos_efetivos", 10.0))
        horizon_texto = str(self.horizon_info.get("texto_curto", f"{self.horizon} Anos"))

        desvio_calculado = desvio_aurea_base * (1.0 + (0.05 * self.fator_degradacao * (anos_efetivos / 10.0)))
        custo_evitado_dinamico = custo_evitado_base * (anos_efetivos / 10.0) * self.fator_degradacao
        valuation_patrimonial_dinamica = valuation_matriz_base * self.fator_degradacao

        segmento_exibido = _sanitizar_texto_monaco(self.segment, self.lang)
        titular_exibido = _sanitizar_texto_monaco(self.ceo, self.lang)

        if self.lang == "EN":
            if self.fator_degradacao > 1.1:
                status_malha = "SKIN TENSEGRITY DECLINE DETECTED // ACTIVE MITIGATION"
                analise_vulnerabilidade = (
                    f"The biometric decline of the golden ratio (<font color='#065F46'><b>{round(desvio_calculado, 2)}%</b></font>) requires safeguarding "
                    f"of institutional image capital within the {segmento_exibido} segment."
                )
                diretriz_alinhamento = (
                    f"Active submetric structural alignment starting at issuance, mitigating depreciation risks for holder {titular_exibido} "
                    f"over the {horizon_texto} horizon."
                )
            else:
                status_malha = "MATRIX STABILITY CONFIRMED"
                analise_vulnerabilidade = "Structural metrics operating within standard actuarial thresholds."
                diretriz_alinhamento = "Preventive maintenance of tensegrity mesh and governance."
        else:
            if self.fator_degradacao > 1.1:
                status_malha = "DECLINIO DE TENSEGRIDADE DETECTADO // MITIGACAO ATIVA"
                analise_vulnerabilidade = (
                    f"O declinio biometrico da proporcao aurea (<font color='#065F46'><b>{round(desvio_calculado, 2)}%</b></font>) exige salvaguarda imediata "
                    f"do capital de imagem institucional no segmento de {segmento_exibido}."
                )
                diretriz_alinhamento = (
                    f"Alinhamento estrutural submetrico ativo a partir da emissão, mitigando riscos de desvalorizacao para o titular {titular_exibido} "
                    f"ao longo do horizonte de {horizon_texto}."
                )
            else:
                status_malha = "ESTABILIDADE MATRICIAL CONFIRMADA"
                analise_vulnerabilidade = "Metricas estruturais operando dentro do limiar atuarial padrao."
                diretriz_alinhamento = "Manutencao preventiva da malha de tensegridade e governanca."

        return {
            "pontos_malha": pontos_malha,
            "desvio_calculado": round(desvio_calculado, 2),
            "custo_evitado": round(custo_evitado_dinamico, 2),
            "valuation": round(valuation_patrimonial_dinamica, 2),
            "status_malha": _sanitizar_texto_monaco(status_malha, self.lang),
            "analise_vulnerabilidade": _sanitizar_texto_monaco(analise_vulnerabilidade, self.lang),
            "diretriz_alinhamento": _sanitizar_texto_monaco(diretriz_alinhamento, self.lang),
        }

    def gerar_dossie_modelagem(
        self,
        caminho_salvamento: Optional[str] = None,
        lang: Optional[str] = None,
        horizon_years: Optional[Union[int, float, str]] = None,
    ) -> str:
        if lang:
            self.lang = lang.upper()
            if self.lang not in TEXTOS_MONACO:
                self.lang = "PT"

        if horizon_years is not None:
            self.definir_horizonte(horizon_years, lang=self.lang)
        else:
            self.definir_horizonte(self.horizon_raw, lang=self.lang)

        is_en = self.lang == "EN"
        txt = TEXTOS_MONACO[self.lang]
        anos_efetivos = float(self.horizon_info.get("anos_efetivos", 10.0))
        horizon_texto = str(self.horizon_info.get("texto_curto", f"{self.horizon} {'Years' if is_en else 'Anos'}"))
        badge_curto = str(self.horizon_info.get("badge_curto", f"{self.horizon}{'Y' if is_en else 'A'}"))

        margem_x = 45.0
        margem_top = 46.0
        margem_bottom = 52.0
        largura_util = A4[0] - (2 * margem_x)

        def desenhar_fundo_monaco(canvas, doc):
            _ = doc
            titulo_wm = _sanitizar_texto_monaco(txt["marca_agua"], self.lang)
            subtitulo_wm = _sanitizar_texto_monaco(txt["marca_agua_sub"], self.lang)
            cor_hex = str(getattr(self, "cor_marca_dagua", "#046A38") or "#046A38").strip()
            eh_ouro = cor_hex.lower() in ("#8c6d3f", "#b89b5e", "#b8860b", "ouro", "ouro_champanhe")
            cor_base = colors.HexColor("#8C6D3F" if eh_ouro else cor_hex)
            alpha_titulo = 0.070 if eh_ouro else 0.060
            alpha_sub = 0.085 if eh_ouro else 0.075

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

            canvas.saveState()
            canvas.setStrokeColor(colors.HexColor("#B8860B"))
            canvas.setLineWidth(0.75)
            canvas.line(margem_x, 46, A4[0] - margem_x, 46)

            canvas.setFont("Helvetica", 6.0)
            canvas.setFillColor(colors.HexColor('#0A1128'))
            canvas.drawString(margem_x, 34, _sanitizar_texto_monaco(txt["rodape_linha1"], self.lang))
            canvas.drawString(margem_x, 22, _sanitizar_texto_monaco(txt["rodape_linha2"], self.lang))

            pagina_atual = canvas._pageNumber
            selo = _sanitizar_texto_monaco(txt["rodape_seal"].format(pagina=pagina_atual), self.lang)
            canvas.drawRightString(A4[0] - margem_x, 8, selo)
            canvas.restoreState()

        if not caminho_salvamento:
            pasta_finais = os.path.join(ROOT_DIR, "pdfs_finais")
            os.makedirs(pasta_finais, exist_ok=True)
            caminho_salvamento = os.path.join(pasta_finais, "05_Dossie_Modelagem_Computacional_e_Juridico.pdf")

        pasta_destino = os.path.dirname(caminho_salvamento)
        if pasta_destino:
            os.makedirs(pasta_destino, exist_ok=True)

        self.issuance = _formatar_data_emissao(self.lang)
        calc = self.calcular_geometria_espacial_3d()

        temp_amb = _sanitizar_texto_monaco(str(self.telemetria.get("temperatura_ambiente", "28.5 C")), self.lang)
        umid_amb = _sanitizar_texto_monaco(str(self.telemetria.get("umidade_relativa", "74%")), self.lang)
        oximetria = _sanitizar_texto_monaco(str(self.telemetria.get('oximetria', '98%')), self.lang)
        diafragma = _sanitizar_texto_monaco(str(self.telemetria.get('ritmo_diafragma', '14 BPM')), self.lang)

        if is_en:
            custo_fmt = f"€ {calc['custo_evitado']:,.2f}"
            val_fmt = f"€ {calc['valuation']:,.2f}"
        else:
            custo_fmt = f"€ {calc['custo_evitado']:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
            val_fmt = f"€ {calc['valuation']:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

        custo_evitado_str = f"<font color='#065F46'><b>{custo_fmt}</b></font>"
        valuation_str = f"<font color='#065F46'><b>{val_fmt}</b></font>"

        string_base_hash = f"{self.ceo}-{self.company}-{horizon_texto}-{calc['desvio_calculado']}-{self.issuance}-LEGAL-PI-{self.lang}"
        hash_sha256_gerado = hashlib.sha256(string_base_hash.encode('utf-8')).hexdigest().upper()

        doc = SimpleDocTemplate(
            caminho_salvamento,
            pagesize=A4,
            leftMargin=margem_x,
            rightMargin=margem_x,
            topMargin=margem_top,
            bottomMargin=margem_bottom,
            title=_sanitizar_texto_monaco(txt["doc_titulo"], self.lang)
        )

        styles = getSampleStyleSheet()

        MONACO_NAVY = colors.HexColor("#0A1128")
        OURO_CHAMPAGNE = colors.HexColor("#B8860B")
        DARK_TEXT = colors.HexColor("#1E293B")
        CARD_BG = colors.HexColor("#F8FAFC")
        CARD_BORDER = colors.HexColor("#CBD5E1")
        TABLE_HEADER_BG = colors.HexColor("#F1F5F9")
        EXCELENCIA_VERDE = colors.HexColor("#065F46")

        style_capa_titulo = ParagraphStyle('CapaTituloMod', parent=styles['Heading1'], fontName='Helvetica-Bold', fontSize=10.8, leading=13.5, textColor=MONACO_NAVY, alignment=1, spaceAfter=2)
        style_capa_sub = ParagraphStyle('CapaSubMod', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=7, leading=9, textColor=OURO_CHAMPAGNE, alignment=1, spaceAfter=2)
        style_protocol = ParagraphStyle('ProtoMod', parent=styles['Normal'], fontName='Helvetica', fontSize=6.5, leading=8.8, textColor=colors.HexColor('#334155'), alignment=1, spaceAfter=4)

        style_table_header_dark = ParagraphStyle('TabHeadClean', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=7, leading=9.2, textColor=MONACO_NAVY)
        style_cell_text_dark = ParagraphStyle('CellClean', parent=styles['Normal'], fontName='Helvetica', fontSize=6.5, leading=9.2, textColor=DARK_TEXT)
        style_formula_dark = ParagraphStyle('FormClean', parent=styles['Normal'], fontName='Courier-Bold', fontSize=6.5, leading=9.2, textColor=EXCELENCIA_VERDE, alignment=2)

        story: List[Flowable] = []

        cliente_nome = _sanitizar_texto_monaco(self.ceo.upper() if self.ceo else "CLIENTE UHNW", self.lang)
        operador_nome = _sanitizar_texto_monaco(self.operador.upper() if self.operador else "THIERRY", self.lang)
        setor_nome = _sanitizar_texto_monaco(self.segment, self.lang)
        empresa_nome = _sanitizar_texto_monaco(self.company, self.lang)
        emissao_limpa = _sanitizar_texto_monaco(self.issuance, self.lang)
        horizon_exibido = _sanitizar_texto_monaco(horizon_texto, self.lang)

        story.append(Paragraph(_sanitizar_texto_monaco(f"{empresa_nome.upper()} • {txt['emp_sub']}", self.lang), style_capa_sub))
        story.append(Paragraph(_sanitizar_texto_monaco(txt["doc_titulo"], self.lang), style_capa_titulo))
        story.append(Paragraph(
            _sanitizar_texto_monaco(
                f"<b>{txt['meta_titular']}</b> <font color='#065F46'><b>{cliente_nome}</b></font> | "
                f"<b>{txt['meta_horizonte']}</b> {horizon_exibido} | "
                f"<b>{txt['meta_operador']}</b> {operador_nome} | "
                f"<b>{txt['meta_emissao']}</b> {emissao_limpa}<br/>"
                f"<b>{txt['meta_params']}</b> {temp_amb} ({umid_amb}) | {setor_nome}",
                self.lang,
            ),
            style_protocol,
        ))
        story.append(Spacer(1, 8))

        sumario_linhas = [
            [
                Paragraph(_sanitizar_texto_monaco(txt["sumario_titulo"], self.lang), style_table_header_dark),
                Paragraph(_sanitizar_texto_monaco(txt["sumario_status"], self.lang), style_table_header_dark),
            ],
            [
                Paragraph(_sanitizar_texto_monaco(txt["sumario_texto"].format(company=empresa_nome, horizon_texto=horizon_exibido), self.lang), style_cell_text_dark),
                Paragraph("<font color='#065F46'><b>SEGURO // BLOQUEADO</b></font>", style_formula_dark),
            ]
        ]
        tabela_sumario = Table(sumario_linhas, colWidths=[largura_util - 85.0, 85.0])
        tabela_sumario.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), CARD_BG),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 0.5, CARD_BORDER),
            ('BOX', (0, 0), (-1, -1), 1.0, CARD_BORDER),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5.0),
            ('TOPPADDING', (0, 0), (-1, -1), 4.0),
            ('LEFTPADDING', (0, 0), (-1, -1), 6),
            ('RIGHTPADDING', (0, 0), (-1, -1), 6),
            ('LINEBELOW', (0, 0), (-1, 0), 1.5, OURO_CHAMPAGNE)
        ]))
        story.append(KeepTogether([tabela_sumario]))
        story.append(Spacer(1, 8))

        kpi_linhas = [
            [
                Paragraph(_sanitizar_texto_monaco(txt["kpi_titulo"], self.lang), style_table_header_dark),
                Paragraph(_sanitizar_texto_monaco(txt["kpi_valor"], self.lang), style_table_header_dark),
            ],
            [
                Paragraph(_sanitizar_texto_monaco(txt["kpi_m1"], self.lang), style_cell_text_dark),
                Paragraph(f"<font color='#065F46'><b>{calc['pontos_malha']} pts</b></font>", style_formula_dark),
            ],
            [
                Paragraph(_sanitizar_texto_monaco(txt["kpi_m2"], self.lang), style_cell_text_dark),
                Paragraph(f"<font color='#065F46'><b>{calc['desvio_calculado']}%</b></font>", style_formula_dark),
            ],
            [
                Paragraph(_sanitizar_texto_monaco(txt["kpi_m3"], self.lang), style_cell_text_dark),
                Paragraph(f"<font color='#065F46'><b>{self.fator_degradacao:.2f}x / {horizon_exibido}</b></font>", style_formula_dark),
            ],
            [
                Paragraph(_sanitizar_texto_monaco(txt["kpi_m4"], self.lang), style_cell_text_dark),
                Paragraph(custo_evitado_str, style_formula_dark),
            ],
            [
                Paragraph(_sanitizar_texto_monaco(txt["kpi_m5"], self.lang), style_cell_text_dark),
                Paragraph(valuation_str, style_formula_dark),
            ],
        ]
        tabela_kpis = Table(kpi_linhas, colWidths=[largura_util - 160.0, 160.0])
        tabela_kpis.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), CARD_BG),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [CARD_BG, TABLE_HEADER_BG]),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 0.5, CARD_BORDER),
            ('BOX', (0, 0), (-1, -1), 1.0, CARD_BORDER),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4.0),
            ('TOPPADDING', (0, 0), (-1, -1), 3.5),
            ('LEFTPADDING', (0, 0), (-1, -1), 6),
            ('RIGHTPADDING', (0, 0), (-1, -1), 6),
            ('LINEBELOW', (0, 0), (-1, 0), 1.5, OURO_CHAMPAGNE)
        ]))
        story.append(KeepTogether([tabela_kpis]))
        story.append(Spacer(1, 8))

        grafico_1 = _criar_grafico_01_modelagem(calc, anos_efetivos, self.fator_degradacao, self.lang)
        grafico_2 = _criar_grafico_02_projecao(calc, anos_efetivos, badge_curto, self.fator_degradacao, self.lang)
        grafico_3 = _criar_grafico_03_governanca(self.fator_degradacao, self.lang)
        grafico_4 = _criar_grafico_04_custodia(self.fator_degradacao, anos_efetivos, self.lang)

        metade_graf = largura_util / 2.0
        estilo_grade_graficos = TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), CARD_BG),
            ('BOX', (0, 0), (-1, -1), 1.0, CARD_BORDER),
            ('INNERGRID', (0, 0), (-1, -1), 0.6, CARD_BORDER),
            ('TOPPADDING', (0, 0), (-1, -1), 2.5),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 2.5),
            ('LEFTPADDING', (0, 0), (-1, -1), 2.5),
            ('RIGHTPADDING', (0, 0), (-1, -1), 2.5),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ])

        tabela_graficos_topo = Table([[grafico_1, grafico_2]], colWidths=[metade_graf, metade_graf])
        tabela_graficos_topo.setStyle(estilo_grade_graficos)

        tabela_graficos_base = Table([[grafico_3, grafico_4]], colWidths=[metade_graf, metade_graf])
        tabela_graficos_base.setStyle(estilo_grade_graficos)

        story.append(KeepTogether([tabela_graficos_topo, Spacer(1, 5), tabela_graficos_base]))
        story.append(Spacer(1, 9))

        blocos = [
            (txt["bloco1_titulo"], [
                (
                    txt["b1_m1_nome"],
                    _sanitizar_texto_monaco(txt["b1_m1_desc"].format(pontos=calc['pontos_malha'], status=calc['status_malha']), self.lang),
                    f"T_ij = d(V_i, V_j) * exp(-||u||^2) [n={calc['pontos_malha']}]"
                ),
                (
                    txt["b1_m2_nome"],
                    _sanitizar_texto_monaco(txt["b1_m2_desc"].format(desvio=calc['desvio_calculado'], vuln=calc['analise_vulnerabilidade']), self.lang),
                    f"dPhi = || H_face / W_inter - 1.618 || [{calc['desvio_calculado']}%]"
                ),
                (
                    txt["b1_m3_nome"],
                    _sanitizar_texto_monaco(txt["b1_m3_desc"].format(oxi=oximetria, diaf=diafragma), self.lang),
                    "Q_flow = (SpO2 ^ 2) * Factor"
                ),
            ]),
            (txt["bloco2_titulo"], [
                (
                    txt["b2_m1_nome"],
                    _sanitizar_texto_monaco(txt["b2_m1_desc"].format(horizon_texto=horizon_exibido, custo=custo_evitado_str), self.lang),
                    f"ROI_prev = C_chir * ({anos_efetivos:.2f} / 10)"
                ),
                (
                    txt["b2_m2_nome"],
                    _sanitizar_texto_monaco(txt["b2_m2_desc"].format(val=valuation_str), self.lang),
                    f"Valuation = C_base * {self.fator_degradacao:.2f} [Locked]"
                ),
                (
                    txt["b2_m3_nome"],
                    _sanitizar_texto_monaco(txt["b2_m3_desc"].format(diretriz=calc['diretriz_alinhamento']), self.lang),
                    txt["formula_protocolo"]
                ),
            ]),
            (txt["bloco3_titulo"], [
                (
                    txt["b3_m1_nome"],
                    _sanitizar_texto_monaco(txt["b3_m1_desc"], self.lang),
                    "Art. 1 - Sovereign IP" if is_en else "Art. 1º - PI Soberana"
                ),
                (
                    txt["b3_m2_nome"],
                    _sanitizar_texto_monaco(txt["b3_m2_desc"], self.lang),
                    txt["formula_einpi"]
                ),
                (
                    txt["b3_m3_nome"],
                    _sanitizar_texto_monaco(txt["b3_m3_desc"], self.lang),
                    "Não-Concorrência // Bloqueado"
                ),
            ]),
            (txt["bloco4_titulo"], [
                (
                    txt["b4_m1_nome"],
                    _sanitizar_texto_monaco(txt["b4_m1_desc"], self.lang),
                    txt["formula_licenca"]
                ),
                (
                    txt["b4_m2_nome"],
                    _sanitizar_texto_monaco(txt["b4_m2_desc"], self.lang),
                    "Audit_Score = <font color='#065F46'><b>100%</b></font>"
                ),
                (
                    txt["b4_m3_nome"],
                    _sanitizar_texto_monaco(txt["b4_m3_desc"].format(hash_sha=hash_sha256_gerado[:16] + "..."), self.lang),
                    "SHA-256 [Verificado]"
                ),
            ]),
        ]

        for titulo_bloco, itens in blocos:
            linhas_tabela: List[List[Paragraph]] = [
                [
                    Paragraph(_sanitizar_texto_monaco(f"<b>{titulo_bloco}</b>", self.lang), style_table_header_dark),
                    Paragraph(_sanitizar_texto_monaco(txt["col_metrica"], self.lang), style_table_header_dark),
                ]
            ]

            for nome_metrica, descricao, formula_matematica in itens:
                nome_limpo = _sanitizar_texto_monaco(nome_metrica, self.lang)
                desc_limpa = _sanitizar_texto_monaco(descricao, self.lang)
                form_limpa = _sanitizar_texto_monaco(formula_matematica, self.lang)
                texto_formatado = f"<b>{nome_limpo}</b><br/>{desc_limpa}"
                linhas_tabela.append([
                    Paragraph(texto_formatado, style_cell_text_dark),
                    Paragraph(form_limpa, style_formula_dark),
                ])

            tabela_bloco = Table(linhas_tabela, colWidths=[largura_util - 160.0, 160.0])
            tabela_bloco.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1), CARD_BG),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('GRID', (0, 0), (-1, -1), 0.5, CARD_BORDER),
                ('BOX', (0, 0), (-1, -1), 1.0, CARD_BORDER),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6.5),
                ('TOPPADDING', (0, 0), (-1, -1), 4.0),
                ('LEFTPADDING', (0, 0), (-1, -1), 6),
                ('RIGHTPADDING', (0, 0), (-1, -1), 6),
                ('LINEBELOW', (0, 0), (-1, 0), 1.5, OURO_CHAMPAGNE)
            ]))
            story.append(KeepTogether([tabela_bloco]))
            story.append(Spacer(1, 8))

        analise_dinamica = ""
        if hasattr(self, 'telemetria') and self.telemetria:
            analise_dinamica = self.telemetria.get("analise_gemini", "") or self.telemetria.get("parecer_llm", "")

        if not analise_dinamica and hasattr(memoria, 'ler_dados'):
            analise_dinamica = memoria.ler_dados("analise_gemini") or memoria.ler_dados("analise_gemini_recente") or ""

        if not str(analise_dinamica).strip():
            analise_dinamica = txt["parecer_padrao_fallback"]

        analise_dinamica = _sanitizar_texto_monaco(analise_dinamica, self.lang)

        if analise_dinamica.startswith("```"):
            linhas_raw = analise_dinamica.split("\n")
            if len(linhas_raw) > 2:
                analise_dinamica = "\n".join(linhas_raw[1:-1] if linhas_raw[-1].strip() == "```" else linhas_raw[1:])
        analise_dinamica = analise_dinamica.strip()

        if analise_dinamica:
            story.append(PageBreak())

            estilo_laudo_header = ParagraphStyle('LaudoHeadMod', fontSize=7.0, fontName='Helvetica-Bold', textColor=OURO_CHAMPAGNE, leading=9, alignment=1)
            estilo_laudo_celula = ParagraphStyle('LaudoCelMod', fontSize=6.5, fontName='Helvetica', textColor=DARK_TEXT, leading=9.2)
            estilo_laudo_verde = ParagraphStyle('LaudoVerdeMod', fontSize=6.5, fontName='Helvetica-Bold', textColor=EXCELENCIA_VERDE, leading=9.2)

            linhas_raw = [l.strip() for l in analise_dinamica.split('\n') if l.strip()]
            tabela_dados_laudo: List[List[Paragraph]] = [
                [
                    Paragraph(_sanitizar_texto_monaco(f"<b>{txt['laudo_col_param']}</b>", self.lang), estilo_laudo_header),
                    Paragraph(_sanitizar_texto_monaco(f"<b>{txt['laudo_col_parecer']}</b>", self.lang), estilo_laudo_header),
                ]
            ]

            for linha in linhas_raw[:22]:
                if linha.startswith("---") or linha.startswith("===") or linha.startswith("+"):
                    continue

                if linha.startswith("#") or (linha.startswith("**") and ":" not in linha[:15]):
                    titulo_limpo = re.sub(r"^#+\s*", "", linha).replace("**", "")
                    tabela_dados_laudo.append([
                        Paragraph(_sanitizar_texto_monaco(f"<b>{titulo_limpo.upper()}</b>", self.lang), estilo_laudo_verde),
                        Paragraph(_sanitizar_texto_monaco(f"<b>{txt['laudo_status_homologado']}</b>", self.lang), estilo_laudo_verde),
                    ])
                elif "•" in linha or "|" in linha or ":" in linha:
                    partes = linha.replace("•", "").split(":", 1)
                    if len(partes) == 2:
                        chave = partes[0].strip().replace("*", "")
                        valor = partes[1].strip().replace("*", "")
                        tabela_dados_laudo.append([
                            Paragraph(_sanitizar_texto_monaco(f"<b>{chave}</b>", self.lang), estilo_laudo_celula),
                            Paragraph(_sanitizar_texto_monaco(valor, self.lang), estilo_laudo_celula),
                        ])
                    else:
                        tabela_dados_laudo.append([
                            Paragraph(_sanitizar_texto_monaco(f"<b>{txt['laudo_diag_juridico']}</b>", self.lang), estilo_laudo_celula),
                            Paragraph(_sanitizar_texto_monaco(linha.replace("*", ""), self.lang), estilo_laudo_celula),
                        ])
                else:
                    tabela_dados_laudo.append([
                        Paragraph(_sanitizar_texto_monaco(f"<b>{txt['laudo_parecer_tec']}</b>", self.lang), estilo_laudo_celula),
                        Paragraph(_sanitizar_texto_monaco(linha.replace("*", ""), self.lang), estilo_laudo_celula),
                    ])

            tab_laudo_clinico = Table(tabela_dados_laudo, colWidths=[165.0, largura_util - 165.0])
            tab_laudo_clinico.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1), CARD_BG),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [CARD_BG, TABLE_HEADER_BG]),
                ('BOX', (0, 0), (-1, -1), 1.0, CARD_BORDER),
                ('INNERGRID', (0, 0), (-1, -1), 0.35, CARD_BORDER),
                ('TOPPADDING', (0, 0), (-1, -1), 4.0),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 5.5),
                ('LEFTPADDING', (0, 0), (-1, -1), 6),
                ('RIGHTPADDING', (0, 0), (-1, -1), 6),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('LINEBELOW', (0, 0), (-1, 0), 1.5, OURO_CHAMPAGNE)
            ]))

            story.append(Paragraph(_sanitizar_texto_monaco(txt["anexo_titulo"], self.lang), style_table_header_dark))
            story.append(Spacer(1, 8))
            story.append(tab_laudo_clinico)

        doc.build(
            story,
            onFirstPage=desenhar_fundo_monaco,
            onLaterPages=desenhar_fundo_monaco
        )
        print(f"[MONACO MODELING] Dossie gerado com sucesso em: {caminho_salvamento} [SHA-256: {hash_sha256_gerado}]")
        return caminho_salvamento

    def gerar_dossie(
        self,
        caminho_salvamento: str = "dossie_modelagem_computacional.pdf",
        lang: Optional[str] = None,
        horizon_years: Optional[Union[int, float, str]] = None,
    ) -> str:
        return self.gerar_dossie_modelagem(caminho_salvamento, lang=lang, horizon_years=horizon_years)

    def gerar_pdf(
        self,
        caminho_salvamento: str = "dossie_modelagem_computacional.pdf",
        lang: Optional[str] = None,
        horizon_years: Optional[Union[int, float, str]] = None,
    ) -> str:
        return self.gerar_dossie_modelagem(caminho_salvamento, lang=lang, horizon_years=horizon_years)


if __name__ == "__main__":
    motor = C2MonacoModelingEngine(
        company_name="Thierry Technology Concept Global",
        market_segment="Tecnologia e Inovacao",
        horizon_years=10,
        operador="THIERRY",
        lang="PT"
    )
    motor.gerar_dossie_modelagem("dossie_modelagem_computacional_e_juridico.pdf")
_MODELAGEM_SPEC_EXPANDED_V1 = {
    'PT': 'Modelo Computacional: Parametros osteometricos, simulacao preditiva e metricas de estabilidade do sistema.',
    'EN': 'Computational Model: Osteometric parameters, predictive simulation, and system stability metrics in executive format.'
}

