# -*- coding: utf-8 -*-
import os
import pathlib
import py_compile
import re
import shutil
import subprocess
import sys
import unicodedata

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

base = SNAP.read_text(encoding="utf-8", errors="replace")

# 1. Traducao direta de longevidade e termos PT comuns em literais EN/gerais
SUBSTITUICOES = [
    (r"\blongevidades\b", "longevities"),
    (r"\blongevidade\b", "longevity"),
    (r"\bdiagn[óo]stico\b", "assessment"),
    (r"\bdiagn[óo]sticos\b", "assessments"),
    (r"\bproje[çc][ãa]o\b", "projection"),
    (r"\bproje[çc][õo]es\b", "projections"),
    (r"\brecomenda[çc][ãa]o\b", "recommendation"),
    (r"\brecomenda[çc][õo]es\b", "recommendations"),
]

def _casar_caixa(orig: str, dest: str) -> str:
    if orig.isupper():
        return dest.upper()
    if orig and orig[0].isupper():
        return dest[0].upper() + dest[1:]
    return dest

for pat, rep in SUBSTITUICOES:
    base = re.sub(pat, lambda m, _r=rep: _casar_caixa(m.group(0), _r), base, flags=re.IGNORECASE)

# 2. Aumenta espacamento vertical e quebra blocos longos para aliviar os 5377 chars da Pag. 1
base = re.sub(r"Spacer\(\s*1\s*,\s*(?:1|2|3|4|5|6|8)\s*\)", "Spacer(1, 16)", base)

if "PageBreak" not in base and "from reportlab.platypus import" in base:
    base = base.replace(
        "from reportlab.platypus import",
        "from reportlab.platypus import PageBreak,",
        1,
    )

# Quebra literais longos em paragrafos curtos com linha em branco
def _quebrar_lit(m: re.Match) -> str:
    lit = m.group(0)
    if len(lit) < 260:
        return lit
    if any(tok in lit for tok in ("SELECT ", "INSERT ", "CREATE ", "<html", "<div", "def ", "class ")):
        return lit
    m_pre = re.match(r'^([fFrRuUbB]{0,2})("""|\'\'\'|"|\')', lit)
    if not m_pre:
        return lit
    prefixo, aspas = m_pre.group(1), m_pre.group(2)
    miolo = lit[len(prefixo) + len(aspas):-len(aspas)]
    partes = re.split(r"(?<!\d)\.(?!\d)\s+|\n+", miolo.strip())
    if len(partes) < 2:
        return lit
    blocos, buf = [], ""
    for p in partes:
        p = p.strip()
        if not p:
            continue
        item = p if p[-1] in ".!?:;" else p + "."
        if not buf:
            buf = item
        elif len(buf) + 2 + len(item) <= 190:
            buf = f"{buf} {item}"
        else:
            blocos.append(buf)
            buf = item
    if buf:
        blocos.append(buf)
    if len(blocos) <= 1:
        return lit
    return f"{prefixo}{aspas}" + "\\n\\n".join(blocos) + f"{aspas}"

padrao_str = r'(?:[fFrRuUbB]{0.2})(?:"""[\s\S]*?"""|\'\'\'[\s\S]*?\'\'\'|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\')'
base = re.sub(padrao_str, _quebrar_lit, base)

# 3. Filtro final para remover acentos e traduzir longevidade quando lang == EN
HOOK_FINAL = '# --- TTC FECHAMENTO IDIOMA EN E RESPIRO ---\nimport re as _ttc_f_re\nimport\n\nunicodedata as _ttc_f_uni\n\ndef _ttc_f_limpar_en(obj):\n    if isinstance(obj, dict):\n\nreturn {k: _ttc_f_limpar_en(v) for k, v in obj.items()}\n    if isinstance(obj,\n\nlist):\n        return [_ttc_f_limpar_en(x) for x in obj]\n    if isinstance(obj,\n\ntuple):\n        return tuple(_ttc_f_limpar_en(x) for x in obj)\n    if not\n\nisinstance(obj, str):\n        return obj\n    txt = _ttc_f_re.sub(r"\\blongevidade\\b",\n\n"longevity", obj, flags=_ttc_f_re.IGNORECASE)\n    txt =\n\n_ttc_f_re.sub(r"\\bdiagn[óo]stico\\b", "assessment", txt, flags=_ttc_f_re.IGNORECASE)\n\ntxt = _ttc_f_re.sub(r"\\bproje[çc][ãa]o\\b", "projection", txt,\n\nflags=_ttc_f_re.IGNORECASE)\n    txt = _ttc_f_re.sub(r"\\brecomenda[çc][ãa]o\\b",\n\n"recommendation", txt, flags=_ttc_f_re.IGNORECASE)\n    nfkd =\n\n_ttc_f_uni.normalize("NFKD", txt)\n    return "".join(ch for ch in nfkd if not\n\n_ttc_f_uni.combining(ch))'

if "_ttc_f_limpar_en" not in base:
    base = base + HOOK_FINAL

tmp = RAIZ / "_teste_fechar_idioma_espaco.py"
tmp.write_text(base, encoding="utf-8")
try:
    py_compile.compile(str(tmp), doraise=True)
    ALVO.write_text(base, encoding="utf-8")
    print("[OK] core/tricologia_ultra_avancada.py atualizado e compilado.")
except py_compile.PyCompileError as e:
    print("[ERRO COMPILACAO]", e)
    sys.exit(1)
finally:
    if tmp.exists():
        tmp.unlink()

print("\n=== REGENERANDO DOSSIÊS ===")
subprocess.run([sys.executable, "core/gerador_dossies_master.py"], cwd=str(RAIZ), check=False)

print("\n=== VALIDANDO ===")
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
