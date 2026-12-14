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

# Lista dos arquivos que o auditor nao encontrou
arquivos_faltantes = [
    "dashboard_global.py", "generator.py", "gerador_faturamento.py", 
    "gerenciador_global.py", "motor_biometrico.py", "processador_inteligente.py", 
    "sentinela_fisio.py", "autodestruicao.py", "interface_layout.py"
]

correcao = "import sys, os\nsys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))\n\n"

# Este script vai procurar em todas as subpastas
for raiz, pastas, arquivos in os.walk("."):
    for nome_arquivo in arquivos:
        if nome_arquivo in arquivos_faltantes:
            caminho_completo = os.path.join(raiz, nome_arquivo)
            with open(caminho_completo, 'r+', encoding='utf-8') as f:
                conteudo = f.read()
                if "sys.path.append" not in conteudo:
                    f.seek(0, 0)
                    f.write(correcao + conteudo)
                    print(f"[SUCESSO] Corrigido em: {caminho_completo}")
                else:
                    print(f"[OK] Ja estava corrigido: {caminho_completo}")

print("\n--- Varredura e correcao profunda concluidas. Pode dormir! ---")