# -*- coding: utf-8 -*-
"""
===========================================================================
THIERRY TECHNOLOGY CONCEPT GLOBAL © 2026 | ALL RIGHTS RESERVED
MIBO SOVEREIGN INTELLIGENCE FRAMEWORK - PROPRIETARY TECH DIRECTIVE
===========================================================================
Módulo auxiliar centralizado: padrao_pdf.py
Marca d'água executiva em 3 faixas diagonais (topo, centro e base)
com suporte a Esmeralda Imperial (#046A38) e Ouro Champanhe (#8C6D3F).
===========================================================================
"""

from typing import Any, Callable, Dict, Optional, Tuple
from reportlab.lib.colors import HexColor


MARCA_PRINCIPAL_PT = "THIERRY TECHNOLOGY CONCEPT GLOBAL"
SUBTITULO_MARCA_PT = "• ANÁLISE DE LIDERANÇA FACIAL E ELITE TIER-1 •"

MARCA_PRINCIPAL_EN = "THIERRY TECHNOLOGY CONCEPT GLOBAL"
SUBTITULO_MARCA_EN = "• FACIAL LEADERSHIP ANALYSIS & TIER-1 ELITE •"

PALETAS_OFICIAIS: Dict[str, Tuple[str, float, float]] = {
    # nome: (hex, alpha_titulo, alpha_subtitulo)
    "esmeralda": ("#046A38", 0.060, 0.075),
    "ouro_champanhe": ("#8C6D3F", 0.070, 0.085),
}

COR_PADRAO_HEX = "#046A38"
OPACIDADE_TITULO_PADRAO = 0.060
OPACIDADE_SUBTITULO_PADRAO = 0.075
ANGULO_FAIXAS = 35


def _resolver_estilo_cor(estilo_ou_hex: str) -> Tuple[HexColor, float, float]:
    chave = (estilo_ou_hex or "").strip().lower()
    if chave in ("esmeralda", "esmeralda_imperial", "emerald", "#046a38"):
        hex_code, a_tit, a_sub = PALETAS_OFICIAIS["esmeralda"]
        return HexColor(hex_code), a_tit, a_sub
    if chave in ("ouro", "champanhe", "ouro_champanhe", "gold", "#8c6d3f"):
        hex_code, a_tit, a_sub = PALETAS_OFICIAIS["ouro_champanhe"]
        return HexColor(hex_code), a_tit, a_sub
    return HexColor(estilo_ou_hex or COR_PADRAO_HEX), OPACIDADE_TITULO_PADRAO, OPACIDADE_SUBTITULO_PADRAO


def aplicar_marca_dagua_padrao(
    canvas: Any,
    doc: Any,
    lang: str = "PT",
    cor: Optional[str] = None,
    cor_hex: Optional[str] = None,
    titulo: Optional[str] = None,
    subtitulo: Optional[str] = None,
) -> None:
    """
    Aplica a marca d'água em 3 faixas diagonais espaçadas
    (Topo ~77%, Centro 50%, Base ~23%) com respiro visual.
    """
    largura, altura = doc.pagesize
    cor_escolhida = cor or cor_hex or COR_PADRAO_HEX
    cor_base, alpha_titulo, alpha_subtitulo = _resolver_estilo_cor(cor_escolhida)
    is_en = str(lang or "PT").strip().upper().startswith("EN")

    texto_titulo = titulo or (MARCA_PRINCIPAL_EN if is_en else MARCA_PRINCIPAL_PT)
    texto_subtitulo = subtitulo or (SUBTITULO_MARCA_EN if is_en else SUBTITULO_MARCA_PT)

    posicoes_y = [altura * 0.77, altura * 0.50, altura * 0.23]

    for pos_y in posicoes_y:
        canvas.saveState()
        canvas.translate(largura / 2.0, pos_y)
        canvas.rotate(ANGULO_FAIXAS)

        canvas.setFillColor(cor_base)

        if hasattr(canvas, "setFillAlpha"):
            canvas.setFillAlpha(alpha_titulo)
        canvas.setFont("Helvetica-Bold", 16)
        canvas.drawCentredString(0, 8, texto_titulo)

        if hasattr(canvas, "setFillAlpha"):
            canvas.setFillAlpha(alpha_subtitulo)
        canvas.setFont("Helvetica-Bold", 9)
        canvas.drawCentredString(0, -7, texto_subtitulo)

        canvas.restoreState()


def criar_callback_marca_dagua(
    lang: str = "PT",
    cor: str = COR_PADRAO_HEX,
) -> Callable[[Any, Any], None]:
    """Retorna callback (canvas, doc) pronto para onFirstPage e onLaterPages."""
    def _callback(canvas: Any, doc: Any) -> None:
        aplicar_marca_dagua_padrao(canvas, doc, lang=lang, cor=cor)
    return _callback