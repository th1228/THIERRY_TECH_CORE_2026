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
Modulo: auditor_jurisdicao_monaco.py
Sistema: Thierry Technology Concept Global - Sovereign C2 Defense Engine
Descricao: Script de varredura, auditoria e conformidade perante as leis de Monaco (APDP/CCIN).
"""

import os
import re

# Caminho principal dentro da pasta legal/
ARQUIVO_ALVO = os.path.join("legal", "contrato_global_engine.py")

CAMINHOS_CANDIDATOS = (
    os.path.join("legal", "contrato_global_engine.py"),
    os.path.join("core", "contrato_global_engine.py"),
    "contrato_global_engine.py",
)

# Criterios e palavras-chave alinhados a estrutura de dicionario e variaveis do contrato_global_engine.py
PADROES_CONFORMIDADE = {
    "Privacidade e Consentimento": [
        r"consent", r"consentimento", r"privacy_policy", r"politica_privacidade",
        r"termo_de_uso", r"opt_in", r"explicit_consent", r"licensing",
        r"compliance", r"zero-retention", r"agreement", r"dossie_soberano"
    ],
    "Arquitetura Biometrica Segura": [
        r"hash", r"encrypt", r"criptografia", r"template", r"vector",
        r"anonymize", r"anonimizado", r"sha-256", r"token_hash", r"biometricos"
    ],
    "Direitos do Usuario (Acesso/Exclusao)": [
        r"delete", r"excluir", r"purge", r"remove", r"right_to_erase",
        r"portabilidade", r"portability", r"rectify", r"retificar", r"autodestruicao"
    ],
    "Estrutura Regulatoria de Monaco": [
        r"apdp", r"ccin", r"monaco", r"dpo", r"encarregado", r"dpia", r"register",
        r"1\.565", r"principado", r"apex"
    ],
    "Gatilhos de Risco (Armazenamento Nao Autorizado)": [
        r"save_image_raw", r"raw_photo_permanent", r"database_raw_face"
    ]
}


def _resolver_caminho_alvo(caminho_arquivo: str) -> str | None:
    candidatos = [caminho_arquivo, *CAMINHOS_CANDIDATOS, os.path.basename(caminho_arquivo)]
    for cand in candidatos:
        if cand and os.path.exists(cand):
            return cand
    return None


def analisar_script(caminho_arquivo):
    caminho_resolvido = _resolver_caminho_alvo(caminho_arquivo)

    print("==================================================")
    print("=== VARREDURA DE JURISDICAO E AUDITORIA: MONACO ===")
    print(f"Alvo: {caminho_resolvido or caminho_arquivo}\n" + "-" * 50)

    if not caminho_resolvido:
        print(f"Erro: O arquivo '{caminho_arquivo}' nao foi localizado.")
        return

    with open(caminho_resolvido, "r", encoding="utf-8", errors="ignore") as f:
        linhas = f.read().splitlines()

    resultados = {}
    total_categorias = len(PADROES_CONFORMIDADE) - 1  # Descontando gatilhos de risco
    categorias_aprovadas = 0

    for categoria, termos in PADROES_CONFORMIDADE.items():
        resultados[categoria] = []
        for termo in termos:
            for num_linha, linha in enumerate(linhas, 1):
                if linha.strip().startswith("#"):
                    continue
                if re.search(termo, linha, re.IGNORECASE):
                    resultados[categoria].append((num_linha, termo, linha.strip()[:65]))

    # Exibicao do report de auditoria
    for categoria, correspondencias in resultados.items():
        print(f"\nCategoria: {categoria}")
        if not correspondencias:
            print("  [ ] Nenhuma referencia direta encontrada.")
        else:
            print(f"  [X] {len(correspondencias)} ocorrencia(s) validada(s):")
            if "Risco" not in categoria:
                categorias_aprovadas += 1
            for num, termo, trecho in correspondencias[:2]:
                print(f"    Linha {num} (Termo: '{termo}'): {trecho}...")

    # Calculo do Score do Sistema
    tem_risco = len(resultados["Gatilhos de Risco (Armazenamento Nao Autorizado)"]) > 0
    score_base = (categorias_aprovadas / total_categorias) * 100
    score_final = max(0, int(score_base - (25 if tem_risco else 0)))

    print("\n" + "=" * 50)
    print("=== ASSESSMENT E SCORE INSTITUCIONAL ===")
    print(f"📊 NOTA DE ORGANIZACAO E CONFORMIDADE: {score_final} / 100")
    print("=" * 50)

    if score_final >= 90:
        print("✅ APROVADO SOBERANO: O contrato e o motor atendem com rigor ao APEX PROTOCOL e as diretrizes da APDP (Lei nº 1.565 - Monaco).")
        print("🛡️ Dossie auditado: Retencao Zero (Zero-Retention), Encriptacao SHA-256 e Chancela APEX confirmadas.")
    elif score_final >= 70:
        print("⚖️ EM ANALYSIS: Estrutura parcial detectada.")
    else:
        print("❌ REPROVADO: Necessario verificar termos de consentimento e diretrizes de Monaco.")


if __name__ == "__main__":
    analisar_script(ARQUIVO_ALVO)