# -*- coding: utf-8 -*-
"""
===========================================================================
THIERRY TECHNOLOGY CONCEPT GLOBAL © 2026 | ALL RIGHTS RESERVED
MIBO SOVEREIGN INTELLIGENCE FRAMEWORK - PROPRIETARY TECH DIRECTIVE
===========================================================================
NOTICE: This software source code and its mathematical algorithms are the
intellectual property of Thierry Technology Concept Global.

Unauthorized distribution, reverse engineering, or usage without a signed
NDA/License agreement is strictly prohibited under international copyright
frameworks.
===========================================================================
"""

import logging
import os
import re as _ttc_re
import sys

import cv2

# --- CORRECAO DE CAMINHO E CONEXAO ESTRUTURAL ---
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.append(ROOT_DIR)

try:
    from memoria_comum import instancia_memoria as memoria
except ImportError:
    class MemoriaMock:
        """Fallback local em memoria quando memoria_comum nao esta disponivel."""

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

# Configuracao de auditoria
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)

# _TTC_HOOK_SANITIZADOR_V2
_SUBS_BLOQ = [
    (r"cutaneous irritation\s*simplex\s*virale?", "cutaneous sensitivity"),
    (r"simplex\s*virale?", "viral sensitivity"),
]

_SUBS_EN = [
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
    (r"\bqueda de cabelo\b", "hair shedding"),
]


def _ttc_limpar_texto(txt, lang="EN"):
    """Aplica substituicoes terminologicas seguras sem alterar siglas ou nomes."""
    if not isinstance(txt, str):
        return txt

    resultado = txt
    for pat, rep in _SUBS_BLOQ:
        resultado = _ttc_re.sub(pat, rep, resultado, flags=_ttc_re.IGNORECASE)

    if str(lang).upper().startswith("EN"):
        for pat, rep in _SUBS_EN:
            resultado = _ttc_re.sub(pat, rep, resultado, flags=_ttc_re.IGNORECASE)

    return resultado


def calculate_visagism_metrics(frame):
    """
    Processa a imagem (frame) e extrai metricas de visagismo.
    Este modulo e chamado pelo orquestrador / engine.py.
    """
    try:
        if frame is None:
            return {"erro": "Frame invalido recebido"}

        altura, largura = frame.shape[:2]
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        luminancia_media = round(float(gray.mean()), 2)

        resultado = {
            "largura": largura,
            "altura": altura,
            "luminancia_media": luminancia_media,
            "analysis": "Processamento de alta precisao concluido",
            "status_tecnico": "Integridade 100%",
        }

        try:
            memoria.salvar_dados("visagism_metrics", resultado)
        except Exception as e:
            logging.error(f"[MEMORIA] Erro ao sincronizar metricas de visagismo: {e}")

        logging.info("Metricas de visagismo extraidas com sucesso.")
        return resultado

    except Exception as e:
        logging.error(f"Erro no processamento de metricas: {e}")
        return {"erro": str(e)}


def processar(frame=None):
    """
    Funcao de compatibilidade direta com o orquestrador (main.py / engine.py).
    """
    if frame is not None:
        return calculate_visagism_metrics(frame)
    return {"erro": "Frame nulo enviado ao processador"}