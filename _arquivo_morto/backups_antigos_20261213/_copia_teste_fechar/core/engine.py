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
import glob
import cv2
import logging
import metrics 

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

# --- DICIONARIO DE SUPORTE BILIGUE AUTOMATICO (APEX GATE) ---
DICIONARIO_IDIOMAS = {
    "PT": {
        "FUNDAMENTACAO": "FUNDAMENTACAO ESTRATEGICA E ANALYSIS DE LIDERANCA FACIAL",
        "CLAUSULA": "CLAUSULA PRIMEIRA: DA ESCASSEZ MUNDIAL DE 10 VAGAS",
        "DEPRECIACAO": "ANALYSIS DE DEPRECIACAO E VALUATION DO CAPITAL DE IMAGEM",
        "ENGENHARIA": "ENGENHARIA DE VALUATION E RETORNO DE BLINDAGEM ATIVA",
    },
    "EN": {
        "FUNDAMENTACAO": "STRATEGIC FOUNDATION AND FACIAL LEADERSHIP ANALYSIS",
        "CLAUSULA": "FIRST CLAUSE: WORLDWIDE SCARCITY OF 10 EXCLUSIVE SLOTS",
        "DEPRECIACAO": "DEPRECIATION ANALYSIS AND IMAGE CAPITAL VALUATION",
        "ENGENHARIA": "VALUATION ENGINEERING AND ACTIVE SHIELDING RETURN",
    }
}
# -----------------------------------------------

# Configuracao de auditoria
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

def processar_ultima_pericia():
    """
    Motor central (Engine) de processamento de pericia.
    Le a ultima imagem capturada e executa a extracao de metricas.
    """
    try:
        # 1. Localiza a ultima pericia
        lista_arquivos = glob.glob("pericia_*.png")
        if not lista_arquivos:
            logging.error("Nenhuma pericia encontrada para processamento.")
            return {"status": "erro", "mensagem": "Sistema Sincronizado"}

        ultimo_arquivo = max(lista_arquivos, key=os.path.getctime)
        logging.info(f"Engine iniciada. Processando: {ultimo_arquivo}")

        # 2. Carrega a imagem com verificacao de integridade
        frame = cv2.imread(ultimo_arquivo)
        if frame is None:
            logging.error("Falha na leitura da imagem: arquivo corrompido.")
            return {"status": "erro", "mensagem": "Imagem corrompida"}

        # Log de status operacional
        altura, largura = frame.shape[:2]
        logging.info(f"Leitura bem-sucedida: {largura}x{altura}px.")

        # 3. Execucao da analysis de metricas
        if hasattr(metrics, 'calculate_visagism_metrics'):
            logging.info("Iniciando extracao de metricas de alta precisao...")
            resultado = metrics.calculate_visagism_metrics(frame)
            
            resposta_final = {"status": "sucesso", "dados": resultado}
            
            # Sincronizacao automatica com a Memoria Comum 🧠
            try:
                memoria.salvar_dados("pericia_engine", resposta_final)
            except Exception:
                pass

            logging.info("Processamento concluido com sucesso.")
            return resposta_final
        
        else:
            logging.warning("Modulo de metricas nao respondeu.")
            return {"status": "erro", "mensagem": "Modulo de metricas indisponivel"}

    except Exception as e:
        logging.error(f"Falha critica no Engine: {e}")
        return {"status": "falha_critica", "mensagem": str(e)}

def processar(frame=None):
    """Funcao de compatibilidade direta com o orquestrador (main.py) 💻."""
    return processar_ultima_pericia()

if __name__ == "__main__":
    resultado = processar_ultima_pericia()
    print(resultado)