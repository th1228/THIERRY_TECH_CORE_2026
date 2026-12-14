keys = ["preventiva", "monaco seal", "pagina", "sha-256", "rodape"]
with open("core/monaco_modelagem_engine.py", encoding="utf-8") as f:
    for i, l in enumerate(f, 1):
        if any(k in l.lower() for k in keys):
            print(f"{i}: {l.rstrip()}")
