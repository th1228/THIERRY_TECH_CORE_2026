from __future__ import annotations
import ast
import hashlib
import json
import py_compile
import re
import shutil
from datetime import datetime
from pathlib import Path
ROOT = Path(".")
INDEX_HTML = ROOT / "index.html"
MAIN_PY = ROOT / "main.py"
LEGAL_LICENCA = ROOT / "legal" / "licenca.py"
BACKUP_ROOT = ROOT / "andamentos" / "backups_pos_21_12"
REPORT_ROOT = ROOT / "andamentos" / "raio_x_json"
NOVO_GUARDA = (
    "function openPdfModal() { "
    "const sessaoMobile = Boolean(window.__TTC_MOBILE_UNLOCK__ || document.cookie.includes('ttc_master_session')); "
    "if (!scanCompletedFlag && !sessaoMobile) return;"
)
def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()
def validar_main_py() -> tuple[bool, str]:
    if not MAIN_PY.exists():
        return True, "MAIN_AUSENTE"
    try:
        src = MAIN_PY.read_text(encoding="utf-8", errors="strict")
        ast.parse(src, filename=str(MAIN_PY))
        py_compile.compile(str(MAIN_PY), doraise=True)
        return True, "OK"
    except Exception as exc:
        return False, str(exc)
def validar_html(texto: str) -> tuple[bool, str]:
    if len(texto) < 50000:
        return False, f"HTML_CURTO_{len(texto)}"
    if "function openPdfModal()" not in texto:
        return False, "OPEN_PDF_MODAL_AUSENTE"
    if "ttc_master_session" not in texto:
        return False, "GUARDA_SESSAO_AUSENTE"
    if texto.count("<script") != texto.count("</script>"):
        return False, f"SCRIPT_DESBALANCEADO_{texto.count('<script')}_vs_{texto.count('</script>')}"
    return True, "OK"
def restaurar(backup_dir: Path) -> None:
    for arq in (INDEX_HTML, MAIN_PY):
        src = backup_dir / arq.relative_to(ROOT)
        if src.exists():
            shutil.copy2(src, arq)
def simular_guarda(texto: str) -> tuple[str, int, str]:
    padroes = [
        r"function\s+openPdfModal\s*\(\s*\)\s*\{\s*if\s*\(\s*!scanCompletedFlag\s*\)\s*return\s*;",
        r"function\s+openPdfModal\s*\(\s*\)\s*\{\s*const\s+sessaoMobile\s*=\s*[^;]+;\s*if\s*\(\s*!scanCompletedFlag\s*&&\s*!sessaoMobile\s*\)\s*return\s*;",
    ]
    for pat in padroes:
        novo, n = re.subn(pat, NOVO_GUARDA, texto, count=1)
        if n > 0:
            return novo, n, f"REGEX:{pat[:36]}"
    return texto, 0, "SEM_MATCH"
def main() -> int:
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = BACKUP_ROOT / f"pre_openpdf_sim_apply_{stamp}"
    backup_dir.mkdir(parents=True, exist_ok=True)
    REPORT_ROOT.mkdir(parents=True, exist_ok=True)
    hashes_antes = {
        "index.html": sha256_file(INDEX_HTML) if INDEX_HTML.exists() else None,
        "main.py": sha256_file(MAIN_PY) if MAIN_PY.exists() else None,
        "legal/licenca.py": sha256_file(LEGAL_LICENCA) if LEGAL_LICENCA.exists() else None,
    }
    for arq in (INDEX_HTML, MAIN_PY, LEGAL_LICENCA):
        if arq.exists():
            dst = backup_dir / arq.relative_to(ROOT)
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(arq, dst)
    orig_html = INDEX_HTML.read_text(encoding="utf-8", errors="replace")
    sim_html, n_match, modo_match = simular_guarda(orig_html)
    ok_sim_html, msg_sim_html = validar_html(sim_html)
    ok_py_antes, msg_py_antes = validar_main_py()
    status = "FALHA_SIMULACAO"
    motivo = ""
    if n_match == 0 or not ok_sim_html or not ok_py_antes:
        motivo = f"match={n_match} html={msg_sim_html} py={msg_py_antes}"
        restaurar(backup_dir)
        status = "REVERTIDO_ANTES_DE_APLICAR"
    else:
        try:
            INDEX_HTML.write_text(sim_html, encoding="utf-8")
            pos_html = INDEX_HTML.read_text(encoding="utf-8", errors="replace")
            ok_pos_html, msg_pos_html = validar_html(pos_html)
            ok_py_pos, msg_py_pos = validar_main_py()
            if not ok_pos_html or not ok_py_pos:
                raise RuntimeError(f"pos_html={msg_pos_html} pos_py={msg_py_pos}")
            status = "APLICADO_E_VALIDADO"
            motivo = f"{modo_match} | pos_html={msg_pos_html} | pos_py={msg_py_pos}"
        except Exception as exc:
            restaurar(backup_dir)
            status = "REVERTIDO_POR_ERRO"
            motivo = str(exc)
    hashes_depois = {
        "index.html": sha256_file(INDEX_HTML) if INDEX_HTML.exists() else None,
        "main.py": sha256_file(MAIN_PY) if MAIN_PY.exists() else None,
        "legal/licenca.py": sha256_file(LEGAL_LICENCA) if LEGAL_LICENCA.exists() else None,
    }
    rel = {
        "stamp": stamp,
        "status": status,
        "motivo": motivo,
        "backup_dir": str(backup_dir),
        "legal_licenca_intacta": hashes_antes["legal/licenca.py"] == hashes_depois["legal/licenca.py"],
        "main_py_intacto": hashes_antes["main.py"] == hashes_depois["main.py"],
        "index_html_alterado": hashes_antes["index.html"] != hashes_depois["index.html"],
        "hashes_antes": hashes_antes,
        "hashes_depois": hashes_depois,
    }
    out_json = REPORT_ROOT / f"openpdf_sim_apply_{stamp}.json"
    out_json.write_text(json.dumps(rel, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(rel, indent=2, ensure_ascii=False))
    print("RELATORIO:", out_json)
    return 0 if status == "APLICADO_E_VALIDADO" else 1
if __name__ == "__main__":
    raise SystemExit(main())
