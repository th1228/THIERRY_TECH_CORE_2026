# -*- coding: utf-8 -*-
import os
import unicodedata
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np
import plotly.graph_objects as go

# ==============================================================================
# 1. PALETA EDITORIAL MINIMALISTA (ALTO LUXO)
# ==============================================================================
COR_ESMERALDA = "#046A38"
COR_DOURADO = "#B89B5E"
COR_GRAFITE = "#14171A"
COR_CINZA_SEC = "#5C6670"
COR_LINHA_FINA = "#E2E6EA"
COR_RISCO_SUAVE = "#991B1B"

_LINHA_PRINCIPAL = "rgba(4, 106, 56, 0.95)"
_LINHA_DOURADA_TRACEJADA = "rgba(184, 155, 94, 0.92)"
_LINHA_RISCO = "rgba(153, 27, 27, 0.80)"

_LARGURA_BASE = 680
_ALTURA_PADRAO = 205


def _slug_holder(texto: str) -> str:
    limpo = unicodedata.normalize("NFKD", str(texto or "Holder_Soberano"))
    ascii_str = limpo.encode("ascii", "ignore").decode("ascii")
    slug = "".join(ch if ch.isalnum() or ch in ("_", "-") else "_" for ch in ascii_str).strip("_")
    return slug or "Holder_Soberano"


def obter_pasta_graficos_pdfs_finais(
    base_dir: Optional[Path] = None,
    holder_nome: str = "Holder_Soberano",
    subpasta: str = "_graficos_c2",
) -> Path:
    raiz_mod = Path(base_dir).resolve() if base_dir else Path(__file__).resolve().parent
    raiz_proj = raiz_mod.parent if (raiz_mod.parent / "pdfs_finais").exists() else raiz_mod
    destino = raiz_proj / "pdfs_finais" / subpasta / _slug_holder(holder_nome)
    destino.mkdir(parents=True, exist_ok=True)
    return destino


def _preparar_caminho_saida(
    caminho_saida: Optional[str],
    nome_padrao: str,
    holder_nome: str,
    base_dir: Optional[Path],
) -> Path:
    if caminho_saida:
        destino = Path(caminho_saida)
        destino.parent.mkdir(parents=True, exist_ok=True)
        return destino
    pasta = obter_pasta_graficos_pdfs_finais(base_dir=base_dir, holder_nome=holder_nome)
    return pasta / nome_padrao


def _curva_elegante_com_nos(
    x_nos: List[float],
    y_nos: List[float],
    assinatura_float: float = 0.0,
    ondulacao_rel: float = 0.015,
    pontos: int = 240,
    piso: Optional[float] = None,
    teto: Optional[float] = None,
) -> Tuple[np.ndarray, np.ndarray]:
    """Gera uma curva contínua e limpa ancorada nos marcos."""
    t = np.linspace(x_nos[0], x_nos[-1], pontos)
    base = np.interp(t, x_nos, y_nos)

    escala_y = max(1.0, (max(y_nos) - min(y_nos)))
    amp = escala_y * ondulacao_rel
    fase = float(assinatura_float) * 1.4

    span_x = max(1e-6, float(x_nos[-1] - x_nos[0]))
    prog = np.clip((t - x_nos[0]) / span_x, 0.0, 1.0)
    envelope = np.sin(np.pi * prog) ** 1.15
    onda_suave = np.sin(2.0 * np.pi * prog + fase) * 0.75 + np.cos(4.0 * np.pi * prog - fase * 0.5) * 0.25

    curva = base + amp * envelope * onda_suave

    for x_no, y_no in zip(x_nos, y_nos):
        idx = int(np.argmin(np.abs(t - x_no)))
        curva[idx] = y_no

    if piso is not None and teto is not None:
        curva = np.clip(curva, piso, teto)
    elif piso is not None:
        curva = np.maximum(curva, piso)
    elif teto is not None:
        curva = np.minimum(curva, teto)

    return t, curva


