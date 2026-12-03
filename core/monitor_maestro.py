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
import os
import json
import datetime
import psutil

CHECKLIST_FILE = "checklist_15_dias.json"

def executar_monitoramento():
    agora = datetime.datetime.now()
    data_hoje = agora.date()
    hora_hoje = agora.strftime("%H:%M:%S")

    cpu_geral = psutil.cpu_percent(interval=1)
    ram_pc = psutil.virtual_memory().percent

    print(f"\n--- [MONITORAMENTO SISTEMA] Sincronizacao Ativa ---")
    print(f"[{data_hoje} {hora_hoje}] - CPU: {cpu_geral}% | RAM: {ram_pc}%")

    # Carrega o checklist existente para nao perder o que ja foi guardado
    checklist = {}
    if os.path.exists(CHECKLIST_FILE):
        with open(CHECKLIST_FILE, "r", encoding="utf-8") as f:
            try:
                checklist = json.load(f)
            except json.JSONDecodeError:
                checklist = {}

    # Se o ficheiro nao existir ou estiver vazio, cria o ciclo de 15 dias a partir de hoje
    if not checklist:
        for i in range(1, 16):
            d = data_hoje + datetime.timedelta(days=i-1)
            checklist[f"Dia {i}"] = {
                "data": str(d),
                "status": "Pendente",
                "ram_app_mb": 0.0,
                "api_ok": False
            }

    # Atualiza o status: Tudo o que for igual ou anterior a data de hoje vira "Concluido"
    for k, v in checklist.items():
        data_item = datetime.date.fromisoformat(v["data"])
        if data_item <= data_hoje:
            v["status"] = "Concluido"
        else:
            v["status"] = "Pendente"

    # Salva o ficheiro atualizado em JSON
    with open(CHECKLIST_FILE, "w", encoding="utf-8") as f:
        json.dump(checklist, f, indent=4, ensure_ascii=False)

    print(f"\n--- CICLO ATUALIZADO DE 15 DIAS ---")
    for k, v in checklist.items():
        icone = "✅ Concluido" if v["status"] == "Concluido" else "⏳ Pendente"
        destaque = " <--- HOJE" if v["data"] == str(data_hoje) else ""
        print(f"{k} ({v['data']}): {icone}{destaque}")
    print("-" * 50 + "\n")

if __name__ == "__main__":
    executar_monitoramento()