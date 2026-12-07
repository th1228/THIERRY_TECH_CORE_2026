import importlib.util
import os
import re
from datetime import datetime

PASTA_RAIZ = "."
RELATORIO_SAIDA = "diagnostico_pdfs_plano.txt"
MAX_PROFUNDIDADE = 5

PASTAS_IGNORADAS = {
    ".git",
    "__pycache__",
    "venv",
    ".venv",
    "env",
    "node_modules",
    "cidades",
    "cities",
    "monaco_security_vault",
    "vault_uhnw_storage",
}

PASTAS_BACKUP_TESTE = {
    "_archive",
    "backup",
    "backups",
}

TERMOS_CONTEUDO = {
    "bio-gemeos": re.compile(r"bio[-_\s]?g[eê]meos?", re.IGNORECASE),
    "icr": re.compile(r"\bicr\b", re.IGNORECASE),
    "camadas": re.compile(r"superficial|m[eé]dia|profunda|camada", re.IGNORECASE),
    "dosagem": re.compile(r"dosag|dose|trava", re.IGNORECASE),
    "gatekeeper": re.compile(r"gatekeeper|verde|amarelo|vermelho", re.IGNORECASE),
    "plano_paciente": re.compile(r"plano|paciente|laudo|dossi[eê]|apex|100x", re.IGNORECASE),
}


def extrair_texto_pdf(caminho_pdf: str) -> tuple[int | None, str, str]:
    """Tenta extrair texto e total de paginas com bibliotecas comuns (pypdf / PyPDF2 / PyMuPDF)."""
    try:
        from pypdf import PdfReader  # type: ignore

        reader = PdfReader(caminho_pdf)
        partes = [pagina.extract_text() or "" for pagina in reader.pages]
        return len(reader.pages), "\n".join(partes), "pypdf"
    except Exception:
        pass

    try:
        from PyPDF2 import PdfReader  # type: ignore

        reader = PdfReader(caminho_pdf)
        partes = [pagina.extract_text() or "" for pagina in reader.pages]
        return len(reader.pages), "\n".join(partes), "PyPDF2"
    except Exception:
        pass

    if importlib.util.find_spec("fitz") is not None:
        try:
            import fitz  # type: ignore

            doc = fitz.open(caminho_pdf)
            partes = [str(page.get_text("text") or "") for page in doc]
            qtd = len(doc)
            doc.close()
            return qtd, "\n".join(partes), "PyMuPDF"
        except Exception:
            pass

    return None, "", "sem_leitor_pdf"


def avaliar_melhor_lugar(
    caminho_relativo: str,
    tamanho_bytes: int,
    qtd_paginas: int | None,
    texto: str,
) -> tuple[str, str]:
    caminho_norm = caminho_relativo.replace("\\", "/").lower()
    nome_arq = os.path.basename(caminho_norm)

    eh_backup_ou_teste = (
        any(
            parte.startswith("_")
            or parte.startswith("copia_")
            or "backup" in parte
            or "teste" in parte
            for parte in caminho_norm.split("/")[:-1]
        )
        or any(
            tok in nome_arq
            for tok in ("teste", "test", "rascunho", "draft", "temp", "tmp", "bak", "copia")
        )
    )

    tem_sinais_plano = any(
        padrao.search(texto)
        for chave, padrao in TERMOS_CONTEUDO.items()
        if chave != "plano_paciente"
    ) or bool(TERMOS_CONTEUDO["plano_paciente"].search(f"{nome_arq} {texto[:1500]}"))

    if eh_backup_ou_teste:
        return (
            "QUARENTENA / ARQUIVO DE TESTE OU BACKUP",
            "Mover ou manter fora da pasta de entrega final (ex.: '_archive/testes_pdf') para nao misturar com o PDF oficial do paciente.",
        )

    if tem_sinais_plano:
        if tamanho_bytes < 4096 or (isinstance(qtd_paginas, int) and qtd_paginas <= 1):
            return (
                "PASTA OFICIAL DE LAUDOS/PLANOS (REVISAR CONTEUDO/TAMANHO)",
                "Parece ser PDF de plano/laudo, mas esta curto ou pequeno; vale manter na pasta final de planos (ex.: 'pdfs_finais/planos_paciente') e validar geracao completa.",
            )
        return (
            "PASTA OFICIAL DE LAUDOS/PLANOS (LUGAR ADEQUADO)",
            "Bom candidato para ficar na pasta final organizada de planos/laudos do paciente (ex.: 'pdfs_finais/planos_paciente'), separado de scripts e arquivos temporarios.",
        )

    if "/" not in caminho_norm.lstrip("./"):
        return (
            "SOLTO NA RAIZ DO PROJETO",
            "Evitar deixar PDF final solto na raiz; organizar em uma subpasta dedicada de saida (ex.: 'pdfs_finais/relatorios') ou mover para testes se for antigo.",
        )

    return (
        "PASTA ATUAL (AVALIAR SE E RELATORIO FINAL OU GERADO)",
        "Manter onde esta se for saida automatica de modulo, ou centralizar em uma pasta dedicada de relatorios/PDFs se for entrega ao paciente.",
    )


