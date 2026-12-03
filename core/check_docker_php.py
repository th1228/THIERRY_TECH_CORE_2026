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

import os
import re

def scan_project_for_php_docker(base_dir):
    print(f"=== Varrendo diretorio em busca de referencias ao PHP no Docker/Servidores ===")
    print(f"Diretorio base: {base_dir}\n")
    
    found_dockerfiles = 0
    found_compose = 0

    for root, dirs, files in os.walk(base_dir):
        # Ignorar pastas virtuais ou de controle de versao
        if any(excluded in root for excluded in ['.git', '__pycache__', 'node_modules', 'venv']):
            continue
            
        for file in files:
            file_path = os.path.join(root, file)
            
            # Analisa Dockerfiles
            if file.lower() == "dockerfile" or file.lower().startswith("dockerfile."):
                found_dockerfiles += 1
                check_dockerfile_content(file_path)
                
            # Analisa arquivos Docker Compose
            elif file.lower() in ["docker-compose.yml", "docker-compose.yaml"]:
                found_compose += 1
                check_compose_content(file_path)

    print("\n--- Resumo da Varredura ---")
    print(f"Dockerfiles analisados: {found_dockerfiles}")
    print(f"Arquivos Docker Compose analisados: {found_compose}")

def check_dockerfile_content(path):
    try:
        with open(path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
            # Procura por imagens base do PHP (ex: php:8.2, php:8.3-fpm, etc.)
            matches = re.findall(r"FROM\s+([^\s]*php[^\s]*)", content, re.IGNORECASE)
            if matches:
                print(f"[ALERTA DOCKERFILE] Encontrado em: {path}")
                for img in matches:
                    print(f"    -> Imagem PHP utilizada: {img}")
                    if any(ver in img for ver in ["8.2", "8.3", "8.4", "8.5"]):
                        print(f"    [!] Verifique se a tag da imagem usa uma subversao corrigida (ex: >= 8.2.35 / 8.3.36).")
    except Exception as e:
        pass

def check_compose_content(path):
    try:
        with open(path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
            if "php" in content.lower():
                print(f"[COMPOSE] Mencao ao PHP encontrada em: {path}")
    except Exception as e:
        pass

if __name__ == "__main__":
    # Pega o diretorio atual onde o script esta rodando
    current_dir = os.getcwd()
    scan_project_for_php_docker(current_dir)