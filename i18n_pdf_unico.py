from pathlib import Path
import re
import shutil

PASTA_SAIDA_PADRAO = Path("pdfs_i18n")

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


def resolver_idioma_pdf(caminho_pdf: Path, idioma_informado: str | None = None) -> str:
    """
    Função única que resolve 'pt-BR' ou 'en-US' sem duplicar lógica.
    Prioridade: 1) idioma informado explicitamente, 2) nome do arquivo, 3) conteúdo do PDF.
    """
    if idioma_informado:
        limpo = str(idioma_informado).strip().lower().replace("_", "-")
        if limpo.startswith("en"):
            return "en-US"
        if limpo.startswith("pt"):
            return "pt-BR"

    nome_low = caminho_pdf.stem.lower()
    if re.search(r"(?:^|[_-])en(?:[-_]|$)", nome_low) or "_en" in nome_low:
        return "en-US"
    if re.search(r"(?:^|[_-])pt(?:[-_]|$)", nome_low) or "pt-br" in nome_low or "tricologia" in nome_low:
        return "pt-BR"

    try:
        import fitz
        doc = fitz.open(caminho_pdf)
        partes = []
        for pagina in doc:
            partes.append(str(pagina.get_text("text") or ""))
        doc.close()

        tokens = set(re.findall(r"[a-zA-ZÀ-ÿ]{2,}", "\n".join(partes).lower()))
        score_en = len(tokens & PALAVRAS_EN)
        score_pt = len(tokens & PALAVRAS_PT)
        if score_en > score_pt:
            return "en-US"
    except Exception:
        pass

    return "pt-BR"


def aplicar_i18n_pdf(
    caminho_pdf: str | Path,
    idioma: str | None = None,
    pasta_saida: str | Path = PASTA_SAIDA_PADRAO,
) -> Path | None:
    """
    Função única de saída i18n (pt-BR / en-US): aplica /Lang e metadados no PDF
    e grava o resultado na pasta i18n sem alterar o gerador original.
    """
    origem = Path(caminho_pdf)
    if not origem.exists() or not origem.is_file() or origem.suffix.lower() != ".pdf":
        return None

    lang_tag = resolver_idioma_pdf(origem, idioma)
    saida_dir = Path(pasta_saida)
    saida_dir.mkdir(parents=True, exist_ok=True)

    stem_limpo = re.sub(r"_(?:pt-BR|en-US)$", "", origem.stem, flags=re.IGNORECASE)
    destino = saida_dir / f"{stem_limpo}_{lang_tag}.pdf"
    temp_path = destino.with_suffix(".tmp.pdf")

    try:
        import fitz
        doc = fitz.open(origem)

        atual = doc.metadata or {}
        meta_seguro = {
            k: v for k, v in atual.items()
            if k in {"title", "author", "subject", "keywords", "creator", "producer"} and v is not None
        }
        meta_seguro["subject"] = f"i18n:{lang_tag}"
        doc.set_metadata(meta_seguro)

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
        return destino
    except Exception:
        if temp_path.exists():
            try:
                temp_path.unlink()
            except Exception:
                pass
        return origem