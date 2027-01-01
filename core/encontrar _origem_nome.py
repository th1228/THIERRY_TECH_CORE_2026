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
import os
from pathlib import Path

# Termo exato que aparece na imagem impressa no PDF
TERMO_ALVO = "thiêrry"

def varrer_sistema():
    diretorio_raiz = Path(__file__).resolve().parent
    print(f"[🔍 FORENSE TCC] A procurar pelo termo exato '{TERMO_ALVO}' a partir de: {diretorio_raiz}\n")
    
    arquivos_encontrados = 0
    pastas_ignoradas = ['.git', '__pycache__', 'venv', 'env', 'pdfs_finais', 'monaco_security_vault']
    
    for caminho_arquivo in diretorio_raiz.glob("**/*"):
        if any(p in caminho_arquivo.parts for p in pastas_ignoradas):
            continue
            
        if caminho_arquivo.is_file():
            try:
                with open(caminho_arquivo, "r", encoding="utf-8", errors="ignore") as f:
                    conteudo = f.read()
                    
                if TERMO_ALVO in conteudo.lower():
                    arquivos_encontrados += 1
                    print(f"🎯 [ENCONTRADO] Ficheiro: {caminho_arquivo.relative_to(diretorio_raiz)}")
                    
                    with open(caminho_arquivo, "r", encoding="utf-8", errors="ignore") as f:
                        for num_linha, linha in enumerate(f, 1):
                            if TERMO_ALVO in linha.lower():
                                print(f"   -> Linha {num_linha}: {linha.strip()[:120]}")
                    print("-" * 50)
                    
            except (OSError, UnicodeError):
                continue
                
    print(f"\n[🏁 FIM] Varredura concluida. Total de ficheiros contendo '{TERMO_ALVO}': {arquivos_encontrados}")

if __name__ == "__main__":
    varrer_sistema()
