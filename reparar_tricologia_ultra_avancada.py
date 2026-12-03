# -*- coding: utf-8 -*-
"""
Script: reparar_tricologia_ultra_avancada.py
Objetivo: Quebrar ao máximo textos densos e aumentar respiro/espaçamento
          nos arquivos de Tricologia Avançada (com backup automático e idempotência).
"""

import ast
import os
import re
import shutil
from pathlib import Path
from typing import List


BLOCO_QUEBRA_TRICO_ULTRA = '''
# === INICIO QUEBRA MAXIMA TRICOLOGIA ULTRA (REPARAR_TRICOLOGIA_ULTRA_AVANCADA) ===
import re as _re_trico_ultra
from typing import List as _List_trico_ultra


def _quebrar_maximo_tricologia_ultra(
    texto: object,
    max_chars: int = 85,
    respiro_duplo: bool = True,
) -> str:
    """
    Fragmenta ao máximo textos densos de tricologia em blocos curtos com respiro
    visual para eliminar alertas de densidade textual e melhorar Visual/Espaco.
    """
    if texto is None:
        return ""
    raw = str(texto).strip()
    if not raw:
        return ""

    normalizado = _re_trico_ultra.sub(r"[ \\t]+", " ", raw)

    segmentos = _re_trico_ultra.split(
        r"(?<=[.!?;:])\\s+|\\s+(?=[•\\-–—|])\\s*|,\\s+(?=.{25,})",
        normalizado,
    )

    pedacos: _List_trico_ultra[str] = []
    for seg in segmentos:
        trecho = seg.strip()
        if not trecho:
            continue

        while len(trecho) > max_chars:
            corte = trecho.rfind(" ", 18, max_chars)
            if corte == -1:
                corte = max_chars
            parte = trecho[:corte].strip()
            if parte:
                pedacos.append(parte)
            trecho = trecho[corte:].strip()

        if trecho:
            pedacos.append(trecho)

    if not pedacos:
        return raw

    sep = "<br/><br/>" if respiro_duplo else "<br/>"
    return sep.join(pedacos)
# === FIM QUEBRA MAXIMA TRICOLOGIA ULTRA (REPARAR_TRICOLOGIA_ULTRA_AVANCADA) ===
'''


def _fatiar_literal_ultra(valor: str, max_chars: int = 85) -> str:
    """Quebra strings literais longas em blocos curtos com respiro duplo."""
    if len(valor) <= max_chars:
        return valor

    linhas: List[str] = []
    atual = valor.strip()
    while len(atual) > max_chars:
        corte = atual.rfind(" ", 18, max_chars)
        if corte == -1:
            corte = max_chars
        linhas.append(atual[:corte].strip())
        atual = atual[corte:].strip()
    if atual:
        linhas.append(atual)
    return "\n\n".join(linhas)


def reparar_arquivo_tricologia_ultra(caminho: Path, max_chars: int = 85) -> bool:
    """
    Aplica quebra máxima de texto e aumenta espaçamento/respiro em um arquivo
    de tricologia de forma idempotente.
    """
    conteudo = caminho.read_text(encoding="utf-8", errors="ignore")
    if "# === INICIO QUEBRA MAXIMA TRICOLOGIA ULTRA (REPARAR_TRICOLOGIA_ULTRA_AVANCADA) ===" in conteudo:
        return False

    backup_path = caminho.with_suffix(caminho.suffix + ".bak_trico_ultra")
    if not backup_path.exists():
        shutil.copy2(caminho, backup_path)

    # Aumenta o entrelinhamento (leading) e o espaçamento vertical (Spacer)
    modificado = re.sub(
        r"\bleading\s*=\s*([6789]|10)(?:\.\d+)?\b",
        lambda m: f"leading={max(11.5, float(m.group(1)) + 3.0):.1f}",
        conteudo,
    )
    modificado = re.sub(
        r"\bSpacer\(\s*1\s*,\s*([2345678])(?:\.\d+)?\s*\)",
        lambda m: f"Spacer(1, {float(m.group(1)) + 5.0:.1f})",
        modificado,
    )

    # Quebra literais longos (> 150 chars) em blocos curtos
    try:
        arvore = ast.parse(modificado)
        substituicoes = []
        for no in ast.walk(arvore):
            if (
                isinstance(no, ast.Constant)
                and isinstance(no.value, str)
                and len(no.value) > 150
                and hasattr(no, "lineno")
                and hasattr(no, "col_offset")
                and hasattr(no, "end_lineno")
                and hasattr(no, "end_col_offset")
            ):
                novo_texto = _fatiar_literal_ultra(no.value, max_chars=max_chars)
                if novo_texto != no.value:
                    substituicoes.append((
                        no.lineno,
                        no.col_offset,
                        no.end_lineno,
                        no.end_col_offset,
                        repr(novo_texto),
                    ))

        if substituicoes:
            linhas_arq = modificado.splitlines(keepends=True)
            for l1, c1, l2, c2, rep_str in sorted(
                substituicoes, key=lambda x: (x[0], x[1]), reverse=True
            ):
                if l1 == l2:
                    linha = linhas_arq[l1 - 1]
                    linhas_arq[l1 - 1] = linha[:c1] + rep_str + linha[c2:]
                else:
                    primeira = linhas_arq[l1 - 1][:c1]
                    ultima = linhas_arq[l2 - 1][c2:]
                    linhas_arq[l1 - 1 : l2] = [primeira + rep_str + ultima]
            modificado = "".join(linhas_arq)
    except SyntaxError:
        pass

    modificado = modificado.rstrip() + "\n\n" + BLOCO_QUEBRA_TRICO_ULTRA.strip() + "\n"
    caminho.write_text(modificado, encoding="utf-8")
    return True


def executar_reparar_tricologia_ultra(raiz: str = ".", max_chars: int = 85) -> None:
    base = Path(raiz).resolve()
    alvos: List[Path] = []

    for pasta_atual, _, arquivos in os.walk(base):
        if any(p in pasta_atual for p in (".git", "__pycache__", ".venv", "venv")):
            continue
        for nome in arquivos:
            baixo = nome.lower()
            if baixo.endswith(".py") and ("trico" in baixo or "tricologia" in baixo):
                alvos.append(Path(pasta_atual) / nome)

    if not alvos:
        print("[REPARAR_TRICOLOGIA_ULTRA_AVANCADA] Nenhum arquivo *trico* ou *tricologia* encontrado.")
        return

    alterados = 0
    for arq in sorted(alvos):
        if reparar_arquivo_tricologia_ultra(arq, max_chars=max_chars):
            alterados += 1
            print(f"[REPARAR_TRICOLOGIA_ULTRA_AVANCADA] Aplicado em: {arq}")
        else:
            print(f"[REPARAR_TRICOLOGIA_ULTRA_AVANCADA] Já aplicado anteriormente: {arq}")

    print(f"[REPARAR_TRICOLOGIA_ULTRA_AVANCADA] Concluído. Arquivos alterados: {alterados}/{len(alvos)}")


if __name__ == "__main__":
    executar_reparar_tricologia_ultra(".", max_chars=85)