# -*- coding: utf-8 -*-
"""Módulo adaptador de nomenclatura canônica (PT / EN) independente da localização do arquivo."""

from __future__ import annotations

from pathlib import Path
import re
import sys


# Chave de controle e rollback:
# False = mantém o nome original sem alterar (seguro para teste/reversão)
# True  = aplica o nome canônico padronizado por idioma (PT ou EN)
HABILITAR_NOMENCLATURA_CANONICA: bool = False

VERSAO_PADRAO: str = "v1.0"

# Mapeamento oficial 1 a 6:
# chave: (nome_base_pt, nome_base_en)
MAPA_DOSSIES_1_A_6: dict[str, tuple[str, str]] = {
    "01": ("Dossie_Inteligencia_Soberana", "Sovereign_Intelligence_Dossier"),
    "02": ("Super_Retorno_Financeiro", "Super_Financial_Return"),
    "03": ("Dossie_Tricologia_Avancada", "Advanced_Trichology_Dossier"),
    "04": ("Carta_Internacional_UHNW", "International_UHNW_Letter"),
    "05": ("Dossie_Modelagem_Computacional", "Computational_Modeling_Dossier"),
    "06": ("Contrato_Licenciamento_Global", "Global_Licensing_Agreement"),
}

# Aliases para reconhecer variações dos nomes atuais (com ou sem _EN / Dossie)
ALIASES_PARA_INDICE: dict[str, str] = {
    "01": "01",
    "sovereign_intelligence": "01",
    "dossie_sovereign_intelligence": "01",
    "inteligencia_soberana": "01",
    "02": "02",
    "super_retorno_financeiro": "02",
    "super_financial_return": "02",
    "03": "03",
    "dossie_tricologia_avancada": "03",
    "tricologia_avancada": "03",
    "advanced_trichology": "03",
    "04": "04",
    "carta_internacional_uhnw": "04",
    "international_uhnw_letter": "04",
    "05": "05",
    "dossie_modelagem_computacional": "05",
    "modelagem_computacional": "05",
    "computational_modeling": "05",
    "06": "06",
    "contrato_licenciamento_global": "06",
    "global_licensing_agreement": "06",
}


def localizar_raiz_projeto(inicio: Path | None = None) -> Path:
    """Localiza a raiz do projeto independentemente de onde este script esteja salvo."""
    base = (inicio or Path(__file__)).resolve()
    pasta_inicial = base if base.is_dir() else base.parent

    marcadores = [
        "auditar_padrao_organizacao.py",
        "pdfs_finais",
        "gerador_dossies_master.py",
    ]

    for candidato in [pasta_inicial, *pasta_inicial.parents]:
        if any((candidato / marcador).exists() for marcador in marcadores):
            return candidato

    return pasta_inicial


RAIZ_PROJETO: Path = localizar_raiz_projeto(Path(__file__))
if str(RAIZ_PROJETO) not in sys.path:
    sys.path.insert(0, str(RAIZ_PROJETO))


def _normalizar_chave(texto: str) -> str:
    limpo = re.sub(r"\.pdf$", "", texto.strip(), flags=re.IGNORECASE)
    limpo = re.sub(r"_(EN|PT|v\d+(\.\d+)?)$", "", limpo, flags=re.IGNORECASE)
    limpo = re.sub(r"^\d{2}[_-]", "", limpo)
    return limpo.strip().lower()


def identificar_indice_dossie(nome_ou_indice: str) -> str | None:
    """Identifica o índice '01' a '06' a partir do número ou nome do arquivo."""
    bruto = nome_ou_indice.strip()
    if bruto in MAPA_DOSSIES_1_A_6:
        return bruto

    match_prefixo = re.match(r"^0?([1-6])(?:[\s_-]|$)", bruto)
    if match_prefixo:
        return f"0{match_prefixo.group(1)}"

    chave = _normalizar_chave(bruto)
    return ALIASES_PARA_INDICE.get(chave)


def obter_nome_canonico_pdf(
    nome_atual: str,
    lang: str = "PT",
    versao: str = VERSAO_PADRAO,
    forcar: bool = False,
) -> str:
    """Retorna o nome canônico do PDF ou o nome original se a chave estiver desligada."""
    nome_limpo = Path(nome_atual).name
    if not forcar and not HABILITAR_NOMENCLATURA_CANONICA:
        return nome_limpo

    indice = identificar_indice_dossie(nome_limpo)
    if indice is None:
        return nome_limpo

    idioma = "EN" if lang.strip().upper() == "EN" else "PT"
    nome_pt, nome_en = MAPA_DOSSIES_1_A_6[indice]
    titulo_idioma = nome_en if idioma == "EN" else nome_pt
    return f"TCC-{indice}_{titulo_idioma}_{idioma}_{versao}.pdf"


def simular_mapeamento() -> list[tuple[str, str, str]]:
    """Gera a prévia em PT e EN dos 6 dossiês sem alterar nenhum arquivo."""
    originais = [
        "01_Dossie_Sovereign_Intelligence.pdf",
        "02_Super_Retorno_Financeiro.pdf",
        "03_Dossie_Tricologia_Avancada.pdf",
        "04_Carta_Internacional_UHNW.pdf",
        "05_Dossie_Modelagem_Computacional.pdf",
        "06_Contrato_Licenciamento_Global.pdf",
    ]
    linhas: list[tuple[str, str, str]] = []
    for orig in originais:
        pt_nome = obter_nome_canonico_pdf(orig, lang="PT", forcar=True)
        en_nome = obter_nome_canonico_pdf(orig, lang="EN", forcar=True)
        linhas.append((orig, pt_nome, en_nome))
    return linhas


if __name__ == "__main__":
    print(f"Arquivo atual         : {Path(__file__).resolve()}")
    print(f"Raiz detectada        : {RAIZ_PROJETO}")
    print(f"HABILITAR_NOMENCLATURA: {HABILITAR_NOMENCLATURA_CANONICA}")
    print("-" * 80)
    for orig, pt_out, en_out in simular_mapeamento():
        print(f"Original : {orig}")
        print(f"  -> PT  : {pt_out}")
        print(f"  -> EN  : {en_out}")
        print("-" * 80)