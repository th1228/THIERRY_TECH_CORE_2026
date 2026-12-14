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

# Termos que estamos cacando no codigo
TERMOS_BUSCA = ["300000", "300.000", "stripe", "buy.stripe.com", "unit_amount"]

def varrer_projeto():
    print(">>> Iniciando varredura no diretorio por vestigios de valores ou links do Stripe...\n")
    diretorio_atual = os.getcwd()
    
    encontrados = 0
    
    for root, dirs, files in os.walk(diretorio_atual):
        # Ignorar pastas de ambiente virtual ou git para acelerar
        if "venv" in root or ".git" in root or "__pycache__" in root:
            continue
            
        for file in files:
            if file.endswith((".py", ".html", ".json", ".txt")):
                caminho_completo = os.path.join(root, file)
                try:
                    with open(caminho_completo, "r", encoding="utf-8", errors="ignore") as f:
                        linhas = f.readlines()
                        for numero_linha, linha in enumerate(linhas, 1):
                            for termo in TERMOS_BUSCA:
                                if termo.lower() in linha.lower():
                                    print(f"[{file}] Linha {numero_linha} (Termo: '{termo}'):")
                                    print(f"   -> {linha.strip()}")
                                    encontrados += 1
                except Exception as e:
                    pass
                    
    print(f"\n>>> Varredura concluida. Total de ocorrencias encontradas: {encontrados}")

if __name__ == "__main__":
    varrer_projeto()