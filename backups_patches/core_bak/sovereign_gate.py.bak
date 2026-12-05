# -*- coding: utf-8 -*-
import re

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

import platform
import uuid
import math

def obter_fingerprint_hardware():
    """Gera uma assinatura unica e infalsificavel baseada no hardware da maquina."""
    node = uuid.getnode()
    sistema = platform.system()
    maquina = platform.node()
    # Combina componentes estaticos do computador
    fingerprint_base = f"{node}-{sistema}-{maquina}"
    return fingerprint_base

def calcular_distancia_km(lat1, lon1, lat2, lon2):
    """Calcula a distancia em quilometros usando a formula de Haversine."""
    R = 6371.0  # Raio medio da Terra em km
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = math.sin(delta_phi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    
    return R * c

def soberign_gate_validador(lat_atual, lon_atual, lat_base, lon_base, hash_hardware_autorizado):
    """Executa a checagem dupla: Hardware + Raio Territorial de 100 km."""
    
    print("[*] SOVEREIGN GATE: Iniciando varredura de integridade e perimetro...")

    # Camada A: Validacao de Hardware (Maquina unica)
    hardware_atual = obter_fingerprint_hardware()
    if hardware_atual != hash_hardware_autorizado:
        print("[X] FALHA CRITICA: Assinatura de hardware incompativel. Acesso negado.")
        return False
    print("[✓] Hardware validado com sucesso.")

    # Camada B: Validacao de Dominio Territorial (Geofence de 100 km)
    distancia_km = calcular_distancia_km(lat_atual, lon_atual, lat_base, lon_base)
    print(f"[i] Distancia calculada do dominio central: {distancia_km:.2f} km")

    LIMITE_TERRITORIAL_KM = 100.0

    if distancia_km <= LIMITE_TERRITORIAL_KM:
        print("[✓] Perimetro Territorial OK: Dentro do limite de 100 km.")
        return True
    else:
        print(f"[X] FALHA CRITICA: Fora do dominio autorizado ({distancia_km:.2f} km > 100 km). Acesso bloqueado.")
        return False

if __name__ == "__main__":
    # Exemplo de uso:
    # 1. Defina as coordenadas da base (ex: Sao Luis / MA)
    LAT_SEDE = -2.53073
    LON_SEDE = -44.30680

    # 2. Defina o hash do hardware autorizado (voce pode gerar uma vez na sua maquina e salvar no config)
    MEU_HARDWARE_HASH = obter_fingerprint_hardware() 

    # Simulacao de teste com a localizacao atual dentro do limite de 100 km
    permissao_concedida = soberign_gate_validador(
        lat_atual=-2.54000, 
        lon_atual=-44.31000, 
        lat_base=LAT_SEDE, 
        lon_base=LON_SEDE, 
        hash_hardware_autorizado=MEU_HARDWARE_HASH
    )
    
    if permissao_concedida:
        print("\n[STATUS] Sistema liberado para operacao.")
    else:
        print("\n[STATUS] Sistema travado por violacao de seguranca.")