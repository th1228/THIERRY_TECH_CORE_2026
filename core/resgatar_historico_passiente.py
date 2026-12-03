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

import os
from pathlib import Path
from datetime import datetime

def varrer_todos_os_pdfs():
    base_dir = Path(__file__).resolve().parent
    print(f"\n==================================================")
    print(f" VARREDURA UNIVERSAL DE PDFS NO PROJETO")
    print(f"==================================================")
    
    # Procura ficheiros PDF em todas as pastas e subpastas do projeto
    pdfs = list(base_dir.rglob("*.pdf"))
    
    if pdfs:
        print(f"\n[SUCESSO] Encontrados {len(pdfs)} relatorios PDF no total:\n")
        
        # Ordenar do mais recente para o mais antigo
        pdfs_ordenados = sorted(pdfs, key=os.path.getmtime, reverse=True)
        
        for i, pdf in enumerate(pdfs_ordenados, 1):
            data_mod = datetime.fromtimestamp(pdf.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S")
            tamanho_kb = round(pdf.stat().st_size / 1024, 2)
            caminho_relativo = pdf.relative_to(base_dir)
            
            print(f"[{i}] Ficheiro: {caminho_relativo}")
            print(f"    Data/Hora: {data_mod}")
            print(f"    Tamanho: {tamanho_kb} KB")
            print(f"    ----------------------------------------------")
    else:
        print(f"\n[!] Nenhum ficheiro PDF foi encontrado nas pastas do projeto.")

if __name__ == "__main__":
    varrer_todos_os_pdfs()