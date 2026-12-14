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

# Linha de correcao oficial
LINHA_CORRECAO = "import sys, os\nsys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))"

def aplicar_correcao_definitiva():
    # Caminho base do projeto
    base_dir = os.getcwd()
    
    for root, dirs, files in os.walk(base_dir):
        for file in files:
            if file.endswith(".py"):
                file_path = os.path.join(root, file)
                
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        conteudo = f.read()
                    
                    # Remove correcoes antigas se existirem para evitar poluicao
                    novo_conteudo = conteudo.replace("import sys, os\nsys.path.append(os.path.dirname(os.path.abspath(__file__))))", "")
                    
                    # Adiciona a correcao correta se nao estiver la
                    if "sys.path.append" not in novo_conteudo:
                        with open(file_path, 'w', encoding='utf-8') as f:
                            f.write(LINHA_CORRECAO + "\n\n" + novo_conteudo.lstrip())
                            print(f"[BLINDADO] {file}")
                    else:
                        print(f"[OK] Ja integrado: {file}")
                        
                except (OSError, UnicodeError) as e:
                    print(f"[ERRO] Falha ao processar {file}: {e}")

if __name__ == "__main__":
    aplicar_correcao_definitiva()
    print("\n--- SISTEMA INTEGRADO COM SUCESSO. DORMIR! ---")
