import glob
keys = ["aviso preventivo", "rodape_linha2", "pqc secured"]
for path in sorted(glob.glob("**/*.py", recursive=True)):
    try:
        with open(path, encoding="utf-8") as f:
            for i, line in enumerate(f, 1):
                low = line.lower()
                if any(k in low for k in keys):
                    print(f"{path}:{i} -> {line.strip()}")
    except Exception:
        pass