def _layout_minimalista_sem_caixa(
    largura: int,
    altura: int,
    x_ticks: List[float],
    rotulos_x: List[str],
    min_y: float,
    max_y: float,
    dtick_y: Optional[float] = None,
) -> Dict[str, Any]:
    """Layout sem caixa externa, sem linhas verticais e com base limpa."""
    yaxis_cfg: Dict[str, Any] = dict(
        range=[min_y, max_y],
        showticklabels=True,
        tickfont=dict(family="Helvetica, Arial, DejaVu Sans", size=9.0, color=COR_CINZA_SEC),
        showgrid=True,
        gridcolor=COR_LINHA_FINA,
        gridwidth=0.6,
        griddash="solid",
        zeroline=False,
        showline=False,
    )
    if dtick_y is not None and dtick_y > 0:
        yaxis_cfg["dtick"] = dtick_y

    return dict(
        width=largura,
        height=altura,
        margin=dict(l=44, r=20, t=20, b=26),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0.0,
            tracegroupgap=16,
            bgcolor="rgba(255,255,255,0.0)",
            borderwidth=0,
            font=dict(family="Helvetica, Arial, DejaVu Sans", size=9.0, color=COR_GRAFITE),
        ),
        xaxis=dict(
            range=[min(x_ticks) - 0.06, max(x_ticks) + 0.06],
            tickmode="array",
            tickvals=x_ticks,
            ticktext=rotulos_x,
            showgrid=False,
            zeroline=False,
            showline=True,
            linecolor=COR_LINHA_FINA,
            linewidth=0.8,
            tickfont=dict(family="Helvetica, Arial, DejaVu Sans", size=9.2, color=COR_CINZA_SEC),
        ),
        yaxis=yaxis_cfg,
    )


def _renderizar_plotly_para_arquivo(fig: go.Figure, destino_png: Path) -> str:
    if destino_png.exists():
        try:
            os.remove(destino_png)
        except OSError:
            pass
    try:
        svg_bytes = fig.to_image(format="svg")
        if svg_bytes:
            destino_png.with_suffix(".svg").write_bytes(svg_bytes)
    except Exception:
        pass

    fig.write_image(str(destino_png), format="png", scale=2)
    return str(destino_png)


def gerar_grafico_valuation_perfeito(
    horizontes: List[str],
    valores: List[float],
    variacoes: List[str],
) -> bytes:
    x_pos = [float(i) for i in range(len(horizontes))]
    t, y_curva = _curva_elegante_com_nos(
        x_pos,
        valores,
        assinatura_float=0.25,
        ondulacao_rel=0.015,
        piso=min(valores) * 0.85 if valores else 0.0,
        teto=max(valores) * 1.15 if valores else 100.0,
    )
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=t,
            y=y_curva,
            mode="lines",
            name="Valuation",
            line=dict(color=_LINHA_PRINCIPAL, width=2.2),
        )
    )
    if valores:
        ref_media = float(np.mean(valores))
        fig.add_trace(
            go.Scatter(
                x=[x_pos[0], x_pos[-1]],
                y=[ref_media, ref_media],
                mode="lines",
                name="Referência",
                line=dict(color=_LINHA_DOURADA_TRACEJADA, width=1.6, dash="dash"),
            )
        )
    fig.add_trace(
        go.Scatter(
            x=x_pos,
            y=valores,
            mode="markers+text",
            name="Marcos",
            marker=dict(size=6, color=COR_ESMERALDA, line=dict(color="#FFFFFF", width=1.1)),
            text=[f"<b>€ {v:.2f}M</b> ({var})" for v, var in zip(valores, variacoes)],
            textposition="top center",
            textfont=dict(family="Helvetica, Arial, DejaVu Sans", size=9.0, color=COR_GRAFITE),
        )
    )
    min_y = min(valores) * 0.88 if valores else 0.0
    max_y = max(valores) * 1.14 if valores else 10.0
    fig.update_layout(**_layout_minimalista_sem_caixa(_LARGURA_BASE, _ALTURA_PADRAO, x_pos, horizontes, min_y, max_y))
    return fig.to_image(format="svg")


