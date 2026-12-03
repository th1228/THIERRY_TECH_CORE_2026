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
from datetime import datetime

caminho_base = r"C:\projetos python" 
print(f"Varredura profunda iniciada (filtrando a partir de 2026): {caminho_base}\nAguarde...")

arquivo_mais_antigo = None
menor_tempo = float('inf')
total_verificados = 0

for raiz, diretorios, arquivos in os.walk(caminho_base):
    # Ignora pastas de sistema desnecessarias
    if any(p in raiz for p in ['.git', '__pycache__', 'venv', 'node_modules']):
        continue
        
    for arquivo in arquivos:
        caminho_completo = os.path.join(raiz, arquivo)
        try:
            tempo_criacao = os.path.getctime(caminho_completo)
            tempo_mod = os.path.getmtime(caminho_completo)
            tempo_real = min(tempo_criacao, tempo_mod)
            
            data_arquivo = datetime.fromtimestamp(tempo_real)
            
            # Filtra estritamente para o ano de 2026 em diante
            if data_arquivo.year >= 2026:
                total_verificados += 1
                if tempo_real < menor_tempo:
                    menor_tempo = tempo_real
                    arquivo_mais_antigo = caminho_completo
        except (OSError, ValueError, OverflowError):
            pass

print(f"\n--- RESULTADO DA VARREDURA (2026) ---")
print(f"Total de arquivos analisados em 2026: {total_verificados}")

if arquivo_mais_antigo:
    data_encontrada = datetime.fromtimestamp(menor_tempo)
    print(f"Arquivo mais antigo deste ano encontrado:")
    print(f"-> {arquivo_mais_antigo}")
    print(f"-> Data: {data_encontrada.strftime('%d/%m/%Y as %H:%M:%S')}")
else:
    print("Nenhum arquivo encontrado para o ano de 2026.")
