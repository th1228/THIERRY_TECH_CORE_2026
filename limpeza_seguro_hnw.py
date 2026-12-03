# -*- coding: utf-8 -*-
"""
limpeza_seguro_hnw.py
1. Faz backup automatico do arquivo alvo.
2. Inspeciona duplicacoes completas e itens sem serventia (imports mortos, variaveis mortas).
3. Prepara o plano de limpeza e pede confirmacao explicita do usuario.
4. Aplica a limpeza no arquivo original; se der erro, repoe o backup automaticamente.
"""

import argparse
import ast
import hashlib
import os
import shutil
import sys
from collections import defaultdict
from datetime import datetime
from typing import Dict, List, Optional, Set, Tuple


def criar_backup(caminho_alvo: str, pasta_backup: str = ".backup_limpeza") -> str:
    os.makedirs(pasta_backup, exist_ok=True)
    nome_base = os.path.basename(caminho_alvo)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    destino = os.path.join(pasta_backup, f"{nome_base}.{stamp}.bak")
    shutil.copy2(caminho_alvo, destino)
    return destino


def repor_backup(caminho_backup: str, caminho_alvo: str) -> None:
    if os.path.exists(caminho_backup):
        shutil.copy2(caminho_backup, caminho_alvo)
        print(f"[AUTO-REPOSICAO] Erro detectado! Backup reposto em: {caminho_alvo}")


def validar_sintaxe_python(caminho_alvo: str) -> Tuple[bool, str]:
    try:
        with open(caminho_alvo, "r", encoding="utf-8", errors="replace") as f:
            codigo = f.read()
        ast.parse(codigo, filename=caminho_alvo)
        return True, "OK"
    except Exception as exc:
        return False, f"{type(exc).__name__}: {exc}"


def _norm_linhas(trecho: List[str]) -> str:
    limpas = [ln.strip() for ln in trecho if ln.strip() and not ln.strip().startswith("#")]
    return "\n".join(limpas)


def inspecionar_excesso_e_duplicatas(caminho_alvo: str) -> Dict[str, object]:
    with open(caminho_alvo, "r", encoding="utf-8", errors="replace") as f:
        conteudo = f.read()

    linhas = conteudo.splitlines()
    tree = ast.parse(conteudo, filename=caminho_alvo)

    nomes_usados: Set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            nomes_usados.add(node.id)
        elif isinstance(node, ast.Attribute):
            cur = node
            while isinstance(cur, ast.Attribute):
                cur = cur.value
            if isinstance(cur, ast.Name):
                nomes_usados.add(cur.id)

    linhas_marcar_remocao: Dict[int, str] = {}

    # 1. Funcoes/classes completas exatamente duplicadas (mantem a ultima)
    blocos_hash: Dict[str, List[Tuple[int, int, str]]] = defaultdict(list)
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            ini = getattr(node, "lineno", 1)
            fim = getattr(node, "end_lineno", ini)
            h = hashlib.md5(_norm_linhas(linhas[ini - 1 : fim]).encode("utf-8")).hexdigest()
            blocos_hash[h].append((ini, fim, node.name))

    for _, ocorr in blocos_hash.items():
        if len(ocorr) > 1:
            for ini, fim, nome in ocorr[:-1]:
                for idx in range(ini, fim + 1):
                    linhas_marcar_remocao[idx] = f"Duplicata completa ({nome})"

    # 2. Imports de topo nao usados
    for node in tree.body:
        if isinstance(node, ast.Import):
            ini = getattr(node, "lineno", 1)
            fim = getattr(node, "end_lineno", ini)
            usado = any((alias.asname or alias.name.split(".")[0]) in nomes_usados for alias in node.names)
            if not usado:
                for ln in range(ini, fim + 1):
                    linhas_marcar_remocao.setdefault(ln, "Import sem serventia")

        elif isinstance(node, ast.ImportFrom):
            if node.module == "__future__":
                continue
            ini = getattr(node, "lineno", 1)
            fim = getattr(node, "end_lineno", ini)
            usado = False
            for alias in node.names:
                if alias.name == "*":
                    usado = True
                    break
                nome_ref = alias.asname or alias.name
                if nome_ref in nomes_usados:
                    usado = True
                    break
            if not usado:
                for ln in range(ini, fim + 1):
                    linhas_marcar_remocao.setdefault(ln, "From-import sem serventia")

        # 3. Atribuicoes simples no topo nao usadas
        elif isinstance(node, ast.Assign) and len(node.targets) == 1:
            target = node.targets[0]
            if isinstance(target, ast.Name) and not target.id.startswith("__"):
                ocorrencias_id = sum(
                    1
                    for n in ast.walk(tree)
                    if isinstance(n, ast.Name) and n.id == target.id
                )
                if ocorrencias_id <= 1:
                    ini = getattr(node, "lineno", 1)
                    fim = getattr(node, "end_lineno", ini)
                    for ln in range(ini, fim + 1):
                        linhas_marcar_remocao.setdefault(ln, f"Variavel sem uso ({target.id})")

    return {
        "total_linhas": len(linhas),
        "linhas": linhas,
        "linhas_marcar_remocao": linhas_marcar_remocao,
    }


