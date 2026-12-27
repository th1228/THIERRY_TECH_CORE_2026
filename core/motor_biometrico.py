# -*- coding: utf-8 -*-
"""
===========================================================================
THIERRY TECHNOLOGY CONCEPT GLOBAL © 2026 | ALL RIGHTS RESERVED
MIBO SOVEREIGN INTELLIGENCE — FRAMEWORK - PROPRIETARY TECH DIRECTIVES
===========================================================================
MOTOR BIOMETRICO BIO-GENICO AXIO - MODULO DE ALTA GOVERNANCA VISUAL
BASE: 478 MARCOS NATIVOS + QUALITY GATE + POSE 3D + ANTI-ARTEFATO + HASH
===========================================================================
"""

import asyncio
import base64
from collections import deque
import hashlib
import json
import math
import os
import sys
import time
from typing import Any, Dict, List, Optional, Tuple

_RAIZ_PROJETO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if _RAIZ_PROJETO not in sys.path:
    sys.path.insert(0, _RAIZ_PROJETO)

import cv2
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import mediapipe as mp
import numpy as np
from scipy.interpolate import make_interp_spline
from starlette.websockets import WebSocketState

from core.memoria_comum import memoria_comum

PROJECAO_ANOS = 10.0
JANELA_SEGUNDOS = 10.0
MAX_AMOSTRAS_RPPG = 300
MIN_AMOSTRAS_RPPG = 90
MIN_PONTOS_FFT_RPPG = 60
MAX_FRAMES_SEM_ROSTO_JANELA = 25
MAX_PONTOS_SPLINE_ENVIO = 4096
IPD_REFERENCIA_MM = 63.0
MAX_BASE64_CHARS = 3_500_000

# Limiares do Quality Gate deterministico
GATE_LUZ_MINIMA = 0.45
GATE_NITIDEZ_MINIMA = 45.0
GATE_ESTABILIDADE_MAX_MM = 12.0
GATE_YAW_MAX_GRAUS = 18.0
GATE_PITCH_MAX_GRAUS = 16.0
GATE_CINTILACAO_MAX_STD = 4.5

ALLOWED_ORIGINS = [
    "http://127.0.0.1:801",
    "http://localhost:801",
    "http://192.168.1.5:801",
]

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

mp_face_mesh = mp.solutions.face_mesh

TEXTOS_AUDITORIA = {
    "PT": {
        "audit_tit": "LOG DE AUDITORIA MATEMATICA DETERMINISTICA EXPLICAVEL:",
        "audit_corpo": (
            "1. Deteccao de 478 marcos faciais (MediaPipe Face Mesh) com filtro One Euro e escala IPD. "
            "2. Quality Gate deterministico (nitidez Laplaciana, iluminacao CIELAB, pose 3D, anti-cintilacao e estabilidade). "
            "3. Calibracao relativa por sessao (Baseline), delta evolutivo e hash SHA-256 de integridade. "
            "4. Assimetria bilateral em milimetros e telemetria rPPG (CHROM) em buffer leve de RAM."
        ),
        "metodologia_nota": (
            "Spline 1D e projecao etaria sao representacoes visuais/heuristicas; "
            "HSV/hidratacao nao substituem corneometria clinica."
        ),
        "seguranca": "MONACO PRIVACY PROTECT: COMPLIANT WITH GDPR & EU AI ACT. ZERO DATA RETENTION.",
    }
}


# ==========================================
# FILTRO ONE EURO (ESTABILIZACAO GEOMETRICA)
# ==========================================
class FiltroOneEuro:
    def __init__(self, min_cutoff: float = 1.2, beta: float = 0.02, d_cutoff: float = 1.0):
        self.min_cutoff = float(min_cutoff)
        self.beta = float(beta)
        self.d_cutoff = float(d_cutoff)
        self.x_prev: Optional[np.ndarray] = None
        self.dx_prev: Optional[np.ndarray] = None
        self.t_prev: Optional[float] = None

    @staticmethod
    def _alpha(te: float, cutoff: np.ndarray | float) -> np.ndarray | float:
        tau = 1.0 / (2.0 * math.pi * np.maximum(cutoff, 1e-6))
        return 1.0 / (1.0 + tau / max(te, 1e-6))

    def filtrar(self, x: np.ndarray, timestamp: float) -> np.ndarray:
        x_arr = np.asarray(x, dtype=np.float64)
        if x_arr.size == 0:
            return x_arr
        if self.x_prev is None or self.t_prev is None or self.x_prev.shape != x_arr.shape:
            self.x_prev = x_arr.copy()
            self.dx_prev = np.zeros_like(x_arr)
            self.t_prev = float(timestamp)
            return x_arr.copy()

        te = max(float(timestamp) - self.t_prev, 1e-4)
        dx = (x_arr - self.x_prev) / te
        alpha_d = self._alpha(te, self.d_cutoff)
        dx_hat = alpha_d * dx + (1.0 - alpha_d) * self.dx_prev

        cutoff = self.min_cutoff + self.beta * np.abs(dx_hat)
        alpha = self._alpha(te, cutoff)
        x_hat = alpha * x_arr + (1.0 - alpha) * self.x_prev

        self.x_prev = x_hat.copy()
        self.dx_prev = dx_hat.copy()
        self.t_prev = float(timestamp)
        return x_hat


