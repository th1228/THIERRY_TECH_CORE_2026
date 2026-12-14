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

# -*- coding: utf-8 -*-
import sys
import os
import cv2
import numpy as np

# --- CORRECAO DE CAMINHO E CONEXAO ESTRUTURAL ---
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.append(ROOT_DIR)

try:
    from memoria_comum import instancia_memoria as memoria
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
# -----------------------------------------------

def calcular_vitalidade_completa(hidrofobia, espessura, dermatite_risco, tipo_reflexo):
    peso_reflexo = {"BRILHOSO": 10, "TRANSLUCIDO": 5, "OPACO": 2}
    score = (hidrofobia * 0.3) + (espessura * 0.2) + (peso_reflexo[tipo_reflexo] * 0.3) + (10 if dermatite_risco == "BAIXA" else 3) * 0.2
    return round(max(1, min(10, score / 10)), 1)

def processar(frame=None):
    if frame is None: 
        return frame
    
    # Area de analysis centralizada
    roi = frame[50:200, 200:400] 
    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    
    # 1. Analysis de Density (Strands por cm²)
    edges = cv2.Canny(gray, 50, 150)
    contagem_fios = cv2.countNonZero(edges)
    densidade_fios = contagem_fios / 100  # Estimativa de strands/cm² na area
    espessura_media = np.mean(edges) / 10.0 
    
    # 2. Deteccao de Alopecia (Areas Lisas)
    media_brilho = np.mean(gray)
    risco_alopecia = "ALERTA: POSSIVEL ALOPECIA" if (densidade_fios < 5 and media_brilho > 150) else "SAUDAVEL"
    
    # Classificacao de Reflexo
    if media_brilho > 180: tipo_reflexo = "BRILHOSO"
    elif media_brilho > 100: tipo_reflexo = "TRANSLUCIDO"
    else: tipo_reflexo = "OPACO"
    
    nivel_hidrofobia = media_brilho / 25.5
    tendencia_dermatite = "BAIXA" if np.std(gray) > 30 else "ALTA"
    
    vitalidade = calcular_vitalidade_completa(nivel_hidrofobia, espessura_media, tendencia_dermatite, tipo_reflexo)
    
    dados_cabelo = {
        "VITALIDADE_SCORE": vitalidade,
        "DENSIDADE_CM2": round(densidade_fios, 1),
        "RISCO_ALOPECIA": risco_alopecia,
        "REFLEXO": tipo_reflexo,
        "SAUDE_COURO": tendencia_dermatite
    }
    
    # Gravacao segura no sistema de memoria 🧠
    try:
        if hasattr(memoria, 'salvar_dados'):
            memoria.salvar_dados("CABELO_DIAGNOSTICO", dados_cabelo)
        elif hasattr(memoria, 'registrar'):
            memoria.registrar("CABELO_DIAGNOSTICO", dados_cabelo)
    except Exception:
        pass
    
    # Feedback Visual High-End
    cor_alerta = (0, 0, 255) if risco_alopecia != "SAUDAVEL" else (0, 255, 0)
    
    cv2.putText(frame, f"VITALIDADE: {vitalidade}/10", (50, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    cv2.putText(frame, f"DENSITY: {dados_cabelo['DENSIDADE_CM2']} strands/cm2", (50, 110), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
    cv2.putText(frame, f"STATUS: {risco_alopecia}", (50, 140), cv2.FONT_HERSHEY_SIMPLEX, 0.6, cor_alerta, 2)
    
    return frame

if __name__ == "__main__":
    print("Modulo analise_cabelo integrado com sucesso.")