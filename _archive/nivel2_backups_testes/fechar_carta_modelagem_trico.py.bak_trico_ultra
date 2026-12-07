# -*- coding: utf-8 -*-
import os
import pathlib
import py_compile
import shutil
import sys

os.environ["PYTHONUTF8"] = "1"
os.environ["PYTHONIOENCODING"] = "utf-8"

RAIZ = pathlib.Path(__file__).resolve().parent
ALVO = RAIZ / "core" / "monaco_modelagem_engine.py"
SNAP = RAIZ / "_snapshot_antes_reparo" / "core" / "monaco_modelagem_engine.py"

if not ALVO.exists():
    print("[ERRO] Não encontrado:", ALVO)
    sys.exit(1)

SNAP.parent.mkdir(parents=True, exist_ok=True)
if not SNAP.exists():
    shutil.copy2(ALVO, SNAP)

txt = ALVO.read_text(encoding="utf-8", errors="replace")

# Garante List importado se usado em anotações de tipo
if "List[" in txt and "from typing import" in txt and "List" not in txt.split("from typing import", 1)[1].splitlines()[0]:
    txt = txt.replace("from typing import", "from typing import List,", 1)
elif "List[" in txt and "List" not in txt:
    txt = "from typing import List\n" + txt

# Garante Flowable e Paragraph importados se usados no ficheiro
if "Flowable" in txt and "Flowable" not in "\n".join(l for l in txt.splitlines() if "import" in l):
    txt = "from reportlab.platypus import Flowable\n" + txt

if "Paragraph" in txt and "Paragraph" not in "\n".join(l for l in txt.splitlines() if "import" in l):
    txt = "from reportlab.platypus import Paragraph\n" + txt

tmp = RAIZ / "_teste_monaco_512.py"
tmp.write_text(txt, encoding="utf-8")

try:
    py_compile.compile(str(tmp), doraise=True)
    ALVO.write_text(txt, encoding="utf-8")
    print("[OK] Imports verificados e monaco_modelagem_engine.py compilado com sucesso.")
except py_compile.PyCompileError as e:
    print("[ERRO DE COMPILAÇÃO]:", e)
    sys.exit(1)
finally:
    if tmp.exists():
        tmp.unlink()