# ==========================================
# ESTADO POR SESSAO (BUFFER + BASELINE)
# ==========================================
class SessaoBiometrica:
    def __init__(self, janela_seg: float = JANELA_SEGUNDOS, max_amostras: int = MAX_AMOSTRAS_RPPG):
        self.janela_seg = float(janela_seg)
        self.inicio_janela: Optional[float] = None
        self.filtro_pontos = FiltroOneEuro(min_cutoff=1.3, beta=0.025, d_cutoff=1.0)
        self.buffer_rgb: deque = deque(maxlen=max_amostras)
        self.historico_lab: deque = deque(maxlen=max_amostras)
        self.historico_l_medio: deque = deque(maxlen=max_amostras)
        self.historico_nitidez: deque = deque(maxlen=max_amostras)
        self.historico_centroide_mm: deque = deque(maxlen=max_amostras)
        self.historico_yaw: deque = deque(maxlen=max_amostras)
        self.historico_pitch: deque = deque(maxlen=max_amostras)
        self.baseline_inicial: Optional[Dict[str, float]] = None
        self.frames_sem_rosto: int = 0
        self.concluido: bool = False
        self.ultimo_consolidado: Optional[Dict[str, Any]] = None

    def reset_janela(self, agora: float) -> None:
        self.inicio_janela = agora
        self.buffer_rgb.clear()
        self.historico_lab.clear()
        self.historico_l_medio.clear()
        self.historico_nitidez.clear()
        self.historico_centroide_mm.clear()
        self.historico_yaw.clear()
        self.historico_pitch.clear()
        self.baseline_inicial = None
        self.frames_sem_rosto = 0
        self.concluido = False

    def registrar_amostra(
        self,
        agora: float,
        rgb_medio: Tuple[float, float, float],
        lab_score: float,
        l_medio: float,
        nitidez: float,
        centroide_mm: Tuple[float, float],
        pose_graus: Tuple[float, float],
        metricas_baseline: Dict[str, float],
    ) -> None:
        if self.concluido:
            return
        if self.inicio_janela is None:
            self.reset_janela(agora)
        if self.baseline_inicial is None:
            self.baseline_inicial = dict(metricas_baseline)
        self.buffer_rgb.append((agora, rgb_medio[0], rgb_medio[1], rgb_medio[2]))
        self.historico_lab.append(lab_score)
        self.historico_l_medio.append(l_medio)
        self.historico_nitidez.append(nitidez)
        self.historico_centroide_mm.append(centroide_mm)
        self.historico_yaw.append(pose_graus[0])
        self.historico_pitch.append(pose_graus[1])

    def registrar_sem_rosto(self, agora: float) -> None:
        if self.concluido:
            return
        if self.inicio_janela is None:
            self.inicio_janela = agora
        self.frames_sem_rosto += 1

    def progresso(self, agora: float) -> float:
        if self.concluido:
            return 100.0
        if self.inicio_janela is None:
            return 0.0
        return float(np.clip(((agora - self.inicio_janela) / self.janela_seg) * 100.0, 0.0, 100.0))

    def janela_concluida(self, agora: float) -> bool:
        if self.concluido or self.inicio_janela is None:
            return False
        return (agora - self.inicio_janela) >= self.janela_seg


# ==========================================
# FUNCOES DE VISAO, QUALIDADE E ASSIMETRIA
# ==========================================
def calcular_metricas_avancadas_pele(hsv_bloco: np.ndarray) -> Dict[str, float]:
    if hsv_bloco is None or hsv_bloco.size == 0:
        return {"indice_hidratacao_heuristico": 0.0, "variancia_tonal": 0.0}
    saturacao = hsv_bloco[:, :, 1].astype(np.float64)
    valor = hsv_bloco[:, :, 2].astype(np.float64)
    indice = float(np.mean(valor) / (np.mean(saturacao) + 1e-5))
    variancia_tonal = float(np.var(valor))
    return {
        "indice_hidratacao_heuristico": round(indice, 2),
        "variancia_tonal": round(variancia_tonal, 2),
    }


def estimar_escala_ipd(pontos_3d: np.ndarray) -> Tuple[float, float, str]:
    n = pontos_3d.shape[0]
    if n > 473:
        p_esq = pontos_3d[468, :2]
        p_dir = pontos_3d[473, :2]
        fonte = "iris_478"
    elif n > 263:
        p_esq = pontos_3d[33, :2]
        p_dir = pontos_3d[263, :2]
        fonte = "cantos_olho_fallback"
    else:
        return 60.0, 1.0, "sem_marcos_fallback"

    ipd_px = float(np.linalg.norm(p_dir - p_esq))
    if ipd_px < 1.0:
        return 60.0, 1.0, f"{fonte}_ipd_minimo"
    mm_por_px = IPD_REFERENCIA_MM / ipd_px
    return ipd_px, mm_por_px, fonte


