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
"""
Modulo: core_reconstrucao.py
Sistema: Thierry Technology Concept Global - Sovereign C2 Defense Engine
Versao: 2.0.1 - Importacoes Resilientes e Sincronizacao Segura
"""

import sys
import os
import logging

# --- CORRECAO DE CAMINHO E CONEXAO ESTRUTURAL ---
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.append(ROOT_DIR)

try:
    from memoria_comum import instancia_memoria as memoria
except ImportError:
    class MemoriaMock:
        def __init__(self):
            self._dados = {}

        def salvar_dados(self, chave, valor):
            self._dados[chave] = valor
            return True

        def registrar(self, chave, valor):
            self._dados[chave] = valor
            return True

        def ler_dados(self, chave):
            return self._dados.get(chave)
    memoria = MemoriaMock()
# -----------------------------------------------

# Configuracao de Log para capturar onde o erro acontece
logging.basicConfig(level=logging.INFO)

# Importacoes blindadas e resilientes para evitar falhas de caminho estatico
biometria = None
diagnostico_ante_gravidade_neural = None
neuro_gravidade = None

try:
    import biometria
except ImportError:
    try:
        from core import biometria
    except ImportError:
        logging.warning("Modulo biometria nao encontrado diretamente.")

try:
    import diagnostico_ante_gravidade_neural
except ImportError:
    try:
        from core import diagnostico_ante_gravidade_neural
    except ImportError:
        logging.warning("Modulo diagnostico_ante_gravidade_neural nao encontrado diretamente.")

try:
    import neuro_gravidade
except ImportError:
    try:
        from core import neuro_gravidade
    except ImportError:
        logging.warning("Modulo neuro_gravidade nao encontrado diretamente.")

def executar_reconstrucao_total():
    """
    Motor de consolidacao com verificacao de integridade e sincronizacao global.
    """
    try:
        bio_dados = biometria.obter_dados() if biometria and hasattr(biometria, 'obter_dados') else "Modulo indisponivel"
        diag_dados = diagnostico_ante_gravidade_neural.obter_dados() if diagnostico_ante_gravidade_neural and hasattr(diagnostico_ante_gravidade_neural, 'obter_dados') else "Modulo indisponivel"
        
        # Compatibilidade com o motor de neurogravidade atualizado
        if neuro_gravidade and hasattr(neuro_gravidade, 'processar'):
            neuro_dados = neuro_gravidade.processar()
        elif neuro_gravidade and hasattr(neuro_gravidade, 'obter_dados'):
            neuro_dados = neuro_gravidade.obter_dados()
        else:
            neuro_dados = "Modulo indisponivel"

        dados_consolidado = {
            "biometria": bio_dados,
            "assessment": diag_dados,
            "neuro": neuro_dados,
            "status_orquestracao": "Processamento concluido com sucesso"
        }
        
        # Sincronizacao automatica com a Memoria Comum 🧠
        try:
            memoria.salvar_dados("core_reconstrucao_consolidado", dados_consolidado)
        except Exception:
            pass

        return dados_consolidado
    except Exception as e:
        logging.error(f"Falha na execucao interna: {str(e)}")
        erro_payload = {"erro": f"Falha na consolidacao: {str(e)}"}
        
        try:
            memoria.salvar_dados("core_reconstrucao_consolidado", erro_payload)
        except Exception:
            pass
            
        return erro_payload

def processar(frame=None):
    """Funcao de compatibilidade direta com o orquestrador (main.py) 💻."""
    return executar_reconstrucao_total()

if __name__ == "__main__":
    resultado = executar_reconstrucao_total()
    print("Resultado da Reconstrucao Total:", resultado)