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

import sqlite3
import os

# Caminho para o banco dentro da pasta 'database' que voce ja tem
db_path = os.path.join('database', 'sistema_seguro.db')

def configurar_banco():
    # Garante que a pasta existe (so por seguranca)
    if not os.path.exists('database'):
        os.makedirs('database')
        
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Cria a tabela de permissoes (RBAC)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS permissao_scanner (
            id_scanner TEXT PRIMARY KEY,
            permissao_nivel TEXT,
            liberado INTEGER
        )
    ''')
    
    # Insere um scanner de teste (o seu admin)
    cursor.execute("INSERT OR IGNORE INTO permissao_scanner VALUES ('THIERRY_ADMIN', 'ADMIN', 1)")
    
    conn.commit()
    conn.close()
    print("Banco de dados configurado com sucesso!")

if __name__ == "__main__":
    configurar_banco()