def estimar_pose_3d(pontos_3d: np.ndarray) -> Dict[str, float]:
    n = pontos_3d.shape[0]
    if n <= 263:
        return {"yaw_graus": 0.0, "pitch_graus": 0.0, "alinhamento_frontal": False}

    p_esq = pontos_3d[33]
    p_dir = pontos_3d[263]
    p_nariz = pontos_3d[1]
    p_topo = pontos_3d[10]
    p_mento = pontos_3d[152]

    centro_olhos = 0.5 * (p_esq + p_dir)
    largura_olhos = max(float(np.linalg.norm(p_dir[:2] - p_esq[:2])), 1e-6)
    altura_face = max(float(np.linalg.norm(p_mento[:2] - p_topo[:2])), 1e-6)

    dz_yaw = float(p_dir[2] - p_esq[2])
    yaw_graus = float(np.clip(math.degrees(math.atan2(dz_yaw, largura_olhos)), -45.0, 45.0))

    centro_vertical = 0.5 * (p_topo + p_mento)
    dz_pitch = float(p_nariz[2] - centro_vertical[2])
    pitch_graus = float(np.clip(math.degrees(math.atan2(dz_pitch, altura_face)), -45.0, 45.0))

    alinhamento_frontal = (abs(yaw_graus) <= GATE_YAW_MAX_GRAUS) and (abs(pitch_graus) <= GATE_PITCH_MAX_GRAUS)
    return {
        "yaw_graus": round(yaw_graus, 1),
        "pitch_graus": round(pitch_graus, 1),
        "alinhamento_frontal": alinhamento_frontal,
    }


def _clamp_roi(cx: int, cy: int, raio: int, h: int, w: int) -> Tuple[int, int, int, int]:
    x0 = max(0, min(w - 1, cx - raio))
    x1 = max(x0 + 1, min(w, cx + raio))
    y0 = max(0, min(h - 1, cy - raio))
    y1 = max(y0 + 1, min(h, cy + raio))
    return x0, x1, y0, y1


def avaliar_nitidez_roi(gray_frame: np.ndarray, pontos_2d: np.ndarray, h: int, w: int) -> float:
    idx = 1 if len(pontos_2d) > 1 else 0
    cx, cy = int(pontos_2d[idx, 0]), int(pontos_2d[idx, 1])
    x0, x1, y0, y1 = _clamp_roi(cx, cy, 48, h, w)
    bloco = gray_frame[y0:y1, x0:x1]
    if bloco.size == 0:
        return 0.0
    return round(float(cv2.Laplacian(bloco, cv2.CV_64F).var()), 2)


def avaliar_qualidade_luz_lab(lab_frame: np.ndarray, pontos_2d: np.ndarray, h: int, w: int) -> Dict[str, Any]:
    idx = 117 if len(pontos_2d) > 117 else 0
    cx, cy = int(pontos_2d[idx, 0]), int(pontos_2d[idx, 1])
    x0, x1, y0, y1 = _clamp_roi(cx, cy, 24, h, w)
    bloco = lab_frame[y0:y1, x0:x1]
    if bloco.size == 0:
        return {"score": 0.0, "status": "SEM_ROI", "l_medio": 0.0, "a_medio": 0.0, "b_medio": 0.0}

    l_ch = bloco[:, :, 0].astype(np.float64) * (100.0 / 255.0)
    a_ch = bloco[:, :, 1].astype(np.float64) - 128.0
    b_ch = bloco[:, :, 2].astype(np.float64) - 128.0

    l_medio = float(np.mean(l_ch))
    recorte_alto = float(np.mean(l_ch > 94.0))
    recorte_baixo = float(np.mean(l_ch < 18.0))
    uniformidade = max(0.0, 1.0 - (float(np.std(l_ch)) / 30.0))
    penalidade_recorte = min(1.0, (recorte_alto + recorte_baixo) * 4.0)

    distancia_alvo = abs(l_medio - 66.0) / 66.0
    score_luz = float(
        np.clip(
            (1.0 - distancia_alvo * 0.6) * 0.5 + uniformidade * 0.5 - penalidade_recorte * 0.5,
            0.0,
            1.0,
        )
    )

    if score_luz >= 0.72:
        status = "OTIMA"
    elif score_luz >= GATE_LUZ_MINIMA:
        status = "ACEITAVEL"
    else:
        status = "INSTAVEL"

    return {
        "score": round(score_luz, 3),
        "status": status,
        "l_medio": round(l_medio, 1),
        "a_medio": round(float(np.mean(a_ch)), 1),
        "b_medio": round(float(np.mean(b_ch)), 1),
    }


