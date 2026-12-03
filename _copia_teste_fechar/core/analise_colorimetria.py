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

# Tabela Mundial de Colorimetria (Baseada em circulo cromatico e fototipos)
MAPA_CIENTIFICO_COR = {
    "FRIA": {
        "BASE_RAIZ": ["Castanho Profundo (2.0)", "Castanho Acinzentado (4.1)", "Preto Natural (1.0)"],
        "MECHAS": ["Platinado (10.01)", "Perola (9.89)", "Bege Acinzentado (8.11)", "Violeta"],
        "REFLETANCIA": "Alta (Foco em neutralizar o amarelo/laranja)"
    },
    "QUENTE": {
        "BASE_RAIZ": ["Castanho Dourado (4.3)", "Chocolate (5.7)", "Louro Mel (7.3)"],
        "MECHAS": ["Dourado (9.3)", "Mel (8.3)", "Caramelo (7.7)", "Cobre (7.4)"],
        "REFLETANCIA": "Media (Foco em iluminar com calor)"
    },
    "NEUTRA": {
        "BASE_RAIZ": ["Castanho Natural (4.0)", "Louro Escuro (6.0)"],
        "MECHAS": ["Champanhe (9.02)", "Amendoa (8.7)", "Dourado Suave (9.31)"],
        "REFLETANCIA": "Equilibrada (Foco em harmonia)"
    }
}

def calcular_cor_forense(dados_rgb_sensor):
    """
    1. Extrai a media de RGB da pele.
    2. Calcula a temperatura (R vs B).
    3. Cruza com os Fototipos Mundiais e salva na Memoria Comum 🧠.
    """
    r, g, b = dados_rgb_sensor
    
    temperatura = "QUENTE" if r > b else "FRIA"
    if abs(r - b) < 10: temperatura = "NEUTRA"
    
    resultado = {
        "ASSESSMENT": temperatura,
        "DADOS": MAPA_CIENTIFICO_COR[temperatura]
    }
    
    try:
        memoria.salvar_dados("COLORIMETRIA_STATUS", resultado)
    except Exception:
        pass
        
    return resultado

def processar(dados_entrada=None):
    """Funcao de compatibilidade direta com o orquestrador (main.py) 💻."""
    if dados_entrada and isinstance(dados_entrada, (list, tuple)) and len(dados_entrada) == 3:
        return calcular_cor_forense(dados_entrada)
    # Fallback padrao caso nenhum dado RGB seja passado na chamada
    return calcular_cor_forense((150, 120, 100))