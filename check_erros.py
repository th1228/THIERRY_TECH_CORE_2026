import ast
import hashlib
import json
import os
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path

IGNORED_DIRS = {
    ".git",
    ".hg",
    ".svn",
    "__pycache__",
    ".venv",
    "venv",
    "env",
    ".tox",
    ".nox",
    "node_modules",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "dist",
    "build",
    ".next",
    ".nuxt",
    ".backup_correcao_erros",
    ".backup_tricologia",
}

LEGACY_DIR_NAMES = {
    "_snapshot_antes_reparo",
    "_archive",
    "backup",
    "backups",
    "old",
    "antigo",
    "antigos",
    "legado",
    "legacy",
    "archive",
    "arquivo",
    "arquivos_antigos",
    "copia",
    "copias",
    "copy",
    "copies",
    "rascunho",
    "rascunhos",
    "draft",
    "drafts",
    "temp",
    "tmp",
    "lixeira",
    "trash",
}

LEGACY_DIR_SUBSTRINGS = (
    "snapshot",
    "archive",
    "backup",
    "antigo",
    "legado",
    "legacy",
    "copia",
    "rascunho",
    "lixeira",
)

LEGACY_FILE_PATTERNS = [
    r"(?i)(^|[_-])(backup|bkp|old|antigo|copia|copy|draft|rascunho|temp|tmp)([_.-]|$)",
    r"(?i)_v\d+(\.py)$",
    r"(?i)\.(bak|old|orig|copy|bkp)$",
]

CRITICAL_PATTERNS = [
    (r"\b(eval|exec)\s*\(", "Chamada dinâmica eval()/exec()"),
    (r"\bpickle\.loads\s*\(", "Desserialização com pickle.loads()"),
    (r"\bsubprocess\.(Popen|run|call|check_output)\b.*\bshell\s*=\s*True\b", "Subprocess com shell=True"),
    (r"\bverify\s*=\s*False\b", "SSL verify=False"),
]

GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
BOLD = "\033[1m"
RESET = "\033[0m"


def enable_windows_ansi() -> None:
    if os.name == "nt":
        os.system("")


def is_legacy_dir(dir_name: str) -> bool:
    low = dir_name.lower()
    if low in LEGACY_DIR_NAMES:
        return True
    return any(sub in low for sub in LEGACY_DIR_SUBSTRINGS)


def is_legacy_file(fname: str) -> bool:
    low_fname = fname.lower()
    return any(re.search(pat, low_fname) for pat in LEGACY_FILE_PATTERNS)


def syntax_ok(source: str, filename: str) -> tuple[bool, SyntaxError | None]:
    try:
        ast.parse(source, filename=filename)
        return True, None
    except SyntaxError as exc:
        return False, exc


def fix_idioma_indent(source: str) -> tuple[str, bool]:
    pattern = re.compile(
        r"^(?P<indent>[ \t]+)if not \(idioma or ''\)\.strip\(\)\.upper\(\)\.startswith\('EN'\):\s*$",
        re.MULTILINE,
    )

    def _repl(match: re.Match) -> str:
        indent = match.group("indent")
        if len(indent.expandtabs(4)) >= 2:
            return "if not (idioma or '').strip().upper().startswith('EN'):"
        return match.group(0)

    new_src, count = pattern.subn(_repl, source)
    return new_src, count > 0


