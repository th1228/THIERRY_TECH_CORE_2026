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
BLOCO_NOVO = """function gerarPdfComHistorico() {
            const clientName = document.getElementById('client-name-input') ? document.getElementById('client-name-input').value : 'THIÉRY RODRIGUES';
            const t = traducoesUHNW[idiomaAtualUHNW];
            fecharModalHistoricoUHNW();
            if (typeof openPdfModal === 'function') {
                openPdfModal();
                const isMobile = window.matchMedia && window.matchMedia('(max-width: 768px)').matches;
                if (isMobile) {
                    const urlPdf = `${window.location.origin}/api/v1/pdfs/abrir/01_Dossie_Sovereign_Intelligence.pdf`;
                    setTimeout(() => {
                        const frame = document.getElementById('pdf-embedded-frame');
                        if (!frame || !frame.src || frame.src === 'about:blank') {
                            window.open(urlPdf, '_blank', 'noopener,noreferrer');
                        }
                    }, 350);
                }
            } else {
                const msg = (t && t.alertPdf) ? t.alertPdf : 'Não foi possível abrir o modal de PDF.';
                console.warn(msg);
                alert(msg);
            }
        }"""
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
    if "function gerarPdfComHistorico()" not in texto:
        return False, "FUNCAO_AUSENTE"
    if "/api/v1/pdfs/abrir/01_Dossie_Sovereign_Intelligence.pdf" not in texto:
        return False, "FALLBACK_MOBILE_AUSENTE"
    if texto.count("<script") != texto.count("</script>"):
        return False, f"SCRIPT_DESBALANCEADO_{texto.count('<script')}_vs_{texto.count('</script>')}"
    return True, "OK"
def restaurar(backup_dir: Path) -> None:
    for arq in (INDEX_HTML, MAIN_PY):
        src = backup_dir / arq.relative_to(ROOT)
        if src.exists():
            shutil.copy2(src, arq)
def main() -> int:
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = BACKUP_ROOT / f"pre_historico_pdf_mobile_{stamp}"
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
    raw_bytes = INDEX_HTML.read_bytes()
    has_bom = raw_bytes.startswith(b"\xef\xbb\xbf")
    orig_html = raw_bytes.decode("utf-8-sig" if has_bom else "utf-8", errors="replace")
    padrao = re.compile(
        r"function\s+gerarPdfComHistorico\s*\(\s*\)\s*\{.*?\n\s*\}",
        re.DOTALL,
    )
    sim_html, n_match = padrao.subn(BLOCO_NOVO, orig_html, count=1)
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
            out_bytes = sim_html.encode("utf-8-sig" if has_bom else "utf-8")
            INDEX_HTML.write_bytes(out_bytes)
            pos_raw = INDEX_HTML.read_bytes()
            pos_html = pos_raw.decode("utf-8-sig" if has_bom else "utf-8", errors="replace")
            ok_pos_html, msg_pos_html = validar_html(pos_html)
            ok_py_pos, msg_py_pos = validar_main_py()
            if not ok_pos_html or not ok_py_pos:
                raise RuntimeError(f"pos_html={msg_pos_html} pos_py={msg_py_pos}")
            status = "APLICADO_E_VALIDADO"
            motivo = f"bom={has_bom} | pos_html={msg_pos_html} | pos_py={msg_py_pos}"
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
    out_json = REPORT_ROOT / f"historico_pdf_mobile_{stamp}.json"
    out_json.write_text(json.dumps(rel, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(rel, indent=2, ensure_ascii=False))
    print("RELATORIO:", out_json)
    return 0 if status == "APLICADO_E_VALIDADO" else 1
if __name__ == "__main__":
    raise SystemExit(main())
