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

# --- CORRECAO DE PATH PARA AUDITORIA PROFUNDA ---
# Adiciona a raiz do projeto ao path para garantir que 'core' seja encontrado
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Agora que o path esta correto, os imports funcionam sem conflito
from core.memoria_comum import instancia_memoria as memoria
from core.script_clima import obter_dados 

def rodar():
    """
    Modulo Oficial: Monaco Ambiente
    Responsavel pela leitura e formatacao dos dados climaticos e vinculacao a Memoria.
    """
    try:
        dados = obter_dados()
        
        if dados.get("status") == "sucesso":
            # Extracao dos dados
            info_ambiente = {
                "regiao": dados.get("regiao", "Desconhecido"),
                "clima": dados.get("clima_agora", "Indisponivel"),
                "data": dados.get("data_processamento", "---"),
                "hora": dados.get("hora_processamento", "---")
            }
            
            # --- INTEGRACAO COM MEMORIA COMUM ---
            # Salva no hub central para o Monaco Plan ler depois
            memoria.salvar_dados("ambiente", info_ambiente)
            
            # Feedback no terminal
            print(f"\n--- [MONACO AMBIENTE ATIVO] ---")
            for k, v in info_ambiente.items():
                print(f"{k.capitalize()}: {v}")
            print(f"Status: Dados registrados na Memoria Comum.")
            print(f"----------------------------")
            
            return f"Condicao: {info_ambiente['clima']}"
        else:
            return f"[MONACO AMBIENTE] Alerta: {dados.get('mensagem', 'Erro no sensor')}"
            
    except Exception as e:
        return f"[MONACO AMBIENTE] Erro critico no motor: {str(e)}"

def iniciar():
    """Ponte de comando para a Central."""
    return rodar()

if __name__ == "__main__":
    print(rodar())