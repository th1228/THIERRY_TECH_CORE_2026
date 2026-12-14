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

import sys, os

import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# -*- coding: utf-8 -*-
import datetime
import os

# --- Configuracoes de Limiar ---
LIMIAR_EMG = 500  
LIMIAR_VFC = 60   

def registrar_log(estado, fase):
    """Registra a acao na pasta raiz do projeto para auditoria centralizada."""
    caminho_log = os.path.join(os.path.dirname(__file__), "..", "protocolo_monaco_log.txt")
    
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    mensagem = f"{timestamp} | Estado: {estado} | Acao: {fase}\n"
    
    with open(caminho_log, "a") as f:
        f.write(mensagem)
    print(f"[LOG MONACO]: {mensagem.strip()}")

def processar_protocolo(emg_valor, vfc_valor, refletancia_ok):
    """Motor de decisao do Protocolo Monaco com conversao de tipos blindada."""
    try:
        # Protocol preventivo para valores nulos ou vazios
        emg_str = str(emg_valor) if emg_valor is not None else "0"
        vfc_str = str(vfc_valor) if vfc_valor is not None else "0"

        # Extrai apenas os digitos com seguranca
        digitos_emg = ''.join(filter(str.isdigit, emg_str))
        digitos_vfc = ''.join(filter(str.isdigit, vfc_str))

        emg_int = int(digitos_emg) if digitos_emg else 0
        vfc_int = int(digitos_vfc) if digitos_vfc else 0
        
        # Logica de decisao
        if emg_int > LIMIAR_EMG and vfc_int < LIMIAR_VFC:
            estado = "Simpatico"
            fase = "Fase 1: Detox Seletivo (Senoliticos/Calma)"
            registrar_log(estado, fase)
            return fase
            
        elif emg_int < LIMIAR_EMG and vfc_int > LIMIAR_VFC and refletancia_ok:
            estado = "Parassimpatico"
            fase = "Fase 2: Regeneracao (Autologos/Exossomos)"
            registrar_log(estado, fase)
            return fase
        
        else:
            return "Estado Neutro - Monitorando..."
            
    except Exception as e:
        print(f"[ERRO NO PROTOCOLO] Falha ao processar: {e}")
        return "Erro de Processamento"