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
import re

def mapear_toda_hierarquia():
    print(f"{'ARQUIVO':<40} | {'CHAMA (IMPORTACOES)'}")
    print("-" * 100)
    
    # Percorre todas as pastas recursivamente
    for raiz, pastas, arquivos in os.walk('.'):
        for arquivo in arquivos:
            if arquivo.endswith('.py'):
                caminho = os.path.join(raiz, arquivo)
                
                with open(caminho, 'r', encoding='utf-8', errors='ignore') as f:
                    conteudo = f.read()
                    # Procura por 'from X import' ou 'import X'
                    imports = re.findall(r'(?:from|import)\s+([\w\.]+)', conteudo)
                    
                    # Filtra apenas o que parece ser um modulo interno seu (nao bibliotecas padrao)
                    # Consideramos interno se nao for algo obvio do sistema (tipo os, sys, cv2, json)
                    padroes_internos = ['core', 'motores', 'security', 'monaco', 'motor', 'db', 'interface']
                    conexoes = [i for i in imports if any(p in i for p in padroes_internos)]
                    
                    if conexoes:
                        print(f"{caminho:<40} | {', '.join(set(conexoes))}")

if __name__ == "__main__":
    mapear_toda_hierarquia()