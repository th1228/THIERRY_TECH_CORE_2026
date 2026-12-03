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
from datetime import datetime
from fpdf import FPDF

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

def enviar_laudo(relatorio_dados=None, nome_arquivo_foto=None):
    try:
        # Se os dados nao forem passados, busca automaticamente na Memoria Comum 🧠
        if relatorio_dados is None:
            relatorio_dados = memoria.ler_dados("visagism_metrics") or {"status": "Dados nao encontrados na memoria"}

        agora = datetime.now()
        timestamp_str = agora.strftime("%Y-%m-%d %H:%M:%S")
        nome_arquivo_base = agora.strftime("Laudo_%Y%m%d_%H%M%S")
        
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", 'B', 16)
        pdf.cell(200, 10, txt="TTC GLOBAL - REPORT DE ANALYSIS FORENSE", ln=True, align='C')
        
        pdf.set_font("Arial", size=12)
        pdf.ln(10)
        pdf.cell(200, 10, txt=f"Data e Hora: {timestamp_str}", ln=True)
        pdf.ln(5)
        
        pdf.set_font("Arial", size=10)
        texto_dados = json.dumps(relatorio_dados, indent=4)
        pdf.multi_cell(0, 10, txt=texto_dados)
        
        pdf_final = f"{nome_arquivo_base}.pdf"
        pdf.output(pdf_final)
        
        # Sincroniza o status do laudo gerado de volta na Memoria Comum 🧠
        memoria.salvar_dados("status_laudo", {"arquivo": pdf_final, "timestamp": timestamp_str})

        print("--- TTC GLOBAL: INTEGRACAO EM EXECUCAO ---")
        print(f"Laudo gerado e salvo como: {pdf_final}")
        
        return True

    except Exception as e:
        print(f"Erro no modulo de integracao: {str(e)}")
        return False

def processar(frame=None):
    """Funcao de compatibilidade direta com o orquestrador (main.py) 💻."""
    return enviar_laudo()

if __name__ == "__main__":
    enviar_laudo()