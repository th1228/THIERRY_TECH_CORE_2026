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


# --- PONTE DE MEMORIA AUTOMATICA (THIERRY TECH) ---
try:
    from memoria_comum import instancia_memoria as memoria
except ImportError:
    try:
        from core.memoria_comum import instancia_memoria as memoria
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
# ---------------------------------------------------

import sys, os

import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import asyncio
import aiohttp
import time

# Configuracao do alvo
TARGET_URL = "http://localhost:8000" 

async def testar_servidor(session, user_id):
    start_time = time.perf_counter()
    try:
        async with session.get(TARGET_URL, timeout=5) as response:
            if response.status == 200:
                latency = (time.perf_counter() - start_time) * 1000
                return True, latency
            return False, 0
    except Exception:
        return False, 0

async def stress_test():
    chunk_size = 10000        # Mantemos um lote estavel para nao sobrecarregar
    total_requisicoes = 500000 # O volume total que voce quer validar
    requisicoes_realizadas = 0
    
    print(f"Iniciando Teste de Estresse: {total_requisicoes} requisicoes.")
    
    async with aiohttp.ClientSession() as session:
        while requisicoes_realizadas < total_requisicoes:
            tasks = [testar_servidor(session, j) for j in range(chunk_size)]
            results = await asyncio.gather(*tasks)
            
            sucessos = sum(1 for r in results if r[0])
            latencia_media = sum(r[1] for r in results if r[0]) / (sucessos if sucessos > 0 else 1)
            
            requisicoes_realizadas += chunk_size
            output = f"Progresso: {requisicoes_realizadas}/{total_requisicoes} | Sucessos: {sucessos}/{chunk_size} | Latencia Media: {latencia_media:.2f}ms"
            print(output)
            
            with open("stress_test_completo.log", "a") as f:
                f.write(output + "\n")
            
            # Pequena pausa para o sistema respirar entre os lotes
            await asyncio.sleep(0.5)
    
    print("Teste finalizado com sucesso.")

if __name__ == "__main__":
    asyncio.run(stress_test())