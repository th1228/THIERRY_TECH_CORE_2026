# -*- coding: utf-8 -*-
"""Verificação rápida de saúde dos módulos principais e PDFs gerados."""

import importlib
from pathlib import Path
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
    return convertido.replace('__RDT__', '.').replace('__RMIL__', ',')ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

modulos = [
    "main",
    "core.c2_sovereign_intelligence",
    "core.tricologia_ultra_avancada",
]

print("=== 1. TESTE DE IMPORTAÇÃO ===")
for nome in modulos:
    try:
        importlib.import_module(nome)
        print(f"[OK] {nome} importado sem erro.")
    except Exception as exc:
        print(f"[FALHA] {nome}: {type(exc).__name__}: {exc}")

print("\n=== 2. TESTE RÁPIDO DO MOTOR DE TRICOLOGIA ===")
try:
    from core.tricologia_ultra_avancada import C2UltraAdvancedTrichologyEngine

    pdfs_dir = ROOT / "pdfs_finais"
    pdfs_dir.mkdir(exist_ok=True)
    saida = pdfs_dir / "check_rapido_tricologia.pdf"

    motor = C2UltraAdvancedTrichologyEngine(
        ceo_name="Genilson Rodrigues",
        market_segment="Tecnologia",
        net_worth_eur=4500000.0,
        lang="PT",
    )
    caminho = motor.gerar_pdf_tricologia_avancada(str(saida))
    tamanho = Path(caminho).stat().st_size
    print(f"[OK] PDF gerado: {caminho} ({tamanho} bytes)")
except Exception as exc:
    print(f"[FALHA] Teste do motor de tricologia: {type(exc).__name__}: {exc}")

print("\n=== 3. ARQUIVOS EM pdfs_finais ===")
pdfs_dir = ROOT / "pdfs_finais"
if pdfs_dir.exists():
    arquivos = sorted(pdfs_dir.glob("*.pdf"))
    for arq in arquivos:
        print(f" - {arq.name}: {arq.stat().st_size} bytes")
else:
    print("[AVISO] Pasta pdfs_finais ainda não existe.")