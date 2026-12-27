from pathlib import Path
lines = Path("index.html").read_text(encoding="utf-8", errors="replace").splitlines()
for marker in [
    "function garantirControlesMobile()",
    "function preencherBiogemeosComFoto(",
    "auto-click desativado",
    "biogen-cv-",
]:
    hits = [i + 1 for i, line in enumerate(lines) if marker in line]
    print(f"{marker}: linhas {hits}")