def gerar_grafico_erosao_soberano(
    projecao_temporal: Dict[int, Any],
    caminho_saida: Optional[str] = None,
    assinatura_float: float = 0.0,
    txt_fn: Optional[Callable[[Any], str]] = None,
    holder_nome: str = "Holder_Soberano",
    base_dir: Optional[Path] = None,
) -> str:
    """Gráfico 1: IEP Mitigado (esmeralda sólido) vs. Referência (dourado tracejado) e Erosão."""
    _txt = txt_fn or (lambda x: str(x))
    slug = _slug_holder(holder_nome)
    saida = _preparar_caminho_saida(caminho_saida, f"01_erosao_{slug}.png", holder_nome, base_dir)

    chaves_orig = list(projecao_temporal.keys()) if isinstance(projecao_temporal, dict) else []
    anos = sorted(chaves_orig, key=lambda x: str(x))
    def _buscar_ciclo(chave_alvo, padrao_idx):
        if isinstance(projecao_temporal, dict):
            if chave_alvo in projecao_temporal:
                return projecao_temporal[chave_alvo]
            for cand in (str(chave_alvo), int(chave_alvo) if str(chave_alvo).isdigit() else None):
                if cand is not None and cand in projecao_temporal:
                    return projecao_temporal[cand]
            if anos:
                return projecao_temporal[anos[min(padrao_idx, len(anos) - 1)]]
        return {}
    marcos_lookup = [anos[0] if len(anos) > 0 else 5, anos[1] if len(anos) > 1 else 10, anos[2] if len(anos) > 2 else 15]
    riscos = []
    recuperados = []
    for idx_m, m in enumerate(marcos_lookup):
        item = _buscar_ciclo(m, idx_m)
        metricas = item.get('metricas', {}) if isinstance(item, dict) else {}
        rec = item.get('recuperacao', {}) if isinstance(item, dict) else {}
        riscos.append(float(metricas.get('iva_score', 15.0)))
        recuperados.append(float(rec.get('ive_tratado', 92.0)))
    anos = [str(m) for m in marcos_lookup]
    x_ticks = [0.0, 1.0, 2.0]
    rotulos_x = [
        _txt(f"{anos[0]} Anos"),
        _txt(f"{anos[1]} Anos"),
        _txt(f"{anos[2]} Anos"),
    ]

    t_iep, y_iep = _curva_elegante_com_nos(
        x_ticks, recuperados[:3], assinatura_float, ondulacao_rel=0.015, piso=0.0, teto=100.0
    )
    t_rsk, y_rsk = _curva_elegante_com_nos(
        x_ticks, riscos[:3], -assinatura_float, ondulacao_rel=0.02, piso=0.0, teto=100.0
    )
    media_ref = round(float(np.mean(recuperados[:3])), 1)

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=t_iep,
            y=y_iep,
            mode="lines",
            name=_txt("IEP Mitigado"),
            line=dict(color=_LINHA_PRINCIPAL, width=2.2),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=[0.0, 2.0],
            y=[media_ref, media_ref],
            mode="lines",
            name=_txt("Referência"),
            line=dict(color=_LINHA_DOURADA_TRACEJADA, width=1.6, dash="dash"),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=t_rsk,
            y=y_rsk,
            mode="lines",
            name=_txt("Erosão / Risco"),
            line=dict(color=_LINHA_RISCO, width=1.4),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=x_ticks,
            y=recuperados[:3],
            mode="markers+text",
            name=_txt("Marcos IEP"),
            marker=dict(size=6.0, color=COR_ESMERALDA, line=dict(color="#FFFFFF", width=1.1)),
            text=[f"<b>{v:.1f}%</b>" for v in recuperados[:3]],
            textposition="top center",
            textfont=dict(family="Helvetica, Arial, DejaVu Sans", size=9.0, color=COR_ESMERALDA),
            cliponaxis=False,
        )
    )
    fig.add_trace(
        go.Scatter(
            x=x_ticks,
            y=riscos[:3],
            mode="markers+text",
            name=_txt("Marcos Risco"),
            marker=dict(size=5.0, color=COR_RISCO_SUAVE, line=dict(color="#FFFFFF", width=1.0)),
            text=[f"{v:.1f}%" for v in riscos[:3]],
            textposition="bottom center",
            textfont=dict(family="Helvetica, Arial, DejaVu Sans", size=8.6, color=COR_RISCO_SUAVE),
            cliponaxis=False,
        )
    )

    fig.update_layout(
        **_layout_minimalista_sem_caixa(_LARGURA_BASE, _ALTURA_PADRAO, x_ticks, rotulos_x, 0.0, 114.0, dtick_y=20.0)
    )
    return _renderizar_plotly_para_arquivo(fig, saida)


