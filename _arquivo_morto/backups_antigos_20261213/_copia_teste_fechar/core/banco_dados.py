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
import sys
import os
import sqlite3

# --- CORRECAO DE CAMINHO E CONEXAO ESTRUTURAL ---
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.append(ROOT_DIR)

try:
    from memoria_comum import instancia_memoria as memoria
except ImportError:
    class MemoriaMock:
        def __init__(self):
            self._dados = {}

        def salvar_dados(self, chave, valor):
            self._dados[chave] = valor
            return True

        def registrar(self, chave, valor):
            self._dados[chave] = valor
            return True

        def ler_dados(self, chave):
            return self._dados.get(chave)
    memoria = MemoriaMock()
# -----------------------------------------------

# Caminho do banco de dados centralizado na pasta 'storage'
DB_PATH = os.path.join(ROOT_DIR, 'storage', 'thierry_tech_global.db')

def inicializar_banco():
    """Cria a estrutura da tabela se ela nao existir e sincroniza com a memoria 🧠."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute('''CREATE TABLE IF NOT EXISTS clientes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, 
                    nome TEXT, 
                    bio_age REAL, 
                    osteometria TEXT, 
                    status TEXT DEFAULT 'ativo')''')
    conn.commit()
    conn.close()
    
    try:
        memoria.salvar_dados("banco_status", {"status": "inicializado", "path": DB_PATH})
    except Exception:
        pass

def salvar_cliente(nome, bio_age, osteometria):
    """Salva um novo registro no banco e atualiza a Memoria Comum 🧠."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute('INSERT INTO clientes (nome, bio_age, osteometria) VALUES (?, ?, ?)', 
                 (nome, bio_age, osteometria))
    conn.commit()
    conn.close()
    print(f"[BANCO] {nome} registrado com sucesso.")
    
    try:
        memoria.salvar_dados("ultimo_cliente_salvo", {
            "nome": nome, 
            "bio_age": bio_age, 
            "osteometria": osteometria
        })
    except Exception:
        pass

def buscar_cliente(nome):
    """Busca um cliente especifico pelo nome."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM clientes WHERE nome = ?', (nome,))
    resultado = cursor.fetchone()
    conn.close()
    return resultado

def listar_todos():
    """Retorna todos os clientes cadastrados."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM clientes')
    todos = cursor.fetchall()
    conn.close()
    return todos

def processar(frame=None):
    """Funcao de compatibilidade direta com o orquestrador (main.py) 💻."""
    inicializar_banco()
    clientes = listar_todos()
    return {
        "status": "Banco operacional",
        "total_clientes": len(clientes),
        "clientes": clientes
    }

if __name__ == "__main__":
    inicializar_banco()
    print("Banco de dados configurado e integrado com sucesso.")