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
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import os
import shutil

def organizar_definitivamente():
    # Define os destinos
    categorias = {
        'UI': ['.py'], # Vamos ajustar isso no proximo passo para separar o resto
        'CORE_LOGIC': ['biometria', 'scanner', 'analysis', 'engine', 'motor', 'seguranca'],
        'STORAGE_DATA': ['.db', '.json', '.sqbpro', '.txt'],
        'LAUDOS_DOCS': ['.pdf', 'Dossie', 'REPORT', 'laudo'],
        'ASSETS_MEDIA': ['.jpg', '.png', '.wav']
    }
    
    for pasta in categorias.keys():
        os.makedirs(pasta, exist_ok=True)

    for arquivo in os.listdir("."):
        if arquivo in ["limpeza_profissional.py", "gui_main.py", "organizador_sistema.py", ".git", "__pycache__"] or os.path.isdir(arquivo):
            continue

        movido = False
        # Regra especial: Mover arquivos por categoria
        for pasta, extensao_ou_nome in categorias.items():
            if any(ext in arquivo.lower() for ext in extensao_ou_nome):
                shutil.move(arquivo, os.path.join(pasta, arquivo))
                print(f"[ORGANIZANDO] {arquivo} -> {pasta}/")
                movido = True
                break
        
        if not movido:
            print(f"[IGNORADO] {arquivo}")

if __name__ == "__main__":
    organizar_definitivamente()