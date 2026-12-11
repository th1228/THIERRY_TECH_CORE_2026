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
    print("[ERRO] Ficheiro não encontrado:", ALVO)
    sys.exit(1)

SNAP.parent.mkdir(parents=True, exist_ok=True)
if not SNAP.exists():
    shutil.copy2(ALVO, SNAP)

txt = SNAP.read_text(encoding="utf-8", errors="replace")

# 1. Tradução directa de longevidade e variações
txt = re.sub(r"\blongevidades\b", "longevities", txt, flags=re.IGNORECASE)
txt = re.sub(r"\blongevidade\b", "longevity", txt, flags=re.IGNORECASE)

# 2. Garante PageBreak importado e adicionado ao story
if "PageBreak" not in txt and "from reportlab.platypus import" in txt:
    txt = txt.replace(
        "from reportlab.platypus import",
        "from reportlab.platypus import PageBreak,",
        1,
    )

if "story.append(PageBreak())" not in txt:
    # Insere um PageBreak() após o primeiro bloco grande de story.append(...)
    m_story = list(re.finditer(r"^\s*story\.append\([^\n]+\)\s*$", txt, flags=re.MULTILINE))
    if len(m_story) >= 6:
        alvo_pos = m_story[5].end()
        txt = txt[:alvo_pos] + "\n    story.append(PageBreak())" + txt[alvo_pos:]

# 3. Garante que _ttc_f_limpar_en é efectivamente chamada no fluxo de geração
GANCHO_CHAMADA = '# --- CHAMADA EFECTIVA DO FILTRO EN ---\ntry:\n    _ttc_orig_paragraph = Paragraph\n\ndef _ttc_paragraph_en(text, *args, **kwargs):\n        if isinstance(text, str):\n\ntext = _ttc_f_limpar_en(text)\n        return _ttc_orig_paragraph(text, *args,\n\n**kwargs)\n    Paragraph = _ttc_paragraph_en\nexcept Exception:\n    pass'

if "_ttc_paragraph_en" not in txt:
    txt = txt + "\n" + GANCHO_CHAMADA

tmp = RAIZ / "_teste_tricologia_agora.py"
tmp.write_text(txt, encoding="utf-8")

try:
    py_compile.compile(str(tmp), doraise=True)
    ALVO.write_text(txt, encoding="utf-8")
    print("[OK] core/tricologia_ultra_avancada.py actualizado e compilado.")
except py_compile.PyCompileError as e:
    print("[ERRO DE COMPILAÇÃO]:", e)
    sys.exit(1)
finally:
    if tmp.exists():
        tmp.unlink()

print("\n=== A REGENERAR DOSSIÊS ===")
subprocess.run([sys.executable, "core/gerador_dossies_master.py"], cwd=str(RAIZ), check=False)

print("\n=== A VALIDAR ===")
proc = subprocess.run(
    [sys.executable, "validar_dossies_100.py"],
    cwd=str(RAIZ),
    capture_output=True,
    text=True,
    encoding="utf-8",
    errors="replace",
)
print(proc.stdout[-3000:] if proc.stdout else "")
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