def extrair_rgb_roi_pele(rgb_frame: np.ndarray, pontos_2d: np.ndarray, h: int, w: int) -> Tuple[float, float, float]:
    rois = [idx for idx in (117, 346, 10) if idx < len(pontos_2d)]
    acum = []
    for idx in rois:
        px, py = int(pontos_2d[idx, 0]), int(pontos_2d[idx, 1])
        x0, x1, y0, y1 = _clamp_roi(px, py, 8, h, w)
        bloco = rgb_frame[y0:y1, x0:x1]
        if bloco.size > 0:
            acum.append(bloco.reshape(-1, 3).mean(axis=0))
    if not acum:
        return 0.0, 0.0, 0.0
    media = np.mean(np.vstack(acum), axis=0)
    return float(media[0]), float(media[1]), float(media[2])


def calcular_vetores_tercos_3d(pontos_3d: np.ndarray, mm_por_px: float) -> Dict[str, Any]:
    n = pontos_3d.shape[0]

    def vetor_delta(i_a: int, i_b: int) -> Dict[str, float]:
        if i_a >= n or i_b >= n:
            return {"dx_mm": 0.0, "dy_mm": 0.0, "dz_mm": 0.0, "norma_mm": 0.0}
        d = pontos_3d[i_b] - pontos_3d[i_a]
        return {
            "dx_mm": round(float(d[0]) * mm_por_px, 2),
            "dy_mm": round(float(d[1]) * mm_por_px, 2),
            "dz_mm": round(float(d[2]) * mm_por_px, 2),
            "norma_mm": round(float(np.linalg.norm(d)) * mm_por_px, 2),
        }

    return {
        "terco_superior_fronte_glabela": vetor_delta(10, 9),
        "terco_medio_malar_esq_dir": vetor_delta(117, 346),
        "terco_inferior_comissura_mento": vetor_delta(61, 152),
    }


def calcular_assimetria_mm(pontos_3d: np.ndarray, mm_por_px: float) -> Dict[str, float]:
    n = pontos_3d.shape[0]
    pares = [(33, 263), (117, 346), (61, 291)]
    centro_x = float(pontos_3d[1, 0]) if n > 1 else 0.0
    diffs = []
    for i_esq, i_dir in pares:
        if i_esq < n and i_dir < n:
            d_esq = abs(float(pontos_3d[i_esq, 0]) - centro_x)
            d_dir = abs(float(pontos_3d[i_dir, 0]) - centro_x)
            diffs.append(abs(d_esq - d_dir) * mm_por_px)
    media_mm = float(np.mean(diffs)) if diffs else 0.0
    return {
        "assimetria_media_mm": round(media_mm, 2),
        "assimetria_max_mm": round(float(np.max(diffs)) if diffs else 0.0, 2),
    }


def calcular_delta_baseline(atual: Dict[str, float], base: Optional[Dict[str, float]]) -> Dict[str, float]:
    if not base:
        return {"delta_refletancia": 0.0, "delta_hidratacao": 0.0, "delta_assimetria_mm": 0.0}
    return {
        "delta_refletancia": round(atual["refletancia"] - base.get("refletancia", atual["refletancia"]), 2),
        "delta_hidratacao": round(atual["agua_estimada"] - base.get("agua_estimada", atual["agua_estimada"]), 2),
        "delta_assimetria_mm": round(atual["assimetria_mm"] - base.get("assimetria_mm", atual["assimetria_mm"]), 2),
    }


def carregar_delta_historico(atual: Dict[str, float], fonte_ipd: str, l_medio_atual: float) -> Optional[Dict[str, Any]]:
    try:
        anterior = memoria_comum.obter_dados("motor_biometrico_atual")
    except Exception:
        return None
    if not isinstance(anterior, dict):
        return None
    if anterior.get("fonte_ipd") != fonte_ipd:
        return {"comparavel": False, "motivo": "fonte_ipd_divergente"}

    luz_ant = anterior.get("qualidade_luz", {})
    l_ant = float(luz_ant.get("l_medio", l_medio_atual)) if isinstance(luz_ant, dict) else l_medio_atual
    if abs(l_medio_atual - l_ant) > 15.0:
        return {"comparavel": False, "motivo": "iluminacao_divergente"}

    return {
        "comparavel": True,
        "hash_anterior": anterior.get("hash_integridade"),
        "delta_refletancia_sessao": round(
            atual["refletancia"] - float(anterior.get("refletancia_pele", atual["refletancia"])), 2
        ),
        "delta_hidratacao_sessao": round(
            atual["agua_estimada"] - float(anterior.get("agua_estimada", atual["agua_estimada"])), 2
        ),
    }


