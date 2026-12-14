from pathlib import Path
import re

alvo = Path("core/gerador_dossies_master.py")
linhas = alvo.read_text(encoding="utf-8", errors="replace").splitlines()
print(f"Total de linhas no disco: {len(linhas)}")

# 1. Procura ocorrências de 0,0 dentro de float(...)
for idx, linha in enumerate(linhas, start=1):
    if "0,0" in linha and "float" in linha:
        print(f"[0,0 em float] Linha {idx}: {linha.strip()}")

# 2. Localiza compilar_dossies_com_biometria_e_json e o bloco orquestrador_json
for idx, linha in enumerate(linhas, start=1):
    if "def compilar_dossies_com_biometria_e_json" in linha:
        print(f"\n[Função encontrada na linha {idx}]")
        inicio = max(0, idx - 2)
        fim = min(len(linhas), idx + 65)
        for j in range(inicio, fim):
            print(f"{j + 1:4d}: {linhas[j]}")
        break
else:
    print("\n[AVISO] Função compilar_dossies_com_biometria_e_json não encontrada no arquivo.")