def detectar_pdfs(
    pasta_raiz: str = PASTA_RAIZ,
    relatorio_saida: str = RELATORIO_SAIDA,
    max_profundidade: int | None = MAX_PROFUNDIDADE,
) -> None:
    raiz_abs = os.path.abspath(pasta_raiz)
    pdfs_encontrados: list[dict[str, object]] = []

    for raiz, dirs, arquivos in os.walk(pasta_raiz):
        raiz_abs_atual = os.path.abspath(raiz)
        rel_path = os.path.relpath(raiz_abs_atual, raiz_abs)
        profundidade = 0 if rel_path == "." else len(rel_path.split(os.sep))

        dirs[:] = [
            d
            for d in dirs
            if d not in PASTAS_IGNORADAS and d.lower() not in PASTAS_BACKUP_TESTE
        ]

        if max_profundidade is not None and profundidade >= max_profundidade:
            dirs[:] = []

        for nome_arquivo in arquivos:
            if not nome_arquivo.lower().endswith(".pdf"):
                continue

            caminho_completo = os.path.join(raiz, nome_arquivo)
            caminho_rel = os.path.relpath(caminho_completo, raiz_abs)

            try:
                stat = os.stat(caminho_completo)
            except OSError:
                continue

            tamanho = stat.st_size
            modificado_em = datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
            paginas, texto, leitor = extrair_texto_pdf(caminho_completo)

            sinais_presentes = [
                nome for nome, padrao in TERMOS_CONTEUDO.items() if padrao.search(texto)
            ]
            categoria, recomendacao = avaliar_melhor_lugar(caminho_rel, tamanho, paginas, texto)

            pdfs_encontrados.append(
                {
                    "caminho": caminho_rel,
                    "tamanho": tamanho,
                    "modificado": modificado_em,
                    "paginas": paginas if paginas is not None else "N/A",
                    "leitor": leitor,
                    "sinais": sinais_presentes,
                    "categoria": categoria,
                    "recomendacao": recomendacao,
                    "trecho": (
                        " ".join(texto.split())[:220]
                        if texto.strip()
                        else "(sem texto extraivel / imagem ou escaneado)"
                    ),
                }
            )

    linhas = [
        "=== DIAGNOSTICO DE PDFS DO PROJETO (SOMENTE LEITURA) ===",
        f"Total de PDFs encontrados: {len(pdfs_encontrados)}",
        "",
    ]

    if not pdfs_encontrados:
        linhas.append("Nenhum arquivo .pdf encontrado dentro do limite/filtros configurados.")
    else:
        for idx, item in enumerate(pdfs_encontrados, start=1):
            sinais_lista = item["sinais"]
            sinais_str = (
                ", ".join(str(x) for x in sinais_lista)
                if isinstance(sinais_lista, list) and sinais_lista
                else "nenhum termo-chave detectado no texto"
            )
            linhas.extend(
                [
                    f"[{idx}] {item['caminho']}",
                    f"    Tamanho: {item['tamanho']} bytes | Paginas: {item['paginas']} | Modificado: {item['modificado']} (leitor: {item['leitor']})",
                    f"    Sinais no texto: {sinais_str}",
                    f"    Diagnostico de local: {item['categoria']}",
                    f"    Melhor lugar / acao: {item['recomendacao']}",
                    f"    Amostra de texto: {item['trecho']}",
                    "",
                ]
            )

    linhas.extend(
        [
            "=== DIRETRIZ PRATICA ===",
            "- Este script apenas inspeciona e gera este relatorio; ele nao move nem apaga nenhum PDF.",
            "- Antes de mover qualquer PDF oficial que o sistema ja gere automaticamente, confira se ha caminho fixo no codigo apontando para ele.",
        ]
    )

    relatorio_texto = "\n".join(linhas)
    with open(relatorio_saida, "w", encoding="utf-8") as f:
        f.write(relatorio_texto)

    print(relatorio_texto)
    print(f"\nRelatorio salvo em: {relatorio_saida}")


if __name__ == "__main__":
    detectar_pdfs()