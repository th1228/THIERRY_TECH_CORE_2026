# -*- coding: utf-8 -*-
import re
import zlib
from pathlib import Path
from typing import List, Tuple

import re as _re_raiz_tric_en

def _normalizar_decimal_raiz_en(texto: str, idioma:

str = 'EN') -> str:
    if not isinstance(texto, str) or not texto:
        return

texto
if not (idioma or '').strip().upper().startswith('EN'):
        return

texto
    protegido = _re_raiz_tric_en.sub(r'\b(\d{1.3}),(\d{3})(?!,\d{3})\b',

r'\1__RMIL__\2', texto)
    sem_data =

_re_raiz_tric_en.sub(r'\b(\d{1.2})\.(\d{1.2})\.(\d{2.4})\b',

r'\1__RDT__\2__RDT__\3', protegido)
    convertido =

_re_raiz_tric_en.sub(r'(?<![A-Za-z0-9_.])(\d+),(\d+)(?![A-Za-z0-9_])', r'\1.\2',

sem_data)
    return convertido.replace('__RDT__', '.').replace('__RMIL__', ',')try:
    from pypdf import PdfReader  # type: ignore
except ImportError:
    PdfReader = None  # type: ignore

try:
    from core.c2_bilingue import SUBSTITUICOES_EN
except ImportError:
    SUBSTITUICOES_EN = []


PASTA_PDFS_FINAIS = Path("pdfs_finais")

PALAVRAS_EN = {
    "the", "and", "for", "with", "from", "that", "this", "are", "is",
    "of", "to", "in", "on", "global", "intelligence", "model", "license",
    "agreement", "letter", "report", "system", "data", "security", "analysis"
}

PALAVRAS_PT = {
    "de", "da", "do", "das", "dos", "para", "com", "que", "em", "por",
    "uma", "um", "não", "ao", "aos", "às", "relatório", "contrato", "carta",
    "modelo", "sistema", "dados", "segurança", "análise", "licenciamento"
}


def listar_pdfs_finais_1_a_6() -> List[Path]:
    """Lista apenas os PDFs dentro de pdfs_finais ligados aos itens 1 a 6, carta ou contrato."""
    if not PASTA_PDFS_FINAIS.exists():
        return []

    padrao_alvo = re.compile(
        r"(^|[_\-/])(0?[1-6])([_\-.]|$)|cenario[_\-]?0?[1-6]|carta|contrato",
        re.IGNORECASE,
    )

    selecionados: List[Path] = []
    for arq in sorted(PASTA_PDFS_FINAIS.rglob("*.pdf")):
        if not arq.is_file():
            continue
        nome_rel = str(arq.relative_to(PASTA_PDFS_FINAIS))
        if padrao_alvo.search(nome_rel):
            selecionados.append(arq)

    return selecionados


def _extrair_texto_zlib(caminho_pdf: Path) -> str:
    """Descomprime streams FlateDecode do PDF e extrai texto legível sem dependências."""
    dados = caminho_pdf.read_bytes()
    partes: List[str] = []

    for match in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", dados, flags=re.DOTALL):
        bloco = match.group(1)
        try:
            decodificado = zlib.decompress(bloco).decode("latin1", errors="ignore")
        except Exception:
            decodificado = bloco.decode("latin1", errors="ignore")

        strings_pdf = re.findall(r"\(([^()\\]*(?:\\.[^()\\]*)*)\)", decodificado)
        if strings_pdf:
            limpos = [re.sub(r"\\[0-7]{1,3}|\\.", " ", s) for s in strings_pdf]
            partes.append(" ".join(limpos))
        else:
            visiveis = re.findall(r"[A-Za-zÀ-ÿ0-9%./:_-]{2,}", decodificado)
            if visiveis:
                partes.append(" ".join(visiveis))

    return re.sub(r"\s+", " ", " ".join(partes)).strip()


def extrair_texto_real(caminho_pdf: Path) -> Tuple[str, str]:
    """Extrai o texto real do PDF usando pypdf se disponível, com fallback via zlib."""
    if PdfReader is not None:
        try:
            leitor = PdfReader(str(caminho_pdf))
            texto_pag = "\n".join((p.extract_text() or "") for p in leitor.pages).strip()
            if texto_pag:
                return texto_pag, "pypdf"
        except Exception as erro_leitura:
            _ = erro_leitura

    return _extrair_texto_zlib(caminho_pdf), "zlib_stream"


def detetar_idioma_texto(texto: str) -> Tuple[str, int, int]:
    """Compara indicadores frequentes em EN e PT no texto extraído."""
    tokens = re.findall(r"\b[a-zà-ÿ]{2,}\b", texto.lower())
    score_en = sum(1 for t in tokens if t in PALAVRAS_EN)
    score_pt = sum(1 for t in tokens if t in PALAVRAS_PT)

    if score_en > score_pt * 1.3 and score_en >= 3:
        return "EN", score_en, score_pt
    if score_pt > score_en * 1.3 and score_pt >= 3:
        return "PT", score_en, score_pt
    if score_en > 0 or score_pt > 0:
        return "MISTO", score_en, score_pt
    return "SEM_TEXTO", score_en, score_pt


def auditar_pdfs_finais() -> None:
    arquivos = listar_pdfs_finais_1_a_6()
    print(f"Pasta auditada: {PASTA_PDFS_FINAIS.resolve()}")
    print(f"PDFs encontrados (1-6 / carta / contrato): {len(arquivos)}")

    if not arquivos:
        print("Nenhum arquivo correspondente encontrado em pdfs_finais.")
        return

    pares: List[Tuple[str, str]] = [
        (str(pt), str(en))
        for pt, en in SUBSTITUICOES_EN
        if isinstance(pt, str) and isinstance(en, str) and pt.strip() and en.strip()
    ]

    for arq in arquivos:
        texto, metodo = extrair_texto_real(arq)
        texto_lower = texto.lower()
        idioma_conteudo, score_en, score_pt = detetar_idioma_texto(texto)

        en_batidos = [en for _, en in pares if en.lower() in texto_lower]
        pt_batidos = [pt for pt, _ in pares if pt.lower() in texto_lower]

        print("-" * 74)
        print(f"Arquivo   : {arq}")
        print(f"Idioma    : {idioma_conteudo} (EN={score_en} | PT={score_pt}) | Fonte: {metodo}")
        print(f"Caracteres: {len(texto)} | Tamanho: {arq.stat().st_size} bytes")
        print(f"EN termos : {len(en_batidos)} | PT termos: {len(pt_batidos)}")
        print(f"PT amostra: {pt_batidos[:6]}")


if __name__ == "__main__":
    auditar_pdfs_finais()