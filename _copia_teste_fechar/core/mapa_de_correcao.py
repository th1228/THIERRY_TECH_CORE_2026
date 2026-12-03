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

# -*- coding: utf-8 -*-
import os

def gerar_mapa():
    print("--- GERANDO MAPA DE CONEXAO E CORRECAO ---")
    raiz = os.getcwd()
    
    # Estrutura esperada pelo sistema
    arquivos_esperados = {
        "scanner.py": "core/scanner.py",
        "main.py": "main.py",
        "run_all.py": "run_all.py"
    }

    print(f"\n[DIRETORIO ATUAL]: {raiz}")
    print("-" * 50)

    # Varredura Real
    for nome, local_correto in arquivos_esperados.items():
        encontrado = False
        for root, dirs, files in os.walk(raiz):
            if nome in files:
                caminho_atual = os.path.join(root, nome)
                encontrado = True
                if caminho_atual.replace(raiz + os.sep, "").replace("\\", "/") == local_correto:
                    print(f"[OK] {nome} esta no lugar certo: {local_correto}")
                else:
                    print(f"[ERRO DE LOCAL] {nome} esta em: {caminho_atual.replace(raiz, '')}")
                    print(f"    -> ACAO: Mova este arquivo para: {local_correto}")
        
        if not encontrado:
            print(f"[CRITICO] {nome} NAO foi encontrado em lugar nenhum do projeto.")

    print("\n--- RESUMO DE ACOES ---")
    print("1. Se apareceu [ERRO DE LOCAL], mova o arquivo conforme a indicacao.")
    print("2. Apos mover, apague os arquivos 'tempCodeRunnerFile.py' que aparecerem.")
    input("\nPressione Enter para sair...")

if __name__ == "__main__":
    gerar_mapa()