# -*- coding: utf-8 -*-
"""
Diagnóstico rápido (somente leitura):
1. Lista os PDFs em pdfs_finais/ com data/hora e tamanho.
2. Procura termos bloqueados e termos residuais PT/EN nos ficheiros .py e .json.
"""

from datetime import datetime
from pathlib import Path
import re


TERMOS_ALVO = [
    r"herpes",
    r"simplex",
    r"diagn[óo]stico",
    r"hidrata[çc][ãa]o",
    r"proje[çc][ãa]o",
    r"recomenda[çc][ãa]o",
    r"selamento",
    r"couro cabeludo",
    r"queda capilar",
]

PASTAS_IGNORAR = {
    ".git",
    "__pycache__",
    "_snapshot_antes_reparo",
    "_copia_teste_limpo",
    "_copia_teste_trinca",
    "venv",
    ".venv",
    "env",
}


def listar_pdfs(raiz: Path) -> None:
    print("=== 1. PDFS EM pdfs_finais/ ===")
    pasta_pdfs = raiz / "pdfs_finais"
    if not pasta_pdfs.exists():
        print("  [AVISO] Pasta pdfs_finais/ não encontrada.")
        return

    pdfs = sorted(pasta_pdfs.rglob("*.pdf"))
    if not pdfs:
        print("  [AVISO] Nenhum .pdf encontrado em pdfs_finais/.")
        return

    for pdf in pdfs:
        st = pdf.stat()
        dt = datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
        kb = st.st_size / 1024
        rel = pdf.relative_to(raiz)
        print(f"  {dt} | {kb:6.1f} KB | {rel}")


def procurar_termos(raiz: Path) -> None:
    print("\n=== 2. OCORRÊNCIAS EM .py E .json ===")
    padroes = [(pat, re.compile(pat, flags=re.IGNORECASE)) for pat in TERMOS_ALVO]
    total_achados = 0

    for arq in sorted(raiz.rglob("*")):
        if not arq.is_file():
            continue
        if any(parte in PASTAS_IGNORAR for parte in arq.parts):
            continue
        if arq.suffix.lower() not in {".py", ".json"}:
            continue

        try:
            texto = arq.read_text(encoding="utf-8", errors="replace")
        except Exception as exc:
            print(f"  [ERRO LEITURA] {arq.relative_to(raiz)}: {exc}")
            continue

        for num_linha, linha in enumerate(texto.splitlines(), start=1):
            for pat, regex in padroes:
                if regex.search(linha):
                    total_achados += 1
                    trecho = linha.strip()
                    if len(trecho) > 110:
                        trecho = trecho[:107] + "..."
                    print(f"  [{pat}] {arq.relative_to(raiz)}:{num_linha} -> {trecho}")
                    if total_achados >= 60:
                        print("  ... (limite de 60 ocorrências atingido)")
                        return

    if total_achados == 0:
        print("  Nenhuma ocorrência encontrada nos .py e .json.")


def main() -> None:
    raiz = Path(__file__).resolve().parent
    listar_pdfs(raiz)
    procurar_termos(raiz)


if __name__ == "__main__":
    main()