def fix_unexpected_indent_near_error(source: str, filename: str) -> tuple[str, bool]:
    """
    Corrige 'unexpected indent' em torno de blocos com startswith('EN')
    ou com `protegido = _re_raiz_tric_en.sub(...)` e linhas seguintes recuadas a mais.
    """
    ok, exc = syntax_ok(source, filename)
    if ok or exc is None or "unexpected indent" not in (exc.msg or "").lower():
        return source, False

    lines = source.splitlines(keepends=True)
    err_idx = (exc.lineno or 0) - 1
    if err_idx < 0 or err_idx >= len(lines):
        return source, False

    anchors = ("startswith('EN')", 'startswith("EN")', "_re_raiz_tric_en", "protegido =")
    anchor_idx = None
    for i in range(max(0, err_idx - 25), min(len(lines), err_idx + 3)):
        if any(a in lines[i] for a in anchors):
            anchor_idx = i
            break

    if anchor_idx is None:
        return source, False

    start = min(anchor_idx, err_idx)
    end = min(len(lines), max(anchor_idx, err_idx) + 16)
    changed_any = False

    for _ in range(16):
        ok_now, cur_exc = syntax_ok("".join(lines), filename)
        if ok_now or cur_exc is None or "unexpected indent" not in (cur_exc.msg or "").lower():
            break

        target = (cur_exc.lineno or 0) - 1
        if target < start or target >= end:
            break

        line = lines[target]
        m = re.match(r"^([ \t]+)(.*)$", line)
        if not m:
            break

        ws, rest = m.group(1), m.group(2)
        expanded = ws.expandtabs(4)
        if len(expanded) >= 4:
            new_ws = " " * (len(expanded) - 4)
        elif len(expanded) >= 2:
            new_ws = " " * (len(expanded) - 2)
        else:
            break

        lines[target] = f"{new_ws}{rest}"
        changed_any = True

    new_source = "".join(lines)
    ok_after, _ = syntax_ok(new_source, filename)
    return (new_source, True) if (changed_any and ok_after) else (source, False)


def backup_file(backup_root: Path, fpath: Path, rel: str) -> None:
    dest = backup_root / rel
    if not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(fpath, dest)


def run_check_and_fix(root_dir: Path) -> dict:
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_root = root_dir / ".backup_correcao_erros" / timestamp

    seen_hashes = set()
    ok_files = []
    fixed_files = []
    still_broken = []
    bare_excepts = []
    critical_risks = []
    ignored_legacy = []
    ignored_dups = []

    scanned_py = 0
    total_found = 0

    for current_root, dirs, files in os.walk(root_dir):
        dirs[:] = [d for d in dirs if d not in IGNORED_DIRS and not is_legacy_dir(d)]
        cur_path = Path(current_root)

        for fname in sorted(files):
            if fname in {Path(__file__).name, "check_erros.py", "check_errors.py"}:
                continue
            if not fname.endswith(".py"):
                continue

            total_found += 1
            fpath = cur_path / fname
            rel = fpath.relative_to(root_dir).as_posix()

            if is_legacy_file(fname):
                ignored_legacy.append(rel)
                continue

            try:
                raw_bytes = fpath.read_bytes()
            except OSError as exc:
                scanned_py += 1
                still_broken.append((rel, f"Falha ao ler arquivo: {exc}"))
                continue

            file_hash = hashlib.sha256(raw_bytes).hexdigest()
            if file_hash in seen_hashes:
                ignored_dups.append(rel)
                continue
            seen_hashes.add(file_hash)

            scanned_py += 1
            original_text = raw_bytes.decode("utf-8", errors="replace")
            working_text = original_text
            changed = False

            is_valid, _ = syntax_ok(working_text, rel)
            if not is_valid:
                if working_text.startswith("\ufeff"):
                    working_text = working_text.lstrip("\ufeff")
                    changed = True

                is_valid, _ = syntax_ok(working_text, rel)
                if not is_valid:
                    fixed_src, did_fix = fix_idioma_indent(working_text)
                    if did_fix:
                        working_text = fixed_src
                        changed = True

                is_valid, _ = syntax_ok(working_text, rel)
                if not is_valid:
                    fixed_block, did_block = fix_unexpected_indent_near_error(working_text, rel)
                    if did_block:
                        working_text = fixed_block
                        changed = True

                if changed and syntax_ok(working_text, rel)[0]:
                    backup_file(backup_root, fpath, rel)
                    fpath.write_text(working_text, encoding="utf-8")
                    fixed_files.append(rel)

            lines = working_text.splitlines()
            for idx, ln in enumerate(lines, start=1):
                for pat, label in CRITICAL_PATTERNS:
                    if re.search(pat, ln):
                        critical_risks.append({
                            "file": rel,
                            "line": idx,
                            "detail": label,
                            "snippet": ln.strip()[:120],
                        })

            try:
                tree = ast.parse(working_text, filename=rel)
                ok_files.append(rel)
            except SyntaxError as exc:
                err_line = exc.lineno or 0
                snippet = lines[err_line - 1].strip()[:120] if 1 <= err_line <= len(lines) else ""
                still_broken.append((rel, f"linha {err_line}, col {exc.offset or 0}: {exc.msg} | {snippet}"))
                continue

            for node in ast.walk(tree):
                if isinstance(node, ast.ExceptHandler) and node.type is None:
                    ln_num = node.lineno or 0
                    snippet = lines[ln_num - 1].strip()[:120] if 1 <= ln_num <= len(lines) else ""
                    bare_excepts.append({
                        "file": rel,
                        "line": ln_num,
                        "snippet": snippet,
                    })

    return {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "total_py_found_before_filter": total_found,
        "scanned_py_files": scanned_py,
        "ignored_legacy_count": len(ignored_legacy),
        "ignored_duplicates_count": len(ignored_dups),
        "ok_files_count": len(ok_files),
        "fixed_files_count": len(fixed_files),
        "syntax_errors_count": len(still_broken),
        "bare_excepts_count": len(bare_excepts),
        "critical_risks_count": len(critical_risks),
        "ok_files": ok_files,
        "fixed_files": fixed_files,
        "syntax_errors": [{"file": f, "detail": d} for f, d in still_broken],
        "bare_excepts": bare_excepts,
        "critical_risks": critical_risks,
        "backup_dir": str(backup_root) if fixed_files else None,
    }


