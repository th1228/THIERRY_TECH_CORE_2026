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
import json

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

class GerenciadorGeografico:
    def __init__(self, pasta_config='config/paises', lang: str = "PT"):
        self.pasta_config = pasta_config
        self.configuracao_ativa = None

    def carregar_pais(self, codigo_iso):
        """Carrega o JSON do pais, define as regras e sincroniza com a Memoria Comum 🧠."""
        caminho = os.path.join(self.pasta_config, f"{codigo_iso}.json")
        if os.path.exists(caminho):
            try:
                with open(caminho, 'r', encoding='utf-8') as f:
                    self.configuracao_ativa = json.load(f)
                
                # Sincronizacao automatica com a Memoria Comum 🧠
                memoria.salvar_dados("contexto_geografico", codigo_iso)
                memoria.salvar_dados("configuracao_geografica_ativa", self.configuracao_ativa)
                
                print(f"[SISTEMA] Contexto geografico definido e sincronizado: {codigo_iso}")
                return self.configuracao_ativa
            except Exception as e:
                print(f"[ERRO] Falha ao processar JSON do pais {codigo_iso}: {e}")
                return None
        else:
            print(f"[ERRO] Pais {codigo_iso} nao configurado em {caminho}.")
            return None

    def obter(self, chave):
        """Retorna uma regra especifica do pais ativo"""
        return self.configuracao_ativa.get(chave) if self.configuracao_ativa else None

# Instancia global para ser usada em todo o sistema
gerente_geo = GerenciadorGeografico()

def processar(frame=None, codigo_iso="KR"):
    """Funcao de compatibilidade direta com o orquestrador 💻."""
    return gerente_geo.carregar_pais(codigo_iso)