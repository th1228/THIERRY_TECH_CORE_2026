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
import importlib

# --- BLOCO DE CONEXAO ESTRUTURAL ---
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from core.memoria_comum import instancia_memoria
    print("🧠 Memoria Comum conectada com sucesso.")
except ImportError as e:
    instancia_memoria = None
    print(f"⚠️ Memoria Comum nao encontrada: {e}")

def carregar_todos_os_modulos():
    """
    Varre tanto a raiz do projeto quanto a pasta core para 
    integrar dinamicamente todos os motores disponiveis.
    """
    modulos_carregados = 0
    diretorio_raiz = "."
    pasta_core = "core"

    # 1. Carrega motores da raiz (como os arquivos monaco_*.py)
    print("\n🔍 Verificando motores na Raiz...")
    for arquivo in os.listdir(diretorio_raiz):
        if arquivo.endswith(".py") and arquivo not in ["carregador_automatico.py", "__init__.py"]:
            nome_modulo = arquivo[:-3]
            try:
                importlib.import_module(nome_modulo)
                print(f"✅ Modulo raiz integrado: {nome_modulo}")
                modulos_carregados += 1
            except Exception as e:
                # Ignora arquivos que nao sao modulos importaveis diretamente
                pass

    # 2. Carrega motores de dentro da pasta core
    print("\n🔍 Verificando motores na pasta Core...")
    if os.path.exists(pasta_core):
        for arquivo in os.listdir(pasta_core):
            if arquivo.endswith(".py") and arquivo != "__init__.py":
                nome_modulo = arquivo[:-3]
                try:
                    importlib.import_module(f"{pasta_core}.{nome_modulo}")
                    print(f"✅ Modulo core integrado: {nome_modulo}")
                    modulos_carregados += 1
                except Exception as e:
                    print(f"⚠️ Falha ao carregar core.{nome_modulo}: {e}")

    print(f"\n📊 Total geral de modulos integrados: {modulos_carregados}")

    if instancia_memoria is not None:
        instancia_memoria.salvar_dados("STATUS_AUTO_CARREGAMENTO", {
            "total_integrados": modulos_carregados,
            "status": "ativo"
        })

if __name__ == "__main__":
    print("=========================================================")
    print("TTC GLOBAL - CARREGAMENTO HIBRIDO (RAIZ + CORE)")
    print("=========================================================")
    carregar_todos_os_modulos()
    print("=========================================================")