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

# Garante o acesso aos caminhos da raiz e da pasta core
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def gerar_inventario_completo():
    print("=================================================================")
    print("📋 RAIO-X GLOBAL DO PROJETO - INVENTARIO E ESTRUTURA")
    print("=================================================================")
    
    diretorio_raiz = "."
    pasta_core = "core"
    
    # 1. Analysis da Raiz (Onde ficam o main.py e os nucleos Monaco)
    print("\n[1] MODULOS E ARQUIVOS NA RAIZ (Controle e Orquestracao):")
    arquivos_raiz = [f for f in os.listdir(diretorio_raiz) if os.path.isfile(f)]
    
    total_raiz = 0
    for arq in sorted(arquivos_raiz):
        if arq.endswith(".py"):
            print(f"   🐍 (Python) {arq}")
            total_raiz += 1
        elif arq.endswith((".txt", ".json", ".pdf", ".html")):
            print(f"   📄 (Dado/Config) {arq}")
    print(f"   ➡️ Total de arquivos Python na raiz: {total_raiz}")

    # 2. Analysis da Pasta Core (Onde ficam os motores especializados)
    print("\n[2] MODULOS NA PASTA CORE (Motores Especializados):")
    total_core = 0
    if os.path.exists(pasta_core):
        arquivos_core = os.listdir(pasta_core)
        for arq in sorted(arquivos_core):
            if arq.endswith(".py"):
                print(f"   ⚙️ core.{arq[:-3]}")
                total_core += 1
    else:
        print("   ⚠️ A pasta 'core' nao foi encontrada.")
    print(f"   ➡️ Total de motores na pasta core: {total_core}")

    # 3. Verificacao do Orquestrador e Memoria Comum
    print("\n[3] STATUS DOS NUCLEOS PRINCIPAIS:")
    tem_main = os.path.exists("main.py")
    tem_memoria = os.path.exists(os.path.join(pasta_core, "memoria_comum.py"))
    
    print(f"   🎯 Orquestrador principal (main.py): {'✅ Presente' if tem_main else '❌ Ausente'}")
    print(f"   🧠 Memoria Comum (core/memoria_comum.py): {'✅ Presente' if tem_memoria else '❌ Ausente'}")

    # 4. Tentativa de inspecionar o comportamento da Memoria Comum (Fila/Dados)
    if tem_memoria:
        try:
            from core.memoria_comum import instancia_memoria
            if instancia_memoria is not None:
                print("\n[4] ASSESSMENT DA MEMORIA COMUM:")
                print("   🔗 Instancia da memoria carregada com sucesso pelo inventario.")
                # Tenta puxar dados se houver metodo compativel
                if hasattr(instancia_memoria, "carregar_dados"):
                    dados = instancia_memoria.carregar_dados()
                    print(f"   📦 Registros atuais na fila/memoria: {len(dados) if dados else 0}")
                else:
                    print("   📦 Memoria ativa e operando por fluxo direto.")
            else:
                print("\n[4] ⚠️ A memoria comum existe, mas a instancia retornou vazia.")
        except Exception as e:
            print(f"\n[4] ⚠️ Nao foi possivel inspecionar os dados internos da memoria: {e}")

    print("\n=================================================================")
    print(f"📊 RESUMO: {total_raiz} scripts na raiz + {total_core} motores no core.")
    print("=================================================================")

if __name__ == "__main__":
    gerar_inventario_completo()