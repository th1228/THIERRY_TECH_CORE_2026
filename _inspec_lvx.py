from pathlib import Path
linhas = Path("core/tricologia_ultra_avancada.py").read_text(encoding="utf-8", errors="replace").splitlines()
for idx, ln in enumerate(linhas, start=1):
    if "def ttc_consolidar_limbico_voz_dia_x" in ln:
        print(f"--- ttc_consolidar_limbico_voz_dia_x (linha {idx}) ---")
        for j in range(idx, min(len(linhas) + 1, idx + 85)):
            print(f"{j}: {linhas[j-1]}")
        break
for idx, ln in enumerate(linhas, start=1):
    if 'txt["sec_00"]' in ln or "txt['sec_00']" in ln:
        print(f"--- sec_00 (linha {idx}) ---")
        for j in range(max(1, idx - 2), min(len(linhas) + 1, idx + 32)):
            print(f"{j}: {linhas[j-1]}")
        break
