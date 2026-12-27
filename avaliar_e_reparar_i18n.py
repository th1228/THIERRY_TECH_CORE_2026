import argparse
import json
import re
import shutil
from datetime import datetime
from pathlib import Path

PASTA_ORIGEM = Path("pdfs_finais")
PASTA_SAIDA = Path("pdfs_i18n")
PASTA_BACKUP = Path("backup_i18n_reparo")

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

# Mapeamento padrão dos PDFs conhecidos (podes ajustar conforme precisares)
MAPA_IDIOMAS = {
    "01_Dossie_Sovereign_Intelligence_EN.pdf": ("en-US", "01_Dossie_Sovereign_Intelligence_en-US.pdf"),
    "02_Super_Retorno_Financeiro_EN.pdf": ("en-US", "02_Super_Retorno_Financeiro_en-US.pdf"),
    "03_Dossie_Tricologia_Avancada_EN.pdf": ("en-US", "03_Dossie_Tricologia_Avancada_en-US.pdf"),
    "04_Carta_Internacional_UHNW_EN.pdf": ("en-US", "04_Carta_Internacional_UHNW_en-US.pdf"),
    "05_Dossie_Modelagem_Computacional_EN.pdf": ("en-US", "05_Dossie_Modelagem_Computacional_en-US.pdf"),
    "06_Contrato_Licenciamento_Global_EN.pdf": ("en-US", "06_Contrato_Licenciamento_Global_en-US.pdf"),
    "check_rapido_tricologia.pdf": ("pt-BR", "check_rapido_tricologia_pt-BR.pdf"),
    "01_Dossie_Sovereign_Intelligence.pdf": ("pt-BR", "01_Dossie_Sovereign_Intelligence_pt-BR.pdf"),
    "02_Super_Retorno_Financeiro.pdf": ("pt-BR", "02_Super_Retorno_Financeiro_pt-BR.pdf"),
    "03_Dossie_Tricologia_Avancada.pdf": ("pt-BR", "03_Dossie_Tricologia_Avancada_pt-BR.pdf"),
    "04_Carta_Internacional_UHNW.pdf": ("pt-BR", "04_Carta_Internacional_UHNW_pt-BR.pdf"),
    "05_Dossie_Modelagem_Computacional.pdf": ("pt-BR", "05_Dossie_Modelagem_Computacional_pt-BR.pdf"),
    "06_Contrato_Licenciamento_Global.pdf": ("pt-BR", "06_Contrato_Licenciamento_Global_pt-BR.pdf"),
    "modelagem_soberana_PT.pdf": ("pt-BR", "modelagem_soberana_pt-BR.pdf"),
}


def _carregar_fitz():
    try:
        import fitz
        return fitz, None
    except ImportError:
        return None, "PyMuPDF (fitz) não está instalado neste ambiente."


def _ler_lang_catalogo(doc, fitz) -> str | None:
    try:
        meta = doc.metadata or {}
        for chave in ("language", "lang"):
            valor = meta.get(chave)
            if isinstance(valor, str) and valor.strip():
                return valor.strip()
    except Exception:
        pass

    try:
        xref_cat = doc.pdf_catalog()
        lang_raw = doc.xref_get_key(xref_cat, "Lang")
        if lang_raw and lang_raw[0] == "name" and lang_raw[1]:
            return str(lang_raw[1]).lstrip("/")
        if lang_raw and lang_raw[0] == "string" and lang_raw[1]:
            return str(lang_raw[1]).strip("()")
    except Exception:
        pass
    return None


