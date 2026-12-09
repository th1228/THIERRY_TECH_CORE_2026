# -*- coding: utf-8 -*-
"""
===========================================================================
THIERRY TECHNOLOGY CONCEPT GLOBAL © 2026 | ALL RIGHTS RESERVED
MIBO SOVEREIGN INTELLIGENCE FRAMEWORK - PROPRIETARY TECH DIRECTIVE
===========================================================================
"""

import ipaddress
import json
import os
import time
import urllib.request
from typing import Any, Dict, Optional, Tuple

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CAMINHO_MMDB = os.path.join(BASE_DIR, "GeoLite2-City.mmdb")

_CACHE_IP: Dict[str, Tuple[float, Dict[str, Any]]] = {}
_TTL_CACHE_SEGUNDOS = 900.0


def _ip_e_privado_ou_local(ip_str: str) -> bool:
    try:
        ip_obj = ipaddress.ip_address(ip_str.strip())
        return (
            ip_obj.is_private
            or ip_obj.is_loopback
            or ip_obj.is_reserved
            or ip_obj.is_link_local
            or ip_obj.is_multicast
        )
    except ValueError:
        return True


def _ler_cache(ip_limpo: str) -> Optional[Dict[str, Any]]:
    entrada = _CACHE_IP.get(ip_limpo)
    if not entrada:
        return None
    timestamp, dados = entrada
    if (time.monotonic() - timestamp) > _TTL_CACHE_SEGUNDOS:
        _CACHE_IP.pop(ip_limpo, None)
        return None
    return dict(dados)


def _gravar_cache(ip_limpo: str, dados: Dict[str, Any]) -> None:
    if len(_CACHE_IP) >= 2048:
        _CACHE_IP.clear()
    _CACHE_IP[ip_limpo] = (time.monotonic(), dict(dados))


def resolver_origem_por_ip(ip_cliente: Optional[str]) -> Dict[str, Any]:
    """
    Resolve país (ISO 2 letras), cidade e coordenadas aproximadas a partir do IP.
    1. Consulta banco local GeoLite2-City.mmdb se existir na pasta security/.
    2. Usa consulta HTTP com timeout curto como fallback.
    """
    ip_limpo = (ip_cliente or "").strip()
    if not ip_limpo or _ip_e_privado_ou_local(ip_limpo):
        return {
            "status": "erro",
            "motivo": "ip_invalido_ou_local",
            "mensagem": "Não foi possível determinar origem pública válida a partir do endereço de IP.",
        }

    em_cache = _ler_cache(ip_limpo)
    if em_cache is not None:
        em_cache["cache_hit"] = True
        return em_cache

    # 1. Banco local offline (.mmdb), se disponível
    if os.path.exists(CAMINHO_MMDB):
        try:
            import geoip2.database  # type: ignore

            with geoip2.database.Reader(CAMINHO_MMDB) as reader:
                resp = reader.city(ip_limpo)
                pais = (resp.country.iso_code or "").upper()
                lat = resp.location.latitude
                lon = resp.location.longitude
                if pais and lat is not None and lon is not None:
                    resultado = {
                        "status": "ok",
                        "fonte": "mmdb_local",
                        "cache_hit": False,
                        "ip": ip_limpo,
                        "codigo_pais": pais,
                        "cidade": resp.city.name or "",
                        "latitude": float(lat),
                        "longitude": float(lon),
                    }
                    _gravar_cache(ip_limpo, resultado)
                    return resultado
        except Exception:
            pass

    # 2. Fallback por consulta HTTP com timeout curto
    try:
        url = f"http://ip-api.com/json/{ip_limpo}?fields=status,countryCode,city,lat,lon,message"
        req = urllib.request.Request(url, headers={"User-Agent": "TCC-Global-GeoCheck/1.0"})
        with urllib.request.urlopen(req, timeout=4) as resp_http:
            dados = json.loads(resp_http.read().decode("utf-8"))

        if dados.get("status") == "success":
            pais = (dados.get("countryCode") or "").upper()
            lat = dados.get("lat")
            lon = dados.get("lon")
            if pais and lat is not None and lon is not None:
                resultado = {
                    "status": "ok",
                    "fonte": "ip_api",
                    "cache_hit": False,
                    "ip": ip_limpo,
                    "codigo_pais": pais,
                    "cidade": dados.get("city") or "",
                    "latitude": float(lat),
                    "longitude": float(lon),
                }
                _gravar_cache(ip_limpo, resultado)
                return resultado
    except Exception:
        pass

    return {
        "status": "erro",
        "motivo": "falha_resolucao_ip",
        "mensagem": f"Falha ao resolver geolocalização para o IP {ip_limpo}.",
    }