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
import subprocess
import sys
from pathlib import Path

DEPENDENCIAS = [
    "fastapi", 
    "uvicorn", 
    "pydantic", 
    "opencv-python", 
    "pillow", 
    "numpy", 
    "reportlab", 
    "pymupdf", 
    "cryptography", 
    "weasyprint"
]

def verificar_e_instalar():
    print("[TCC] A verificar integridade do ambiente...")
    for pacote in DEPENDENCIAS:
        nome_import = pacote.replace("-python", "").replace("pymupdf", "fitz")
        try:
            __import__(nome_import)
        except ImportError:
            print(f"[TCC] A instalar dependencia em falta: {pacote}")
            subprocess.check_call([sys.executable, "-m", "pip", "install", pacote])
    print("[TCC] Ambiente verificado com sucesso.")

if __name__ == "__main__":
    verificar_e_instalar()
    caminho_main = Path(__file__).resolve().parent / "main.py"
    if caminho_main.exists():
        print(f"[TCC] A iniciar o orquestrador principal na porta 801...")
        subprocess.run([sys.executable, str(caminho_main)])
    else:
        print("[ERRO] O ficheiro 'main.py' nao foi encontrado na pasta.")