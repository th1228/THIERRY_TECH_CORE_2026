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
import sys
import os

# Configuracao de caminhos para encontrar os modulos
raiz = os.path.dirname(os.path.abspath(__file__))
sys.path.append(raiz)
sys.path.append(os.path.join(raiz, 'core'))

# Importa os modulos principais
from security import blindagem
from auditoria_profunda import auditar_imports

def menu_principal():
    while True:
        print("\n--- PAINEL DE CONTROLE THIERRY TECH CORE 2026 ---")
        print("1. Iniciar Scanner Biometrico (Protegido)")
        print("2. Ativar Blindagem Manual")
        print("3. Executar Auditoria Profunda")
        print("4. Sair")
        
        escolha = input("Escolha uma opcao: ")
        
        try:
            if escolha == "1":
                print("\n[SISTEMA] Preparando captura...")
                # A blindagem ja ativa todos os outros modulos (Portaria, Detector, Honeypot)
                frame_seguro = blindagem.rodar("FRAME_CAPTURA_BIOMETRICA")
                
                from core.scanner import ScannerCamera
                ScannerCamera().processar(frame_seguro)
                
            elif escolha == "2":
                # Ativa manualmente todas as camadas de seguranca
                blindagem.ativar_protecao()
                
            elif escolha == "3":
                # Executa a sua auditoria de imports
                auditar_imports()
                
            elif escolha == "4":
                print("Encerrando sistema... Ate logo!")
                break
                
            else:
                print("Opcao invalida, tente novamente.")
                
        except Exception as e:
            print(f"\n[ERRO DURANTE EXECUCAO]: {e}")

if __name__ == "__main__":
    menu_principal()