from pathlib import Path
linhas = Path("core/tricologia_ultra_avancada.py").read_text(encoding="utf-8", errors="replace").splitlines()
print("--- TABELA SEC_00 (LINHAS 2540-2580) ---")
for i in range(2540, min(len(linhas) + 1, 2581)):
    print(f"{i}: {linhas[i-1]}")
print("--- BUSCA CONSOLIDACAO LVX ---")
for i, ln in enumerate(linhas, start=1):
    if "ttc_consolidar_limbico_voz_dia_x" in ln or "status_limbico" in ln or "tonus_parassimpatico" in ln or "dia_x" in ln:
        print(f"{i}: {ln[:140]}")
