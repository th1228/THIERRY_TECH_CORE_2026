# -*- coding: utf-8 -*-
import pathlib
import re

raiz = pathlib.Path(__file__).resolve().parent
alvo = raiz / "core" / "tricologia_ultra_avancada.py"

if not alvo.exists():
    print("Ficheiro não encontrado:", alvo)
    raise SystemExit(1)

linhas = alvo.read_text(encoding="utf-8", errors="replace").splitlines()
print(f"Total de linhas em {alvo.name}: {len(linhas)}\n")

palavras_chave = (
    "drawstring",
    "drawtext",
    "textobject",
    "showpage",
    "paragraph(",
    "spacer(",
    "table(",
    "simpledoctemplate",
    "canvas(",
    "pagina 1",
    "página 1",
    "page 1",
    "cabecalho",
    "cabeçalho",
    "sumario",
    "sumário",
    "resumo",
)

ocorrencias = []
for idx, ln in enumerate(linhas, start=1):
    low = ln.lower()
    if any(k in low for k in palavras_chave):
        ocorrencias.append((idx, ln))

print(f"Linhas relevantes encontradas: {len(ocorrencias)}")
for idx, ln in ocorrencias[:45]:
    print(f"  L{idx:04d}: {ln.rstrip()}")

# Mostra também onde ficam as definições de funções principais
print("\n--- FUNÇÕES NO FICHEIRO ---")
for idx, ln in enumerate(linhas, start=1):
    if re.match(r"^\s*(async\s+)?def\s+\w+", ln):
        print(f"  L{idx:04d}: {ln.strip()}")