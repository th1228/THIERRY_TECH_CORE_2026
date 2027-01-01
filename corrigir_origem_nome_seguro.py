from __future__ import annotations
import ast, hashlib, json, py_compile, shutil
from datetime import datetime
from pathlib import Path
ROOT = Path(".")
MAIN_PY = ROOT / "main.py"
LEGAL_LICENCA = ROOT / "legal" / "licenca.py"
BACKUP_ROOT = ROOT / "andamentos" / "backups_pos_21_12"
REPORT_ROOT = ROOT / "andamentos" / "raio_x_json"
def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else ""
def validar_py(p: Path) -> tuple[bool, str]:
    if not p.exists():
        return True, "AUSENTE"
    try:
        src = p.read_text(encoding="utf-8", errors="strict")
        ast.parse(src, filename=str(p))
        py_compile.compile(str(p), doraise=True)
        return True, "OK"
    except Exception as exc:
        return False, str(exc)
def localizar_alvo() -> Path | None:
    candidatos = [
        ROOT / "core" / "encontrar _origem_nome.py",
        ROOT / "core" / "encontrar_origem_nome.py",
    ]
    for c in candidatos:
        if c.exists():
            return c
    achados = list(ROOT.rglob("*origem_nome*.py"))
    return achados[0] if achados else None
def main() -> int:
    alvo = localizar_alvo()
    if not alvo:
        print("ERRO: ficheiro alvo nao encontrado.")
        return 1
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    bak_dir = BACKUP_ROOT / f"pre_origem_nome_{stamp}"
    bak_dir.mkdir(parents=True, exist_ok=True)
    REPORT_ROOT.mkdir(parents=True, exist_ok=True)
    arquivos = [alvo, MAIN_PY, LEGAL_LICENCA]
    hashes_antes = {str(p): sha256_file(p) for p in arquivos}
    for p in arquivos:
        if p.exists():
            dst = bak_dir / p.relative_to(ROOT)
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, dst)
    raw = alvo.read_bytes()
    has_bom = raw.startswith(b"\xef\xbb\xbf")
    txt = raw.decode("utf-8-sig" if has_bom else "utf-8", errors="replace")
    novo = txt.replace('TERMO_ALVO = "thiebry"', 'TERMO_ALVO = "thiêrry"', 1)
    status = "REVERTIDO"
    motivo = "SEM_ALTERACAO"
    if novo != txt:
        try:
            alvo.write_text(novo, encoding="utf-8-sig" if has_bom else "utf-8")
            ok_alvo, msg_alvo = validar_py(alvo)
            ok_main, msg_main = validar_py(MAIN_PY)
            if not ok_alvo or not ok_main:
                raise RuntimeError(f"alvo={msg_alvo} main={msg_main}")
            status = "APLICADO_E_VALIDADO"
            motivo = f"alvo={msg_alvo} | main={msg_main}"
        except Exception as exc:
            shutil.copy2(bak_dir / alvo.relative_to(ROOT), alvo)
            motivo = str(exc)
    hashes_depois = {str(p): sha256_file(p) for p in arquivos}
    rel = {
        "stamp": stamp,
        "alvo": str(alvo),
        "status": status,
        "motivo": motivo,
        "backup_dir": str(bak_dir),
        "legal_licenca_intacta": hashes_antes[str(LEGAL_LICENCA)] == hashes_depois[str(LEGAL_LICENCA)],
        "main_py_intacto": hashes_antes[str(MAIN_PY)] == hashes_depois[str(MAIN_PY)],
        "alvo_alterado": hashes_antes[str(alvo)] != hashes_depois[str(alvo)],
    }
    out = REPORT_ROOT / f"origem_nome_{stamp}.json"
    out.write_text(json.dumps(rel, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(rel, indent=2, ensure_ascii=False))
    return 0 if status == "APLICADO_E_VALIDADO" else 1
if __name__ == "__main__":
    raise SystemExit(main())