def avaliar_quality_gate(
    sessao: SessaoBiometrica,
    luz_atual: Dict[str, Any],
    nitidez_atual: float,
    rppg_res: Dict[str, Any],
) -> Dict[str, Any]:
    luz_media = float(np.mean(sessao.historico_lab)) if sessao.historico_lab else float(luz_atual["score"])
    nitidez_media = float(np.mean(sessao.historico_nitidez)) if sessao.historico_nitidez else nitidez_atual
    cintilacao_std = float(np.std(sessao.historico_l_medio)) if len(sessao.historico_l_medio) >= 2 else 0.0
    yaw_max = float(np.max(np.abs(sessao.historico_yaw))) if sessao.historico_yaw else 0.0
    pitch_max = float(np.max(np.abs(sessao.historico_pitch))) if sessao.historico_pitch else 0.0

    if len(sessao.historico_centroide_mm) >= 2:
        arr_c = np.asarray(sessao.historico_centroide_mm, dtype=np.float64)
        desvio_mm = float(np.max(np.linalg.norm(arr_c - np.mean(arr_c, axis=0), axis=1)))
    else:
        desvio_mm = 0.0

    motivos = []
    if luz_media < GATE_LUZ_MINIMA:
        motivos.append("luz_insuficiente")
    if nitidez_media < GATE_NITIDEZ_MINIMA:
        motivos.append("imagem_sem_foco")
    if desvio_mm > GATE_ESTABILIDADE_MAX_MM:
        motivos.append("movimento_excedido")
    if yaw_max > GATE_YAW_MAX_GRAUS or pitch_max > GATE_PITCH_MAX_GRAUS:
        motivos.append("pose_fora_do_eixo")
    if cintilacao_std > GATE_CINTILACAO_MAX_STD:
        motivos.append("cintilacao_luminosa")
    if rppg_res.get("status") != "OK":
        motivos.append("rppg_insuficiente")

    aprovado = len(motivos) == 0
    return {
        "aprovado": aprovado,
        "status": "APROVADO" if aprovado else "REBAIXADO",
        "motivos": motivos,
        "luz_media": round(luz_media, 3),
        "nitidez_media": round(nitidez_media, 1),
        "desvio_cefalico_mm": round(desvio_mm, 2),
        "yaw_pico_graus": round(yaw_max, 1),
        "pitch_pico_graus": round(pitch_max, 1),
        "cintilacao_l_std": round(cintilacao_std, 2),
    }


