# -*- coding: utf-8 -*-
"""
Script de Inspecao — 02_Super_Retorno_Financeiro_EN.pdf
Localiza exatamente onde aparecem termos/acentos em PT no PDF final,
gera uma copia de backup do PDF e salva um relatorio detalhado em TXT.
"""

from datetime import datetime
import os
import re
import shutil
from typing import Dict, List, Tuple

try:
    from pypdf import PdfReader
except ImportError:
    from PyPDF2 import PdfReader  # type: ignore

PADRAO_ACENTO = re.compile(r"[ãõçáéíóúâêôàÃÕÇÁÉÍÓÚÂÊÔÀ]")
PADRAO_TERMOS_PT = re.compile(
    r"\b(an[aá]lise|an[aá]lises|lideran[cç]a|retorno|financeiro|cen[aá]rio|cen[aá]rios|"
    r"m[oó]dulo|m[oó]dulos|risco|riscos|perda|perdas|valor|valores|taxa|taxas|"
    r"mercado|segmento|gest[aã]o|preserva[cç][aã]o|imagem|reten[cç][aã]o|"
    r"assegurado|dedut[ií]vel|certifica[cç][aã]o|autenticidade|chancela|titular|"
    r"emiss[aã]o|relat[oó]rio|patrim[oó]nio|or[cç]amento|diagn[oó]stico|proje[cç][aã]o)\b",
    flags=re.IGNORECASE,
)


def _resolver_caminho_pdf(nome_arquivo: str = "02_Super_Retorno_Financeiro_EN.pdf") -> str:
    base_dir = os.path.dirname(os.path.abspath(__file__))
    candidatos = [
        os.path.join(base_dir, "pdfs_finais", nome_arquivo),
        os.path.join(os.path.dirname(base_dir), "pdfs_finais", nome_arquivo),
        os.path.abspath(os.path.join("pdfs_finais", nome_arquivo)),
    ]
    for c in candidatos:
        if os.path.isfile(c):
            return c
    return candidatos[0]


def inspecionar_pdf_en(caminho_pdf: str) -> Tuple[str, Dict[str, str]]:
    linhas_log: List[str] = []
    agora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    linhas_log.append("=" * 80)
    linhas_log.append(f"INSPECAO DE ERROS EN — {agora}")
    linhas_log.append(f"Arquivo alvo: {os.path.abspath(caminho_pdf)}")
    linhas_log.append("=" * 80)

    if not os.path.isfile(caminho_pdf):
        msg = f"[ERRO] Arquivo nao encontrado: {caminho_pdf}"
        linhas_log.append(msg)
        return "\n".join(linhas_log), {}

    st = os.stat(caminho_pdf)
    dt_mod = datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
    linhas_log.append(f"Tamanho: {st.st_size} bytes | Ultima modificacao: {dt_mod}")

    # Gera copia de backup antes de qualquer ajuste
    pasta_inspecao = os.path.join(os.path.dirname(os.path.abspath(caminho_pdf)), "_inspecao_copias")
    os.makedirs(pasta_inspecao, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    copia_pdf = os.path.join(pasta_inspecao, f"copia_{ts}_{os.path.basename(caminho_pdf)}")
    shutil.copy2(caminho_pdf, copia_pdf)
    linhas_log.append(f"Copia de seguranca salva em: {copia_pdf}")

    reader = PdfReader(caminho_pdf)
    linhas_log.append(f"Total de paginas: {len(reader.pages)}\n")

    achados_por_pagina: Dict[str, str] = {}

    for num_pag, page in enumerate(reader.pages, start=1):
        texto = page.extract_text() or ""
        texto_normalizado = re.sub(r"\s+", " ", texto).strip()
        achados_por_pagina[f"pagina_{num_pag}"] = texto_normalizado

        acentos = PADRAO_ACENTO.findall(texto)
        termos_pt = PADRAO_TERMOS_PT.findall(texto)

        linhas_log.append("-" * 80)
        linhas_log.append(
            f"PAGINA {num_pag} | {len(texto.strip())} chars | "
            f"Acentos: {len(acentos)} {sorted(set(a.lower() for a in acentos))} | "
            f"Termos PT: {sorted(set(t.lower() for t in termos_pt))}"
        )

        # Mostra linhas ou trechos onde ha acento ou termo em PT
        for match in PADRAO_TERMOS_PT.finditer(texto_normalizado):
            ini = max(0, match.start() - 45)
            fim = min(len(texto_normalizado), match.end() + 45)
            trecho = texto_normalizado[ini:fim]
            linhas_log.append(f"  [TERMO PT '{match.group(0)}'] ...{trecho}...")

        for match in PADRAO_ACENTO.finditer(texto_normalizado):
            ini = max(0, match.start() - 45)
            fim = min(len(texto_normalizado), match.end() + 45)
            trecho = texto_normalizado[ini:fim]
            linhas_log.append(f"  [ACENTO '{match.group(0)}'] ...{trecho}...")

    linhas_log.append("\n" + "=" * 80)
    linhas_log.append("DIAGNOSTICO RAPIDO:")
    linhas_log.append(
        "Se 'ANÁLISE DE LIDERANÇA FACIAL' aparecer em todas as paginas apos\n"
        "'THIERRY TECHNOLOGY CONCEPT GLOBAL', verifique:\n"
        "1) core/gerador_dossies_master.py -> _garantir_marca_agua_integral(..., lang=lang)\n"
        "2) core/padrao_pdf.py -> aplicar_marca_dagua_padrao(...)\n"
        "3) Se algum outro script roda apos compilar_dossies_master e carimba marca d'agua fixa."
    )
    linhas_log.append("=" * 80)

    relatorio_texto = "\n".join(linhas_log)
    caminho_relatorio = os.path.join(pasta_inspecao, f"relatorio_{ts}_02_Super_Retorno_Financeiro_EN.txt")
    with open(caminho_relatorio, "w", encoding="utf-8") as f:
        f.write(relatorio_texto)

    print(relatorio_texto)
    print(f"\n[OK] Relatorio salvo em: {caminho_relatorio}")
    return relatorio_texto, achados_por_pagina


if __name__ == "__main__":
    alvo = _resolver_caminho_pdf("02_Super_Retorno_Financeiro_EN.pdf")
    inspecionar_pdf_en(alvo)