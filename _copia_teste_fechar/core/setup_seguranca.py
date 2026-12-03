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
import shutil

# O caminho exato onde o arquivo esta agora
ARQUIVO_ORIGEM = os.path.join("security", "seguranca_audit.db")
PASTA_DESTINO = "C:/TTC_SECURE_STORAGE"
DESTINO_FINAL = os.path.join(PASTA_DESTINO, "seguranca_audit.db")

def mover_agora():
    if not os.path.exists(ARQUIVO_ORIGEM):
        print(f"ERRO: Nao encontrei o arquivo em: {os.path.abspath(ARQUIVO_ORIGEM)}")
        return

    if not os.path.exists(PASTA_DESTINO):
        os.makedirs(PASTA_DESTINO)
    
    shutil.move(ARQUIVO_ORIGEM, DESTINO_FINAL)
    
    # Cria o arquivo de configuracao
    with open("db_config.py", "w") as f:
        f.write(f"PATH_DB = '{DESTINO_FINAL.replace(chr(92), '/')}'")
    
    print(f"SUCESSO! O banco foi movido para: {DESTINO_FINAL}")

if __name__ == "__main__":
    mover_agora()