from pathlib import Path
linhas = Path("core/tricologia_ultra_avancada.py").read_text(encoding="utf-8", errors="replace").splitlines()
print("--- INICIO DO STORY (LINHAS 2520-2620) ---")
for i in range(2520, min(len(linhas) + 1, 2621)):
    print(f"{i}: {linhas[i-1][:140]}")
print("--- BUSCA SUMARIO / ESCOPO (LINHAS 1-2877) ---")
for i in range(1, min(len(linhas) + 1, 2878)):
    low = linhas[i-1].lower()
    if any(k in low for k in ("sumário", "sumario", "escopo", "executive summary", "technical scope")):
        print(f"{i}: {linhas[i-1][:140]}")