def gerar_grafico_eixos_soberano(
    projecao_temporal: Dict[int, Any],
    caminho_saida: Optional[str] = None,
    assinatura_float: float = 0.0,
    lang: str = "PT",
    txt_fn: Optional[Callable[[Any], str]] = None,
    holder_nome: str = "Holder_Soberano",
    base_dir: Optional[Path] = None,
) -> str:
    """Gráfico 2: Valuation Projetado (esmeralda sólido) vs. Média de Referência (dourado tracejado)."""
    _txt = txt_fn or (lambda x: str(x))
    slug = _slug_holder(holder_nome)
    saida = _preparar_caminho_saida(caminho_saida, f"02_eixos_valuation_{slug}.png", holder_nome, base_dir)

    anos = sorted(projecao_temporal.keys())
    _anos_raw = list(anos) if isinstance(anos, (list, tuple)) else []
    _pad_eixos = [5, 10, 15]
    while len(_anos_raw) < 3:
        _anos_raw.append(_pad_eixos[len(_anos_raw)])
    anos = _anos_raw[:3]
    _vals_tmp = []
    _ultimo_val = 100.0
    for _a in anos:
        _item = None
        if isinstance(projecao_temporal, dict):
            if _a in projecao_temporal:
                _item = projecao_temporal[_a]
            elif str(_a) in projecao_temporal:
                _item = projecao_temporal[str(_a)]
            elif str(_a).isdigit() and int(_a) in projecao_temporal:
                _item = projecao_temporal[int(_a)]
        if isinstance(_item, dict):
            _rec = _item.get('recuperacao', {})
            if isinstance(_rec, dict) and _rec.get('valuation_otimizado') is not None:
                _ultimo_val = float(_rec['valuation_otimizado'])
        _vals_tmp.append(_ultimo_val)
    valuations = _vals_tmp

    while len(valuations) < 3:
        valuations.append(valuations[-1] if valuations else 25.0)

    x_ticks = [0.0, 1.0, 2.0]
    rotulos_x = [
        _txt(f"{anos[0]} Anos"),
        _txt(f"{anos[1]} Anos"),
        _txt(f"{anos[2]} Anos"),
    ]
    unidade_m = _txt("M")
    eh_en = (lang or "PT").strip().upper() == "EN"
    moeda = "€ " if eh_en else ""

    min_y = min(valuations[:3]) * 0.86
    max_y = max(valuations[:3]) * 1.15
    dtick_val = round((max_y - min_y) / 5.0, 2)

    t_val, y_val = _curva_elegante_com_nos(
        x_ticks, valuations[:3], assinatura_float, ondulacao_rel=0.015, piso=min_y * 0.9, teto=max_y * 1.05
    )
    media_val = round(float(np.mean(valuations[:3])), 2)

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=t_val,
            y=y_val,
            mode="lines",
            name=_txt("Valuation"),
            line=dict(color=_LINHA_PRINCIPAL, width=2.2),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=[0.0, 2.0],
            y=[media_val, media_val],
            mode="lines",
            name=_txt("Referência"),
            line=dict(color=_LINHA_DOURADA_TRACEJADA, width=1.6, dash="dash"),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=x_ticks,
            y=valuations[:3],
            mode="markers+text",
            name=_txt("Marcos"),
            marker=dict(size=6.0, color=COR_ESMERALDA, line=dict(color="#FFFFFF", width=1.1)),
            text=[f"<b>{moeda}{v:.2f}{unidade_m}</b>" for v in valuations[:3]],
            textposition="top center",
            textfont=dict(family="Helvetica, Arial, DejaVu Sans", size=9.0, color=COR_GRAFITE),
            cliponaxis=False,
        )
    )

    fig.update_layout(
        **_layout_minimalista_sem_caixa(_LARGURA_BASE, _ALTURA_PADRAO, x_ticks, rotulos_x, min_y, max_y, dtick_y=dtick_val)
    )
    return _renderizar_plotly_para_arquivo(fig, saida)


