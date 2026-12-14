# -*- coding: utf-8 -*-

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

"""Modulo dedicado do grafico divergente da Matriz Nutraceutica por rosto/perfil."""

import hashlib
import io
from typing import Any, Dict, Optional
import plotly.graph_objects as go
from reportlab.platypus import Image as RLImage


def _extrair_semente_rosto(
    identificador_rosto: Optional[str],
    dens: float,
    mini: float,
    umid: float,
    cort: float,
    extra_dados: Optional[Dict[str, Any]] = None,
) -> int:
    """Gera uma semente numerica deterministica para o rosto/evaluation atual."""
    base_str = (
        f"{identificador_rosto or ''}|"
        f"{dens:.4f}|{mini:.4f}|{umid:.4f}|{cort:.4f}|{repr(sorted((extra_dados or {}).items()))}"
    )
    digest = hashlib.sha256(base_str.encode("utf-8")).hexdigest()
    return int(digest[:12], 16)


def _micro_delta(semente: int, indice: int, amplitude: float = 4.5) -> float:
    """Retorna variacao fina (-amplitude a +amplitude) estavel para aquele rosto."""
    mistura = ((semente + (indice + 1) * 2654435761) % 10000) / 10000.0
    return round((mistura * 2.0 - 1.0) * amplitude, 1)


def _ler_campo(fonte: Optional[Dict[str, Any]], chaves: list[str], padrao: Optional[float]) -> Optional[float]:
    if not isinstance(fonte, dict):
        return padrao
    for chave in chaves:
        if chave in fonte and fonte[chave] is not None:
            try:
                return float(fonte[chave])
            except (TypeError, ValueError):
                pass
    return padrao


def gerar_grafico_matriz_nutraceutica_divergente(
    densidade_fios: Optional[float] = 78.0,
    miniaturizacao: Optional[float] = 18.0,
    umidade_ar: Optional[float] = 62.0,
    fator_cortisol: Optional[float] = 1.35,
    largura_pt: float = 535.0,
    altura_pt: float = 185.0,
    identificador_rosto: Optional[str] = None,
    dados_rosto: Optional[Dict[str, Any]] = None,
) -> Optional[RLImage]:
    try:
        dens_in = _ler_campo(dados_rosto, ["densidade_fios", "density", "densidade_capilar"], densidade_fios)
        mini_in = _ler_campo(dados_rosto, ["miniaturizacao", "afinamento", "indice_miniaturizacao"], miniaturizacao)
        umid_in = _ler_campo(dados_rosto, ["umidade_ar", "umidade", "umidade_relativa"], umidade_ar)
        cort_in = _ler_campo(dados_rosto, ["fator_cortisol", "cortisol", "estresse_cortisol"], fator_cortisol)

        dens = float(dens_in if dens_in is not None else 78.0)
        mini = float(mini_in if mini_in is not None else 18.0)
        umid = float(umid_in if umid_in is not None else 62.0)
        cort = float(cort_in if cort_in is not None else 1.35)

        id_rosto = identificador_rosto
        if not id_rosto and isinstance(dados_rosto, dict):
            for k in ("id_rosto", "rosto_id", "cliente_id", "nome", "assinatura_facial", "hash_rosto"):
                if dados_rosto.get(k):
                    id_rosto = str(dados_rosto[k])
                    break

        semente = _extrair_semente_rosto(id_rosto, dens, mini, umid, cort, dados_rosto)

        # Influencia sutil de parametros faciais/biometricos adicionais, se enviados
        simetria = _ler_campo(dados_rosto, ["simetria_facial", "simetria"], 85.0) or 85.0
        oleosidade = _ler_campo(dados_rosto, ["oleosidade", "sebo"], 50.0) or 50.0

        ganho_biodisp = round(
            min(100.0, max(20.0, 65.0 + (umid - 50.0) * 0.4 + (100.0 - oleosidade) * 0.05 + _micro_delta(semente, 0, 3.5))),
            1,
        )
        ganho_protecao = round(
            min(100.0, max(20.0, 58.0 + (dens - 70.0) * 0.5 + (simetria - 80.0) * 0.08 + _micro_delta(semente, 1, 3.5))),
            1,
        )
        ganho_aderencia = round(
            min(100.0, max(25.0, 74.0 - max(0.0, cort - 1.2) * 15.0 + _micro_delta(semente, 2, 3.5))),
            1,
        )

        perda_deficit = round(
            -min(100.0, max(8.0, mini * 1.6 + _micro_delta(semente, 3, 3.0))),
            1,
        )
        perda_oxidativa = round(
            -min(100.0, max(10.0, (cort - 1.0) * 48.0 + _micro_delta(semente, 4, 3.0))),
            1,
        )
        perda_ambiente = round(
            -min(100.0, max(8.0, abs(75.0 - umid) * 1.1 + _micro_delta(semente, 5, 3.0))),
            1,
        )

        categorias = [
            "Biodisponibilidade (+)",
            "Defesa Antioxidante (+)",
            "Aderencia / Resposta (+)",
            "Defice Folicular (-)",
            "Carga Oxidativa (-)",
            "Pressao Higrometrica (-)",
        ]
        valores = [
            ganho_biodisp,
            ganho_protecao,
            ganho_aderencia,
            perda_deficit,
            perda_oxidativa,
            perda_ambiente,
        ]

        cores_preenchimento = ["#C8A96E" if v >= 0 else "#9E2A2B" for v in valores]
        cores_borda = ["#9A7B42" if v >= 0 else "#6E1B1C" for v in valores]

        fig = go.Figure(
            data=[
                go.Bar(
                    x=categorias,
                    y=valores,
                    width=0.46,
                    marker=dict(
                        color=cores_preenchimento,
                        line=dict(color=cores_borda, width=0.9),
                    ),
                    text=[f"{v:+.1f}" for v in valores],
                    textposition="outside",
                    textfont=dict(size=9.5, color="#222222"),
                    cliponaxis=False,
                )
            ]
        )

        fig.add_hline(y=0, line_width=1.0, line_color="#666666")

        fig.update_layout(
            title={
                "text": "Matriz Nutraceutica Dinamica — Balanco Positivo (+) vs. Negativo (-)",
                "font": {"size": 11, "color": "#1E1E1E"},
                "x": 0.01,
                "xanchor": "left",
            },
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FAF9F6",
            margin=dict(l=32, r=12, t=36, b=50),
            yaxis=dict(
                range=[-112, 120],
                zeroline=False,
                showgrid=True,
                gridcolor="rgba(0,0,0,0.06)",
                gridwidth=1,
                tickfont=dict(size=8.5, color="#555555"),
            ),
            xaxis=dict(
                tickfont=dict(size=8.5, color="#2B2B2B"),
                automargin=True,
                showline=False,
            ),
            showlegend=False,
            width=1040,
            height=340,
        )

        png_bytes = fig.to_image(format="png", scale=2.2)
        if not png_bytes:
            return None
        return RLImage(io.BytesIO(png_bytes), width=float(largura_pt), height=float(altura_pt))
    except Exception:
        return None