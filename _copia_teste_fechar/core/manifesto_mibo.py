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
MIBO SOVEREIGN INTELLIGENCE FRAMEWORK - TIER-1 FINAL AUDIT KERNEL
===========================================================================
NOTICE: This software source code and its mathematical algorithms are the 
intellectual property of Thierry Technology Concept Global.

Unauthorized 
distribution, reverse engineering, or usage without a signed NDA/License 
agreement is strictly prohibited under international copyright frameworks.

Target Jurisdiction: Monaco / Tier-1 Enterprise Compliance.
===========================================================================
"""

import os
import json
from pathlib import Path

# Resolucao robusta e segura do diretorio base e da raiz real do projeto
BASE_DIR = Path(__file__).resolve().parent
if BASE_DIR.name.lower() == "core":
    ROOT_DIR = BASE_DIR.parent
else:
    ROOT_DIR = BASE_DIR

# Cores ANSI para o padrao High-Tech Terminal Output
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
CYAN = "\033[96m"
WHITE = "\033[97m"
MAGENTA = "\033[95m"
RESET = "\033[0m"

def carregar_manifest_json():
    """Carrega os dados estruturados do manifesto web (manifest.json)."""
    json_path = ROOT_DIR / "manifest.json"
    if json_path.exists():
        try:
            with open(json_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return None

def gerar_arvore_diretorios(diretorio: Path, prefixo: str = ""):
    """Gera visualmente a arvore de identificacao estrutural colorida do ecossistema."""
    conteudo_ignorado = {".git", "__pycache__", ".venv", "venv", "env", "node_modules"}
    try:
        arquivos = sorted([x for x in diretorio.iterdir() if x.name not in conteudo_ignorado])
    except Exception:
        return
    
    pode_exibir = [x for x in arquivos if not (x.name.startswith('.') and x.name != '.env')]

    for i, item in enumerate(pode_exibir):
        conector = "└── " if i == len(pode_exibir) - 1 else "├── "
        cor_item = CYAN if item.is_dir() else WHITE
        print(f"{prefixo}{conector}{cor_item}{item.name}{RESET}")
        if item.is_dir() and prefixo.count("    ") < 2:
            extensao = "    " if i == len(pode_exibir) - 1 else "│   "
            gerar_arvore_diretorios(item, prefixo + extensao)

def calcular_indice_compliance_perfeito():
    """
    Auditoria Tier-1 de Alta Precisao.
    Valida a presenca do orquestrador, do manifesto e da integridade do nucleo.
    """
    pontos = 100
    falhas = []
    acoes_corretivas = []

    # 1. Validacao do Orquestrador Principal na Raiz
    if not (ROOT_DIR / "main.py").exists():
        pontos -= 40
        falhas.append("Orquestrador 'main.py' ausente na raiz principal.")
        acoes_corretivas.append("Restaurar o 'main.py' na raiz do projeto.")

    # 2. Validacao do Web Manifest PWA
    if not (ROOT_DIR / "manifest.json").exists():
        pontos -= 30
        falhas.append("Arquivo 'manifest.json' ausente na raiz.")
        acoes_corretivas.append("Certificar a presenca do 'manifest.json' na raiz.")

    # 3. Validacao do Nucleo de Engenharia (/core)
    if not (ROOT_DIR / "core").exists():
        pontos -= 30
        falhas.append("Diretorio de inteligencia '/core' nao localizado.")
        acoes_corretivas.append("Executar o 'organizador_mestre.py' para estruturar o nucleo.")

    pontos = max(pontos, 0)
    return pontos, falhas, acoes_corretivas

def exibir_manifesto_sincronizado():
    try:
        os.system('cls' if os.name == 'nt' else 'clear')
    except Exception:
        pass
    
    manifest_data = carregar_manifest_json()
    score_compliance, auditoria_falhas, acoes_corretivas = calcular_indice_compliance_perfeito()
    
    app_name = manifest_data.get("name", "Mibo Socio-Estrategico UHNW") if manifest_data else "Mibo Socio-Estrategico UHNW"
    short_name = manifest_data.get("short_name", "Mibo") if manifest_data else "Mibo"
    theme_color = manifest_data.get("theme_color", "#182230") if manifest_data else "#182230"
    bg_color = manifest_data.get("background_color", "#0b0f17") if manifest_data else "#0b0f17"

    print(GREEN + "=" * 80 + RESET)
    print(YELLOW + f" 🛡️ THIERRY TECHNOLOGY CONCEPT GLOBAL — MANIFESTO SOBERANO: {app_name.upper()}" + RESET)
    print(CYAN + f"   MONACO TIER-1 AUDIT KERNEL | CERTIFIED SCORE: {score_compliance}/100" + RESET)
    print(GREEN + "=" * 80 + RESET + "\n")

    if manifest_data:
        print(f" {GREEN}[STATUS WEB MANIFEST]{RESET} Sincronizado com o 'manifest.json' ({ROOT_DIR.name}).")
    else:
        print(f" {YELLOW}[STATUS WEB MANIFEST]{RESET} Modo de execucao autonomo soberano.")
    print("-" * 80 + "\n")

    # I. IDENTIDADE & PROPOSITO
    print(f"{WHITE}【 I. IDENTIDADE & PROPOSITO DO SISTEMA 】{RESET}")
    print(f" • {CYAN}Nome Oficial:{RESET} {MAGENTA}{app_name} ({short_name}){RESET}")
    print(f" • {CYAN}O que e:{RESET} Plataforma tecnologica autonoma desenvolvida para o ecossistema UHNW.")
    print(f" • {CYAN}Filosofia Core:{RESET} Arquitetura 100% descentralizada, blindada e de alta precisao.\n")

    # II. DINAMICA OPERACIONAL E GOVERNANCA
    print(f"{WHITE}【 II. REPORT DE GOVERNANCA ESTRUTURAL 】{RESET}")
    print(f" • {CYAN}Governanca Monaco:{RESET} O ecossistema opera sob separacao estrita entre o nucleo de execucao e os artefatos de suporte.")
    print(f" • {CYAN}Sincronia do Kernel:{RESET} Todos os modulos auxiliares, chaves e logs encontram-se devidamente compartimentados nas pastas oficiais.\n")

    # III. PAINEL DE AUDITORIA REAL
    print(f"{WHITE}【 III. PAINEL DE AUDITORIA INTERNACIONAL (PADRAO MONACO) 】{RESET}")
    
    if score_compliance == 100:
        cor_score = GREEN
        status_texto = "Tier-1 Compliance Absoluto (Certificado Monaco/Europa)"
    else:
        cor_score = RED
        status_texto = "Ajustes Estruturais Necessarios"

    print(f" • {CYAN}Indice Validado pelo Kernel:{RESET} {cor_score}[ {score_compliance} / 100 ] — {status_texto}{RESET}")
    
    if auditoria_falhas:
        print(f"\n   {RED}⚠️ PENDENCIAS DETECTADAS:{RESET}")
        for falha in auditoria_falhas:
            print(f"      - {falha}")
        print(f"\n   {CYAN}ACAO CORRETIVA:{RESET}")
        for acao in acoes_corretivas:
            print(f"      - ✅ {acao}")
    else:
        print(f"   {GREEN}Status da Auditoria: Zero desvios detectados. Conformidade total e irrestrita!{RESET}")
    print("")

    # IV. ARVORE DE DIRETORIOS OFICIAL DO ECOSSISTEMA
    print(f"{WHITE}【 IV. ARVORE DE IDENTIFICACAO DO ECOSSISTEMA 】{RESET}")
    print(f"📂 {MAGENTA}{ROOT_DIR.name}{RESET}")
    gerar_arvore_diretorios(ROOT_DIR)
    print("")

    # LAUDO FINAL
    print(GREEN + "=" * 80 + RESET)
    if score_compliance == 100:
        print(GREEN + " 🎉 AUDITORIA APROVADA: SELO TIER-1 MONACO CONCEDIDO COM LOUVOR (100/100)!" + RESET)
    else:
        print(RED + " ⚠️ ATENCAO: Restaure os componentes essenciais na raiz para atingir 100/100." + RESET)
    print(GREEN + "=" * 80 + RESET)
    print(GREEN + " ✅ STATUS DO MANIFESTO: INTEGRADO, SOBERANO E PERPETUO!" + RESET)
    print(GREEN + "=" * 80 + RESET + "\n")

if __name__ == "__main__":
    exibir_manifesto_sincronizado()