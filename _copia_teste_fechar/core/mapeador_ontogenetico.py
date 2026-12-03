# -*- coding: utf-8 -*-
# =====================================================================
# THIERRY TECHNOLOGY CONCEPT GLOBAL © 2026
# MIBO SOVEREIGN INTELLIGENCE - MAPEADOR & TELEMETRIA PSIQUICA DINAMICA
# Versao: 2.2.0 - Dynamic Runtime Inspector & Ontogenetic Mapping
# =====================================================================

import os
import sys
from pathlib import Path

# Garante que o Python enxergue a raiz do projeto e o diretorio core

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

script_dir = os.path.dirname(os.path.abspath(__file__))
raiz_projeto = os.path.abspath(os.path.join(script_dir, "..")) if "core" in script_dir else script_dir
if raiz_projeto not in sys.path:
    sys.path.append(raiz_projeto)

core_dir = os.path.join(raiz_projeto, "core")
if core_dir not in sys.path:
    sys.path.append(core_dir)

# Tenta importar a memoria comum para fazer a leitura dinamica dos estados
try:
    from memoria_comum import instancia_memoria as memoria
    tem_memoria = True
except ImportError:
    try:
        from core.memoria_comum import instancia_memoria as memoria
        tem_memoria = True
    except ImportError:
        tem_memoria = False

# Cores ANSI para o padrao High-Tech
VERDE = "\033[92m"
AMARELO = "\033[93m"
CIANO = "\033[96m"
BRANCO = "\033[97m"
CINZA = "\033[90m"
MAGENTA = "\033[95m"
NEGRITO = "\033[1m"
RESET = "\033[0m"

def inspecionar_estado_psiquico():
    """Le os registos ativos da memoria comum gerados pelo modulo psiquico."""
    if not tem_memoria:
        return "Indisponivel (Memoria comum nao detetada no escopo atual)"
    
    status = memoria.ler_dados("PSICO_STATUS") or "Inativo / Aguardando Execucao"
    laudo = memoria.ler_dados("laudo_psiquico") or "Nenhum laudo registado"
    frequencia = memoria.ler_dados("FREQUENCIA_SONICA") or "528.0"
    coerencia = memoria.ler_dados("COERENCIA_BIOGINICA") or "0.0000"
    
    return {
        "status": status,
        "laudo": laudo,
        "frequencia": frequencia,
        "coerencia": coerencia
    }

def desenhar_arvore_dinamica():
    os.system('cls' if os.name == 'nt' else 'clear')
    
    print(VERDE + "=" * 105 + RESET)
    print(AMARELO + "   THIERRY TECHNOLOGY CONCEPT GLOBAL • MAPA DINAMICO & TELEMETRIA PSIQUICA" + RESET)
    print(CIANO + "   INSPECAO EM TEMPO REAL DO MOTOR DE ONTOGENESE BIOMETRICA" + RESET)
    print(VERDE + "=" * 105 + RESET + "\n")

    raiz = Path(raiz_projeto)
    print(f"{BRANCO}📁 Raiz do Projeto:{RESET} {CINZA}{raiz}{RESET}\n")

    # Recolhe os dados diretamente da memoria do ecossistema
    telemetria = inspecionar_estado_psiquico()

    print(f"{BRANCO}[DIAGRAMA DA ARVORE DO ECOSSISTEMA & ESTADO ATIVO]:{RESET}")
    print(f" └── THIERRY_TECH_CORE_2026/")
    print(f"     ├── {CIANO}main.py{RESET} {CINZA}(Ponto de Entrada FastAPI - Porta 801){RESET}")
    print(f"     ├── {CIANO}biometria.py{RESET} {CINZA}(Fonte de Telemetria e Fatores de Perturbacao){RESET}")
    print(f"     └── {AMARELO}core/{RESET}")
    print(f"         ├── c2_sovereign_intelligence.py {CINZA}(Nucleo C2){RESET}")
    print(f"         ├── mibo_adaptive_neural_core.py {CINZA}(Nucleo Neural Adaptativo){RESET}")
    print(f"         ├── mibo_security_sovereign.py  {CINZA}(Seguranca Soberana){RESET}")
    print(f"         ├── mibo_quantum_shield.py      {CINZA}(Escudo Quantico){RESET}")
    print(f"         ├── {VERDE}modulo_psiquico.py{RESET} {BRANCO}ativo [{MAGENTA}{NEGRITO}\"FREQUENCIA DE DEUS\" - 528 Hz{RESET}{BRANCO}]{RESET}")
    print(f"         └── {AMARELO}storage/{RESET}")
    print(f"             └── {CINZA}sovereign_international_audit_*.log{RESET}")

    print("\n" + VERDE + "-" * 105 + RESET)
    print(MAGENTA + " 🧬 [TELEMETRIA DO MODULO PSIQUICO EM TEMPO REAL]:" + RESET)
    if isinstance(telemetria, dict):
        print(f"    • Estado do Modulo   -> {BRANCO}{telemetria['status']}{RESET}")
        print(f"    • Frequencia Sonica  -> {CIANO}{telemetria['frequencia']} Hz{RESET}")
        print(f"    • Coerencia Biogenica-> {VERDE}{telemetria['coerencia']}{RESET}")
        print(f"    • Ultimo Laudo       -> {AMARELO}\"{telemetria['laudo']}\"{RESET}")
    else:
        print(f"    • {telemetria}")
    print(VERDE + "-" * 105 + RESET + "\n")

if __name__ == "__main__":
    desenhar_arvore_dinamica()