# -*- coding: utf-8 -*-
import os
import pathlib
import subprocess
import sys

os.environ["PYTHONUTF8"] = "1"
os.environ["PYTHONIOENCODING"] = "utf-8"

raiz = pathlib.Path(__file__).resolve().parent
pdfs_dir = raiz / "pdfs_finais"

# 1. Remove PDFs antigos de tricologia
if pdfs_dir.exists():
    for f in pdfs_dir.rglob("*tricologia*.pdf"):
        try:
            f.unlink()
            print("Removido:", f.name)
        except Exception as e:
            print("Aviso ao remover:", f.name, e)

# 2. Executa apenas o motor de tricologia
motor = raiz / "core" / "tricologia_ultra_avancada.py"
if motor.exists():
    print("\n=== Executando core/tricologia_ultra_avancada.py ===")
    proc = subprocess.run(
        [sys.executable, str(motor)],
        cwd=str(raiz),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if proc.stdout:
        print(proc.stdout[-2000:])
    if proc.stderr:
        print("[STDERR]", proc.stderr[-1000:])
else:
    print("Motor não encontrado em:", motor)

# 3. Inspeciona o PDF gerado
pdfs = sorted(pdfs_dir.rglob("*tricologia*.pdf")) if pdfs_dir.exists() else []

print("\nPDF final:", pdfs[-1] if pdfs else "NENHUM")

if pdfs:
    try:
        import pypdf

        leitor = pypdf.PdfReader(str(pdfs[-1]))
        termos = ("herpes", "simplex viral", "simplex virale", "simplex", "virale")
        for idx, pag in enumerate(leitor.pages, start=1):
            txt = pag.extract_text() or ""
            achados = [t for t in termos if t in txt.lower()]
            print(f"Pag {idx} ({len(txt)} chars):", achados)
    except Exception as e:
        print("Aviso ao ler PDF com pypdf:", e)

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
