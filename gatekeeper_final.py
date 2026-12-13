import ast
import hashlib
import importlib.util
import json
import re
import sys
from datetime import datetime
from pathlib import Path

DIRETORIO_PROJETO = Path(".")
PASTA_SAIDA_PDFS = Path("pdfs_finais")
PASTA_RELEASE = Path("release_final")

ARQUIVOS_OBRIGATORIOS = [
    "main.py",
    # Adicione aqui os nomes exatos dos seus motores principais
]

PASTAS_IGNORADAS = {
    ".venv",
    "venv",
    "__pycache__",
    ".git",
    "build",
    "dist",
    PASTA_RELEASE.name,
    ".auditor_tricologia_backups",
    ".backup_correcao_erros",
    "_backup_pre_correcao",
    "_copia_teste_ajuste_final",
    "_copia_teste_definitivo",
    "_copia_teste_fechar",
    "_snapshot_antes_reparo",
}

TERMOS_BLOQUEIO = [r"#\s*TODO", r"#\s*FIXME", r"raise NotImplementedError"]


def _pasta_deve_ser_ignorada(caminho: Path) -> bool:
    # Ignora pastas intermediárias que começam com '.' ou '_' (backups, snapshots, cópias)
    partes_intermediarias = caminho.parts[:-1]
    for parte in partes_intermediarias:
        if parte in {".", ".."}:
            continue
        if parte in PASTAS_IGNORADAS or parte.startswith(".") or parte.startswith("_"):
            return True
    return False


def verificar_sintaxe_e_pendencias(arquivos_py):
    erros = []
    for arquivo in arquivos_py:
        if arquivo.name == "gatekeeper_final.py":
            continue

        conteudo = arquivo.read_text(encoding="utf-8", errors="ignore")

        try:
            ast.parse(conteudo, filename=str(arquivo))
        except SyntaxError as e:
            erros.append(f"[SINTAXE] {arquivo}: linha {e.lineno} -> {e.msg}")

        for linha_num, linha in enumerate(conteudo.splitlines(), 1):
            for padrao in TERMOS_BLOQUEIO:
                if re.search(padrao, linha):
                    erros.append(f"[PENDÊNCIA] {arquivo}: linha {linha_num} -> {linha.strip()}")
    return erros


def verificar_imports_principais():
    erros = []
    raiz_str = str(DIRETORIO_PROJETO.resolve())
    if raiz_str not in sys.path:
        sys.path.insert(0, raiz_str)

    for arq in ARQUIVOS_OBRIGATORIOS:
        caminho = Path(arq)
        if not caminho.exists():
            erros.append(f"[ARQUIVO AUSENTE] {arq} não encontrado na raiz.")
            continue

        modulo_nome = f"_gatekeeper_check_{caminho.stem}"
        spec = importlib.util.spec_from_file_location(modulo_nome, caminho)
        if spec is None or spec.loader is None:
            erros.append(f"[IMPORT] Não foi possível carregar spec de {arq}.")
            continue

        modulo = importlib.util.module_from_spec(spec)
        try:
            spec.loader.exec_module(modulo)
        except Exception as e:
            erros.append(f"[IMPORT/EXECUÇÃO] {arq} falhou ao carregar: {type(e).__name__}: {e}")
    return erros


def _extrair_texto_pdf(pdf: Path):
    try:
        import fitz  # PyMuPDF

        doc = fitz.open(pdf)
        total_paginas = len(doc)
        textos = [str(pagina.get_text("text") or "") for pagina in doc]
        doc.close()
        return total_paginas, "".join(textos).strip(), None
    except ImportError:
        return None, None, None
    except Exception as e:
        return None, None, f"[PDF CORROMPIDO] {pdf.name} falhou ao abrir: {e}"


def _validar_pdf_individual(pdf: Path):
    if pdf.stat().st_size < 1024:
        return f"[PDF INVÁLIDO] {pdf.name} está vazio ou menor que 1 KB."

    cabecalho = pdf.read_bytes()[:5]
    if cabecalho != b"%PDF-":
        return f"[PDF INVÁLIDO] {pdf.name} não possui cabeçalho PDF válido."

    total_paginas, texto_total, erro_abertura = _extrair_texto_pdf(pdf)
    if erro_abertura:
        return erro_abertura

    if total_paginas is not None:
        if total_paginas < 1:
            return f"[PDF INVÁLIDO] {pdf.name} não possui páginas."
        if texto_total is not None and len(texto_total) < 20:
            return f"[PDF SUSPEITO] {pdf.name} tem {total_paginas} página(s), mas quase nenhum texto extraído."

    return None


