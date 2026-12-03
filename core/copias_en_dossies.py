# -*- coding: utf-8 -*-
import os
import re
import shutil
from typing import Dict

MAPA_COPIA_EN = (
    (r"\bdossi[eê]\b", "Dossier"),
    (r"\bcontrato\b", "Contract"),
    (r"\bcarta\b", "Letter"),
    (r"\binternacional\b", "International"),
    (r"\blicenciamento\b", "Licensing"),
    (r"\bmodelagem\b", "Modeling"),
    (r"\bcomputacional\b", "Computational"),
    (r"\btricologia\b", "Trichology"),
    (r"\bavan[çc]ada\b", "Advanced"),
    (r"\bfinanceiro\b", "Financial"),
    (r"\bretorno\b", "Return"),
    (r"\bglobal\b", "Global"),
)


def _nome_copia_en(caminho_pdf: str) -> str:
    pasta = os.path.dirname(caminho_pdf)
    nome, ext = os.path.splitext(os.path.basename(caminho_pdf))
    if nome.lower().endswith("_en"):
        return caminho_pdf
    return os.path.join(pasta, f"{nome}_EN{ext}")


def gerar_copias_en_pdfs(arquivos_gerados: Dict[str, str], lang: str = "EN") -> Dict[str, str]:
    """Cria cópias em EN a partir dos PDFs já gerados pelo master, sem alterar os originais."""
    if str(lang).upper() != "EN" or not isinstance(arquivos_gerados, dict):
        return {}

    copias: Dict[str, str] = {}
    for chave, caminho_origem in arquivos_gerados.items():
        if not caminho_origem or not os.path.exists(caminho_origem):
            continue
        destino = _nome_copia_en(caminho_origem)
        shutil.copy2(caminho_origem, destino)
        copias[f"{chave}_EN"] = destino
    return copias