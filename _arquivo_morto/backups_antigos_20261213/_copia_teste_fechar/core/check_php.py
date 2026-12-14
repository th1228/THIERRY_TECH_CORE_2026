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

import subprocess
import re
import sys

# Versoes seguras minimas lancadas pela PHP Foundation em Outubro de 2026
SAFE_VERSIONS = {
    "8.2": (8, 2, 35),
    "8.3": (8, 3, 36),
    "8.4": (8, 4, 27),
    "8.5": (8, 5, 12),
}

def get_php_version():
    try:
        result = subprocess.run(["php", "-v"], capture_output=True, text=True, check=True)
        first_line = result.stdout.splitlines()[0]
        # Exemplo de saida: PHP 8.3.14 (cli) ...
        match = re.search(r"PHP\s+(\d+)\.(\d+)\.(\d+)", first_line)
        if match:
            return int(match.group(1)), int(match.group(2)), int(match.group(3)), first_line
    except (subprocess.SubprocessError, FileNotFoundError):
        return None
    return None

def main():
    print("=== Verificador de Vulnerabilidade do PHP (PHP2Shell) ===")
    php_info = get_php_version()
    
    if not php_info:
        print("\n[!] O executavel do PHP nao foi encontrado no PATH do sistema.")
        print("    Se o seu projeto roda em containers Docker ou servidores remotos, verifique a imagem base.")
        return

    major, minor, patch, full_string = php_info
    print(f"\nVersao detectada: {full_string}")
    
    version_key = f"{major}.{minor}"
    
    # Abaixo de 8.2 (ex: 8.1, 7.4, etc.) ja estao em Fim de Vida (EOL) e nao receberao patch oficial
    if major < 8 or (major == 8 and minor < 2):
        print("\n[ALERTA CRITICO] Voce esta usando uma versao do PHP abaixo da 8.2 (End-of-Life).")
        print("    Essa versao NAO recebeu patch oficial da fundacao PHP e esta altamente vulneravel!")
        sys.exit(1)
        
    if version_key in SAFE_VERSIONS:
        safe_major, safe_minor, safe_patch = SAFE_VERSIONS[version_key]
        if (major, minor, patch) < (safe_major, safe_minor, safe_patch):
            print(f"\n[ALERTA] Sua versao ({major}.{minor}.{patch}) e VULNERAVEL ao PHP2Shell!")
            print(f"    -> Acao necessaria: Atualize imediatamente para o PHP {safe_major}.{safe_minor}.{safe_patch} ou superior.")
            sys.exit(1)
        else:
            print(f"\n[SEGURO] Sua versao do PHP ({major}.{minor}.{patch}) ja possui o patch de correcao aplicado.")
    else:
        print(f"\n[AVISO] Versao {version_key} nao mapeada. Certifique-se de que esta utilizando uma versao segura.")

if __name__ == "__main__":
    main()