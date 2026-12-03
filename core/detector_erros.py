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
import sys
import traceback
from datetime import datetime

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

class DetectorErrosTTC:
    def __init__(self, nome_arquivo_log="ttc_diagnostico_erros.log", lang: str = "PT"):
        self.caminho_log = nome_arquivo_log

    def registrar_falha(self, modulo, excecao):
        """Captura o erro, a linha e o motivo exato, salvando no log, console e Memoria Comum 🧠."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        tracelist = traceback.format_exc()
        
        mensagem_erro = (
            f"\n[ASSESSMENT DE ERRO TTC] ============================\n"
            f"DATA/HORA: {timestamp}\n"
            f"MODULO AFETADO: {modulo}\n"
            f"ERRO CAPTURADO: {str(excecao)}\n"
            f"RASTREAMENTO COMPLETO (TRACEBACK):\n{tracelist}"
            f"=====================================================\n"
        )
        
        print(mensagem_erro)
        
        # Sincroniza o ultimo erro ocorrido na Memoria Comum 🧠
        try:
            memoria.salvar_dados("ultimo_erro_sistema", {
                "modulo": modulo,
                "erro": str(excecao),
                "timestamp": timestamp
            })
        except Exception:
            pass

        try:
            with open(self.caminho_log, "a", encoding="utf-8") as f:
                f.write(mensagem_erro + "\n")
        except Exception as e:
            print(f"[ERRO CRITICO] Nao foi possivel escrever no log de erros: {e}")

# Instancia global para uso no projeto
monitor_erros = DetectorErrosTTC()

def processar(frame=None):
    """Funcao de compatibilidade direta com o orquestrador (main.py) 💻."""
    return {"status": "Detector de erros ativo e monitorando", "log": monitor_erros.caminho_log}

if __name__ == "__main__":
    print("Modulo de Detector de Erros carregado corretamente.")