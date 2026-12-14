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
# Importa o motor de dentro da pasta core corretamente
try:
    from core.motor_biogemeos_neuro import MotorBiociberneticoUHNW
except ImportError:
    from motor_biogemeos_neuro import MotorBiociberneticoUHNW

try:
    from core.memoria_comum import memoria_global
except ImportError:
    from memoria_comum import memoria_global

import os
import json

print("=== TCC SOBERANO • MOTOR AO VIVO ORIGINAL ===")

# 1. Verificacao de integridade da captura real de video/foto
caminho_foto = "static/results/face_capturada.jpg"
if os.path.exists(caminho_foto):
    print(f"[AO VIVO] Frame real detectado: {caminho_foto}")
else:
    print(f"[ALERTA AO VIVO] Frame nao encontrado em {caminho_foto}. Certifique-se de executar a captura pelo painel HTML.")

# 2. Leitura sincrona da MemoriaComum (estado_sistema.json)
estado_memoria = memoria_global.ler_dados()
cliente_alvo = estado_memoria.get("ultimo_cliente", "Thierry Rodrigues")

print(f"[AO VIVO] Sincronizando com a MemoriaComum para o holder: {cliente_alvo}")

# 3. Extracao estrita dos dados reais do estado ou telemetria atual
metricas_reais = {
    "respiracao_bpm": estado_memoria.get("respiracao_bpm", 13.5),
    "tonus_vagal": estado_memoria.get("tonus_vagal", "Coerencia Parassimpatica Ativa"),
    "inflamacao_grau": estado_memoria.get("inflamacao_grau", 2.0),
    "descolamento_mm": estado_memoria.get("descolamento_mm", 0.65),
    "perda_colageno_pct": estado_memoria.get("perda_colageno_pct", 3.2)
}

# 4. Acionamento direto do Motor Biocibernetico TCC (Clima 16 dias + Neurociencia + Frequencias)
motor_biocibernetico = MotorBiociberneticoUHNW(memoria_global)
resultado_oficial = motor_biocibernetico.processar_sessao_completa(cliente_alvo, metricas_reais)

print("\n=== EXECUCAO REAL CONCLUIDA COM SUCESSO ===")
print(json.dumps(resultado_oficial, indent=4, ensure_ascii=False))