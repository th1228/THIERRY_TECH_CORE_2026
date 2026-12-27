import argparse
import hashlib
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path
MAIN_PY = Path("main.py")
BACKUP_ROOT = Path(r"C:\backups_ttc")
START_MARK = "# === TTC_LEGAL_DIRECT_START ==="
END_MARK = "# === TTC_LEGAL_DIRECT_END ==="
HELPER_BLOCK = f"""{START_MARK}
def _estado_diretorio_legal() -> dict:
    base = BASE_DIR if "BASE_DIR" in globals() else Path(__file__).resolve().parent
    legal_dir = base / "legal"
    licenca_py = legal_dir / "licenca.py"
    return {{
        "pasta": "legal",
        "existe": legal_dir.is_dir(),
        "licenca_py": licenca_py.is_file(),
        "origem": globals().get("_LICENCA_ORIGEM", "legal.licenca"),
    }}
def _imprimir_status_legal() -> None:
    info = _estado_diretorio_legal()
    estado = "OK" if (info["existe"] and info["licenca_py"]) else "ALERTA"
    green = globals().get("GREEN", "")
    reset = globals().get("RESET", "")
    print(
        f"{{green}}[ {{estado}} ] Diretório seguro verificado: legal/ "
        f"(licenca.py={{info['licenca_py']}} | origem={{info['origem']}}){{reset}}"
    )
{END_MARK}"""
def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest().upper()
def aplicar(texto: str) -> str:
    texto = re.sub(
        rf"\r?\n?{re.escape(START_MARK)}.*?{re.escape(END_MARK)}\r?\n?",
        "\n",
        texto,
        flags=re.DOTALL,
    )
    texto = re.sub(r'[ \t]*_imprimir_status_legal\(\)\r?\n', "", texto)
    texto = re.sub(r'[ \t]*"legal":\s*_estado_diretorio_legal\(\),\r?\n', "", texto)
    # 1. Inserir helpers antes de @app.on_event("startup") ou app = FastAPI(
    ancora_helper = re.search(r'^@app\.on_event\(["\']startup["\']\)', texto, flags=re.M)
    if not ancora_helper:
        ancora_helper = re.search(r'^app\s*=\s*FastAPI\(', texto, flags=re.M)
    if not ancora_helper:
        raise RuntimeError("Não foi possível localizar âncora de topo para os helpers.")
    pos = ancora_helper.start()
    texto = texto[:pos] + HELPER_BLOCK + "\n\n" + texto[pos:]
    # 2. Chamar _imprimir_status_legal() com a mesma indentação da linha de config/
    m_cfg = re.search(
        r'^([ \t]*)print\(f"\{GREEN\}\[ OK \] Diret[oó]rio seguro verificado: config/.*?\n',
        texto,
        flags=re.M,
    )
    if not m_cfg:
        raise RuntimeError("Linha de verificação de config/ não encontrada.")
    indent = m_cfg.group(1)
    texto = texto[: m_cfg.end()] + f"{indent}_imprimir_status_legal()\n" + texto[m_cfg.end() :]
    # 3. Incluir "legal" dentro do dicionário de /api/v1/health (se existir)
    m_health = re.search(r'^([ \t]*)"modulos"\s*:\s*\{', texto, flags=re.M)
    if m_health:
        ind_m = m_health.group(1) + "    "
        texto = texto[: m_health.end()] + f'\n{ind_m}"legal": _estado_diretorio_legal(),' + texto[m_health.end() :]
    return texto
def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    original = MAIN_PY.read_text(encoding="utf-8")
    hash_antes = sha256_file(MAIN_PY)
    novo = aplicar(original)
    compile(novo, str(MAIN_PY), "exec")
    print(f"Arquivo : {MAIN_PY.resolve()}")
    print(f"SHA-256 : {hash_antes}")
    print(f"Modo    : {'APPLY' if args.apply else 'DRY-RUN'}")
    print("Sintaxe : OK")
    if not args.apply:
        return 0
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    bak_dir = BACKUP_ROOT / f"legal_direto_{stamp}"
    bak_dir.mkdir(parents=True, exist_ok=True)
    bak_file = bak_dir / "main.py"
    shutil.copy2(MAIN_PY, bak_file)
    hash_bak = sha256_file(bak_file)
    (bak_dir / "manifesto.sha256").write_text(f"{hash_bak}  main.py\n", encoding="utf-8")
    MAIN_PY.write_text(novo, encoding="utf-8", newline="\n")
    print(f"Backup  : {bak_file} ({hash_bak})")
    print(f"Novo SHA: {sha256_file(MAIN_PY)}")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
