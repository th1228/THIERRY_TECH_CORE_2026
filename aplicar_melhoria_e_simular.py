import os
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ALERT_REGEX = re.compile(r"console\.log|debugger|TODO|FIXME|lorem ipsum", flags=re.I)


def run_cmd(cmd: list[str], cwd: Path) -> tuple[int, str]:
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    proc = subprocess.run(
        cmd,
        cwd=str(cwd),
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    out = (proc.stdout or "") + (("\n" + proc.stderr) if proc.stderr else "")
    return proc.returncode, out.strip()


def list_backups(root: Path) -> list[Path]:
    candidates: list[Path] = []
    for base in (
        root / "_archive" / "simulacao_segura",
        root / "_archive" / "alertas_backup",
    ):
        if base.exists():
            for p in base.rglob("*.html"):
                if p.is_file() and p.name.startswith("index"):
                    candidates.append(p)
    return sorted(candidates, key=lambda p: p.stat().st_mtime, reverse=True)


def revert_backup(root: Path, filter_term: str | None = None) -> int:
    target_html = root / "index.html"
    backups = list_backups(root)

    if not backups:
        print("[ERRO] Nenhum backup de index.html encontrado em _archive.")
        return 1

    chosen: Path | None = None
    if filter_term:
        q = filter_term.strip().lower()
        for b in backups:
            if q in str(b).lower():
                chosen = b
                break
        if chosen is None:
            print(f"[ERRO] Nenhum backup encontrado contendo '{filter_term}'.")
            print("Backups disponíveis:")
            for b in backups[:10]:
                print(f"  - {b.relative_to(root)}")
            return 1
    else:
        chosen = backups[0]

    if target_html.exists():
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        pre_revert = root / "_archive" / "antes_de_reverter" / ts
        pre_revert.mkdir(parents=True, exist_ok=True)
        shutil.copy2(target_html, pre_revert / "index.html")
        print(f"[OK] Estado atual salvo por precaução em: {pre_revert / 'index.html'}")

    shutil.copy2(chosen, target_html)
    print(f"[OK] index.html revertido com sucesso a partir de: {chosen.relative_to(root)}")
    return 0


def transform_index_lines(lines: list[str]) -> tuple[list[str], list[str], list[str]]:
    """
    Altera apenas:
    1) Comentário contendo 'TODOS' (perto da linha 1260 ou onde existir) -> 'todos'
    2) Linhas de console.log do Mibo (perto de 3110/3131 ou correspondentes) -> comentadas com //
    Retorna: (novas_linhas, mudancas, avisos_futuros)
    """
    new_lines = list(lines)
    changes: list[str] = []
    future_notes: list[str] = []

    # 1. Comentário com 'TODOS'
    todo_idx: int | None = None
    for i, ln in enumerate(new_lines):
        if "TODOS" in ln and ("<video>" in ln or "tracks" in ln or ln.lstrip().startswith("//")):
            todo_idx = i
            break

    if todo_idx is not None:
        updated = re.sub(r"\bTODOS\b", "todos", new_lines[todo_idx])
        if updated != new_lines[todo_idx]:
            new_lines[todo_idx] = updated
            changes.append(f"Linha {todo_idx + 1}: 'TODOS' ajustado para 'todos'.")
            if (todo_idx + 1) != 1260:
                future_notes.append(
                    f"Linha do comentário 'TODOS' está na {todo_idx + 1} (antes era 1260): "
                    "futuras edições no HTML podem deslocar linhas, mas a busca por padrão protege isso."
                )
    else:
        future_notes.append(
            "Comentário com 'TODOS' não encontrado: se você editar o HTML no futuro, "
            "a numeração fixa antiga (1260) pode não bater."
        )

    # 2. console.log do frontend/backend Mibo
    target_markers = ["[Mibo Frontend]", "[Mibo Backend Response]"]
    matched_log_indices: list[int] = []
    for i, ln in enumerate(new_lines):
        if "console.log" in ln and any(mk in ln for mk in target_markers):
            matched_log_indices.append(i)

    if not matched_log_indices:
        for fallback_no in (3110, 3131):
            idx = fallback_no - 1
            if 0 <= idx < len(new_lines) and "console.log" in new_lines[idx]:
                matched_log_indices.append(idx)

    for idx in matched_log_indices:
        m = re.match(r"^(\s*)(.*)$", new_lines[idx], flags=re.S)
        if m:
            indent, rest = m.groups()
            if not rest.lstrip().startswith("//"):
                new_lines[idx] = f"{indent}// {rest}"
                changes.append(f"Linha {idx + 1}: console.log comentado com segurança.")

    return new_lines, changes, future_notes


def inspect_script_blocks(html_text: str) -> tuple[bool, list[str], list[str]]:
    """
    Retorna: (estrutura_ok, problemas_criticos, riscos_futuros)
    """
    critical_issues: list[str] = []
    future_risks: list[str] = []
    lower = html_text.lower()

    if "<html" not in lower or "</html>" not in lower:
        critical_issues.append("Estrutura HTML incompleta (falta <html> ou </html>).")

    script_opens = len(re.findall(r"<script\b[^>]*>", html_text, flags=re.I))
    script_closes = len(re.findall(r"</script\s*>", html_text, flags=re.I))
    if script_opens != script_closes:
        critical_issues.append(
            f"Tags <script> desbalanceadas: {script_opens} abertura(s) vs {script_closes} fechamento(s)."
        )

    for idx, m in enumerate(
        re.finditer(
            r"<script(?![^>]*\bsrc\s*=)[^>]*>(.*?)</script\s*>",
            html_text,
            flags=re.I | re.S,
        ),
        start=1,
    ):
        block = m.group(1)
        # Remove comentários, strings simples/duplas/template e regex literais simples
        cleaned = re.sub(r"//[^\n]*", "", block)
        cleaned = re.sub(r"/\*.*?\*/", "", cleaned, flags=re.S)
        cleaned = re.sub(r"`(?:\\.|[^`])*`", '""', cleaned, flags=re.S)
        cleaned = re.sub(r'"(?:\\.|[^"])*"', '""', cleaned)
        cleaned = re.sub(r"'(?:\\.|[^'])*'", "''", cleaned)
        cleaned = re.sub(r"(?<![A-Za-z0-9_$)\]])/(?![/*])(?:\\.|[^/\n])*/[gimsuvy]*", '""', cleaned)

        brace_diff = cleaned.count("{") - cleaned.count("}")
        paren_diff = cleaned.count("(") - cleaned.count(")")
        brack_diff = cleaned.count("[") - cleaned.count("]")

        if brace_diff != 0 or brack_diff != 0:
            future_risks.append(
                f"Bloco <script #{idx}> com diferença de chaves/colchetes "
                f"({{}}={brace_diff:+d}, []={brack_diff:+d}): pode exigir revisão manual se mexer perto."
            )
        if paren_diff != 0:
            future_risks.append(
                f"Bloco <script #{idx}> com diferença de parênteses (()={paren_diff:+d}): "
                "pode ser apenas regex/template no código ou ponto sensível em futuras alterações."
            )

    return (len(critical_issues) == 0), critical_issues, future_risks


def collect_html_alerts(root: Path, override_index_text: str | None = None) -> list[str]:
    found: list[str] = []
    for p in root.rglob("*"):
        if not p.is_file() or p.suffix.lower() not in {".html", ".htm"}:
            continue
        if "_archive" in p.parts:
            continue
        if p.name.lower() == "abertura_index.html":
            continue

        if p.resolve() == (root / "index.html").resolve() and override_index_text is not None:
            txt = override_index_text
        else:
            txt = p.read_text(encoding="utf-8", errors="replace")

        for ln, ltxt in enumerate(txt.splitlines(), start=1):
            if ALERT_REGEX.search(ltxt):
                found.append(f"{p.relative_to(root)}:{ln} -> {ltxt.strip()}")
    return found


def main() -> int:
    root = Path.cwd()

    if len(sys.argv) > 1 and sys.argv[1].lower() in {"--reverter", "reverter", "--rollback"}:
        extra_arg = sys.argv[2] if len(sys.argv) > 2 else None
        return revert_backup(root, extra_arg)

    html_file = root / "index.html"
    if not html_file.exists():
        print("[ERRO] index.html não encontrado na raiz do projeto.")
        return 1

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = root / "_archive" / "simulacao_segura" / ts
    backup_dir.mkdir(parents=True, exist_ok=True)

    print("=== 1. CÓPIA SEGURA (BACKUP) DO ESTADO ATUAL ===")
    html_backup = backup_dir / "index.html"
    shutil.copy2(html_file, html_backup)
    print(f"[OK] Backup do index.html salvo em: {html_backup.relative_to(root)}")

    for extra_name in [
        "extrair_raio_x_sistema.py",
        "Thierry_Global_RaioX_1.py",
        "Thierry_Global_RaioX_2.py",
    ]:
        src = root / extra_name
        if src.exists():
            shutil.copy2(src, backup_dir / extra_name)
            print(f"[OK] Backup de {extra_name} salvo.")

    print("\n=== 2. SIMULAÇÃO E PREVISÃO DE ERRO NO FUTURO ===")
    original_text = html_file.read_text(encoding="utf-8", errors="replace")
    original_lines = original_text.splitlines(keepends=True)
    simulated_lines, planned_changes, line_notes = transform_index_lines(original_lines)
    simulated_text = "".join(simulated_lines)

    if planned_changes:
        for ch in planned_changes:
            print(f"[SIMULAÇÃO] {ch}")
    else:
        print("[SIMULAÇÃO] Nenhuma alteração pendente necessária no index.html.")

    struct_ok, critical_issues, block_risks = inspect_script_blocks(simulated_text)
    future_risks = line_notes + block_risks

    if not struct_ok:
        print("[PREVISÃO DE ERRO] VAI DAR ERRO ESTRUTURAL — aplicação bloqueada:")
        for it in critical_issues:
            print(f"  - {it}")
        print("Para reverter: python .\\aplicar_melhoria_e_simular.py --reverter")
        return 1

    if future_risks:
        print("[PREVISÃO FUTURA] PODE DAR ERRO / EXIGE ATENÇÃO NO FUTURO:")
        for rk in future_risks:
            print(f"  - {rk}")
    else:
        print("[PREVISÃO FUTURA] NÃO DEVE DAR ERRO — estrutura íntegra e sem sinais de risco.")

    remaining_alerts = collect_html_alerts(root, override_index_text=simulated_text)
    print(f"[ALERTAS NO index.html APÓS AJUSTE] {len(remaining_alerts)} ocorrência(s):")
    for item in remaining_alerts:
        print(f"  - {item}")

    print("\n=== 3. APLICANDO MELHORIA NO index.html ===")
    html_file.write_text(simulated_text, encoding="utf-8")
    print("[OK] index.html atualizado com segurança.")

    print("\n=== 4. SIMULAÇÃO REAL DOS SCRIPTS ===")
    py_exe = sys.executable
    sim_targets = [
        ("Gerador Raio-X", root / "extrair_raio_x_sistema.py"),
        ("Raio-X 1", root / "Thierry_Global_RaioX_1.py"),
        ("Raio-X 2", root / "Thierry_Global_RaioX_2.py"),
    ]

    scripts_ok = True
    for label, script_path in sim_targets:
        if script_path.exists():
            print(f"\n--- Executando {label} ({script_path.name}) ---")
            code, output = run_cmd([py_exe, str(script_path)], root)
            if output:
                print(output[-2000:])
            if code == 0:
                print(f"[OK] {label} executou sem erro.")
            else:
                scripts_ok = False
                print(f"[ERRO] {label} retornou código {code}.")

    print("\n=== DIAGNÓSTICO FINAL ===")
    if scripts_ok and not future_risks:
        print("RESULTADO: TUDO OK — sem erro agora e baixa chance de erro no futuro.")
    elif scripts_ok and future_risks:
        print("RESULTADO: OK NA EXECUÇÃO ATUAL, MAS PODE DAR ERRO NO FUTURO se mexer nos pontos listados acima.")
    else:
        print("RESULTADO: ATENÇÃO / ERRO EM SCRIPT — revise os logs acima.")

    print("Para reverter quando quiser: python .\\aplicar_melhoria_e_simular.py --reverter")
    return 0 if scripts_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())