def gerar_grafico_consolidado_plurianual(
    projecao_ciclos: Dict[str, Dict[str, Any]],
    caminho_saida: Optional[str] = None,
    assinatura_float: float = 0.0,
    iep_fallback: float = 92.4,
    txt_fn: Optional[Callable[[Any], str]] = None,
    holder_nome: str = "Holder_Soberano",
    base_dir: Optional[Path] = None,
) -> str:
    """Gráfico auxiliar de compatibilidade para o histórico plurianual."""
    _txt = txt_fn or (lambda x: str(x))
    slug = _slug_holder(holder_nome)
    saida = _preparar_caminho_saida(caminho_saida, f"03_consolidado_plurianual_{slug}.png", holder_nome, base_dir)

    chaves = ("5_anos", "10_anos", "15_anos")
    x_ticks = [0.0, 1.0, 2.0]
    rotulos_x = [_txt("5 Anos"), _txt("10 Anos"), _txt("15 Anos")]
    reg_vals: List[float] = []

    for k in chaves:
        item = projecao_ciclos.get(k, {})
        reg_vals.append(float(item.get("regeneracao_projetada_pct", iep_fallback)))

    menor = min(reg_vals) if reg_vals else 50.0
    maior = max(reg_vals) if reg_vals else 100.0
    piso_y = max(0.0, menor - 8.0)
    teto_y = min(108.0, maior + 9.0)
    dtick_ciclo = round((teto_y - piso_y) / 5.0, 1)

    t_reg, y_reg = _curva_elegante_com_nos(
        x_ticks, reg_vals, assinatura_float, ondulacao_rel=0.015, piso=piso_y, teto=teto_y
    )
    ref_media = round(float(np.mean(reg_vals)), 1)

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=t_reg,
            y=y_reg,
            mode="lines",
            name=_txt("Regeneração"),
            line=dict(color=_LINHA_PRINCIPAL, width=2.2),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=[0.0, 2.0],
            y=[ref_media, ref_media],
            mode="lines",
            name=_txt("Referência"),
            line=dict(color=_LINHA_DOURADA_TRACEJADA, width=1.6, dash="dash"),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=x_ticks,
            y=reg_vals,
            mode="markers+text",
            name=_txt("Marcos"),
            marker=dict(size=6.0, color=COR_ESMERALDA, line=dict(color="#FFFFFF", width=1.1)),
            text=[f"<b>{v:.1f}%</b>" for v in reg_vals],
            textposition="top center",
            textfont=dict(family="Helvetica, Arial, DejaVu Sans", size=9.0, color=COR_ESMERALDA),
            cliponaxis=False,
        )
    )

    fig.update_layout(
        **_layout_minimalista_sem_caixa(_LARGURA_BASE, _ALTURA_PADRAO, x_ticks, rotulos_x, piso_y, teto_y, dtick_y=dtick_ciclo)
    )
    return _renderizar_plotly_para_arquivo(fig, saida)


