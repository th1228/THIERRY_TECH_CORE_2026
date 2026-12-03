# -*- coding: utf-8 -*-
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
TERMOS = ("SovereignC2DefenseEngine", "Modo fallback / não configurado")
IGNORAR = {".git", "__pycache__", ".venv", "venv", "node_modules", "monaco_security_vault", "vault_uhnw_storage", "pdfs_finais"}

for arq in RAIZ.rglob("*.py"):
    if any(parte in IGNORAR for parte in arq.parts):
        continue
    try:
        linhas = arq.read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError:
        continue
    for idx, linha in enumerate(linhas, start=1):
        if any(termo in linha for termo in TERMOS):
            print(f"{arq.relative_to(RAIZ)}:{idx} -> {linha.strip()}")