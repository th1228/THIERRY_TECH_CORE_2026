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
import threading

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

class CameraHub:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(CameraHub, cls).__new__(cls)
                # Abre a camera apenas UMA vez para o sistema todo
                cls._instance.cap = cv2.VideoCapture(0, cv2.CAP_ANY)
                
                # Configuracoes de alta performance
                cls._instance.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
                cls._instance.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
                cls._instance.cap.set(cv2.CAP_PROP_FPS, 60)
                
                status_camera = cls._instance.cap.isOpened()
                print(f"[HARDWARE] Camera inicializada pelo CameraHub. Status: {status_camera}")
                
                # Sincronizacao automatica com a Memoria Comum 🧠
                try:
                    memoria.salvar_dados("camera_hub_status", {"aberta": status_camera})
                except Exception:
                    pass
                    
        return cls._instance

    def get_frame(self):
        # Retorna o frame atual da camera
        if self.cap and self.cap.isOpened():
            ret, frame = self.cap.read()
            return frame if ret else None
        return None

    def release(self):
        # Apenas fecha se realmente precisar desligar tudo
        if self.cap and self.cap.isOpened():
            self.cap.release()
            print("[HARDWARE] Camera liberada.")
            try:
                memoria.salvar_dados("camera_hub_status", {"aberta": False})
            except Exception:
                pass

# Instancia global ajustada para o padrao esperado pelo ecossistema
instancia_camera = CameraHub()

def processar(frame=None):
    """Funcao de compatibilidade direta com o orquestrador (main.py) 💻."""
    f = instancia_camera.get_frame()
    return {"status": "Frame capturado" if f is not None else "Falha na captura", "frame_disponivel": f is not None}

if __name__ == "__main__":
    frame_teste = instancia_camera.get_frame()
    print("Teste de frame obtido:", frame_teste is not None)