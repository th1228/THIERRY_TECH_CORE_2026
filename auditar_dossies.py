# -*- coding: utf-8 -*-
import hashlib
from pathlib import Path
import re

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
    return convertido.replace('__RDT__', '.').replace('__RMIL__', ',')RAIZ = Path(__file__).resolve().parent
PASTA_PDFS = RAIZ / "pdfs_finais"
MASTER_PY = RAIZ / "core" / "gerador_dossies_master.py"
if not MASTER_PY.exists():
    MASTER_PY = RAIZ / "gerador_dossies_master.py"

PALAVRAS_PT = {
    "dossie", "dossiê", "executivo", "financeiro", "retorno", "clausula", "cláusula",
    "licenca", "licença", "titular", "emissao", "emissão", "anos", "meses", "historico",
    "histórico", "relatorio", "relatório", "tricologia", "cabelo", "fios", "risco", "riscos",
}

PALAVRAS_EN = {
    "dossier", "executive", "financial", "return", "clause", "license", "licence",
    "holder", "issuance", "years", "months", "history", "report", "trichology",
    "hair", "strands", "risk", "risks", "global", "protocol", "summary",
}


def sha256_curto(caminho: Path) -> str:
    h = hashlib.sha256()
    with caminho.open("rb") as f:
        for bloco in iter(lambda: f.read(65536), b""):
            h.update(bloco)
    return h.hexdigest()[:12]


def extrair_texto_pdf(caminho: Path) -> str:
    if not caminho.exists() or caminho.stat().st_size == 0:
        return ""

    try:
        from pypdf import PdfReader  # type: ignore
        leitor = PdfReader(str(caminho))
        return "\n".join((p.extract_text() or "") for p in leitor.pages)
    except Exception:
        pass

    try:
        from PyPDF2 import PdfReader  # type: ignore
        leitor = PdfReader(str(caminho))
        return "\n".join((p.extract_text() or "") for p in leitor.pages)
    except Exception:
        pass

    try:
        raw = caminho.read_bytes()
        pedacos = re.findall(rb"[A-Za-z0-9\xc0-\xff ,.;:()\-_/]{4,}", raw)
        return " ".join(p.decode("latin-1", errors="ignore") for p in pedacos)
    except Exception:
        return ""


def detectar_idioma(texto: str) -> str:
    if not texto.strip():
        return "SEM_TEXTO"
    tokens = re.findall(r"[a-zà-ÿ]+", texto.lower())
    if not tokens:
        return "SEM_TEXTO"
    pts = sum(1 for tok in tokens if tok in PALAVRAS_PT)
    ens = sum(1 for tok in tokens if tok in PALAVRAS_EN)
    if pts == 0 and ens == 0:
        return "INDEFINIDO"
    if pts > ens * 1.25:
        return f"PT ({pts} vs {ens})"
    if ens > pts * 1.25:
        return f"EN ({ens} vs {pts})"
    return f"MISTO ({pts} PT / {ens} EN)"


def explicar_motivo_duplicacao() -> list[str]:
    motivos = []
    if not MASTER_PY.exists():
        return ["Não encontrei gerador_dossies_master.py para inspecionar o fluxo de compilação."]

    codigo = MASTER_PY.read_text(encoding="utf-8", errors="ignore")
    if "def compilar_dossies_bilingue" in codigo:
        motivos.append(
            "Existe a função 'compilar_dossies_bilingue', que roda a compilação em 'PT' e depois em 'EN'."
        )
    if "gerar_copias_en_pdfs" in codigo:
        motivos.append(
            "Existe o bloco de 'gerar_copias_en_pdfs' no fluxo, que gera/atualiza as cópias em inglês (*_EN.pdf) ao lado dos arquivos base."
        )
    if not motivos:
        motivos.append(
            "Os arquivos vêm em pares (*.pdf e *_EN.pdf) por conta do pipeline de saída bilíngue."
        )
    return motivos


def rodar_auditoria() -> None:
    print("=" * 78)
    print("AUDITORIA DOS DOSSIÊS EM pdfs_finais")
    print("=" * 78)

    if not PASTA_PDFS.is_dir():
        print(f"Pasta não encontrada: {PASTA_PDFS}")
        return

    bases = sorted(
        p for p in PASTA_PDFS.iterdir()
        if p.is_file() and p.suffix.lower() == ".pdf" and not p.stem.endswith("_EN")
    )

    if not bases:
        print("Nenhum PDF base encontrado em pdfs_finais/.")
        return

    total_pares_ok = 0

    for base in bases:
        en = PASTA_PDFS / f"{base.stem}_EN.pdf"
        tam_pt = base.stat().st_size if base.exists() else 0
        existe_en = en.exists()
        tam_en = en.stat().st_size if existe_en else 0

        hash_pt = sha256_curto(base) if tam_pt > 0 else "N/A"
        hash_en = sha256_curto(en) if tam_en > 0 else "AUSENTE"

        lang_pt = detectar_idioma(extrair_texto_pdf(base)) if tam_pt > 0 else "VAZIO"
        lang_en = detectar_idioma(extrair_texto_pdf(en)) if tam_en > 0 else "AUSENTE"

        mesmo_hash = (tam_pt > 0 and tam_en > 0 and hash_pt == hash_en)
        par_ok = (tam_pt > 0 and existe_en and tam_en > 0)
        if par_ok:
            total_pares_ok += 1

        print(f"\nArquivo base : {base.name} ({tam_pt} bytes | SHA {hash_pt})")
        print(f"Versão EN    : {en.name if existe_en else 'NÃO EXISTE'} ({tam_en} bytes | SHA {hash_en})")
        print(f"Idioma base  : {lang_pt}")
        print(f"Idioma _EN   : {lang_en}")
        if mesmo_hash:
            print("Alerta       : O arquivo base e o _EN.pdf têm o MESMO hash (conteúdo byte a byte idêntico).")
        elif not par_ok:
            print("Alerta       : Par incompleto ou arquivo zerado.")
        else:
            print("Situação     : Duas versões presentes com hashes distintos.")

    print("\n" + "-" * 78)
    print(f"RESUMO: {total_pares_ok} de {len(bases)} dossiês estão com par (PT + _EN) gerado.")
    print("\nPOR QUE ESTÃO SAINDO DOIS:")
    for m in explicar_motivo_duplicacao():
        print(f" - {m}")
    print("=" * 78)


if __name__ == "__main__":
    rodar_auditoria()