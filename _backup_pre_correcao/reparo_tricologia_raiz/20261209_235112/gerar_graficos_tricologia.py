# -*- coding: utf-8 -*-
"""
Gerador editorial de gráficos de Tricologia (A4 - TTC Global).
Gera:
- trico_radar.png
- trico_curva.png
- trico_nutraceutica.png
"""

from __future__ import annotations

import argparse
from pathlib import Path
import unicodedata
from typing import Dict, List, Optional, Tuple, Union

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

BG_FIG = "#FFFFFF"
BG_AX = "#FAFDFB"
INK_PRIMARY = "#0F172A"
INK_SECONDARY = "#475569"
INK_MUTED = "#64748B"
ACCENT_TEAL = "#0F766E"
ACCENT_GOLD = "#B45309"
LINE_GRID = "#E2E8F0"
TRACK_GRAY = "#EDF2F7"

FIG_W = 8.4
FIG_H = 4.25
DPI = 260


def _norm_lang(lang: Optional[str]) -> str:
    return "EN" if str(lang or "PT").strip().upper().startswith("EN") else "PT"


def _sem_acento(texto: str) -> str:
    nfkd = unicodedata.normalize("NFKD", texto)
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch))


def _fmt_txt(texto: str, lang: str) -> str:
    return _sem_acento(texto) if _norm_lang(lang) == "EN" else texto


def _suavizar_curva_fechada(
    angulos: np.ndarray,
    valores: np.ndarray,
    pontos_por_segmento: int = 40,
) -> Tuple[np.ndarray, np.ndarray]:
    n = len(valores)
    if n < 3:
        return np.append(angulos, angulos[0]), np.append(valores, valores[0])

    a_ext = np.concatenate(
        ([angulos[-1] - 2 * np.pi], angulos, [angulos[0] + 2 * np.pi, angulos[1] + 2 * np.pi])
    )
    v_ext = np.concatenate(([valores[-1]], valores, [valores[0], valores[1]]))

    a_out: List[float] = []
    v_out: List[float] = []

    for i in range(1, len(v_ext) - 2):
        a1, a2 = a_ext[i], a_ext[i + 1]
        v0, v1, v2, v3 = v_ext[i - 1], v_ext[i], v_ext[i + 1], v_ext[i + 2]
        t = np.linspace(0.0, 1.0, pontos_por_segmento, endpoint=(i == len(v_ext) - 3))

        a_seg = a1 + (a2 - a1) * t
        v_seg = 0.5 * (
            (2.0 * v1)
            + (-v0 + v2) * t
            + (2.0 * v0 - 5.0 * v1 + 4.0 * v2 - v3) * (t ** 2)
            + (-v0 + 3.0 * v1 - 3.0 * v2 + v3) * (t ** 3)
        )
        v_seg = np.clip(v_seg, 0.0, 100.0)

        if i > 1:
            a_seg = a_seg[1:]
            v_seg = v_seg[1:]

        a_out.extend(a_seg.tolist())
        v_out.extend(v_seg.tolist())

    return np.array(a_out, dtype=float), np.array(v_out, dtype=float)


def _suavizar_curva_aberta(
    x: np.ndarray,
    y: np.ndarray,
    pontos: int = 160,
) -> Tuple[np.ndarray, np.ndarray]:
    if len(x) < 2:
        return x.astype(float), y.astype(float)
    x_dense = np.linspace(float(x[0]), float(x[-1]), pontos)
    y_lin = np.interp(x_dense, x, y)
    if len(x) >= 3:
        coef = np.polyfit(x, y, 2)
        y_poly = np.polyval(coef, x_dense)
        y_smooth = 0.4 * y_poly + 0.6 * y_lin
    else:
        y_smooth = y_lin
    return x_dense, y_smooth


