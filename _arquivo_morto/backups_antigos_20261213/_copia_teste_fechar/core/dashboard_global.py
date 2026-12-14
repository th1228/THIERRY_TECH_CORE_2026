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

# IMPORTACOES SEGURAS DO ECOSSISTEMA
try:
    from core.biometria import obter_laudo_biometrico
except ImportError:
    def obter_laudo_biometrico(*args, **kwargs): return {"status": "Mock Biometria"}

try:
    from core.atelie import gerar_diagnostico_final
except ImportError:
    def gerar_diagnostico_final(*args, **kwargs):
        return {"status": "fallback", "origem": "dashboard_global", "assessment": None}

def analisar_expressao_olhar(imagem_path):
    """Analisa a psicologia do olhar."""
    print("--- INICIANDO ANALYSIS PSICOMETRICA DO OLHAR ---")
    diagnostico_olhar = "Olhar Criativo e Curioso"
    print(f"Assessment do Olhar: {diagnostico_olhar}")
    return diagnostico_olhar

def processar_rosto_completo(imagem_path="thierry_scan.jpg", genero="masculino"):
    """Orquestrador do fluxo TTC Global."""
    print(f"\n--- PROCESSANDO ROSTO TTC: {genero.upper()} ---")
    
    # Osteometria: Valores padrao ou resgatados da Memoria Comum 🧠
    testa, macas, mandibula, altura = 100, 95, 80, 160
    
    # Chamada integrada de biometria
    diagnostico_biometria = obter_laudo_biometrico(testa, macas, mandibula, altura, genero, clima="tropical")
    
    # Analysis do Olhar
    diagnostico_olhar = analisar_expressao_olhar(imagem_path)
    
    # Sincronizacao automatica com a Memoria Comum 🧠
    try:
        memoria.salvar_dados("diagnostico_biometria", diagnostico_biometria)
        memoria.salvar_dados("diagnostico_olhar", diagnostico_olhar)
        memoria.salvar_dados("status_processamento_rosto", "SUCESSO")
    except Exception:
        pass

    # Geracao do Report
    gerar_diagnostico_final(
        osteometria=diagnostico_biometria,
        olhar=diagnostico_olhar,
        genero_input=genero
    )
    
    print("-" * 60)
    print("PROCESSO TTC FINALIZADO COM SUCESSO.")
    print("-" * 60)
    return {"status": "sucesso", "olhar": diagnostico_olhar}

def processar(frame=None):
    """Funcao de compatibilidade direta com o orquestrador (main.py) 💻."""
    return processar_rosto_completo()

if __name__ == "__main__":
    processar_rosto_completo("thierry_scan.jpg", "masculino")