def avaliar_pdf(pdf: Path, fitz) -> dict:
    info = {
        "arquivo": pdf.name,
        "existe": pdf.exists(),
        "paginas": 0,
        "caracteres": 0,
        "lang_atual": None,
        "pt_hits": [],
        "en_hits": [],
        "ocorrencias_mistas": [],
        "pronto_para_classificar": False,
        "problemas": [],
    }

    if not pdf.exists():
        info["problemas"].append("Arquivo não encontrado.")
        return info

    if pdf.stat().st_size < 1024 or pdf.read_bytes()[:5] != b"%PDF-":
        info["problemas"].append("Arquivo vazio, menor que 1 KB ou sem cabeçalho %PDF- válido.")
        return info

    try:
        doc = fitz.open(pdf)
        info["paginas"] = len(doc)
        info["lang_atual"] = _ler_lang_catalogo(doc, fitz)

        texto_completo = []
        for idx, pagina in enumerate(doc, start=1):
            txt_pag = str(pagina.get_text("text") or "")
            texto_completo.append(txt_pag)

            for num_linha, linha in enumerate(txt_pag.splitlines(), start=1):
                tokens_linha = set(re.findall(r"[a-zA-ZÀ-ÿ]{2,}", linha.lower()))
                pt_l = sorted(tokens_linha & PALAVRAS_PT)
                en_l = sorted(tokens_linha & PALAVRAS_EN)
                if pt_l and en_l and len(info["ocorrencias_mistas"]) < 8:
                    trecho = linha.strip()
                    if len(trecho) > 120:
                        trecho = trecho[:117] + "..."
                    info["ocorrencias_mistas"].append(
                        f"Pág {idx}, linha {num_linha}: PT={pt_l} | EN={en_l} -> \"{trecho}\""
                    )

        doc.close()
        texto_unido = "\n".join(texto_completo).strip()
        info["caracteres"] = len(texto_unido)

        tokens_gerais = set(re.findall(r"[a-zA-ZÀ-ÿ]{2,}", texto_unido.lower()))
        info["pt_hits"] = sorted(tokens_gerais & PALAVRAS_PT)
        info["en_hits"] = sorted(tokens_gerais & PALAVRAS_EN)
    except Exception as e:
        info["problemas"].append(f"Falha ao abrir/ler PDF: {e}")
        return info

    if info["paginas"] == 0:
        info["problemas"].append("PDF sem páginas.")
    elif info["caracteres"] < 30:
        info["problemas"].append("Pouco ou nenhum texto extraível (menos de 30 caracteres).")

    if not info["lang_atual"]:
        info["problemas"].append("Sem marcação de idioma (/Lang) definida.")

    if info["pt_hits"] and info["en_hits"]:
        info["problemas"].append("Contém termos em PT e EN no mesmo documento.")

    info["pronto_para_classificar"] = (
        info["paginas"] > 0
        and info["caracteres"] >= 30
        and not any("Falha ao abrir" in p or "PDF sem páginas" in p or "Pouco ou nenhum texto" in p for p in info["problemas"])
    )
    return info


def executar_diagnostico(fitz):
    print("=" * 68)
    print("DIAGNÓSTICO I18N DOS PDFs (MODO LEITURA — NADA SERÁ ALTERADO)")
    print("=" * 68)

    if not PASTA_ORIGEM.exists():
        print(f"Pasta de origem '{PASTA_ORIGEM}' não encontrada.")
        return

    pdfs = sorted(PASTA_ORIGEM.glob("*.pdf"))
    if not pdfs:
        print(f"Nenhum PDF encontrado em '{PASTA_ORIGEM}'.")
        return

    for pdf in pdfs:
        res = avaliar_pdf(pdf, fitz)
        print(f"\nArquivo: {res['arquivo']}")
        print(f"  - Páginas: {res['paginas']} | Caracteres extraídos: {res['caracteres']}")
        print(f"  - Idioma atual (/Lang): {res['lang_atual'] or 'NÃO DEFINIDO'}")
        print(f"  - Termos PT ({len(res['pt_hits'])}): {', '.join(res['pt_hits']) if res['pt_hits'] else 'nenhum'}")
        print(f"  - Termos EN ({len(res['en_hits'])}): {', '.join(res['en_hits']) if res['en_hits'] else 'nenhum'}")

        if res["ocorrencias_mistas"]:
            print("  - Exemplos de linhas com mistura PT/EN:")
            for occ in res["ocorrencias_mistas"]:
                print(f"      * {occ}")

        if res["problemas"]:
            print("  - Pontos de atenção:")
            for prob in res["problemas"]:
                print(f"      ! {prob}")
        else:
            print("  - Estado: OK para classificação i18n.")

    print("\nPara aplicar a classificação com backup automático, rode:")
    print("  python avaliar_e_reparar_i18n.py --reparar")
    print("Se quiser voltar ao normal depois de um reparo, rode:")
    print("  python avaliar_e_reparar_i18n.py --rollback\n")


def _criar_backup(arquivos_alvo: list[Path]) -> Path:
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    sessao_backup = PASTA_BACKUP / f"sessao_{timestamp}"
    sessao_backup.mkdir(parents=True, exist_ok=True)

    registro = {"timestamp": timestamp, "itens": []}
    for arq in arquivos_alvo:
        if arq.exists() and arq.is_file():
            destino_bk = sessao_backup / arq.name
            shutil.copy2(arq, destino_bk)
            registro["itens"].append({
                "origem_relativa": str(arq.as_posix()),
                "backup_arquivo": destino_bk.name,
            })

    (sessao_backup / "manifesto_backup.json").write_text(
        json.dumps(registro, indent=4, ensure_ascii=False), encoding="utf-8"
    )
    return sessao_backup


