# -*- coding: utf-8 -*-
import os
import pathlib
import re
import subprocess
import sys

os.environ["PYTHONUTF8"] = "1"
os.environ["PYTHONIOENCODING"] = "utf-8"

RAIZ = pathlib.Path(__file__).resolve().parent
PDFS_DIR = RAIZ / "pdfs_finais"


def normalizar_decimal_en(texto: str, idioma: str = "EN") -> str:
    if not isinstance(texto, str) or not texto:
        return texto
    if not (idioma or "").strip().upper().startswith("EN"):
        return texto

    protegido = re.sub(r"\b(\d{1,3}),(\d{3})(?!,\d{3})\b", r"\1__RMIL__\2", texto)
    sem_data = re.sub(r"\b(\d{1,2})\.(\d{1,2})\.(\d{2,4})\b", r"\1__RDT__\2__RDT__\3", protegido)
    convertido = re.sub(r"(?<![A-Za-z0-9_.])(\d+),(\d+)(?![A-Za-z0-9_])", r"\1.\2", sem_data)
    return convertido.replace("__RDT__", ".").replace("__RMIL__", ",")


def limpar_pdfs_antigos() -> None:
    if not PDFS_DIR.exists():
        return
    for f in PDFS_DIR.rglob("*tricologia*.pdf"):
        try:
            f.unlink()
            print("Removido:", f.name)
        except Exception as e:
            print("Aviso ao remover:", f.name, e)


def rodar_motor_tricologia() -> None:
    motor = RAIZ / "core" / "tricologia_ultra_avancada.py"
    if not motor.exists():
        print("Motor não encontrado em:", motor)
        return

    print("\n=== Executando core/tricologia_ultra_avancada.py ===")
    proc = subprocess.run(
        [sys.executable, str(motor)],
        cwd=str(RAIZ),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if proc.stdout:
        print(proc.stdout[-2000:])
    if proc.stderr:
        print("[STDERR]", proc.stderr[-1000:])


def inspecionar_pdf_final() -> None:
    pdfs = sorted(PDFS_DIR.rglob("*tricologia*.pdf")) if PDFS_DIR.exists() else []
    print("\nPDF final:", pdfs[-1] if pdfs else "NENHUM")
    if not pdfs:
        return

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


if __name__ == "__main__":
    limpar_pdfs_antigos()
    rodar_motor_tricologia()
    inspecionar_pdf_final()