def _gerar_radar(caminho: Path, radar: Dict[str, float], lang: str = "PT") -> None:
    plt.rcParams["font.family"] = "DejaVu Sans"
    idioma = _norm_lang(lang)

    if idioma == "EN":
        mapa = {
            "Hidratacao": "Hydration",
            "Hidratação": "Hydration",
            "Refracao": "Refraction",
            "Refração": "Refraction",
            "Longevidade": "Vitality",
            "Ancoragem": "Anchoring",
        }
        padrao_itens = [
            ("Hydration", 74.0),
            ("Refraction", 82.0),
            ("Vitality", 68.0),
            ("Anchoring", 79.0),
        ]
        titulo = "MULTIDIMENSIONAL HAIR INDEX"
        subtitulo = "Biometric telemetry & structural balance • A4 Format"
        lbl_meta = "Target 80%"
        lbl_atual = "Current Score"
    else:
        mapa = {
            "Hidratacao": "Hidratação",
            "Refracao": "Refração",
            "Longevidade": "Longevidade",
            "Ancoragem": "Ancoragem",
        }
        padrao_itens = [
            ("Hidratação", 74.0),
            ("Refração", 82.0),
            ("Longevidade", 68.0),
            ("Ancoragem", 79.0),
        ]
        titulo = "ÍNDICE MULTIDIMENSIONAL CAPILAR"
        subtitulo = "Telemetria biométrica e equilíbrio estrutural • Formato A4"
        lbl_meta = "Meta 80%"
        lbl_atual = "Score Atual"

    itens = list(radar.items()) if radar else padrao_itens
    labels = [_fmt_txt(mapa.get(k, k), idioma) for k, _ in itens]
    vals = np.array([max(0.0, min(100.0, float(v))) for _, v in itens], dtype=float)

    n = len(labels)
    angulos = np.linspace(0, 2 * np.pi, n, endpoint=False)
    ang_c, val_c = _suavizar_curva_fechada(angulos, vals)
    ang_m, val_m = _suavizar_curva_fechada(angulos, np.full(n, 80.0))

    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DPI, subplot_kw={"polar": True})
    fig.patch.set_facecolor(BG_FIG)
    ax.set_facecolor("#F8FAFC")

    fig.suptitle(
        _fmt_txt(titulo, idioma),
        x=0.05,
        y=0.95,
        ha="left",
        fontsize=11,
        fontweight="bold",
        color=INK_PRIMARY,
    )
    fig.text(
        0.05,
        0.895,
        _fmt_txt(subtitulo, idioma),
        fontsize=7.8,
        color=INK_SECONDARY,
    )

    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)
    ax.set_ylim(0, 108)
    ax.set_yticks([25, 50, 75, 100])
    ax.set_yticklabels(["25", "50", "75", "100"], fontsize=7.0, color=INK_MUTED)
    ax.yaxis.grid(True, color="#CBD5E1", linewidth=0.7)
    ax.xaxis.grid(True, color="#CBD5E1", linewidth=0.7, linestyle="--")
    ax.spines["polar"].set_color("#CBD5E1")
    ax.spines["polar"].set_linewidth(0.8)

    ax.set_xticks(angulos)
    ax.set_xticklabels(labels, fontsize=8.6, fontweight="bold", color=INK_PRIMARY)
    ax.tick_params(axis="x", pad=12)

    ax.plot(ang_m, val_m, color=ACCENT_GOLD, linewidth=1.1, linestyle=":", label=_fmt_txt(lbl_meta, idioma))
    ax.plot(ang_c, val_c, color=ACCENT_TEAL, linewidth=2.0, label=_fmt_txt(lbl_atual, idioma))
    ax.fill(ang_c, val_c, color=ACCENT_TEAL, alpha=0.15)
    ax.scatter(angulos, vals, color=ACCENT_TEAL, edgecolors=BG_FIG, linewidth=1.2, s=38, zorder=5)

    for ang, val in zip(angulos, vals):
        r_txt = min(103.0, float(val) + 8.0) if val < 90.0 else float(val) - 9.0
        ax.text(
            ang,
            r_txt,
            f"{val:.0f}",
            fontsize=7.6,
            fontweight="bold",
            color=INK_PRIMARY,
            ha="center",
            va="center",
            bbox=dict(boxstyle="round,pad=0.15", facecolor=BG_FIG, edgecolor="none", alpha=0.9),
        )

    ax.legend(
        loc="upper right",
        bbox_to_anchor=(1.32, 1.04),
        frameon=True,
        facecolor=BG_FIG,
        edgecolor="#CBD5E1",
        fontsize=7.5,
    )
    fig.subplots_adjust(left=0.07, right=0.75, top=0.80, bottom=0.10)
    fig.savefig(caminho, dpi=DPI, facecolor=BG_FIG)
    plt.close(fig)


