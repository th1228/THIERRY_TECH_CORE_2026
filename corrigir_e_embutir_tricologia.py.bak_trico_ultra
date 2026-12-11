# -*- coding: utf-8 -*-
"""
Extrai um resumo limpo e estruturado de core/tricologia_ultra_avancada.py
para facilitar colar aqui no chat e reescrever o motor de forma mais curta e limpa.
"""

import ast
from pathlib import Path
import subprocess

RAIZ = Path(__file__).resolve().parent
ARQUIVO_TRICO = RAIZ / "core" / "tricologia_ultra_avancada.py"
SAIDA_TXT = RAIZ / "resumo_tricologia_para_colar.txt"


def copiar_para_clipboard(texto: str) -> bool:
    try:
        subprocess.run(["clip"], input=texto.encode("utf-16le"), check=True)
        return True
    except Exception:
        return False


def main() -> None:
    if not ARQUIVO_TRICO.exists():
        print(f"[ERRO] Não encontrei: {ARQUIVO_TRICO}")
        return

    codigo = ARQUIVO_TRICO.read_text(encoding="utf-8")
    linhas = codigo.splitlines()
    total_linhas = len(linhas)

    classes_info = []
    funcoes_topo = []

    try:
        tree = ast.parse(codigo)
        for node in tree.body:
            if isinstance(node, ast.ClassDef):
                metodos = []
                for item in node.body:
                    if isinstance(item, ast.FunctionDef):
                        args = [a.arg for a in item.args.args]
                        metodos.append(f"  - {item.name}({', '.join(args)}) [L{item.lineno}-L{item.end_lineno}]")
                classes_info.append(
                    f"Classe: {node.name} [L{node.lineno}-L{node.end_lineno}]\n" + "\n".join(metodos)
                )
            elif isinstance(node, ast.FunctionDef):
                args = [a.arg for a in node.args.args]
                funcoes_topo.append(f"- {node.name}({', '.join(args)}) [L{node.lineno}-L{node.end_lineno}]")
    except SyntaxError as e:
        classes_info.append(f"[AVISO AST] Erro de sintaxe na leitura: {e}")

    # Trecho final (últimas 130 linhas) para ver doc.build, helpers e __main__
    inicio_final = max(1, total_linhas - 130)
    trecho_final = "\n".join(
        f"{idx:4d}: {linhas[idx - 1]}" for idx in range(inicio_final, total_linhas + 1)
    )

    # Linhas que mencionam build, Image, story, tabela ou graficos
    linhas_chave = []
    for idx, l in enumerate(linhas, start=1):
        if any(k in l for k in (".build(", "RLImage", "Image(", "story", "graficos_tricologia", "gerar_pdf")):
            linhas_chave.append(f"{idx:4d}: {l.strip()}")

    resumo = (
        "=== RESUMO PARA REESCRITA DE TRICOLOGIA_ULTRA_AVANCADA.PY ===\n"
        f"Arquivo: {ARQUIVO_TRICO}\n"
        f"Total de linhas atual: {total_linhas}\n\n"
        "--- CLASSES E MÉTODOS ---\n"
        + ("\n\n".join(classes_info) if classes_info else "(nenhuma classe encontrada)")
        + "\n\n--- FUNÇÕES NO NÍVEL DO MÓDULO ---\n"
        + ("\n".join(funcoes_topo) if funcoes_topo else "(nenhuma função encontrada)")
        + "\n\n--- LINHAS CHAVE (BUILD / IMAGENS / STORY) ---\n"
        + "\n".join(linhas_chave[:60])
        + f"\n\n--- TRECHO FINAL (LINHAS {inicio_final} A {total_linhas}) ---\n"
        + trecho_final
        + "\n=== FIM DO RESUMO ===\n"
    )

    SAIDA_TXT.write_text(resumo, encoding="utf-8")
    copiou = copiar_para_clipboard(resumo)

    print(f"[OK] Resumo salvo em: {SAIDA_TXT} ({total_linhas} linhas originais)")
    print(f"[CLIPBOARD] Copiado automaticamente: {'SIM (só apertar Ctrl+V aqui)' if copiou else 'NÃO (abra o arquivo .txt)'}")


if __name__ == "__main__":
    main()