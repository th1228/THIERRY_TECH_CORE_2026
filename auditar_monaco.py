import os
import re

PASTA_RAIZ = "."
RELATORIO_SAIDA = "auditoria_monaco.txt"

# Limite de profundidade de subpastas (None = sem limite; ex.: 4 evita varrer arvores gigantes)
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
    "backup",
    "backups",
}

EXTENSOES_TEXTO = {
    ".py",
    ".html",
    ".htm",
    ".css",
    ".js",
    ".json",
    ".md",
    ".txt",
    ".csv",
    ".yaml",
    ".yml",
    ".ini",
    ".toml",
}

PADRAO_MONACO = re.compile(r"m[oô]naco", re.IGNORECASE)
PADRAO_CONSCIENCIA_EMINENCIA = re.compile(r"m[oô]naco\s+(consci[eê]ncia|emin[eê]ncia)", re.IGNORECASE)


def auditar_monaco(
    pasta_raiz: str = PASTA_RAIZ,
    relatorio_saida: str = RELATORIO_SAIDA,
    max_profundidade: int | None = MAX_PROFUNDIDADE,
):
    achados_conteudo = []
    achados_arquivos = []
    achados_pastas = []
    pastas_cortadas_por_profundidade = []
    pastas_varridas = 0
    arquivos_lidos = 0
    erros_leitura = 0

    raiz_abs = os.path.abspath(pasta_raiz)

    for raiz, dirs, arquivos in os.walk(pasta_raiz):
        raiz_abs_atual = os.path.abspath(raiz)
        rel_path = os.path.relpath(raiz_abs_atual, raiz_abs)
        profundidade = 0 if rel_path == "." else len(rel_path.split(os.sep))

        # Filtra pastas ignoradas
        dirs[:] = [
            d for d in dirs
            if d not in PASTAS_IGNORADAS and not d.lower().startswith("backup")
        ]

        # Controla profundidade para evitar lentidao em projetos com muitas pastas
        if max_profundidade is not None and profundidade >= max_profundidade:
            for d in dirs:
                pastas_cortadas_por_profundidade.append(os.path.join(raiz, d))
            dirs[:] = []

        pastas_varridas += 1

        for nome_dir in dirs:
            if PADRAO_MONACO.search(nome_dir):
                achados_pastas.append(os.path.join(raiz, nome_dir))

        for nome_arquivo in arquivos:
            caminho_completo = os.path.join(raiz, nome_arquivo)

            if PADRAO_MONACO.search(nome_arquivo):
                achados_arquivos.append(caminho_completo)

            ext = os.path.splitext(nome_arquivo)[1].lower()
            if ext not in EXTENSOES_TEXTO:
                continue

            try:
                with open(caminho_completo, "r", encoding="utf-8") as f:
                    linhas = f.readlines()
                arquivos_lidos += 1
            except (UnicodeDecodeError, OSError):
                erros_leitura += 1
                continue

            for num_linha, linha in enumerate(linhas, start=1):
                if PADRAO_MONACO.search(linha):
                    trecho = linha.strip()
                    tem_vinculo_nome = bool(PADRAO_CONSCIENCIA_EMINENCIA.search(trecho))
                    tem_referencia_arquivo = any(
                        token in trecho
                        for token in (
                            "open(",
                            "Path(",
                            "os.path",
                            ".json",
                            ".html",
                            ".py",
                            ".pdf",
                            "import ",
                            "load",
                            "read",
                        )
                    )

                    if tem_vinculo_nome or tem_referencia_arquivo:
                        risco = "ALTO (pode envolver arquivo/chave/nome acoplado)"
                    else:
                        risco = "NORMAL (texto/comentario/rotulo)"

                    achados_conteudo.append((caminho_completo, num_linha, risco, trecho))

    # Gera parecer / aconselhamento com base nos achados reais
    total_achados = len(achados_pastas) + len(achados_arquivos) + len(achados_conteudo)
    qtd_alto_risco = sum(1 for _, _, risco, _ in achados_conteudo if risco.startswith("ALTO"))
    qtd_arquivos_nome = len(achados_arquivos) + len(achados_pastas)

    if total_achados == 0:
        aconselhamento = [
            "1. O QUE O SCRIPT ACONSELHA: Nao ha mencoes a 'Monaco' fora das pastas ignoradas (como 'cidades'). Nao ha o que alterar.",
            "2. PROBLEMA NO FUTURO: Nenhum por conta desse termo.",
            "3. MELHOR DECISAO AGORA: Manter o programa exatamente como esta e focar no fechamento e estabilidade do sistema.",
        ]
    elif qtd_arquivos_nome > 0 or qtd_alto_risco > 0:
        aconselhamento = [
            "1. O QUE O SCRIPT ACONSELHA: NAO sair renomeando arquivos ou chaves acopladas (como 'Monaco consciencia' ou 'Monaco eminencia') agora. Em projetos com muitas pastas, renomear sem rastrear todas as chamadas pode quebrar buscas ou carregamentos.",
            "2. PROBLEMA NO FUTURO: Manter 'Monaco' internamente nao causa erro tecnico nem ilegalidade; o unico problema futuro e confusao de manutencao ou exibir 'Monaco' na interface/PDF quando o seu foco e posicionamento Global.",
            "3. MELHOR DECISAO AGORA: Deixar os arquivos e scripts internos como estao enquanto o sistema esta em fechamento; trocar apenas o que aparece visivel ao cliente/laudo para 'Global' (com backup/Git) e deixar a limpeza profunda dos nomes internos para depois, com calma.",
        ]
    else:
        aconselhamento = [
            "1. O QUE O SCRIPT ACONSELHA: As mencoes encontradas parecem ser apenas textos/comentarios/rotulos, sem arquivos ou caminhos acoplados detectados.",
            "2. PROBLEMA NO FUTURO: Nenhum erro tecnico por manter; trocar para 'Global' ajuda apenas na coerencia visual do posicionamento.",
            "3. MELHOR DECISAO AGORA: Se o sistema estiver em fase de fechamento, pode deixar como esta por enquanto ou alterar apenas os textos visiveis com backup/Git.",
        ]

    linhas_relatorio = [
        "=== AUDITORIA DE OCORRENCIAS: MONACO / MÔNACO ===",
        f"Pastas varridas: {pastas_varridas} | Arquivos de texto lidos: {arquivos_lidos} | Erros de leitura ignorados: {erros_leitura}",
        f"Pastas com o termo: {len(achados_pastas)}",
        f"Arquivos com o termo no nome: {len(achados_arquivos)}",
        f"Linhas de codigo/texto com o termo: {len(achados_conteudo)} (Alto risco/acoplamento: {qtd_alto_risco})",
    ]

    if pastas_cortadas_por_profundidade:
        linhas_relatorio.append(
            f"Subpastas alem da profundidade {max_profundidade} ignoradas para evitar lentidao: {len(pastas_cortadas_por_profundidade)}"
        )

    linhas_relatorio.extend(["", "--- 1. PASTAS ---"])
    linhas_relatorio.extend(achados_pastas or ["Nenhuma."])

    linhas_relatorio.extend(["", "--- 2. NOMES DE ARQUIVOS ---"])
    linhas_relatorio.extend(achados_arquivos or ["Nenhum."])

    linhas_relatorio.extend(["", "--- 3. OCORRENCIAS DENTRO DOS ARQUIVOS ---"])
    if achados_conteudo:
        for arq, num, risco, trecho in achados_conteudo:
            linhas_relatorio.append(f"[{risco}] {arq}:{num} -> {trecho}")
    else:
        linhas_relatorio.append("Nenhuma.")

    linhas_relatorio.extend(["", "=== PARECER E ACONSELHAMENTO ==="])
    linhas_relatorio.extend(aconselhamento)

    texto_final = "\n".join(linhas_relatorio)
    with open(relatorio_saida, "w", encoding="utf-8") as out:
        out.write(texto_final)

    print(texto_final)
    print(f"\nRelatorio salvo em: {relatorio_saida}")


if __name__ == "__main__":
    auditar_monaco()