# -*- coding: utf-8 -*-
"""
Organizador leve para conectar core/matriz_nutraceutica.py em tricologia_ultra_avancada.py.
Uso:
  python organizar_matriz.py --auditar
  python organizar_matriz.py --simular
  python organizar_matriz.py --aplicar
  python organizar_matriz.py --desfazer
"""

from __future__ import annotations

import argparse
import ast
from datetime import datetime
import os
import py_compile
import shutil
import sys
from typing import Optional, Tuple

MARCADOR_INI = "# === [MATRIZ NUTRACEUTICA] INICIO ==="
MARCADOR_FIM = "# === [MATRIZ NUTRACEUTICA] FIM ==="

BLOCO_MATRIZ = f"""{MARCADOR_INI}
        try:
            from core.matriz_nutraceutica import gerar_grafico_matriz_nutraceutica_divergente
            _graf_matriz = gerar_grafico_matriz_nutraceutica_divergente(
                densidade_fios=getattr(self, "densidade_fios", 78.0),
                miniaturizacao=getattr(self, "miniaturizacao", 18.0),
                umidade_ar=getattr(self, "umidade_ar", 62.0),
                fator_cortisol=getattr(self, "fator_cortisol", 1.35),
            )
            if _graf_matriz is not None and "story" in locals():
                story.append(_graf_matriz)
        except Exception:
            pass
{MARCADOR_FIM}
"""


def _limpar_bom(conteudo: str) -> str:
    return conteudo.lstrip("\ufeff")


def achar_alvo() -> str:
    for p in (os.path.join("core", "tricologia_ultra_avancada.py"), "tricologia_ultra_avancada.py"):
        if os.path.isfile(p):
            return os.path.abspath(p)
    raise FileNotFoundError("Arquivo tricologia_ultra_avancada.py não encontrado.")


def localizar_matriz_nutraceutica(alvo: str) -> Optional[str]:
    candidatos = [
        os.path.join(os.path.dirname(alvo), "matriz_nutraceutica.py"),
        os.path.join(os.getcwd(), "core", "matriz_nutraceutica.py"),
    ]
    for c in candidatos:
        if os.path.isfile(c):
            return os.path.abspath(c)
    return None


def ultimo_backup(alvo: str) -> Optional[str]:
    pasta = os.path.dirname(alvo)
    prefixo = os.path.basename(alvo) + ".bak_"
    baks = [
        os.path.join(pasta, f)
        for f in os.listdir(pasta)
        if f.startswith(prefixo) and os.path.isfile(os.path.join(pasta, f))
    ]
    baks.sort(key=os.path.getmtime, reverse=True)
    return baks[0] if baks else None


def desfazer(alvo: str) -> int:
    bak = ultimo_backup(alvo)
    if not bak:
        print("[ERRO] Nenhum backup .bak_ encontrado.")
        return 1
    shutil.copy2(bak, alvo)
    py_compile.compile(alvo, doraise=True)
    print(f"[DESFEITO] Restaurado de: {bak}")
    return 0


def preparar_codigo(texto: str) -> Tuple[str, int]:
    texto_limpo = _limpar_bom(texto)
    ast.parse(texto_limpo)
    if MARCADOR_INI in texto_limpo:
        raise RuntimeError("O bloco da matriz nutracêutica já está aplicado.")

    linhas = texto_limpo.splitlines()
    idx_alvo: Optional[int] = None
    indent_alvo = "        "
    for i, linha in enumerate(linhas):
        if "doc.build(" in linha:
            idx_alvo = i
            indent_alvo = linha[: len(linha) - len(linha.lstrip(" "))] or "        "
            break

    if idx_alvo is None:
        raise RuntimeError("Não encontrei 'doc.build(' para inserir o bloco com segurança.")

    bloco_ajustado = "\n".join(
        (indent_alvo + ln.lstrip()) if ln.strip() else ""
        for ln in BLOCO_MATRIZ.strip("\n").splitlines()
    )
    novo = (
        "\n".join(linhas[:idx_alvo])
        + "\n"
        + bloco_ajustado
        + "\n"
        + "\n".join(linhas[idx_alvo:])
        + "\n"
    )
    ast.parse(novo)
    return novo, idx_alvo + 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Organizador leve da Matriz Nutracêutica")
    parser.add_argument("--auditar", action="store_true")
    parser.add_argument("--simular", action="store_true")
    parser.add_argument("--aplicar", action="store_true")
    parser.add_argument("--desfazer", action="store_true")
    args = parser.parse_args()

    try:
        alvo = achar_alvo()
        caminho_matriz = localizar_matriz_nutraceutica(alvo)
        modulo_ok = caminho_matriz is not None

        if args.desfazer:
            return desfazer(alvo)

        with open(alvo, "r", encoding="utf-8") as f:
            texto = _limpar_bom(f.read())

        ast.parse(texto)
        ja_aplicado = MARCADOR_INI in texto
        print(f"Arquivo alvo       : {alvo}")
        print(f"matriz_nutraceutica: {'OK' if modulo_ok else 'FALTANDO'}")
        print(f"Bloco já aplicado  : {'SIM' if ja_aplicado else 'NÃO'}")

        if args.auditar or not (args.simular or args.aplicar):
            return 0

        novo, linha = preparar_codigo(texto)
        if args.simular:
            print(f"[SIMULAÇÃO] Inserção prevista na linha {linha}.")
            return 0

        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        bak = f"{alvo}.bak_{stamp}"
        shutil.copy2(alvo, bak)
        try:
            with open(alvo, "w", encoding="utf-8") as f:
                f.write(novo)
            py_compile.compile(alvo, doraise=True)
            print(f"[APLICADO] Linha {linha} | Backup: {bak}")
            return 0
        except Exception as err:
            shutil.copy2(bak, alvo)
            print(f"[REVERTIDO] Erro após escrita ({err}). Backup restaurado.")
            return 1

    except Exception as exc:
        print(f"[ERRO] {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())