def _aplicar_lang_seguro(origem: Path, destino: Path, lang_tag: str, fitz):
    destino.parent.mkdir(parents=True, exist_ok=True)
    temp_path = destino.with_suffix(".tmp.pdf")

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


def executar_reparo(fitz):
    print("=" * 68)
    print("REPARO / CLASSIFICAÇÃO I18N COM BACKUP AUTOMÁTICO")
    print("=" * 68)

    if not PASTA_ORIGEM.exists():
        print(f"Pasta de origem '{PASTA_ORIGEM}' não encontrada.")
        return

    pdfs_existentes = sorted(PASTA_ORIGEM.glob("*.pdf"))
    destinos_previstos = []
    for pdf in pdfs_existentes:
        if pdf.name in MAPA_IDIOMAS:
            _, nome_out = MAPA_IDIOMAS[pdf.name]
            destinos_previstos.append(PASTA_SAIDA / nome_out)

    sessao_bk = _criar_backup(destinos_previstos)
    print(f"Backup de segurança criado em: {sessao_bk}\n")

    processados = 0
    for pdf in pdfs_existentes:
        if pdf.name not in MAPA_IDIOMAS:
            print(f"- {pdf.name}: sem mapeamento definido em MAPA_IDIOMAS (ignorado).")
            continue

        lang_tag, nome_out = MAPA_IDIOMAS[pdf.name]
        destino = PASTA_SAIDA / nome_out
        _aplicar_lang_seguro(pdf, destino, lang_tag, fitz)
        processados += 1
        print(f"- {pdf.name} -> {destino} [Lang: {lang_tag}]")

    print(f"\nConcluído: {processados} PDF(s) processado(s) em '{PASTA_SAIDA}/'.")
    print("Os originais em 'pdfs_finais/' permanecem intactos.")
    print("Se algo não ficar como esperado, rode: python avaliar_e_reparar_i18n.py --rollback\n")


def executar_rollback():
    print("=" * 68)
    print("VOLTAR AO NORMAL (ROLLBACK DO ÚLTIMO BACKUP)")
    print("=" * 68)

    if not PASTA_BACKUP.exists():
        print("Nenhuma pasta de backup encontrada.")
        return

    sessoes = sorted(
        [p for p in PASTA_BACKUP.iterdir() if p.is_dir() and p.name.startswith("sessao_")],
        key=lambda p: p.name,
        reverse=True,
    )
    if not sessoes:
        print("Nenhuma sessão de backup disponível para restaurar.")
        return

    ultima = sessoes[0]
    manifesto_path = ultima / "manifesto_backup.json"
    if not manifesto_path.exists():
        print(f"Manifesto de backup ausente em '{ultima}'.")
        return

    dados = json.loads(manifesto_path.read_text(encoding="utf-8"))
    itens = dados.get("itens", [])

    restaurados = 0
    removidos = 0
    for item in itens:
        destino_orig = Path(item["origem_relativa"])
        arq_bk = ultima / item["backup_arquivo"]
        if arq_bk.exists():
            destino_orig.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(arq_bk, destino_orig)
            restaurados += 1
        else:
            if destino_orig.exists():
                destino_orig.unlink()
                removidos += 1

    print(f"Sessão restaurada: {ultima.name}")
    print(f"  - Arquivos restaurados ao estado anterior: {restaurados}")
    print(f"  - Arquivos gerados nessa sessão removidos: {removidos}\n")


def main():
    parser = argparse.ArgumentParser(
        description="Avalia a condição i18n dos PDFs, aplica classificação com backup e permite rollback."
    )
    parser.add_argument(
        "--reparar",
        action="store_true",
        help="Cria backup automático e aplica a classificação i18n na pasta pdfs_i18n/.",
    )
    parser.add_argument(
        "--rollback",
        action="store_true",
        help="Volta ao normal restaurando a última sessão de backup.",
    )
    args = parser.parse_args()

    if args.rollback:
        executar_rollback()
        return

    fitz, erro_fitz = _carregar_fitz()
    if erro_fitz or fitz is None:
        print(erro_fitz or "Erro ao carregar PyMuPDF.")
        return

    if args.reparar:
        executar_reparo(fitz)
    else:
        executar_diagnostico(fitz)


if __name__ == "__main__":
    main()