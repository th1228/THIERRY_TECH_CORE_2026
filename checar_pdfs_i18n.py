import re
from pathlib import Path
PASTA_PDFS = Path("pdfs_finais")
PALAVRAS_PT = {
    "de", "da", "do", "das", "dos", "para", "com", "em", "que", "por",
    "capilar", "couro", "cabelo", "tricologia", "diagnostico", "relatorio",
}
PALAVRAS_EN = {
    "the", "and", "of", "for", "with", "from", "this", "that", "hair",
    "scalp", "trichology", "report", "analysis", "summary",
}
def inspecionar_pdf(pdf: Path):
    motivos = []
    pode_classificar = True
    if pdf.stat().st_size < 1024 or pdf.read_bytes()[:5] != b"%PDF-":
        return {
            "arquivo": pdf.name,
            "status": "NÃO (arquivo inválido/corrompido)",
            "motivos": ["Arquivo menor que 1 KB ou sem cabeçalho %PDF- válido."],
        }
    lang_tag = None
    texto = ""
    paginas = 0
    try:
        import fitz
        doc = fitz.open(pdf)
        paginas = len(doc)
        meta = doc.metadata or {}
        lang_tag = meta.get("language") or meta.get("lang") or None
        if not lang_tag:
            try:
                xref_cat = doc.pdf_catalog()
                lang_raw = doc.xref_get_key(xref_cat, "Lang")
                if lang_raw and lang_raw[0] == "name" and lang_raw[1]:
                    lang_tag = lang_raw[1].lstrip("/")
            except Exception:
                pass
        texto = " ".join(str(p.get_text("text") or "") for p in doc).strip()
        doc.close()
    except ImportError:
        motivos.append("PyMuPDF (fitz) não instalado: leitura de texto e /Lang limitada.")
    except Exception as e:
        return {
            "arquivo": pdf.name,
            "status": "NÃO (falha ao abrir)",
            "motivos": [f"Erro ao abrir PDF: {e}"],
        }
    if paginas == 0:
        pode_classificar = False
        motivos.append("PDF sem páginas.")
    elif len(texto) < 30:
        pode_classificar = False
        motivos.append("Pouco ou nenhum texto extraível (pode ser imagem/vazio; precisa revisar conteúdo).")
    tokens = set(re.findall(r"[a-zA-ZÀ-ÿ]{2,}", texto.lower()))
    tem_pt = len(tokens & PALAVRAS_PT) >= 2
    tem_en = len(tokens & PALAVRAS_EN) >= 2
    if tem_pt and tem_en:
        pode_classificar = False
        motivos.append("Texto contém termos em português e inglês misturados (exige separar ou definir bilíngue).")
    elif tem_pt:
        motivos.append("Conteúdo aparenta estar em Português (PT).")
    elif tem_en:
        motivos.append("Conteúdo aparenta estar em Inglês (EN).")
    else:
        motivos.append("Idioma do texto inconclusivo pelas palavras-chave básicas.")
    if lang_tag:
        motivos.append(f"Já possui marcação de idioma: '{lang_tag}'.")
    else:
        motivos.append("Ainda NÃO possui tag/metadado de idioma definido.")
    if not re.search(r"(^|[_-])(pt|en|es|fr|pt-br|en-us)([_-]|\.pdf$)", pdf.name.lower()):
        motivos.append("Nome do arquivo não indica código de idioma (ex.: _pt-BR ou _en-US).")
    status = "SIM (pode classificar/padronizar)" if pode_classificar else "NÃO (ajustar antes de classificar)"
    return {"arquivo": pdf.name, "status": status, "motivos": motivos}
def main():
    if not PASTA_PDFS.exists():
        print(f"Pasta '{PASTA_PDFS}' não encontrada.")
        return
    pdfs = sorted(PASTA_PDFS.glob("*.pdf"))
    if not pdfs:
        print(f"Nenhum PDF encontrado em '{PASTA_PDFS}'.")
        return
    print(f"Analisando {len(pdfs)} PDF(s) em '{PASTA_PDFS}':\n")
    for pdf in pdfs:
        res = inspecionar_pdf(pdf)
        print(f"- {res['arquivo']} -> {res['status']}")
        for m in res["motivos"]:
            print(f"    • {m}")
        print()
if __name__ == "__main__":
    main()
