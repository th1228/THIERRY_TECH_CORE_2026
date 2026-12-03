# -*- coding: utf-8 -*-
"""
Localizador cirúrgico (somente leitura):
1. Identifica ficheiros em core/ relacionados a tricologia, carta UHNW e modelagem.
2. Aponta linhas exatas com termos bloqueados ou residuais de idioma.
"""

from pathlib import Path
import re


TERMOS = [
    r"herpes",
    r"simplex",
    r"diagn[óo]stico",
    r"hidrata[çc][ãa]o",
    r"proje[çc][ãa]o",
    r"recomenda[çc][ãa]o",
    r"selamento",
    r"capilar",
    r"densidade",
    r"fios",
    r"couro cabeludo",
    r"queda capilar",
]

ALVOS_PALAVRAS = ("tricologia", "carta", "uhnw", "modelagem", "dossie")


def main() -> None:
    raiz = Path(__file__).resolve().parent
    core = raiz / "core"
    if not core.exists():
        print("[ERRO] Pasta core/ não encontrada.")
        return

    print("=== 1. FICHEIROS RELEVANTES EM core/ ===")
    relevantes: list[Path] = []
    for arq in sorted(core.rglob("*.py")):
        if "__pycache__" in arq.parts:
            continue
        nome = arq.name.lower()
        if any(p in nome for p in ALVOS_PALAVRAS):
            relevantes.append(arq)
            print(f"  • {arq.relative_to(raiz)}")

    print("\n=== 2. LINHAS COM TERMOS ALVO ===")
    compilados = [(pat, re.compile(pat, flags=re.IGNORECASE)) for pat in TERMOS]
    total = 0

    for arq in relevantes:
        linhas = arq.read_text(encoding="utf-8", errors="replace").splitlines()
        for idx, linha in enumerate(linhas, start=1):
            for pat, rx in compilados:
                if rx.search(linha):
                    total += 1
                    trecho = linha.strip()
                    if len(trecho) > 105:
                        trecho = trecho[:102] + "..."
                    print(f"  [{pat}] {arq.relative_to(raiz)}:{idx} -> {trecho}")
                    if total >= 80:
                        print("  ... (limite de 80 linhas atingido)")
                        return

    if total == 0:
        print("  Nenhuma ocorrência encontrada nos ficheiros filtrados.")


if __name__ == "__main__":
    main()