def _gerar_curva(caminho: Path, horizontes: List[str], curva: List[float], lang: str = "PT") -> None:
    """Estilo série temporal limpa sobre fundo claro, sem preenchimento sombreado."""
    plt.rcParams["font.family"] = "DejaVu Sans"
    idioma = _norm_lang(lang)

    if idioma == "EN":
        titulo = "LONGITUDINAL PROJECTION / FOLLICULAR CURVE"
        subtitulo = "Projected evolution across time horizon • A4 Format"
        lbl_ativo = "Active TTC Protocol"
        lbl_base = "Baseline Scenario"
        lbl_y = "Density / Index (a.u.)"
    else:
        titulo = "PROJEÇÃO LONGITUDINAL / CURVA FOLICULAR"
        subtitulo = "Evolução projetada por horizonte temporal • Formato A4"
        lbl_ativo = "Protocolo Ativo TTC"
        lbl_base = "Cenário Base"
        lbl_y = "Densidade / Índice (u.a.)"

    labels = horizontes if horizontes else ["M0", "M3", "M6", "M9"]
    vals = [float(v) for v in curva] if curva else [112.0, 115.5, 119.5, 124.0]
    n = min(len(labels), len(vals)) or 1
    labels = [_fmt_txt(str(lb), idioma) for lb in labels[:n]]
    base = np.array(vals[:n], dtype=float)
    ativo = np.array([round(float(v) + 4.5 + i * 2.0, 1) for i, v in enumerate(base)], dtype=float)
    x = np.arange(n, dtype=float)

    x_s, base_s = _suavizar_curva_aberta(x, base)
    _, ativo_s = _suavizar_curva_aberta(x, ativo)

    left_ax = 0.10

    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DPI)
    fig.patch.set_facecolor(BG_FIG)
    ax.set_facecolor(BG_FIG)

    fig.suptitle(
        _fmt_txt(titulo, idioma),
        x=left_ax,
        y=0.95,
        ha="left",
        fontsize=11,
        fontweight="bold",
        color=INK_PRIMARY,
    )
    fig.text(
        left_ax,
        0.895,
        _fmt_txt(subtitulo, idioma),
        fontsize=7.8,
        color=INK_SECONDARY,
    )

    ax.grid(axis="y", color=LINE_GRID, linewidth=0.65, linestyle="-")
    ax.set_axisbelow(True)

    # Linhas sólidas limpas, sem preenchimento entre curvas
    ax.plot(x_s, ativo_s, color=ACCENT_TEAL, linewidth=2.1, label=_fmt_txt(lbl_ativo, idioma))
    ax.plot(x_s, base_s, color=ACCENT_GOLD, linewidth=1.5, linestyle="-", label=_fmt_txt(lbl_base, idioma))

    for i in range(n):
        ax.annotate(
            f"{ativo[i]:.1f}",
            (x[i], ativo[i]),
            xytext=(0, 8),
            textcoords="offset points",
            ha="center",
            fontsize=7.6,
            fontweight="normal",
            color=ACCENT_TEAL,
        )
        ax.annotate(
            f"{base[i]:.1f}",
            (x[i], base[i]),
            xytext=(0, -17),
            textcoords="offset points",
            ha="center",
            fontsize=7.6,
            fontweight="normal",
            color=ACCENT_GOLD,
        )

    todos = np.concatenate([base, ativo, base_s, ativo_s])
    margem = max(5.0, float(np.max(todos) - np.min(todos)) * 0.25)
    ax.set_xlim(-0.35, max(0.35, float(n - 1) + 0.35))
    ax.set_ylim(float(np.min(todos)) - margem, float(np.max(todos)) + margem)

    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8.4, fontweight="bold", color=INK_PRIMARY)
    ax.set_ylabel(_fmt_txt(lbl_y, idioma), fontsize=8.0, fontweight="bold", color=INK_SECONDARY)
    ax.tick_params(axis="y", labelsize=7.6, colors=INK_MUTED, length=0)
    ax.tick_params(axis="x", length=3, color=LINE_GRID)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_color("#CBD5E1")
    ax.spines["bottom"].set_linewidth(0.8)

    ax.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, -0.16),
        ncol=2,
        frameon=False,
        fontsize=7.8,
    )
    fig.subplots_adjust(left=left_ax, right=0.96, top=0.81, bottom=0.22)
    fig.savefig(caminho, dpi=DPI, facecolor=BG_FIG)
    plt.close(fig)


