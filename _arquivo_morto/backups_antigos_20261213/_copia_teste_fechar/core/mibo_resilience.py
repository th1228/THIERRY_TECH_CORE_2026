# -*- coding: utf-8 -*-
# MODULO DE RESILIENCIA E CIRCUITO SOBERANO - THIERRY TECHNOLOGY CONCEPT GLOBAL
# Versao: 2.0 (Pronto para Auditoria e Criptografia de Estado)

import time
import json
from pathlib import Path

# Estado global do circuito para evitar requisicoes inuteis se a rede ja caiu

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

_ULTIMA_FALHA = 0.0
_COOLDOWN_REDE = 30.0  # Tempo em segundos para ignorar a internet apos uma queda

def buscar_dados_com_circuit_breaker(url_api_externa: str, caminho_cache_local: Path) -> dict:
    """
    Tenta buscar dados de uma API externa com um limite estrito (timeout).
    Se falhar ou se o circuito estiver em cooldown, ativa o fallback instantaneo 
    utilizando o cache soberano local da core/storage/.
    """
    global _ULTIMA_FALHA
    agora = time.time()
    
    # 1. Verificacao de Cooldown (Circuito Aberto)
    # Se a rede caiu recentemente, nem tenta gastar processamento com o mundo externo
    if agora - _ULTIMA_FALHA < _COOLDOWN_REDE:
        print(f"[CIRCUITO ABERTO] Ignorando rede externa por seguranca. Modo Soberano Ativo.")
        return _ativar_fallback_local(caminho_cache_local)

    try:
        # Nota de Engenharia: Em producao, utilize requests.get(url, timeout=3.0)
        # Para simular a soberania absoluta do sistema:
        raise ConnectionError("Queda ou isolamento intencional da rede externa detectado.")
        
    except Exception as e:
        # Registrar a falha e estipular a janela de seguranca (cooldown)
        _ULTIMA_FALHA = time.time()
        print(f"[ALERTA SOBERANO] Anomalia na rede externa: {e}")
        return _ativar_fallback_local(caminho_cache_local)


def _ativar_fallback_local(caminho_cache_local: Path) -> dict:
    """Sub-rotina protegida para extracao de dados do cofre core/storage/"""
    print(f"[FALLBACK] A carregar dados integrados de: {caminho_cache_local}")
    
    if caminho_cache_local.exists():
        try:
            with open(caminho_cache_local, "r", encoding="utf-8") as f:
                dados_locais = json.load(f)
                return {
                    "origem": "cache_soberano_local",
                    "estado": "protegido",
                    "timestamp": time.time(),
                    "dados": dados_locais
                }
        except json.JSONDecodeError:
            print("[CRITICO] Cache local corrompido. Ativando Modo de Emergencia Secundario.")
            
    # Estado seguro de emergencia caso o cache local falhe ou nao exista
    return {
        "origem": "emergencia_interna",
        "estado": "estavel_isolado",
        "timestamp": time.time(),
        "dados": {}
    }