# -*- coding: utf-8 -*-
from datetime import datetime
from pathlib import Path
import py_compile
import shutil
import sys
MAIN_PATH = Path("main.py")
BACKUP_DIR = Path("backups_ttc")
GUARD_SNIPPET = '''
# === GUARD DE LICENCA TTC GLOBAL (AUTO-PATCH) ===
from fastapi import Header, HTTPException
def _validar_licenca_http(x_ttc_license: str | None = None) -> dict:
    chave = (x_ttc_license or "").strip()
    if not chave:
        raise HTTPException(
            status_code=401,
            detail="Licenca obrigatoria (informe o header X-TTC-License).",
        )
    return {"status": "ok", "token": chave}
async def exigir_licenca_ativa(
    x_ttc_license: str | None = Header(default=None, alias="X-TTC-License"),
):
    return _validar_licenca_http(x_ttc_license)
# === FIM GUARD DE LICENCA TTC GLOBAL ===
'''
def main() -> int:
    dry_run = "--dry-run" in sys.argv
    if not MAIN_PATH.exists():
        print("ERRO: main.py nao encontrado na raiz do projeto.")
        return 1
    texto = MAIN_PATH.read_text(encoding="utf-8", errors="ignore")
    if "exigir_licenca_ativa" in texto:
        print("Guard exigir_licenca_ativa ja existe no main.py.")
        return 0
    alvo = "app = FastAPI("
    idx = texto.find(alvo)
    if idx == -1:
        print("ERRO: 'app = FastAPI(' nao encontrado no main.py.")
        return 1
    novo = texto[:idx] + GUARD_SNIPPET.lstrip("\n") + "\n" + texto[idx:]
    if dry_run:
        print("DRY-RUN OK: guard seria inserido antes de app = FastAPI(.")
        return 0
    BACKUP_DIR.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = BACKUP_DIR / f"main_{stamp}.py.bak"
    shutil.copy2(MAIN_PATH, backup)
    MAIN_PATH.write_text(novo, encoding="utf-8")
    try:
        py_compile.compile(str(MAIN_PATH), doraise=True)
    except py_compile.PyCompileError as exc:
        shutil.copy2(backup, MAIN_PATH)
        print(f"ERRO de sintaxe apos patch; rollback aplicado de {backup}: {exc}")
        return 1
    print(f"Backup salvo em {backup} e guard inserido no main.py (sintaxe OK).")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
