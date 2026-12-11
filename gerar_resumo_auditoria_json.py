# -*- coding: utf-8 -*-
import json
import os
import subprocess
import sys

ROOT = r"c:\projetos python\THIERRY_TECHNOLOGY_CORE\THIERRY_TECH_CORE_2026"
AUDITOR = os.path.join(ROOT, "auditor_i18n_pdf.py")
JSON_COMPLETO = os.path.join(ROOT, "auditoria_pdfs.json")
JSON_RESUMO = os.path.join(ROOT, "resumo_para_ia.json")

if not os.path.isfile(JSON_COMPLETO):
    subprocess.run([sys.executable, "-u", AUDITOR, "--json-out", JSON_COMPLETO], cwd=ROOT, check=False)

with open(JSON_COMPLETO, "r", encoding="utf-8") as f:
    raw = json.load(f)

itens = raw if isinstance(raw, list) else raw.get("cenarios") or raw.get("resultados") or raw.get("pdfs") or [raw]
resumo = []

for item in (itens if isinstance(itens, list) else []):
    if not isinstance(item, dict):
        continue
    nome = item.get("cenario") or item.get("pdf") or item.get("nome") or "item"
    nota = item.get("nota") or item.get("score") or item.get("nota_final")
    pendencias = []
    for chave in ("metricas", "detalhes", "pendencias", "problemas"):
        val = item.get(chave)
        if isinstance(val, list):
            for m in val:
                if isinstance(m, dict):
                    st = str(m.get("estado") or m.get("status") or "")
                    if any(k in st.upper() for k in ("AMARELO", "VERMELHO", "FALTA", "AJUSTAR", "ERRO")):
                        pendencias.append({
                            "metrica": m.get("metrica") or m.get("nome"),
                            "estado": st,
                            "onde": m.get("onde") or m.get("origem"),
                            "msg": m.get("detalhe") or m.get("mensagem") or m.get("pendencia"),
                        })
        elif isinstance(val, dict):
            pendencias.append({chave: val})
    resumo.append({"nome": nome, "nota": nota, "pendencias": pendencias})

saida = resumo if resumo else raw
with open(JSON_RESUMO, "w", encoding="utf-8") as f:
    json.dump(saida, f, ensure_ascii=False, indent=2)

print(json.dumps(saida, ensure_ascii=False, indent=2))