if __name__ == "__main__":
    enable_windows_ansi()
    root = Path(".").resolve()
    res = run_check_and_fix(root)

    out_json = root / "error_map.json"
    out_json.write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")

    print("=" * 72)
    print(f"{BOLD}CHECK_ERROS.PY — DIAGNÓSTICO E LIMPEZA DO CÓDIGO ATIVO{RESET}")
    print("=" * 72)
    print(f"Arquivos .py ativos varridos : {res['scanned_py_files']} (de {res['total_py_found_before_filter']} encontrados)")
    print(f"Ignorados (antigos/duplic.) : {res['ignored_legacy_count']} antigos | {res['ignored_duplicates_count']} duplicados")
    print(f"{GREEN}Arquivos OK (em verde)       : {res['ok_files_count']} ({res['fixed_files_count']} corrigidos agora){RESET}")
    print(f"{RED if res['syntax_errors_count'] else GREEN}Erros de sintaxe restantes   : {res['syntax_errors_count']}{RESET}")
    print(f"except: genéricos           : {res['bare_excepts_count']}")
    print(f"Riscos críticos             : {res['critical_risks_count']}")

    print(f"\n{GREEN}{BOLD}--- ARQUIVOS VERIFICADOS E OK ---{RESET}")
    for name in res["ok_files"]:
        print(f"{GREEN}  [OK] {name}{RESET}")

    if res["syntax_errors"]:
        print(f"\n{RED}{BOLD}--- AINDA PRECISAM DE AJUSTE ---{RESET}")
        for i, err in enumerate(res["syntax_errors"], start=1):
            print(f"{RED}  {i:02d}. {err['file']} -> {err['detail']}{RESET}")
    else:
        print(f"\n{GREEN}{BOLD}--- NENHUM ERRO DE SINTAXE BLOQUEANDO O CÓDIGO ATIVO ---{RESET}")

    if res["backup_dir"]:
        print(f"\nBackup automático salvo em: {res['backup_dir']}")
    print(f"Mapa JSON salvo em        : {out_json}")