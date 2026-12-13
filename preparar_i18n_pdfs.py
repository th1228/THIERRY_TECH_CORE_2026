import re
import shutil
from pathlib import Path
PASTA_ORIGEM = Path("pdfs_finais")
PASTA_SAIDA = Path("pdfs_i18n")
PALAVRAS_PT = {
    "de", "da", "do", "das", "dos", "para", "com", "em", "que", "por",
    "capilar", "couro", "cabelo", "tricologia", "diagnostico", "relatorio",
    "modelo", "analise", "sistema", "global", "contrato", "financeiro",
}
PALAVRAS_EN = {
    "the", "and", "of", "for", "with", "from", "this", "that", "hair",
    "scalp", "trichology", "report", "analysis", "summary", "model",
    "system", "global", "contract", "financial", "sovereign", "intelligence",
}
ALVOS_MISTURADOS = {
    "01_Dossie_Sovereign_Intelligence_EN.pdf",
    "03_Dossie_Tricologia_Avancada_EN.pdf",
    "05_Dossie_Modelagem_Computacional_EN.pdf",
    "06_Contrato_Licenciamento_Global_EN.pdf",
}
CLASSIFICACAO_DIRETA = {
    "02_Super_Retorno_Financeiro_EN.pdf": ("en-US", "02_Super_Retorno_Financeiro_en-US.pdf"),
    "04_Carta_Internacional_UHNW_EN.pdf": ("en-US", "04_Carta_Internacional_UHNW_en-US.pdf"),
    "check_rapido_tricologia.pdf": ("pt-BR", "check_rapido_tricologia_pt-BR.pdf"),
}
def auditar_misturados(pdf: Path, fitz):
    doc = fitz.open(pdf)
    texto = " ".join(str(p.get_text("text") or "") for p in doc).lower()
    doc.close()
    tokens = set(re.findall(r"[a-zA-ZÀ-ÿ]{2,}", texto))
    achados_pt = sorted(tokens & PALAVRAS_PT)
    achados_en = sorted(tokens & PALAVRAS_EN)
    return achados_pt, achados_en
def aplicar_lang_e_metadados(origem: Path, destino: Path, lang_tag: str, fitz):
    destino.parent.mkdir(parents=True, exist_ok=True)
    temp_path = destino.with_suffix(".tmp.pdf")
    doc = fitz.open(origem)
    atual = doc.metadata or {}
    meta_limpo = {
        k: v for k, v in atual.items()
        if k in {"title", "author", "subject", "keywords", "creator", "producer"} and v is not None
    }
    meta_limpo["subject"] = f"i18n:{lang_tag}"
    doc.set_metadata(meta_limpo)
    try:
        xref_cat = doc.pdf_catalog()
        doc.xref_set_key(xref_cat, "Lang", f"({lang_tag})")
    except Exception:
        pass
    doc.save(temp_path, deflate=True)
    doc.close()
    if destino.exists():
        destino.unlink()
    shutil.move(str(temp_path), str(destino))
def main():
    try:
        import fitz
    except ImportError:
        print("PyMuPDF (fitz) não está disponível neste ambiente.")
        return
    if not PASTA_ORIGEM.exists():
        print(f"Pasta '{PASTA_ORIGEM}' não encontrada.")
        return
    print("=== 1. DETALHE DOS PDFs COM TERMOS PT/EN MISTURADOS ===\n")
    for nome in sorted(ALVOS_MISTURADOS):
        pdf = PASTA_ORIGEM / nome
        if not pdf.exists():
            print(f"- {nome}: não encontrado em {PASTA_ORIGEM}")
            continue
        pt_hits, en_hits = auditar_misturados(pdf, fitz)
        print(f"- {nome}")
        print(f"    • Termos PT encontrados ({len(pt_hits)}): {', '.join(pt_hits) if pt_hits else 'nenhum'}")
        print(f"    • Termos EN encontrados ({len(en_hits)}): {', '.join(en_hits) if en_hits else 'nenhum'}\n")
    print("=== 2. CLASSIFICAÇÃO I18N DOS PDFs PRONTOS (EM 'pdfs_i18n/') ===\n")
    for nome_orig, (lang_tag, nome_novo) in CLASSIFICACAO_DIRETA.items():
        origem = PASTA_ORIGEM / nome_orig
        destino = PASTA_SAIDA / nome_novo
        if not origem.exists():
            print(f"- {nome_orig}: não encontrado em {PASTA_ORIGEM}")
            continue
        aplicar_lang_e_metadados(origem, destino, lang_tag, fitz)
        print(f"- {nome_orig} -> {destino} [Lang: {lang_tag}]")
if __name__ == "__main__":
    main()
