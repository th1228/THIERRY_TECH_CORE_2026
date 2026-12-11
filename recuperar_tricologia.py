# -*- coding: utf-8 -*-
"""
import re as _re_raiz_tric_en

def _normalizar_decimal_raiz_en(texto: str, idioma:

str = 'EN') -> str:
    if not isinstance(texto, str) or not texto:
        return

texto
    if not (idioma or '').strip().upper().startswith('EN'):
        return

texto
    protegido = _re_raiz_tric_en.sub(r'\b(\d{1.3}),(\d{3})(?!,\d{3})\b',

r'\1__RMIL__\2', texto)
    sem_data =

_re_raiz_tric_en.sub(r'\b(\d{1.2})\.(\d{1.2})\.(\d{2.4})\b',

r'\1__RDT__\2__RDT__\3', protegido)
    convertido =

_re_raiz_tric_en.sub(r'(?<![A-Za-z0-9_.])(\d+),(\d+)(?![A-Za-z0-9_])', r'\1.\2',

sem_data)
    return convertido.replace('__RDT__', '.').replace('__RMIL__', ',')Script de recuperação do motor de Tricologia Avançada a partir do backup (.bak).
"""

from pathlib import Path
import datetime
import shutil


def localizar_backup(raiz: Path) -> Path:
    candidatos = [
        raiz / "core" / "tricologia_ultra_avancada.py.bak",
        raiz / "tricologia_ultra_avancada.py.bak",
    ]
    for c in candidatos:
        if c.exists():
            return c

    matches = sorted(raiz.rglob("tricologia_ultra_avancada.py.bak"))
    if matches:
        return matches[0]

    raise FileNotFoundError("Backup tricologia_ultra_avancada.py.bak não encontrado.")


def recuperar(raiz: Path) -> Path:
    backup = localizar_backup(raiz)
    destino = raiz / "core" / "tricologia_ultra_avancada.py"
    destino.parent.mkdir(parents=True, exist_ok=True)

    # Guarda um registo de segurança do ficheiro atual antes de restaurar
    if destino.exists():
        stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        pre_restore = destino.with_name(f"tricologia_ultra_avancada.pre_restore_{stamp}.bak")
        shutil.copy2(destino, pre_restore)
        print(f"[SEGURANÇA] Estado atual guardado em: {pre_restore}")

    shutil.copy2(backup, destino)
    print(f"[RECUPERADO] {destino} restaurado a partir de: {backup}")
    return destino


def main() -> None:
    raiz = Path(__file__).resolve().parent
    recuperar(raiz)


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
