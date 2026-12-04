import re
from pathlib import Path

ROOT = Path(".")
IGNORE = {".git", "_archive", "__pycache__", ".venv", "venv", "env", "node_modules"}
EXTS = {".py", ".html", ".htm", ".js", ".json"}

RX_MAIN = re.compile(r"youtube|youtu\.be|embed|demo|video|rota|route|app\.|router", re.I)
RX_VIDEO = re.compile(r"VÍDEO DE DEMONSTRAÇÃO|TCC GLOBAL|youtube\.com/embed|youtu\.be|demo.*video|video.*demo", re.I)


def main() -> None:
    mains = [p for p in ROOT.rglob("main.py") if not any(d in IGNORE for d in p.parts)]
    print("=== ARQUIVOS main.py ===")
    if not mains:
        print("Nenhum main.py encontrado.")
    for m in mains:
        print(f"\n[{m}]")
        for ln, line in enumerate(m.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if RX_MAIN.search(line):
                print(f"  L{ln}: {line.strip()[:150]}")

    print("\n=== ONDE APARECE O VÍDEO / MODAL ===")
    hits = 0
    for p in ROOT.rglob("*"):
        if not p.is_file() or p.suffix.lower() not in EXTS or any(d in IGNORE for d in p.parts):
            continue
        for ln, line in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if RX_VIDEO.search(line):
                print(f"  {p}:{ln} -> {line.strip()[:150]}")
                hits += 1
    if hits == 0:
        print("  Nenhuma ocorrência direta encontrada.")


if __name__ == "__main__":
    main()