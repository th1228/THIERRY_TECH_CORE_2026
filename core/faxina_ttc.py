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

# Extensoes e pastas mapeadas para a faxina do ecossistema
EXTENSOES_ALVO = ['.log', '.tmp', '.bak']
PASTAS_ALVO = ['__pycache__', 'temp_reports', 'logs_antigos']

def varrer_e_limpar(diretorio_raiz, executar_remocao=True):
    arquivos_para_apagar = []
    pastas_para_apagar = []

    print(f"[*] Varredura iniciada em: {diretorio_raiz}\n")

    for root, dirs, files in os.walk(diretorio_raiz, topdown=False):
        # Identificar pastas indesejadas (como __pycache__)
        for d in dirs:
            if d in PASTAS_ALVO:
                caminho_pasta = os.path.join(root, d)
                pastas_para_apagar.append(caminho_pasta)

        # Identificar arquivos temporarios ou relatorios antigos por extensao
        for f in files:
            if any(f.endswith(ext) for ext in EXTENSOES_ALVO):
                caminho_arquivo = os.path.join(root, f)
                arquivos_para_apagar.append(caminho_arquivo)

    # Exibe o report do que foi localizado
    print("--- ITENS ENCONTRADOS PARA REMOCAO ---")
    print(f"Total de arquivos identificados: {len(arquivos_para_apagar)}")
    for arq in arquivos_para_apagar:
        print(f"  [ARQUIVO] {arq}")

    print(f"\nTotal de pastas identificadas: {len(pastas_para_apagar)}")
    for pas in pastas_para_apagar:
        print(f"  [PASTA] {pas}")
    print("--------------------------------------\n")

    if executar_remocao:
        print("[!] Executando limpeza definitiva...")
        for arq in arquivos_para_apagar:
            try:
                os.remove(arq)
            except Exception as e:
                print(f"Erro ao apagar arquivo {arq}: {e}")

        for pas in pastas_para_apagar:
            try:
                shutil.rmtree(pas)
            except Exception as e:
                print(f"Erro ao apagar pasta {pas}: {e}")
        print("[✓] Faxina concluida com sucesso! Projeto limpo e pronto para compactar.")
    else:
        print("[i] Modo de simulacao (Dry Run). Nenhum arquivo foi apagado.")

if __name__ == "__main__":
    diretorio_atual = os.path.dirname(os.path.abspath(__file__))
    
    # Ja configurado para True para limpar de vez os relatorios e logs
    executar_remocao = True 
    
    varrer_e_limpar(diretorio_atual, executar_remocao=executar_remocao)