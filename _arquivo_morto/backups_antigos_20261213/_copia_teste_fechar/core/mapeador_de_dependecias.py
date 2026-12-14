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
import re

def mapear_importacoes():
    dependencias = {}
    
    # Lista todos os .py
    arquivos = [f for f in os.listdir('.') if f.endswith('.py')]
    # Adiciona tambem os da pasta core se existirem
    if os.path.exists('core'):
        for f in os.listdir('core'):
            if f.endswith('.py'):
                arquivos.append(os.path.join('core', f))

    for arquivo in arquivos:
        try:
            with open(arquivo, 'r', encoding='utf-8', errors='ignore') as f:
                conteudo = f.read()
                # Procura por linhas "import X" ou "from X import Y"
                imports = re.findall(r'from\s+([\w\.]+)\s+import|import\s+([\w\.]+)', conteudo)
                # Limpa os resultados
                lista_imports = [i[0] or i[1] for i in imports]
                dependencias[arquivo] = [imp.split('.')[0] for imp in lista_imports if imp]
        except:
            continue

    print(f"{'ARQUIVO (QUEM CHAMA)':<35} | {'IMPORTA (O QUE PRECISA)'}")
    print("-" * 80)
    for arq, deps in dependencias.items():
        if deps:
            print(f"{arq:<35} | {', '.join(set(deps))}")

if __name__ == "__main__":
    mapear_importacoes()