# -*- coding: utf-8 -*-
"""
Gerador editorial de gráficos de Tricologia (A4 - TTC Global).
Gera:
- trico_radar.png
- trico_curva.png
- trico_nutraceutica.png
- trico_circadiano_decisao.png
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import unicodedata
from typing import Any, Dict, List, Optional, Tuple, Union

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
    """Normaliza o idioma para 'EN' ou 'PT'."""
    return "EN" if str(lang or "PT").strip().upper().startswith("EN") else "PT"


def _sem_acento(texto: str) -> str:
    """Remove acentos mantendo caracteres base."""
    nfkd = unicodedata.normalize("NFKD", texto)
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch))


def _fmt_txt(texto: str, lang: str) -> str:
    """Formata o texto respeitando o idioma selecionado."""
    return _sem_acento(texto) if _norm_lang(lang) == "EN" else texto


def _truncar_curto(texto: Any, limite: int = 26) -> str:
    """Limita rótulos longos para não invadirem outros elementos no gráfico."""
    limpo = " ".join(str(texto or "").split()).strip()
    if not limpo:
        return "-"
    if len(limpo) <= limite:
        return limpo
    return limpo[: max(1, limite - 1)].rstrip() + "…"


def _num_seguro(valor: Any, padrao: float) -> float:
    """Converte números, strings com vírgula ou percentuais com segurança."""
    if isinstance(valor, (int, float)) and not isinstance(valor, bool):
        num = float(valor)
        return num if np.isfinite(num) else padrao
    if isinstance(valor, str):
        limpo = valor.strip().replace("%", "").replace(",", ".")
        partes: List[str] = []
        ponto_usado = False
        for ch in limpo:
            if ch.isdigit():
                partes.append(ch)
            elif ch == "." and not ponto_usado:
                partes.append(ch)
                ponto_usado = True
            elif partes:
                break
        if partes:
            try:
                num = float("".join(partes))
                return num if np.isfinite(num) else padrao
            except ValueError:
                return padrao
    return padrao


def _carregar_leitura_automatica(pasta_saida: Path) -> Dict[str, Any]:
    """Busca dados da leitura em JSONs locais ou memória global quando não informados."""
    dados: Dict[str, Any] = {}
    bases: List[Path] = [Path(".").resolve(), pasta_saida.resolve(), pasta_saida.resolve().parent]
    for base in list(bases):
        if base.name.lower() == "core":
            bases.append(base.parent)
            break

    nomes_json = [
        "leitura_clinica.json",
        "dados_fadiga.json",
        "telemetria_tricologia.json",
        "resumo_leitura.json",
        "biometria_voz.json",
    ]
    vistos = set()
    for base in bases:
        for nome in nomes_json:
            arq = (base / nome).resolve()
            chave_arq = str(arq)
            if chave_arq in vistos or not arq.exists() or not arq.is_file():
                continue
            vistos.add(chave_arq)
            try:
                conteudo = json.loads(arq.read_text(encoding="utf-8"))
                if isinstance(conteudo, dict):
                    dados.update(conteudo)
            except Exception:
                continue

    try:
        from core.memoria_comum import memoria_global  # type: ignore

        mem = getattr(memoria_global, "dados", None)
        if isinstance(mem, dict):
            for chave in (
                "dados_fadiga",
                "motor_biometrico_atual",
                "telemetria_tricologia",
                "leitura_clinica",
            ):
                sub = mem.get(chave)
                if isinstance(sub, dict):
                    for k, v in sub.items():
                        dados.setdefault(k, v)
    except Exception:
        pass

    return dados


def _suavizar_curva_fechada(
    angulos: np.ndarray,
    valores: np.ndarray,
    pontos_por_segmento: int = 40,
) -> Tuple[np.ndarray, np.ndarray]:
    """Suaviza contornos fechados de gráficos radiais via Catmull-Rom."""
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
    """Suaviza séries temporais abertas combinando interpolação linear e polinômio."""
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
    """Gera o gráfico radar multidimensional capilar."""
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
    vals = np.array([max(0.0, min(100.0, _num_seguro(v, 75.0))) for _, v in itens], dtype=float)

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
    """Gera a projeção longitudinal folicular sobre fundo claro."""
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
    vals = [_num_seguro(v, 115.0) for v in curva] if curva else [112.0, 115.5, 119.5, 124.0]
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
    """Gera a matriz nutracêutica em barras horizontais."""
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
    vals = [max(0.0, min(100.0, _num_seguro(v, 80.0))) for v in list(dados.values())[::-1]]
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


def _gerar_circadiano_decisao(
    caminho: Path,
    leitura: Optional[Dict[str, Any]] = None,
    lang: str = "PT",
) -> None:
    """
    Gera o gráfico circadiano e de leitura clínica com:
    - Dia de regeneração ápice e melhor dia para decisão
    - Velocidade de voz, sistema límbico e sistema parassimpático
    - Minutos aproximados de fala do médico e lado prioritário
    """
    plt.rcParams["font.family"] = "DejaVu Sans"
    idioma = _norm_lang(lang)
    d = leitura if isinstance(leitura, dict) else {}

    dia_apice = int(
        max(
            1,
            min(
                30,
                _num_seguro(
                    d.get("dia_regeneracao_apice")
                    or d.get("dia_apice")
                    or d.get("regeneracao_apice_dia"),
                    7.0,
                ),
            ),
        )
    )
    dia_decisao = int(
        max(
            1,
            min(
                30,
                _num_seguro(
                    d.get("dia_melhor_decisao")
                    or d.get("melhor_dia_decisao")
                    or d.get("dia_decisao")
                    or d.get("dia_x"),
                    5.0,
                ),
            ),
        )
    )
    score_limbico = float(
        max(
            0.0,
            min(
                100.0,
                _num_seguro(
                    d.get("score_limbico") or d.get("indice_limbico") or d.get("equilibrio_limbico"),
                    76.0,
                ),
            ),
        )
    )
    score_parassimp = float(
        max(
            0.0,
            min(
                100.0,
                _num_seguro(
                    d.get("score_parassimpatico")
                    or d.get("indice_parassimpatico")
                    or d.get("tonus_parassimpatico"),
                    81.0,
                ),
            ),
        )
    )
    vel_voz_wpm = float(
        max(
            40.0,
            min(
                260.0,
                _num_seguro(
                    d.get("velocidade_voz_wpm")
                    or d.get("velocidade_voz")
                    or d.get("cadencia_voz"),
                    138.0,
                ),
            ),
        )
    )
    score_voz = float(max(0.0, min(100.0, (vel_voz_wpm / 180.0) * 100.0)))
    tom_voz_raw = str(
        d.get("tom_voz")
        or d.get("TOM_VOZ")
        or d.get("tonalidade_voz")
        or d.get("perfil_vocal")
        or ""
    ).strip()
    score_tom_voz = float(
        max(
            0.0,
            min(
                100.0,
                _num_seguro(
                    d.get("score_tom_voz") or d.get("indice_tom_voz"),
                    78.0,
                ),
            ),
        )
    )
    minutos_medico = float(
        max(
            1.0,
            min(
                120.0,
                _num_seguro(
                    d.get("minutos_fala_medico")
                    or d.get("minutos_medico")
                    or d.get("tempo_fala_medico"),
                    15.0,
                ),
            ),
        )
    )
    lado_raw = (
        d.get("lado_prioritario")
        or d.get("lado_decisao")
        or d.get("lado_recomendado")
        or d.get("lado")
    )
    score_lado = float(max(0.0, min(100.0, _num_seguro(d.get("score_lado") or d.get("indice_lado"), 84.0))))

    if idioma == "EN":
        lado_final = str(lado_raw or "Right Side").strip()
        tom_voz_final = tom_voz_raw or "Balanced / Steady"
        titulo = "CIRCADIAN REGENERATION, AUTONOMIC & DECISION WINDOW"
        subtitulo = "Apex regeneration, voice tone & rate, limbic/parasympathetic balance & briefing • A4 Format"
        lbl_ciclo = "Circadian Regeneration Curve (%)"
        lbl_y_esq = "Index / Regeneration (%)"
        lbl_apice = f"Peak Day: D+{dia_apice}"
        lbl_decisao = f"Decision Window: D+{dia_decisao}"
        eixos_nomes = [
            f"Side: {_truncar_curto(lado_final, 18)}",
            f"Doctor Talk (~{minutos_medico:.0f} min)",
            f"Voice Rate ({vel_voz_wpm:.0f} wpm)",
            f"Voice Tone: {_truncar_curto(tom_voz_final, 16)}",
            _truncar_curto(d.get("status_parassimpatico") or "Parasympathetic", 24),
            _truncar_curto(d.get("status_limbico") or "Limbic System", 24),
        ][::-1]
        eixos_vals = [
            score_lado,
            min(100.0, (minutos_medico / 30.0) * 100.0),
            score_voz,
            score_tom_voz,
            score_parassimp,
            score_limbico,
        ][::-1]
        eixos_rotulos = [
            _truncar_curto(lado_final, 14),
            f"~{minutos_medico:.0f} min",
            f"{vel_voz_wpm:.0f} wpm",
            _truncar_curto(tom_voz_final, 14),
            f"{score_parassimp:.0f}%",
            f"{score_limbico:.0f}%",
        ][::-1]
        txt_resumo = (
            f"Apex: D+{dia_apice} | Decision: D+{dia_decisao} | Tone: {_truncar_curto(tom_voz_final, 18)} | "
            f"Talk: ~{minutos_medico:.0f} min | Side: {lado_final}"
        )
    else:
        lado_final = str(lado_raw or "Direito").strip()
        tom_voz_final = tom_voz_raw or "Equilibrado / Estável"
        titulo = "CICLO CIRCADIANO, SISTEMA AUTÔNOMO E JANELA DE DECISÃO"
        subtitulo = "Regeneração ápice, tom e velocidade de voz, límbico/parassimpático, médico e lado • A4"
        lbl_ciclo = "Curva de Regeneração Circadiana (%)"
        lbl_y_esq = "Índice / Regeneração (%)"
        lbl_apice = f"Ápice: Dia +{dia_apice}"
        lbl_decisao = f"Decisão: Dia +{dia_decisao}"
        eixos_nomes = [
            f"Lado: {_truncar_curto(lado_final, 18)}",
            f"Fala Médico (~{minutos_medico:.0f} min)",
            f"Vel. Voz ({vel_voz_wpm:.0f} pal/min)",
            f"Tom de Voz: {_truncar_curto(tom_voz_final, 16)}",
            _truncar_curto(d.get("status_parassimpatico") or "Sist. Parassimpático", 24),
            _truncar_curto(d.get("status_limbico") or "Sistema Límbico", 24),
        ][::-1]
        eixos_vals = [
            score_lado,
            min(100.0, (minutos_medico / 30.0) * 100.0),
            score_voz,
            score_tom_voz,
            score_parassimp,
            score_limbico,
        ][::-1]
        eixos_rotulos = [
            _truncar_curto(lado_final, 14),
            f"~{minutos_medico:.0f} min",
            f"{vel_voz_wpm:.0f} pal/min",
            _truncar_curto(tom_voz_final, 14),
            f"{score_parassimp:.0f}%",
            f"{score_limbico:.0f}%",
        ][::-1]
        txt_resumo = (
            f"Ápice: Dia +{dia_apice} | Decisão: Dia +{dia_decisao} | Tom de Voz: {_truncar_curto(tom_voz_final, 18)} | "
            f"Fala Médico: ~{minutos_medico:.0f} min | Lado: {lado_final}"
        )

    horizonte_max = max(14, dia_apice + 3, dia_decisao + 3)
    dias = np.arange(1, horizonte_max + 1, dtype=float)
    base_onda = 54.0 + 38.0 * np.exp(-0.5 * ((dias - float(dia_apice)) / 2.6) ** 2)
    modulacao_circadiana = 4.5 * np.sin((2.0 * np.pi * dias) / 3.0)
    curva_rec = np.clip(base_onda + modulacao_circadiana, 20.0, 99.0)

    fig, (ax_esq, ax_dir) = plt.subplots(
        1,
        2,
        figsize=(FIG_W, FIG_H),
        dpi=DPI,
        gridspec_kw={"width_ratios": [1.15, 1.0]},
    )
    fig.patch.set_facecolor(BG_FIG)
    ax_esq.set_facecolor(BG_FIG)
    ax_dir.set_facecolor(BG_AX)

    fig.suptitle(
        _fmt_txt(titulo, idioma),
        x=0.05,
        y=0.955,
        ha="left",
        fontsize=10.5,
        fontweight="bold",
        color=INK_PRIMARY,
    )
    fig.text(
        0.05,
        0.905,
        _fmt_txt(subtitulo, idioma),
        fontsize=7.4,
        color=INK_SECONDARY,
    )

    ax_esq.grid(axis="y", color=LINE_GRID, linewidth=0.65)
    ax_esq.set_axisbelow(True)
    ax_esq.plot(dias, curva_rec, color=ACCENT_TEAL, linewidth=2.0, label=_fmt_txt(lbl_ciclo, idioma))

    idx_apice = int(np.argmin(np.abs(dias - float(dia_apice))))
    idx_dec = int(np.argmin(np.abs(dias - float(dia_decisao))))

    ax_esq.scatter([dias[idx_apice]], [curva_rec[idx_apice]], color=ACCENT_TEAL, s=36, zorder=5)
    ax_esq.annotate(
        _fmt_txt(lbl_apice, idioma),
        (dias[idx_apice], curva_rec[idx_apice]),
        xytext=(0, 8),
        textcoords="offset points",
        ha="center",
        fontsize=7.0,
        fontweight="bold",
        color=ACCENT_TEAL,
    )

    ax_esq.scatter([dias[idx_dec]], [curva_rec[idx_dec]], color=ACCENT_GOLD, s=36, zorder=5)
    ax_esq.annotate(
        _fmt_txt(lbl_decisao, idioma),
        (dias[idx_dec], curva_rec[idx_dec]),
        xytext=(0, -14),
        textcoords="offset points",
        ha="center",
        fontsize=7.0,
        fontweight="bold",
        color=ACCENT_GOLD,
    )

    ax_esq.set_ylim(15, 108)
    ax_esq.set_ylabel(_fmt_txt(lbl_y_esq, idioma), fontsize=7.5, fontweight="bold", color=INK_SECONDARY)
    ax_esq.tick_params(axis="both", labelsize=7.0, colors=INK_MUTED)
    ax_esq.spines["top"].set_visible(False)
    ax_esq.spines["right"].set_visible(False)
    ax_esq.spines["left"].set_color("#CBD5E1")
    ax_esq.spines["bottom"].set_color("#CBD5E1")
    ax_esq.legend(loc="lower right", frameon=True, facecolor=BG_FIG, edgecolor="#E2E8F0", fontsize=6.8)

    y_pos = np.arange(len(eixos_nomes), dtype=float)
    vals_clip = np.clip(np.array(eixos_vals, dtype=float), 0.0, 100.0)
    ax_dir.barh(y_pos, np.full_like(y_pos, 100.0), height=0.42, color=TRACK_GRAY, edgecolor="none")
    cores_dir = [ACCENT_GOLD if i % 2 == 0 else ACCENT_TEAL for i in range(len(y_pos))]
    ax_dir.barh(y_pos, vals_clip, height=0.42, color=cores_dir, edgecolor="none", alpha=0.92)

    for idx, rot in enumerate(eixos_rotulos):
        ax_dir.text(
            min(float(vals_clip[idx]) + 2.0, 102.0),
            y_pos[idx],
            _fmt_txt(rot, idioma),
            va="center",
            ha="left",
            fontsize=6.9,
            fontweight="bold",
            color=INK_PRIMARY,
        )

    ax_dir.set_yticks(y_pos)
    ax_dir.set_yticklabels([_fmt_txt(n, idioma) for n in eixos_nomes], fontsize=7.2, fontweight="bold", color=INK_PRIMARY)
    ax_dir.set_xlim(0, 132)
    ax_dir.set_xticks([0, 50, 100])
    ax_dir.set_xticklabels(["0", "50", "100"], fontsize=6.9, color=INK_MUTED)
    ax_dir.grid(axis="x", color=LINE_GRID, linewidth=0.65, linestyle="--")
    ax_dir.set_axisbelow(True)
    ax_dir.spines["top"].set_visible(False)
    ax_dir.spines["right"].set_visible(False)
    ax_dir.spines["left"].set_color("#CBD5E1")
    ax_dir.spines["bottom"].set_color("#CBD5E1")

    fig.text(
        0.05,
        0.03,
        _fmt_txt(txt_resumo, idioma),
        fontsize=7.2,
        fontweight="bold",
        color=INK_PRIMARY,
    )

    fig.subplots_adjust(left=0.09, right=0.97, top=0.82, bottom=0.14, wspace=0.55)
    fig.savefig(caminho, dpi=DPI, facecolor=BG_FIG)
    plt.close(fig)


def gerar_pacote_tricologia(
    pasta_saida: Union[str, Path],
    radar: Optional[Dict[str, float]] = None,
    horizontes: Optional[List[str]] = None,
    curva: Optional[List[float]] = None,
    nutraceutica: Optional[Dict[str, float]] = None,
    lang: str = "PT",
    leitura_clinica: Optional[Dict[str, Any]] = None,
) -> Dict[str, str]:
    """Gera os quatro gráficos editoriais de tricologia e devolve os caminhos gerados."""
    idioma = _norm_lang(lang)
    destino = Path(pasta_saida)
    destino.mkdir(parents=True, exist_ok=True)

    dados_leitura = _carregar_leitura_automatica(destino)
    if isinstance(leitura_clinica, dict) and leitura_clinica:
        dados_leitura.update(leitura_clinica)

    p_radar = destino / "trico_radar.png"
    p_curva = destino / "trico_curva.png"
    p_nutra = destino / "trico_nutraceutica.png"
    p_circ = destino / "trico_circadiano_decisao.png"

    _gerar_radar(p_radar, radar or {}, lang=idioma)
    _gerar_curva(p_curva, horizontes or [], curva or [], lang=idioma)
    _gerar_nutraceutica(p_nutra, nutraceutica, lang=idioma)
    _gerar_circadiano_decisao(p_circ, leitura=dados_leitura, lang=idioma)

    return {
        "radar": str(p_radar),
        "curva": str(p_curva),
        "nutraceutica": str(p_nutra),
        "circadiano_decisao": str(p_circ),
    }


def main() -> None:
    """Execução via linha de comando para gerar o pacote de gráficos de tricologia."""
    parser = argparse.ArgumentParser(description="Gera os gráficos de Tricologia (TTC Global).")
    parser.add_argument("--saida", default="pdfs_finais/tricologia", help="Pasta de saída.")
    parser.add_argument("--lang", default="PT", help="Idioma (PT ou EN).")
    parser.add_argument("--leitura-json", default="", help="JSON ou caminho de arquivo com dados da leitura.")
    args = parser.parse_args()

    leitura_obj: Optional[Dict[str, Any]] = None
    if args.leitura_json:
        raw_arg = args.leitura_json.strip()
        cand_path = Path(raw_arg)
        try:
            if cand_path.exists() and cand_path.is_file():
                leitura_obj = json.loads(cand_path.read_text(encoding="utf-8"))
            else:
                leitura_obj = json.loads(raw_arg)
        except Exception:
            leitura_obj = None

    res = gerar_pacote_tricologia(Path(args.saida), lang=args.lang, leitura_clinica=leitura_obj)
    for chave, caminho in res.items():
        print(f"{chave}: {caminho}")


if __name__ == "__main__":
    main()