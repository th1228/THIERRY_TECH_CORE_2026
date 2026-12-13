from __future__ import annotations

from pathlib import Path
import re

RAIZ = Path(__file__).resolve().parent
PASTAS_IGNORAR = {
    "__pycache__",
    ".git",
    ".venv",
    "venv",
    "node_modules",
    "backup_i18n_reparo",
    "pdfs_finais",
    "pdfs_i18n",
}

ALVOS = {
    "HTML / Painel": re.compile(r"\.html|jinja|templates|static|painel|frontend", re.I),
    "Memória Comum": re.compile(r"memoria|memory|estado|state|contexto|sessao|session", re.I),
    "Tricologia": re.compile(r"tricolog|folicul|capilar|couro", re.I),
    "Gerador de PDF": re.compile(r"pdf|dossie|gerador_dossies|reportlab|weasy|fpdf", re.I),
}


def listar_py() -> list[Path]:
    arquivos: list[Path] = []
    for p in RAIZ.rglob("*.py"):
        if any(parte in PASTAS_IGNORAR or parte.startswith("_") for parte in p.parts):
            continue
        arquivos.append(p)
    return sorted(arquivos)


def inspecionar_main() -> None:
    main_path = RAIZ / "main.py"
    print("=== 1. MAIN.PY (IMPORTS E ROTAS/CHAMADAS) ===")
    if not main_path.exists():
        print("main.py nao encontrado na raiz.")
        return

    linhas = main_path.read_text(encoding="utf-8", errors="replace").splitlines()
    for idx, linha in enumerate(linhas, 1):
        s = linha.strip()
        if s.startswith(("import ", "from ", "@app.", "@router.", "app.", "router.")):
            print(f"  L{idx:03d}: {s}")


def inspecionar_conexoes(arquivos: list[Path]) -> None:
    print("\n=== 2. CONEXOES DETECTADAS NOS ARQUIVOS .PY ===")
    for arq in arquivos:
        rel = arq.relative_to(RAIZ)
        try:
            texto = arq.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue

        achados = [nome for nome, rx in ALVOS.items() if rx.search(texto)]
        if achados:
            print(f"  {rel}  -->  {', '.join(achados)}")


def listar_htmls() -> None:
    print("\n=== 3. ARQUIVOS HTML ENCONTRADOS ===")
    htmls = [
        p.relative_to(RAIZ)
        for p in RAIZ.rglob("*.html")
        if not any(parte in PASTAS_IGNORAR or parte.startswith("_") for parte in p.parts)
    ]
    if not htmls:
        print("  Nenhum .html encontrado.")
    for h in sorted(htmls):
        print(f"  {h}")


if __name__ == "__main__":
    inspecionar_main()
    inspecionar_conexoes(listar_py())
    listar_htmls()