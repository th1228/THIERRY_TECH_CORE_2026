# -*- coding: utf-8 -*-
from pathlib import Path
import re

alvo = Path("core/tricologia_ultra_avancada.py")
if not alvo.exists():
    candidatos = list(Path("core").glob("*tricologia*.py"))
    alvo = candidatos[0] if candidatos else alvo

if alvo.exists():
    texto = alvo.read_text(encoding="utf-8", errors="replace")
    # Corrige literais de regex sem prefixo 'r' que geram aviso de escape no Pylance
    texto = re.sub(r'(?<![rR])(["\'])([^"\']*?\\(?:b|s|d|w|S|D|W|n|r|t)[^"\']*?)\1', r'r\1\2\1', texto)
    alvo.write_text(texto, encoding="utf-8")
    print(f"[OK] Escapes normalizados em: {alvo}")
else:
    print("[AVISO] Arquivo de tricologia não encontrado em core/.")