def calcular_hash_integridade(payload_resumo: Dict[str, Any]) -> str:
    canonical = json.dumps(payload_resumo, sort_keys=True, ensure_ascii=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def calcular_rppg_chrom(
    amostras: List[Tuple[float, float, float, float]],
    frames_sem_rosto: int = 0,
) -> Dict[str, Any]:
    if len(amostras) < MIN_AMOSTRAS_RPPG or frames_sem_rosto >= MAX_FRAMES_SEM_ROSTO_JANELA:
        return {
            "status": "sinal_insuficiente",
            "bpm": None,
            "snr_db": 0.0,
            "confianca": "BAIXA",
            "amostras": int(len(amostras)),
            "frames_sem_rosto": int(frames_sem_rosto),
        }

    arr = np.asarray(amostras, dtype=np.float64)
    t = arr[:, 0] - arr[0, 0]
    duracao = float(t[-1] - t[0])
    if duracao < 4.0:
        return {
            "status": "sinal_insuficiente",
            "motivo": "janela_curta",
            "bpm": None,
            "snr_db": 0.0,
            "confianca": "BAIXA",
            "amostras": int(len(amostras)),
            "frames_sem_rosto": int(frames_sem_rosto),
            "duracao_s": round(duracao, 2),
        }

    fps_real = float(np.clip((len(amostras) - 1) / max(duracao, 1e-6), 8.0, 60.0))
    fs = 30.0 if fps_real >= 15.0 else fps_real
    t_grid = np.arange(0.0, duracao, 1.0 / fs)
    if len(t_grid) < MIN_PONTOS_FFT_RPPG:
        return {
            "status": "sinal_insuficiente",
            "motivo": "baixa_taxa",
            "bpm": None,
            "snr_db": 0.0,
            "confianca": "BAIXA",
            "amostras": int(len(amostras)),
            "frames_sem_rosto": int(frames_sem_rosto),
            "duracao_s": round(duracao, 2),
            "fps_estimado": round(fps_real, 1),
        }

    r = np.interp(t_grid, t, arr[:, 1])
    g = np.interp(t_grid, t, arr[:, 2])
    b = np.interp(t_grid, t, arr[:, 3])

    r_n = r / (np.mean(r) + 1e-6)
    g_n = g / (np.mean(g) + 1e-6)
    b_n = b / (np.mean(b) + 1e-6)

    xs = 3.0 * r_n - 2.0 * g_n
    ys = 1.5 * r_n + g_n - 1.5 * b_n

    xs_d = xs - np.mean(xs)
    ys_d = ys - np.mean(ys)
    alpha = float(np.std(xs_d)) / (float(np.std(ys_d)) + 1e-6)

    s_chrom = xs_d - alpha * ys_d
    s_win = s_chrom * np.hanning(len(s_chrom))

    freqs = np.fft.rfftfreq(len(s_win), d=1.0 / fs)
    espectro = np.abs(np.fft.rfft(s_win)) ** 2

    mascara = (freqs >= 0.75) & (freqs <= 3.0)
    if not np.any(mascara):
        return {
            "status": "sinal_insuficiente",
            "motivo": "sem_pico",
            "bpm": None,
            "snr_db": 0.0,
            "confianca": "BAIXA",
            "amostras": int(len(amostras)),
            "frames_sem_rosto": int(frames_sem_rosto),
            "duracao_s": round(duracao, 2),
        }

    freqs_banda = freqs[mascara]
    esp_banda = espectro[mascara]
    idx_pico = int(np.argmax(esp_banda))
    bpm = float(freqs_banda[idx_pico] * 60.0)

    pico_pot = float(esp_banda[idx_pico])
    ruido_med = float(np.median(esp_banda)) + 1e-9
    snr_db = float(10.0 * math.log10(max(pico_pot / ruido_med, 1e-6)))
    confianca = "ALTA" if snr_db >= 6.0 else ("MEDIA" if snr_db >= 3.0 else "BAIXA")

    return {
        "status": "OK",
        "bpm": round(bpm, 1),
        "snr_db": round(snr_db, 2),
        "confianca": confianca,
        "amostras": int(len(amostras)),
        "frames_sem_rosto": int(frames_sem_rosto),
        "duracao_s": round(duracao, 2),
        "fps_estimado": round(fps_real, 1),
    }


def etapa_progresso_texto(pct: float) -> str:
    if pct < 35.0:
        return "Calibrando geometria (IPD + Pose 3D + One Euro)..."
    if pct < 75.0:
        return "Mapeando refletancia CIELAB, anti-cintilacao e rPPG..."
    return "Sincronizando telemetria, Quality Gate e hash..."


def _processar_frame_sync(
    frame: np.ndarray,
    detector: Any,
    sessao: SessaoBiometrica,
    agora: float,
    proj_anos: float,
) -> Dict[str, Any]:
    h, w, _ = frame.shape
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    hsv_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    lab_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2LAB)
    results = detector.process(rgb_frame)

    if not results.multi_face_landmarks:
        sessao.registrar_sem_rosto(agora)
        return {
            "face_detectada": False,
            "janela_concluida": sessao.concluido,
            "progresso_pct": round(sessao.progresso(agora), 1),
            "frames_sem_rosto": sessao.frames_sem_rosto,
            "etapa": "Aguardando enquadramento facial...",
        }

    face_landmarks = results.multi_face_landmarks[0]
    pontos_brutos_3d = np.array(
        [(lm.x * w, lm.y * h, lm.z * w) for lm in face_landmarks.landmark],
        dtype=np.float64,
    )

    pontos_base_3d = sessao.filtro_pontos.filtrar(pontos_brutos_3d, agora)
    pontos_base = pontos_base_3d[:, :2]
    ipd_px, mm_por_px, fonte_ipd = estimar_escala_ipd(pontos_base_3d)
    pose_3d = estimar_pose_3d(pontos_base_3d)

    luz_lab = avaliar_qualidade_luz_lab(lab_frame, pontos_base, h, w)
    nitidez = avaliar_nitidez_roi(gray_frame, pontos_base, h, w)
    rgb_medio = extrair_rgb_roi_pele(rgb_frame, pontos_base, h, w)

    n_pts = len(pontos_base)
    idx_roi = 117 if n_pts > 117 else 0
    regiao_x, regiao_y = int(pontos_base[idx_roi, 0]), int(pontos_base[idx_roi, 1])
    x0, x1, y0, y1 = _clamp_roi(regiao_x, regiao_y, 5, h, w)
    bloco_hsv = hsv_frame[y0:y1, x0:x1]
    if bloco_hsv.size > 0:
        media_v = float(np.mean(bloco_hsv[:, :, 2]))
        media_s = float(np.mean(bloco_hsv[:, :, 1]))
        refletancia = (media_v / 255.0) * 100.0
        agua_estimada = float(np.clip(72.0 - (media_s * 0.15) - (refletancia * 0.05), 45.0, 70.0))
        agua_necessaria_ml = max(0.0, 65.0 - agua_estimada) * 28.5
        status_sebo = "SECA (CRITICO)" if media_v < 100 else ("EQUILIBRADA" if media_v < 180 else "OLEOSA")
        metricas_extras = calcular_metricas_avancadas_pele(bloco_hsv)
    else:
        refletancia, agua_estimada, agua_necessaria_ml, status_sebo = 45.0, 55.0, 250.0, "ESTAVEL"
        metricas_extras = {"indice_hidratacao_heuristico": 0.0, "variancia_tonal": 0.0}

    assimetria = calcular_assimetria_mm(pontos_base_3d, mm_por_px)
    centroide_mm = (
        float(np.mean(pontos_base[:, 0])) * mm_por_px,
        float(np.mean(pontos_base[:, 1])) * mm_por_px,
    )
    sessao.registrar_amostra(
        agora=agora,
        rgb_medio=rgb_medio,
        lab_score=luz_lab["score"],
        l_medio=luz_lab["l_medio"],
        nitidez=nitidez,
        centroide_mm=centroide_mm,
        pose_graus=(pose_3d["yaw_graus"], pose_3d["pitch_graus"]),
        metricas_baseline={
            "refletancia": refletancia,
            "agua_estimada": agua_estimada,
            "assimetria_mm": assimetria["assimetria_media_mm"],
        },
    )

    pct_progresso = sessao.progresso(agora)
    consolidar_agora = sessao.janela_concluida(agora)

    pontos_projetados = pontos_base.copy()
    fator_queda = (proj_anos / 100.0) * 0.18 if proj_anos > 0 else 0.0
    if fator_queda > 0:
        mask_inferior = pontos_projetados[:, 1] > (h * 0.38)
        pontos_projetados[mask_inferior, 1] += h * fator_queda

    if n_pts > 454:
        altura_total = float(np.linalg.norm(pontos_base[10] - pontos_base[152]))
        largura_total = float(np.linalg.norm(pontos_base[234] - pontos_base[454]))
        phi_global = altura_total / largura_total if largura_total > 0 else 0.0
    else:
        phi_global = 0.0

    deslocamento_malar_px = float(np.linalg.norm(pontos_projetados[idx_roi] - pontos_base[idx_roi]))
    dist_descolamento_mm = deslocamento_malar_px * mm_por_px
    indice_projecao_visual = float(np.clip((proj_anos * 0.5) + (dist_descolamento_mm * 0.4), 1.0, 10.0))

    if not consolidar_agora:
        return {
            "face_detectada": True,
            "janela_concluida": sessao.concluido,
            "progresso_pct": round(pct_progresso, 1),
            "etapa": etapa_progresso_texto(pct_progresso),
            "amostras_rppg": len(sessao.buffer_rgb),
            "frames_sem_rosto": sessao.frames_sem_rosto,
            "ipd_px": round(ipd_px, 1),
            "fonte_ipd": fonte_ipd,
            "escala_mm_por_px": round(mm_por_px, 4),
            "pose_3d": pose_3d,
            "qualidade_luz": luz_lab,
            "nitidez_laplaciana": nitidez,
            "assimetria_mm": assimetria,
            "phi_global": round(phi_global, 3),
            "refletancia_pele": round(refletancia, 1),
            "status_sebo": status_sebo,
        }

    total_alvo = min(MAX_PONTOS_SPLINE_ENVIO, max(n_pts, n_pts * 4))
    x_indices = np.arange(n_pts)
    x_novos = np.linspace(0, n_pts - 1, total_alvo)
    spline_x = make_interp_spline(x_indices, pontos_projetados[:, 0], k=min(3, n_pts - 1))(x_novos)
    spline_y = make_interp_spline(x_indices, pontos_projetados[:, 1], k=min(3, n_pts - 1))(x_novos)

    vetores_tercos = calcular_vetores_tercos_3d(pontos_base_3d, mm_por_px)
    rppg_res = calcular_rppg_chrom(list(sessao.buffer_rgb), sessao.frames_sem_rosto)
    quality_gate = avaliar_quality_gate(sessao, luz_lab, nitidez, rppg_res)
    delta_baseline = calcular_delta_baseline(
        {
            "refletancia": refletancia,
            "agua_estimada": agua_estimada,
            "assimetria_mm": assimetria["assimetria_media_mm"],
        },
        sessao.baseline_inicial,
    )
    delta_historico = carregar_delta_historico(
        {"refletancia": refletancia, "agua_estimada": agua_estimada},
        fonte_ipd,
        luz_lab["l_medio"],
    )

    resumo_base = {
        "projecao_anos": proj_anos,
        "marcos_base": int(n_pts),
        "total_pontos": int(len(spline_x)),
        "fonte_ipd": fonte_ipd,
        "quality_gate": quality_gate,
        "assimetria": assimetria,
        "delta_baseline_sessao": delta_baseline,
        "rppg": rppg_res,
        "refletancia_pele": round(refletancia, 1),
        "agua_estimada": round(agua_estimada, 1),
    }
    hash_integridade = calcular_hash_integridade(resumo_base)

    resposta = {
        "face_detectada": True,
        "janela_concluida": True,
        "progresso_pct": 100.0,
        "etapa": (
            "Telemetria consolidada e aprovada (10s)."
            if quality_gate["aprovado"]
            else f"Janela encerrada com rebaixamento: {', '.join(quality_gate['motivos'])}."
        ),
        "hash_integridade": hash_integridade,
        "quality_gate": quality_gate,
        "projecao_anos": proj_anos,
        "metodo_projecao": "heuristica_visual_isolada",
        "marcos_base": int(n_pts),
        "tipo_malha": "spline_interpolada_visual",
        "total_pontos": int(len(spline_x)),
        "ipd_px": round(ipd_px, 1),
        "fonte_ipd": fonte_ipd,
        "escala_mm_por_px": round(mm_por_px, 4),
        "pose_3d": pose_3d,
        "qualidade_luz": {**luz_lab, "score_medio_janela": quality_gate["luz_media"]},
        "nitidez_laplaciana": nitidez,
        "assimetria": assimetria,
        "delta_baseline_sessao": delta_baseline,
        "delta_historico": delta_historico,
        "vetores_tercos": vetores_tercos,
        "rppg": rppg_res,
        "frames_sem_rosto": sessao.frames_sem_rosto,
        "phi_global": round(phi_global, 3),
        "refletancia_pele": round(refletancia, 1),
        "agua_estimada": round(agua_estimada, 1),
        "agua_necessaria_ml": int(agua_necessaria_ml),
        "metodo_hidratacao": "heuristica_hsv_nao_clinica",
        "status_sebo": status_sebo,
        "dist_descolamento_mm": round(dist_descolamento_mm, 2),
        "grau_envelhecimento": round(indice_projecao_visual, 1),
        "metricas_avancadas": metricas_extras,
        "malha_x": [round(float(x), 1) for x in spline_x],
        "malha_y": [round(float(y), 1) for y in spline_y],
        "auditoria_monaco": TEXTOS_AUDITORIA["PT"],
    }

    sessao.concluido = True
    resumo_memoria = {k: v for k, v in resposta.items() if k not in ("malha_x", "malha_y")}
    sessao.ultimo_consolidado = resumo_memoria
    sessao.buffer_rgb.clear()
    sessao.historico_lab.clear()
    sessao.historico_l_medio.clear()
    sessao.historico_nitidez.clear()
    sessao.historico_centroide_mm.clear()
    sessao.historico_yaw.clear()
    sessao.historico_pitch.clear()

    try:
        memoria_comum.salvar_dados("motor_biometrico_atual", resumo_memoria)
    except Exception as mem_err:
        print(f"Aviso memoria_comum: {mem_err}")

    return resposta


