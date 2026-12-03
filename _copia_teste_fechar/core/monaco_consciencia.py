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
import json
import time

# --- CORRECAO DE CAMINHO ---
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from core.camera_hub import instancia_camera
from core.memoria_comum import instancia_memoria as memoria

class MonacoConsciencia:
    def __init__(self, arquivo_memoria="memoria_historica.json"):
        self.arquivo = arquivo_memoria
        print("[CONSCIENCIA] Motor de memoria persistente ativado.")

    def processar(self, nome_cliente="Cliente Padrao"):
        """Busca o frame atual e registra a consciencia para o cliente informado."""
        print(f"[CONSCIENCIA] Analisando estado atual para: {nome_cliente}...")
        
        frame = instancia_camera.get_frame()
        if frame is not None:
            self.aprender_com_sucesso(
                nome_cliente=nome_cliente,
                dados="Assessment visual capturado via sistema central",
                protocolo="CAPTURA_VIVA_2026",
                nivel="AVANCADO"
            )
            return True
        else:
            print("[CONSCIENCIA] ERRO: Camera nao disponivel.")
            return False

    def aprender_com_sucesso(self, nome_cliente, dados, protocolo, nivel):
        """Salva no historico e tambem na memoria_comum para o Monaco Plan ler."""
        historico = {"registros": []}
        if os.path.exists(self.arquivo):
            try:
                with open(self.arquivo, "r", encoding="utf-8") as f:
                    historico = json.load(f)
            except: pass
        
        novo_registro = {
            "cliente": nome_cliente,
            "timestamp": time.strftime("%d/%m/%Y %H:%M:%S"),
            "dados": dados,
            "protocolo": protocolo,
            "nivel": nivel
        }
        historico["registros"].append(novo_registro)
        with open(self.arquivo, "w", encoding="utf-8") as f:
            json.dump(historico, f, indent=4, ensure_ascii=False)
        
        memoria.salvar_dados("consciencia", {"status": "captura_realizada", "ultimo_registro": novo_registro})
        
        print(f"[CONSCIENCIA] {nome_cliente} registrado na memoria historica e comum.")
        return True

# --- PONTE DE INTEGRACAO ---
motor_consciencia = MonacoConsciencia()

def rodar(nome_cliente="Cliente Padrao"):
    return motor_consciencia.processar(nome_cliente)

def iniciar(nome_cliente="Cliente Padrao"):
    return rodar(nome_cliente)