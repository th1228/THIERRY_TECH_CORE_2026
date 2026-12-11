# -*- coding: utf-8 -*-
import pathlib
import re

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
    return convertido.replace('__RDT__', '.').replace('__RMIL__', ',')raiz = pathlib.Path(__file__).resolve().parent
alvo = raiz / "core" / "tricologia_ultra_avancada.py"

if not alvo.exists():
    print("Ficheiro não encontrado:", alvo)
    raise SystemExit(1)

linhas = alvo.read_text(encoding="utf-8", errors="replace").splitlines()
print(f"Total de linhas em {alvo.name}: {len(linhas)}\n")

palavras_chave = (
    "drawstring",
    "drawtext",
    "textobject",
    "showpage",
    "paragraph(",
    "spacer(",
    "table(",
    "simpledoctemplate",
    "canvas(",
    "pagina 1",
    "página 1",
    "page 1",
    "cabecalho",
    "cabeçalho",
    "sumario",
    "sumário",
    "resumo",
)

ocorrencias = []
for idx, ln in enumerate(linhas, start=1):
    low = ln.lower()
    if any(k in low for k in palavras_chave):
        ocorrencias.append((idx, ln))

print(f"Linhas relevantes encontradas: {len(ocorrencias)}")
for idx, ln in ocorrencias[:45]:
    print(f"  L{idx:04d}: {ln.rstrip()}")

# Mostra também onde ficam as definições de funções principais
print("\n--- FUNÇÕES NO FICHEIRO ---")
for idx, ln in enumerate(linhas, start=1):
    if re.match(r"^\s*(async\s+)?def\s+\w+", ln):
        print(f"  L{idx:04d}: {ln.strip()}")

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