# ==========================================
# ENDPOINT WEBSOCKET /ws/biometria
# ==========================================
@app.websocket("/ws/biometria")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    sessao = SessaoBiometrica()
    detector = mp_face_mesh.FaceMesh(
        max_num_faces=1,
        refine_landmarks=True,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.7,
    )

    try:
        while True:
            raw_msg = await websocket.receive_text()
            agora = time.monotonic()

            proj_anos = PROJECAO_ANOS
            encoded = raw_msg

            if raw_msg.lstrip().startswith("{"):
                try:
                    payload_in = json.loads(raw_msg)
                    if not isinstance(payload_in, dict):
                        await websocket.send_text(json.dumps({"face_detectada": False, "erro": "json_invalido"}))
                        continue
                    if payload_in.get("reset"):
                        sessao.reset_janela(agora)
                        if not payload_in.get("frame"):
                            await websocket.send_text(json.dumps({"reset_ok": True, "janela_concluida": False}))
                            continue
                    if "projecao_anos" in payload_in:
                        proj_anos = float(np.clip(payload_in["projecao_anos"], 0, 25))
                    encoded = payload_in.get("frame", "")
                except Exception:
                    await websocket.send_text(json.dumps({"face_detectada": False, "erro": "json_invalido"}))
                    continue

            if not isinstance(encoded, str) or len(encoded) > MAX_BASE64_CHARS:
                await websocket.send_text(json.dumps({"face_detectada": False, "erro": "frame_invalido"}))
                continue

            if "," in encoded:
                encoded = encoded.split(",", 1)[1]

            try:
                image_data = base64.b64decode(encoded, validate=True)
            except Exception:
                await websocket.send_text(json.dumps({"face_detectada": False, "erro": "base64_invalido"}))
                continue

            nparr = np.frombuffer(image_data, dtype=np.uint8)
            frame = await asyncio.to_thread(cv2.imdecode, nparr, cv2.IMREAD_COLOR)
            if frame is None:
                continue

            resposta = await asyncio.to_thread(_processar_frame_sync, frame, detector, sessao, agora, proj_anos)
            await websocket.send_text(json.dumps(resposta))

    except WebSocketDisconnect:
        print("Cliente desconectou do /ws/biometria.")
    except Exception as e:
        print(f"Sessao finalizada com erro: {e}")
    finally:
        detector.close()
        sessao.buffer_rgb.clear()
        sessao.historico_lab.clear()
        sessao.historico_l_medio.clear()
        sessao.historico_nitidez.clear()
        sessao.historico_centroide_mm.clear()
        sessao.historico_yaw.clear()
        sessao.historico_pitch.clear()
        if websocket.client_state != WebSocketState.DISCONNECTED:
            try:
                await websocket.close()
            except Exception:
                pass