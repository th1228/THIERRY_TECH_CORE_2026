# -*- coding: utf-8 -*-
from datetime import datetime
from pathlib import Path
import py_compile
import re
import shutil
import sys
MAIN_PATH = Path("main.py")
BACKUP_DIR = Path("backups_ttc")
ROTAS_ALVO = [
    r'@app\.post\("/api/gateway/biogemeos"\)',
    r'@app\.post\("/api/gateway/clinica"\)',
    r'@app\.post\("/api/gateway/salao"\)',
    r'@app\.api_route\("/gerar-pdf"[^\n]*\)',
    r'@app\.post\("/api/v1/admin/alterar-status"\)',
    r'@app\.get\("/api/v1/pdfs/listar"\)',
    r'@app\.get\("/api/v1/pdfs/abrir/\{nome_arquivo\}"\)',
    r'@app\.get\("/api/v1/pdfs/renderizar/\{nome_arquivo\}"\)',
]
DEP_ARG = "dependencies=[Depends(exigir_licenca_ativa)]"
def garantir_import_depends(texto: str) -> str:
    if re.search(r'\bDepends\b', texto):
        return texto
    m = re.search(r'(from fastapi import[^\n]+)', texto)
    if not m:
        return "from fastapi import Depends\n" + texto
    linha = m.group(1)
    if "Depends" in linha:
        return texto
    nova_linha = linha + ", Depends"
    return texto.replace(linha, nova_linha, 1)
def aplicar_rotas(texto: str) -> tuple[str, list[str]]:
    alteradas = []
    for padrao in ROTAS_ALVO:
        def _repl(match: re.Match) -> str:
            trecho = match.group(0)
            if "exigir_licenca_ativa" in trecho:
                return trecho
            if trecho.endswith(")"):
                alteradas.append(trecho)
                return trecho[:-1] + f", {DEP_ARG})"
            return trecho
        texto = re.sub(padrao, _repl, texto, count=1)
    return texto, alteradas
def main() -> int:
    dry_run = "--dry-run" in sys.argv
    if not MAIN_PATH.exists():
        print("ERRO: main.py nao encontrado.")
        return 1
    original = MAIN_PATH.read_text(encoding="utf-8", errors="ignore")
    if "exigir_licenca_ativa" not in original:
        print("ERRO: exigir_licenca_ativa nao encontrado no main.py. Rode aplicar_guard_licenca.py antes.")
        return 1
    atualizado = garantir_import_depends(original)
    atualizado, alteradas = aplicar_rotas(atualizado)
    if not alteradas:
        print("Nenhuma rota nova alterada (verifique se ja possuem dependencies=[Depends(exigir_licenca_ativa)]).")
        return 0
    print("Rotas a proteger:")
    for r in alteradas:
        print("  -", r)
    if dry_run:
        print("DRY-RUN OK: nenhuma escrita feita.")
        return 0
    BACKUP_DIR.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = BACKUP_DIR / f"main_pre_deps_{stamp}.py.bak"
    shutil.copy2(MAIN_PATH, backup)
    MAIN_PATH.write_text(atualizado, encoding="utf-8")
    try:
        py_compile.compile(str(MAIN_PATH), doraise=True)
    except py_compile.PyCompileError as exc:
        shutil.copy2(backup, MAIN_PATH)
        print(f"ERRO de sintaxe; rollback aplicado de {backup}: {exc}")
        return 1
    print(f"Backup salvo em {backup}. {len(alteradas)} rotas protegidas (sintaxe OK).")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