def _gerar_nutraceutica(
    caminho: Path,
    nutraceutica: Optional[Dict[str, float]],
    lang: str = "PT",
) -> None:
    """Estilo barras horizontais limpas com régua discreta e valores diretos."""
    plt.rcParams["font.family"] = "DejaVu Sans"
    idioma = _norm_lang(lang)

    if idioma == "EN":
        titulo = "NUTRACEUTICAL MATRIX & FOLLICULAR SUPPORT"
        subtitulo = "Biological coverage by therapeutic axis • A4 Format"
        lbl_x = "Adherence / Follicular Support Index (%)"
        padrao_dados = {
            "Peptides & Factors": 90.0,
            "NAD+ / Cellular Support": 84.0,
            "Enzymatic Modulation": 78.0,
            "Barrier & Hydration": 86.0,
        }
    else:
        titulo = "MATRIZ NUTRACÊUTICA E SUPORTE FOLICULAR"
        subtitulo = "Cobertura biológica por eixo terapêutico • Formato A4"
        lbl_x = "Índice de Adesão / Suporte Folicular (%)"
        padrao_dados = {
            "Peptídeos & Fatores": 90.0,
            "NAD+ / Suporte Celular": 84.0,
            "Modulação Enzimática": 78.0,
            "Barreira & Hidratação": 86.0,
        }

    dados = nutraceutica if isinstance(nutraceutica, dict) and nutraceutica else padrao_dados

    nomes = [_fmt_txt(str(k), idioma) for k in list(dados.keys())[::-1]]
    vals = [max(0.0, min(100.0, float(v))) for v in list(dados.values())[::-1]]
    y = np.arange(len(nomes), dtype=float)

    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DPI)
    fig.patch.set_facecolor(BG_FIG)
    ax.set_facecolor(BG_AX)

    fig.suptitle(
        _fmt_txt(titulo, idioma),
        x=0.05,
        y=0.95,
        ha="left",
        fontsize=11,
        fontweight="bold",
        color=INK_PRIMARY,
    )
    fig.text(
        0.05,
        0.895,
        _fmt_txt(subtitulo, idioma),
        fontsize=7.8,
        color=INK_SECONDARY,
    )

    ax.barh(y, np.full_like(y, 100.0), height=0.38, color=TRACK_GRAY, edgecolor="none")
    cores = [ACCENT_GOLD if i % 2 == 0 else ACCENT_TEAL for i in range(len(y))]
    ax.barh(y, vals, height=0.38, color=cores, edgecolor="none", alpha=0.92)

    for idx, val in enumerate(vals):
        ax.text(
            min(val + 1.8, 102.0),
            y[idx],
            f"{val:.0f}%",
            va="center",
            ha="left",
            fontsize=8.0,
            fontweight="bold",
            color=INK_PRIMARY,
        )

    ax.set_yticks(y)
    ax.set_yticklabels(nomes, fontsize=8.4, fontweight="bold", color=INK_PRIMARY)
    ax.set_xlim(0, 112)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"], fontsize=7.5, color=INK_MUTED)
    ax.set_xlabel(_fmt_txt(lbl_x, idioma), fontsize=8.2, fontweight="bold", color=INK_SECONDARY)

    ax.grid(axis="x", color=LINE_GRID, linewidth=0.7, linestyle="--")
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#CBD5E1")
    ax.spines["bottom"].set_color("#CBD5E1")

    fig.subplots_adjust(left=0.27, right=0.96, top=0.81, bottom=0.15)
    fig.savefig(caminho, dpi=DPI, facecolor=BG_FIG)
    plt.close(fig)