def gerar_grafico_horizonte_c2(
    payload_executivo: Optional[Dict[str, Any]] = None,
    caminho_saida: Optional[str] = None,
    lang: str = "EN",
    assinatura_float: float = 0.0,
    txt_fn: Optional[Callable[[Any], str]] = None,
    holder_nome: str = "Holder_Soberano",
    base_dir: Optional[Path] = None,
) -> str:
    """Gráfico executivo da folha 1 (5 / 10 / 15 anos) no mesmo padrão Plotly do C2."""
    _txt = txt_fn or (lambda x: str(x))
    payload = payload_executivo if isinstance(payload_executivo, dict) else {}
    eh_en = str(lang or "EN").strip().upper().startswith("EN")
    slug = _slug_holder(holder_nome)
    sufixo_lang = "EN" if eh_en else "PT"

    saida = _preparar_caminho_saida(
        caminho_saida,
        f"00_horizonte_c2_{sufixo_lang}_{slug}.png",
        holder_nome,
        base_dir,
    )

    iep_raw = payload.get("iep", [86.4, 93.8, 98.2])
    coe_raw = payload.get("coerencia", [99.1, 99.6, 99.9])

    iep_vals = [float(v) for v in (list(iep_raw)[:3] if isinstance(iep_raw, (list, tuple)) else [86.4, 93.8, 98.2])]
    coe_vals = [float(v) for v in (list(coe_raw)[:3] if isinstance(coe_raw, (list, tuple)) else [99.1, 99.6, 99.9])]
    while len(iep_vals) < 3:
        iep_vals.append(iep_vals[-1] if iep_vals else 92.4)
    while len(coe_vals) < 3:
        coe_vals.append(coe_vals[-1] if coe_vals else 99.4)

    iep_vals = list(np.clip(iep_vals, 0.0, 100.0))
    coe_vals = list(np.clip(coe_vals, 0.0, 100.0))

    licencas = min(10, max(1, int(payload.get("licencas", 10))))
    nos = 1

    x_ticks = [0.0, 1.0, 2.0]
    rotulos_x = (
        [_txt("5 Years"), _txt("10 Years"), _txt("15 Years")]
        if eh_en
        else [_txt("5 Anos"), _txt("10 Anos"), _txt("15 Anos")]
    )

    t_iep, y_iep = _curva_elegante_com_nos(
        x_ticks, iep_vals, assinatura_float, ondulacao_rel=0.012, piso=80.0, teto=100.0
    )
    t_coe, y_coe = _curva_elegante_com_nos(
        x_ticks, coe_vals, -assinatura_float, ondulacao_rel=0.006, piso=80.0, teto=100.0
    )

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=t_iep,
            y=y_iep,
            mode="lines",
            name=_txt("IEP Efficiency Index" if eh_en else "IEP / Eficiência"),
            line=dict(color=_LINHA_PRINCIPAL, width=2.2),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=t_coe,
            y=y_coe,
            mode="lines",
            name=_txt("C2 Coherence" if eh_en else "Coerência C2"),
            line=dict(color=_LINHA_DOURADA_TRACEJADA, width=1.6, dash="dash"),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=x_ticks,
            y=iep_vals,
            mode="markers+text",
            name=_txt("Milestones" if eh_en else "Marcos"),
            marker=dict(size=6.0, color=COR_ESMERALDA, line=dict(color="#FFFFFF", width=1.1)),
            text=[f"<b>{v:.1f}%</b>" for v in iep_vals],
            textposition="top center",
            textfont=dict(family="Helvetica, Arial, DejaVu Sans", size=9.0, color=COR_ESMERALDA),
            cliponaxis=False,
        )
    )

    layout = _layout_minimalista_sem_caixa(
        _LARGURA_BASE,
        _ALTURA_PADRAO,
        x_ticks,
        rotulos_x,
        80.0,
        104.0,
        dtick_y=5.0,
    )
    selo = (
        f"TTC GLOBAL • {licencas} LICENSES ({nos} NODE/LICENSE) • 5/10/15Y"
        if eh_en
        else f"TTC GLOBAL • {licencas} LICENÇAS ({nos} NÓ/LICENÇA) • 5/10/15A"
    )
    layout["annotations"] = [
        dict(
            x=1.0,
            y=1.16,
            xref="paper",
            yref="paper",
            xanchor="right",
            yanchor="bottom",
            showarrow=False,
            text=f"<b>{_txt(selo)}</b>",
            font=dict(family="Helvetica, Arial, DejaVu Sans", size=8.0, color=COR_CINZA_SEC),
        )
    ]
    fig.update_layout(**layout)
    return _renderizar_plotly_para_arquivo(fig, saida)
