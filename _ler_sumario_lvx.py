from pathlib import Path
arq = Path("core/tricologia_ultra_avancada.py")
linhas = arq.read_text(encoding="utf-8", errors="replace").splitlines()
termos = ("sumário", "sumario", "escopo", "executive summary", "technical scope", "story", "paragraph", "simpledoctemplate", "canvas")
for i, ln in enumerate(linhas, start=1):
    low = ln.lower()
    if any(t in low for t in termos):
        print(f"{i}: {ln[:140]}")