def gerar_pacote_tricologia(
    pasta_saida: Union[str, Path],
    radar: Optional[Dict[str, float]] = None,
    horizontes: Optional[List[str]] = None,
    curva: Optional[List[float]] = None,
    nutraceutica: Optional[Dict[str, float]] = None,
    lang: str = "PT",
) -> Dict[str, str]:
    idioma = _norm_lang(lang)
    destino = Path(pasta_saida)
    destino.mkdir(parents=True, exist_ok=True)

    p_radar = destino / "trico_radar.png"
    p_curva = destino / "trico_curva.png"
    p_nutra = destino / "trico_nutraceutica.png"

    _gerar_radar(p_radar, radar or {}, lang=idioma)
    _gerar_curva(p_curva, horizontes or [], curva or [], lang=idioma)
    _gerar_nutraceutica(p_nutra, nutraceutica, lang=idioma)

    return {
        "radar": str(p_radar),
        "curva": str(p_curva),
        "nutraceutica": str(p_nutra),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Gera os gráficos de Tricologia (TTC Global).")
    parser.add_argument("--saida", default="pdfs_finais/tricologia", help="Pasta de saída.")
    parser.add_argument("--lang", default="PT", help="Idioma (PT ou EN).")
    args = parser.parse_args()
    res = gerar_pacote_tricologia(Path(args.saida), lang=args.lang)
    for chave, caminho in res.items():
        print(f"{chave}: {caminho}")


if __name__ == "__main__":
    main()

# === INICIO QUEBRA MAXIMA TRICOLOGIA ULTRA (REPARAR_TRICOLOGIA_ULTRA_AVANCADA) ===
import re as _re_trico_ultra
from typing import List as _List_trico_ultra


def _quebrar_maximo_tricologia_ultra(
    texto: object,
    max_chars: int = 85,
    respiro_duplo: bool = True,
) -> str:
    """
    Fragmenta ao máximo textos densos de tricologia em blocos curtos com respiro
    visual para eliminar alertas de densidade textual e melhorar Visual/Espaco.
    """
    if texto is None:
        return ""
    raw = str(texto).strip()
    if not raw:
        return ""

    normalizado = _re_trico_ultra.sub(r"[ \t]+", " ", raw)

    segmentos = _re_trico_ultra.split(
        r"(?<=[.!?;:])\s+|\s+(?=[•\-–—|])\s*|,\s+(?=.{25,})",
        normalizado,
    )

    pedacos: _List_trico_ultra[str] = []
    for seg in segmentos:
        trecho = seg.strip()
        if not trecho:
            continue

        while len(trecho) > max_chars:
            corte = trecho.rfind(" ", 18, max_chars)
            if corte == -1:
                corte = max_chars
            parte = trecho[:corte].strip()
            if parte:
                pedacos.append(parte)
            trecho = trecho[corte:].strip()

        if trecho:
            pedacos.append(trecho)

    if not pedacos:
        return raw

    sep = "<br/><br/>" if respiro_duplo else "<br/>"
    return sep.join(pedacos)
# === FIM QUEBRA MAXIMA TRICOLOGIA ULTRA (REPARAR_TRICOLOGIA_ULTRA_AVANCADA) ===
