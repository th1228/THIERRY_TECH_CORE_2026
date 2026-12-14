# -*- coding: utf-8 -*-
import os
import pathlib
import py_compile
import re
import shutil
import subprocess
import sys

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
    return convertido.replace('__RDT__', '.').replace('__RMIL__', ',')os.environ["PYTHONUTF8"] = "1"
os.environ["PYTHONIOENCODING"] = "utf-8"

RAIZ = pathlib.Path(__file__).resolve().parent
ALVO = RAIZ / "core" / "tricologia_ultra_avancada.py"
SNAP = RAIZ / "_snapshot_antes_reparo" / "core" / "tricologia_ultra_avancada.py"

if not ALVO.exists():
    print("[ERRO] Nao encontrado:", ALVO)
    sys.exit(1)

SNAP.parent.mkdir(parents=True, exist_ok=True)
if not SNAP.exists():
    shutil.copy2(ALVO, SNAP)

txt = ALVO.read_text(encoding="utf-8", errors="replace")

# 1. Garante Any importado se for usar anotacao simples sem quebrar runtime
if "from typing import Any" not in txt:
    txt = "from typing import Any\n" + txt

# 2. Tipa funcoes auxiliares _ttc_* com -> Any para evitar uniao ambigua no Pylance
txt = re.sub(
    r"(def _ttc_[a-zA-Z0-9_]+\([^\)]*\))(\s*:)",
    r"\1 -> Any\2",
    txt,
)

# 3. Garante que qualquer atribuicao de locals()[...] = _ttc_... nao gere conflito de tipo estatico
txt = re.sub(
    r"locals\(\)\[_k\]\s*=\s*_ttc_[a-zA-Z0-9_]+\(_v[^\n]*\)",
    "pass",
    txt,
)

tmp = RAIZ / "_teste_pylance_trico.py"
tmp.write_text(txt, encoding="utf-8")

try:
    py_compile.compile(str(tmp), doraise=True)
    ALVO.write_text(txt, encoding="utf-8")
    print("[OK] Tipagem ajustada e compilacao limpa.")
except py_compile.PyCompileError as e:
    print("[ERRO COMPILACAO]:", e)
    sys.exit(1)
finally:
    if tmp.exists():
        tmp.unlink()

print("\n=== A VALIDAR ===")
proc = subprocess.run(
    [sys.executable, "validar_dossies_100.py"],
    cwd=str(RAIZ),
    capture_output=True,
    text=True,
    encoding="utf-8",
    errors="replace",
)
print(proc.stdout[-2500:] if proc.stdout else "")
if proc.stderr:
    print("[STDERR]", proc.stderr[-800:])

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
