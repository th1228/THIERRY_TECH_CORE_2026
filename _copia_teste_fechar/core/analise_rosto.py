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
import mediapipe as mp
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

mp_face = mp.solutions.face_mesh
face_mesh = mp_face.FaceMesh(refine_landmarks=True, min_detection_confidence=0.7)
mp_drawing = mp.solutions.drawing_utils

# Visual: Azul Ciano Neon (Pontos apenas, sem malha)
cyan_spec = mp_drawing.DrawingSpec(color=(255, 255, 0), thickness=1, circle_radius=1)

def classificar_formato(lm):
    # Largura (pontas da mandibula/tempora) e Altura (topo ao queixo)
    largura = abs(lm[234].x - lm[454].x)
    altura = abs(lm[10].y - lm[152].y)
    proporcao = altura / (largura + 1e-6)
    
    if proporcao < 1.1: return "QUADRADO"
    if proporcao < 1.25: return "QUADRADO"
    if proporcao > 1.5: return "ALONGADO"
    return "OVAL"

def processar(frame=None):
    """Funcao de compatibilidade direta com o orquestrador (main.py) 💻."""
    if frame is None:
        return {"status": "Frame nao fornecido"}

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = face_mesh.process(rgb)
    
    if results.multi_face_landmarks:
        for face_landmarks in results.multi_face_landmarks:
            # DESENHA APENAS OS PONTOS (Sem conexoes/malha)
            mp_drawing.draw_landmarks(
                image=frame,
                landmark_list=face_landmarks,
                connections=None,  
                landmark_drawing_spec=cyan_spec)

        lm = results.multi_face_landmarks[0].landmark
        formato = classificar_formato(lm)
        proporcao_val = round(abs(lm[10].y - lm[152].y) / abs(lm[234].x - lm[454].x), 2)
        
        status_rosto = {"FORMATO": formato, "PROPORCAO": proporcao_val}
        
        # Sincronizacao segura com a Memoria Comum 🧠
        try:
            if hasattr(memoria, 'salvar_dados'):
                memoria.salvar_dados("ROSTO_STATUS", status_rosto)
            elif hasattr(memoria, 'registrar'):
                memoria.registrar("ROSTO_STATUS", status_rosto)
        except Exception:
            pass
        
        # Texto Neon Ciano 👁️
        cv2.putText(frame, f"TIPO: {formato}", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)

    return frame

if __name__ == "__main__":
    print("Modulo analise_rosto inicializado com sucesso.")