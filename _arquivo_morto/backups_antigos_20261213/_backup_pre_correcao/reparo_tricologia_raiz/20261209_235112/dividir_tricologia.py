# -*- coding: utf-8 -*-
from pathlib import Path
import sys
def main() -> None:
    candidatos = [
        Path("core/tricologia_ultra_avancada.py"),
        Path("tricologia_ultra_avancada.py"),
    ]
    alvo = Path(sys.argv[1]) if len(sys.argv) > 1 else next((p for p in candidatos if p.is_file()), candidatos[0])
    if not alvo.is_file():
        print(f"[ERRO] Arquivo nao encontrado: {alvo}")
        print("Uso: python dividir_tricologia.py caminho\\para\\arquivo.py")
        sys.exit(1)
    linhas = alvo.read_text(encoding="utf-8", errors="replace").splitlines(keepends=True)
    total = len(linhas)
    meio = total // 2
    corte = meio
    for offset in range(0, 25):
        if meio + offset < total and linhas[meio + offset].strip() == "":
            corte = meio + offset + 1
            break
        if meio - offset >= 0 and linhas[meio - offset].strip() == "":
            corte = meio - offset + 1
            break
    parte1_path = Path("tricologia_parte1.txt")
    parte2_path = Path("tricologia_parte2.txt")
    cab1 = f"# === TRICOLOGIA PARTE 1/2 | Arquivo: {alvo} | Linhas 1-{corte} de {total} ===\n\n"
    cab2 = f"# === TRICOLOGIA PARTE 2/2 | Arquivo: {alvo} | Linhas {corte + 1}-{total} de {total} ===\n\n"
    parte1_path.write_text(cab1 + "".join(linhas[:corte]), encoding="utf-8")
    parte2_path.write_text(cab2 + "".join(linhas[corte:]), encoding="utf-8")
    print(f"[OK] Total de linhas: {total}")
    print(f"[OK] Criado: {parte1_path.resolve()} (linhas 1..{corte})")
    print(f"[OK] Criado: {parte2_path.resolve()} (linhas {corte + 1}..{total})")
if __name__ == "__main__":
    main()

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

    normalizado = _re_trico_ultra.sub(r"[ \t]+", " ", raw)

    segmentos = _re_trico_ultra.split(
        r"(?<=[.!?;:])\s+|\s+(?=[•\-–—|])\s*|,\s+(?=.{25,})",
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
