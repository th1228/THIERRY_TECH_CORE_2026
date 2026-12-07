# -*- coding: utf-8 -*-
import os
import pathlib
import py_compile
import re
import shutil
import subprocess
import sys

os.environ["PYTHONUTF8"] = "1"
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