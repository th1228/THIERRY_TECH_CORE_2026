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

# Garante que o python encontre o diretorio core
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

try:
  from core.memoria_comum import instancia_memoria as memoria

  print("=== [INSPECAO DA MEMORIA COMUM // TTC GLOBAL] ===")

  # Tenta puxar os dados principais dependendo de como a sua classe foi estruturada
  if hasattr(memoria, "dados") and isinstance(memoria.dados, dict):
    print(f"Total de chaves na memoria: {len(memoria.dados)}")
    for chave, valor in memoria.dados.items():
      print(f" -> [{chave}]: {valor}")
  else:
    # Caso ela use metodos de leitura padrao
    print("Buscando chaves conhecidas no ecossistema:")
    chaves_comuns = [
        "NOME_PACIENTE",
        "CLIENTE_ATUAL",
        "DADOS_CLIENTE",
        "ULTIMA_BIOMETRIA_PROCESSADA",
        "SCANNER_OSTEOMETRIA",
    ]
    for chave in chaves_comuns:
      val = memoria.ler_dados(chave)
      print(f" -> [{chave}]: {val}")

except Exception as e:
  print(f"[ERRO] Nao foi possivel ler a memoria comum: {e}")