def montar_codigo_limpo(linhas: List[str], linhas_remover: Dict[int, str]) -> str:
    restantes = [ln for idx, ln in enumerate(linhas, start=1) if idx not in linhas_remover]
    compactas: List[str] = []
    vazias = 0
    for ln in restantes:
        if not ln.strip():
            vazias += 1
            if vazias <= 2:
                compactas.append("")
        else:
            vazias = 0
            compactas.append(ln)
    return "\n".join(compactas) + ("\n" if compactas else "")


def imprimir_resumo_e_plano(analise: Dict[str, object], caminho_backup: str) -> None:
    total_linhas: int = analise["total_linhas"]  # type: ignore[assignment]
    linhas_remover: Dict[int, str] = analise["linhas_marcar_remocao"]  # type: ignore[assignment]

    por_motivo: Dict[str, List[int]] = defaultdict(list)
    for ln, motivo in sorted(linhas_remover.items()):
        por_motivo[motivo].append(ln)

    print("\n" + "=" * 72)
    print("PLANO DE INSPECAO E LIMPEZA SEGURA")
    print("=" * 72)
    print(f"Backup criado em : {caminho_backup}")
    print(f"Total de linhas  : {total_linhas}")
    print(f"Linhas a apagar  : {len(linhas_remover)} (restarao ~{total_linhas - len(linhas_remover)})")
    print("-" * 72)

    if not por_motivo:
        print("Nenhum excesso ou duplicata automatica encontrada.")
        return

    for motivo, nums in por_motivo.items():
        intervalos: List[str] = []
        ini = prev = nums[0]
        for n in nums[1:]:
            if n == prev + 1:
                prev = n
            else:
                intervalos.append(f"L{ini}" if ini == prev else f"L{ini}-L{prev}")
                ini = prev = n
        intervalos.append(f"L{ini}" if ini == prev else f"L{ini}-L{prev}")
        print(f"• {motivo} ({len(nums)} linhas): {', '.join(intervalos[:18])}")


def resolver_arquivo_alvo(arquivo_arg: Optional[str]) -> Optional[str]:
    if arquivo_arg:
        return arquivo_arg

    candidatos = [
        os.path.join("core", "c2_sovereign_intelligence.py"),
        os.path.join("core", "sovereign_intelligence.py"),
        os.path.join("core", "01_sovereign_intelligence.py"),
        os.path.join("core", "sovereign.py"),
    ]
    for c in candidatos:
        if os.path.exists(c):
            return c

    if os.path.isdir("core"):
        py_files = sorted(
            os.path.join("core", f)
            for f in os.listdir("core")
            if f.endswith(".py") and "sovereign" in f.lower()
        )
        if py_files:
            return py_files[0]

    return None


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Inspeciona, faz backup, pede comando e apaga com auto-reposicao."
    )
    parser.add_argument("arquivo", nargs="?", help="Caminho do arquivo Python dentro de core/")
    parser.add_argument("--sim", action="store_true", help="Aplica direto sem esperar digitacao no terminal")
    args = parser.parse_args()

    arquivo_alvo = resolver_arquivo_alvo(args.arquivo)
    if not arquivo_alvo or not os.path.exists(arquivo_alvo):
        print("[ERRO] Nao foi possivel localizar o arquivo na pasta core/. Passe o caminho exato, ex.:")
        print("       python limpeza_seguro_hnw.py core\\c2_sovereign_intelligence.py")
        sys.exit(1)

    caminho_backup = criar_backup(arquivo_alvo)
    analise = inspecionar_excesso_e_duplicatas(arquivo_alvo)
    imprimir_resumo_e_plano(analise, caminho_backup)

    linhas: List[str] = analise["linhas"]  # type: ignore[assignment]
    linhas_remover: Dict[int, str] = analise["linhas_marcar_remocao"]  # type: ignore[assignment]

    if not linhas_remover:
        return

    if not args.sim:
        print("\nDigite APAGAR (ou CONFIRMAR) e pressione Enter para executar a limpeza, ou qualquer outra tecla para cancelar:")
        resposta = input("> ").strip().upper()
        if resposta not in {"APAGAR", "CONFIRMAR"}:
            print("[CANCELADO] Nenhuma alteracao aplicada. Seu arquivo original segue intacto.")
            return

    novo_codigo = montar_codigo_limpo(linhas, linhas_remover)
    with open(arquivo_alvo, "w", encoding="utf-8") as f:
        f.write(novo_codigo)

    ok, msg = validar_sintaxe_python(arquivo_alvo)
    if not ok:
        print(f"[ERRO SINTAXE] {msg}")
        repor_backup(caminho_backup, arquivo_alvo)
        sys.exit(1)

    print(f"\n[SUCESSO] Limpeza concluida e validada em: {arquivo_alvo}")
    print(f"[SEGURANCA] Backup disponivel em: {caminho_backup}")


if __name__ == "__main__":
    main()