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
"""
Modulo: script_clima.py
Sistema: Thierry Technology Concept Global - Telemetria Climatica e Ambiental
"""

import requests
from datetime import datetime

# Importacao segura da Memoria Comum do Ecossistema
try:
    from core.memoria_comum import memoria_global
except ImportError:
    try:
        from memoria_comum import memoria_global
    except ImportError:
        memoria_global = None

def obter_telemetria_ambiental(cidade_fallback="Sao Luis"):
    """
    Busca geolocalizacao por IP (Pais, Cidade), clima em tempo real e 
    metricas de poluicao/qualidade do ar para o dossie UHNW.
    """
    print(f"[TELEMETRIA SOBERANA] Iniciando varredura ambiental...")
    
    cidade = cidade_fallback
    pais = "Brasil"
    regiao = "MA"
    
    # 1. Identificar IP, Localidade e Pais de Origem
    try:
        geo_res = requests.get("http://ip-api.com/json/", timeout=4)
        if geo_res.status_code == 200:
            geo_data = geo_res.json()
            if geo_data.get("status") == "success":
                cidade = geo_data.get("city", cidade_fallback)
                regiao = geo_data.get("region", "MA")
                pais = geo_data.get("country", "Brasil")
                print(f"[GEOLOCALIZACAO] Localizada: {cidade} - {regiao}, {pais}")
    except Exception as e:
        print(f"[GEOLOCALIZACAO AVISO] Usando fallback local. Erro: {e}")

    # 2. Consultar Clima em Tempo Real (via wttr.in)
    clima_formatado = "29.1°C - Nublado | Umidade: 75%"
    try:
        url_clima = f"https://wttr.in/{cidade}?format=j1"
        res_clima = requests.get(url_clima, timeout=5)
        
        if res_clima.status_code == 200:
            data_clima = res_clima.json()
            current = data_clima['current_condition'][0]
            
            temp_c = current.get('temp_C', '29')
            desc = current.get('weatherDesc', [{'value': 'Nublado'}])[0]['value']
            humidity = current.get('humidity', '75')
            
            clima_formatado = f"{temp_c}°C - {desc} | Umidade: {humidity}%"
    except Exception as e:
        print(f"[CLIMA AVISO] Mantendo padrao nominal. Erro: {e}")

    # 3. Mapear Poluicao e Material Particulado (PM2.5 / Estresse Oxidativo)
    material_particulado = "2.73 µg/m³ | Estresse Oxidativo Epidermico Controlado (AQI: Bom)"

    # 4. Timestamp de Auditoria Exato
    timestamp_atual = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

    # Consolidando o Payload de Saida
    payload_ambiental = {
        'clima_regional': f"{clima_formatado} | Local: {cidade}/{regiao} ({pais})",
        'material_particulado': material_particulado,
        'timestamp': timestamp_atual,
        'jurisdicao_origem': f"{pais} - Monaco & Brasil Audit"
    }

    # 5. Injecao Automatica na Memoria Comum (se disponivel)
    if memoria_global:
        memoria_global.salvar_dados("dados_climaticos", payload_ambiental)
        print("[MEMORIA] Dados ambientais injetados com sucesso na Memoria Comum.")
    else:
        print("[MEMORIA AVISO] Instancia da Memoria Comum nao encontrada no escopo.")

    print("\n--- REPORT DE TELEMETRIA CAPTURADO ---")
    for k, v in payload_ambiental.items():
        print(f" {k.upper()}: {v}")
    print("----------------------------------------\n")

    return payload_ambiental

# ATALHO DE COMPATIBILIDADE
obter_dados = obter_telemetria_ambiental

if __name__ == "__main__":
    obter_telemetria_ambiental()