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
MIBO SOVEREIGN ENGINE - IP PROTECTOR & BLINDAGE TOOL
---------------------------------------------------
Este motor varre o projeto para injetar os cabecalhos oficiais de protecao
de Propriedade Intelectual e Acordo de Confidencialidade (NDA).
"""

import os
import datetime

# Cabecalho Institucional de Elite (Tier-1 Monaco Standards)
CABECALHO_PROTECAO = f"""# -*- coding: utf-8 -*-
\"\"\"
===========================================================================
THIERRY TECHNOLOGY CONCEPT GLOBAL © {datetime.datetime.now().year} | ALL RIGHTS RESERVED
MIBO SOVEREIGN INTELLIGENCE FRAMEWORK - PROPRIETARY TECH DIRECTIVE
===========================================================================
NOTICE: This software source code and its mathematical algorithms are the 
intellectual property of Thierry Technology Concept Global.

Unauthorized 
distribution, reverse engineering, or usage without a signed NDA/License 
agreement is strictly prohibited under international copyright frameworks.
===========================================================================
\"\"\"
"""

def aplicar_blindagem_patrimonial():
    print("=" * 65)
    print("   MIBO SOVEREIGN ENGINE - INTELLECTUAL PROPERTY BLINDAGE")
    print("   Thierry Technology Concept Global | Deep Tech Governance")
    print("=" * 65)

    arquivos_protegidos = 0

    # Varre todos os arquivos do projeto
    for root, dirs, files in os.walk('.'):
        # Ignora pastas do sistema ou arquivos de teste temporarios
        if any(ignored in root for ignored in ['.git', '__pycache__', 'venv', '.vscode', 'generated', 'pdfs_finals']):
            continue
            
        for file in files:
            # Ignora o proprio script de blindagem para nao duplicar
            if file.endswith('.py') and file != 'blindar_codigo.py':
                filepath = os.path.join(root, file)
                
                try:
                    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                        conteudo_original = f.read()

                    # Verifica se o arquivo ja possui a blindagem ativa da Thierry Tech
                    if "THIERRY TECHNOLOGY CONCEPT GLOBAL" in conteudo_original:
                        print(f"  • SEGURO: {file} ja possui blindagem de IP ativa.")
                        continue

                    # Injeta o cabecalho no topo do arquivo de codigo
                    conteudo_blindado = CABECALHO_PROTECAO + "\n" + conteudo_original
                    
                    with open(filepath, 'w', encoding='utf-8') as f:
                        f.write(conteudo_blindado)
                    
                    print(f"  🔒 BLINDADO: Notificacao de IP inserida em {file}")
                    arquivos_protegidos += 1
                except Exception as e:
                    print(f"  ⚠️  Erro ao processar o arquivo {file}: {str(e)}")

    print("-" * 65)
    print(f"🏆 GESTAO DE GOVERNANCA CONCLUIDA COM SUCESSO!")
    print(f"   Foram blindados {arquivos_protegidos} modulos de software ativos.")
    print("   Seu codigo-fonte agora carrega protecao legal institucional.")
    print("=" * 65)

if __name__ == '__main__':
    aplicar_blindagem_patrimonial()