def verificar_entregaveis():
    erros = []
    pdfs_validados = []

    if not PASTA_SAIDA_PDFS.exists():
        erros.append(f"[SAÍDA] Pasta '{PASTA_SAIDA_PDFS}' não existe.")
        return erros, pdfs_validados

    pdfs = sorted(PASTA_SAIDA_PDFS.glob("*.pdf"))
    if not pdfs:
        erros.append(f"[SAÍDA] Nenhum PDF gerado em '{PASTA_SAIDA_PDFS}'.")
        return erros, pdfs_validados

    for pdf in pdfs:
        erro_pdf = _validar_pdf_individual(pdf)
        if erro_pdf:
            erros.append(erro_pdf)
        else:
            pdfs_validados.append(pdf)

    return erros, pdfs_validados


def gerar_pacote_final(arquivos_py, pdfs_validados):
    PASTA_RELEASE.mkdir(parents=True, exist_ok=True)
    agora = datetime.now().isoformat()

    hashes_py = {}
    for arquivo in sorted(arquivos_py):
        hashes_py[str(arquivo.as_posix())] = hashlib.sha256(arquivo.read_bytes()).hexdigest()

    hashes_pdfs = {}
    for pdf in pdfs_validados:
        hashes_pdfs[str(pdf.as_posix())] = hashlib.sha256(pdf.read_bytes()).hexdigest()

    manifesto = {
        "status": "APROVADO_PARA_PRODUCAO",
        "pasta_fechamento": str(PASTA_RELEASE.as_posix()),
        "timestamp": agora,
        "arquivos_python": hashes_py,
        "pdfs_finais": hashes_pdfs,
    }

    manifesto_path = PASTA_RELEASE / "MANIFESTO_RELEASE_FINAL.json"
    manifesto_path.write_text(
        json.dumps(manifesto, indent=4, ensure_ascii=False), encoding="utf-8"
    )

    relatorio_linhas = [
        "FECHAMENTO OFICIAL DO SISTEMA",
        f"Data/Hora: {agora}",
        f"Pasta do pacote: {PASTA_RELEASE.resolve()}",
        f"Scripts Python auditados: {len(arquivos_py)}",
        f"PDFs finais validados: {len(pdfs_validados)}",
        "Manifesto gerado: MANIFESTO_RELEASE_FINAL.json",
    ]
    relatorio_path = PASTA_RELEASE / "relatorio_fechamento.txt"
    relatorio_path.write_text("\n".join(relatorio_linhas) + "\n", encoding="utf-8")

    return manifesto_path, relatorio_path


def executar_auditoria_final():
    print("=" * 60)
    print("AUDITORIA FINAL DE PRONTIDÃO (RELEASE GATEKEEPER)")
    print("=" * 60)

    arquivos_py = [
        p
        for p in DIRETORIO_PROJETO.rglob("*.py")
        if not _pasta_deve_ser_ignorada(p)
    ]

    falhas = []
    falhas.extend(verificar_sintaxe_e_pendencias(arquivos_py))
    falhas.extend(verificar_imports_principais())
    erros_pdf, pdfs_validados = verificar_entregaveis()
    falhas.extend(erros_pdf)

    if falhas:
        print(f"\n[VEREDITO: NÃO PARE AINDA] Foram encontrados {len(falhas)} bloqueios:\n")
        for f in falhas:
            print(f"  - {f}")
        print("\nCorrija os itens acima e rode este script novamente.")
    else:
        manifesto_path, relatorio_path = gerar_pacote_final(arquivos_py, pdfs_validados)
        print("\n[VEREDITO: PODE PARAR. SISTEMA PRONTO PARA PRODUÇÃO]")
        print(f"  - Pasta central do fechamento: {PASTA_RELEASE}/")
        print(f"  - {len(arquivos_py)} scripts Python validados sem erros ou pendências.")
        print(f"  - {len(pdfs_validados)} PDF(s) final(is) conferido(s) e íntegro(s).")
        print(f"  - Selo criptográfico: {manifesto_path}")
        print(f"  - Resumo de encerramento: {relatorio_path}\n")


if __name__ == "__main__":
    executar_auditoria_final()