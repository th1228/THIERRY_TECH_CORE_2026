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
THIERRY TECH GLOBAL - DISPOSITIVO DE AUDITORIA DE CHAVES
-------------------------------------------------------
Este script isolado inspeciona o contrato de dados do Mibo para
garantir que nenhuma variavel financeira retorne vazia (None).
"""

import os
import json

def executar_auditoria_de_chaves():
    print("=" * 65)
    print("   MIBO SOVEREIGN DIAGNOSTIC - VERIFICACAO INTEGRAL DE CHAVES")
    print("   Thierry Technology Concept Global | Deep Tech & IP Moat")
    print("=" * 65)

    # Procuro o arquivo gerado pelo motor do seu Ledger
    arquivo_alvo = "c2_ledger_result.json"
    
    if not os.path.exists(arquivo_alvo):
        print(f"⚠️  [ARQUIVO AUSENTE]: Nao encontrei o arquivo '{arquivo_alvo}' na raiz.")
        print("Certifique-se de que o motor que calcula os $3.5M USD rodou primeiro.")
        return

    try:
        with open(arquivo_alvo, 'r', encoding='utf-8') as f:
            dados_json = json.load(f)
    except Exception as e:
        print(f"❌ [ERRO DE LEITURA]: O arquivo JSON esta corrompido ou malformado: {str(e)}")
        return

    # Captura das chaves da forma como o Python precisa ler para o PDF
    hash_criptografico = dados_json.get("sha256_ledger_hash", "NAO ENCONTRADO")
    payload = dados_json.get("payload", {})
    financeiro = payload.get("financial_valuation", {})
    metrics_source = payload.get("metrics_source", {})
    meta_metricas = metrics_source.get("meta", {})
    score_saude = metrics_source.get("health_score", "NAO ENCONTRADO")

    # Extracao das variaveis finais de impacto do Mibo
    total_linhas_codigo = meta_metricas.get('total_lloc', None)
    modulos_escaneados = meta_metricas.get('scanned_modules', None)
    valor_em_usd = financeiro.get('asset_value_usd', None)
    valor_em_brl = financeiro.get('asset_value_brl', None)

    # EXIBICAO DO VEREDITO NO TERMINAL
    print("\n🔍 [CONTRATO DE VARIAVEIS EXTRAIDO]:")
    print(f"   -> Hash do Ledger: {hash_criptografico}")
    print(f"   -> Score de Saude: {score_saude}")
    print(f"   -> Linhas de Codigo (LLOC): {total_linhas_codigo}")
    print(f"   -> Modulos Analisados: {modulos_escaneados}")
    print(f"   -> Valoracao Calculada (USD): {valor_em_usd}")
    print(f"   -> Valoracao Calculada (BRL): {valor_em_brl}")
    print("-" * 65)

    # ANALYSIS DE ALINHAMENTO DA LOGICA
    if None in [total_linhas_codigo, modulos_escaneados, valor_em_usd, valor_em_brl] or total_linhas_codigo == 0:
        print("❌ [ALERTA DE DESALINHAMENTO]: O Python encontrou valores vazios (None).")
        print("   As chaves internas do seu JSON nao estao batendo com a pinca do get().")
    else:
        print("🏆 [SUCESSO ABSOLUTO]: Todas as chaves foram mapeadas com precisao!")
        print("   Seu pipeline de dados esta pronto para alimentar a tabela do PDF de luxo.")
    print("=" * 65)

if __name__ == '__main__':
    executar_auditoria_de_chaves()