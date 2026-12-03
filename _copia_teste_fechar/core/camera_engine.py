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
import cv2
import mediapipe as mp
import math
import time

class CameraEngine:
    def __init__(self):
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(refine_landmarks=True)
        self.t_inicio = time.time()
        
        # CORES (BGR)
        self.COR_BASE_CANAVIAL = (50, 255, 100)
        self.COR_LASER_ELETRICO = (255, 255, 0)

    def processar_frame(self, frame):
        frame = cv2.flip(frame, 1)
        h, w, _ = frame.shape
        t = (time.time() - self.t_inicio) * 3.5 
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(rgb_frame)

        if results.multi_face_landmarks:
            for face_landmarks in results.multi_face_landmarks:
                centro_x = 0.5 + 0.4 * math.sin(t * 0.9)
                centro_y = 0.5 + 0.4 * math.cos(t * 1.3)

                for lm in face_landmarks.landmark:
                    px, py = int(lm.x * w), int(lm.y * h)
                    dist = math.sqrt((lm.x - centro_x)**2 + (lm.y - centro_y)**2)
                    if dist < 0.18: 
                        cv2.circle(frame, (px, py), 2, self.COR_LASER_ELETRICO, -1, cv2.LINE_AA)
                    else:
                        cv2.circle(frame, (px, py), 1, self.COR_BASE_CANAVIAL, -1, cv2.LINE_AA)
        return frame

# --- FUNCAO DE TESTE E AUTONOMIA ---
if __name__ == "__main__":
    print("Iniciando modo de teste: Camera Engine...")
    cap = cv2.VideoCapture(0)
    engine = CameraEngine()
    
    while True:
        ret, frame = cap.read()
        if not ret: break
        
        frame = engine.processar_frame(frame)
        cv2.imshow("TESTE DE ENGINE: TTC ELITE", frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
            
    cap.release()
    cv2.destroyAllWindows()