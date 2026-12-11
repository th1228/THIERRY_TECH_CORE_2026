# -*- coding: utf-8 -*-
import os
import shutil
from typing import Dict


def _nome_copia_en(caminho_pdf: str) -> str:
    pasta = os.path.dirname(caminho_pdf)
    nome, ext = os.path.splitext(os.path.basename(caminho_pdf))
    if nome.upper().endswith("_EN"):
        return caminho_pdf
    return os.path.join(pasta, f"{nome}_EN{ext}")


def gerar_copias_en_pdfs(arquivos_gerados: Dict[str, str], lang: str = "EN") -> Dict[str, str]:
    """Promove os PDFs compilados em EN para o sufixo *_EN.pdf sem sobrescrever os base em PT."""
    if str(lang).upper() != "EN" or not isinstance(arquivos_gerados, dict):
        return {}

    copias_en: Dict[str, str] = {}
    for chave, caminho_origem in arquivos_gerados.items():
        if not caminho_origem or not os.path.exists(caminho_origem):
            continue
        destino_en = _nome_copia_en(caminho_origem)
        if os.path.abspath(caminho_origem) != os.path.abspath(destino_en):
            shutil.copy2(caminho_origem, destino_en)
            try:
                os.remove(caminho_origem)
            except OSError:
                pass
        copias_en[f"{chave}_EN"] = destino_en
    return copias_en