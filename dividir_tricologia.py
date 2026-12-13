from pathlib import Path
orig = Path("core/tricologia_ultra_avancada.py")
linhas = orig.read_text(encoding="utf-8", errors="replace").splitlines(keepends=True)
meio = len(linhas) // 2
parte1 = "".join(f"{i+1:04d}: {l}" for i, l in enumerate(linhas[:meio]))
parte2 = "".join(f"{i+1:04d}: {l}" for i, l in enumerate(linhas[meio:], start=meio))
Path("tricologia_parte_1.txt").write_text(parte1, encoding="utf-8")
Path("tricologia_parte_2.txt").write_text(parte2, encoding="utf-8")
print(f"Total de linhas: {len(linhas)} | Corte na linha: {meio + 1}")
print("Gerados: tricologia_parte_1.txt e tricologia_parte_2.txt")
