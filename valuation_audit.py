import ast
import hashlib
import json
import os
import re
import sys
from collections import Counter, defaultdict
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
}

CODE_EXTENSIONS = {
    ".py",
    ".js",
    ".ts",
    ".jsx",
    ".tsx",
    ".html",
    ".css",
    ".scss",
    ".sql",
    ".sh",
    ".ps1",
    ".bat",
}

TEXT_EXTENSIONS = {
    ".md",
    ".txt",
    ".json",
    ".yaml",
    ".yml",
    ".toml",
    ".ini",
    ".cfg",
    ".env",
    ".env.example",
}

CONFIG = {
    "hourly_dev_cost_brl": 95.0,
    "loc_per_hour_effective": 18.0,
    "normal_category_factor": 0.45,
    "commercial_category_factor": 1.00,
    "angel_technical_factor": 2.40,
    "high_complexity_threshold": 12,
    "long_function_lines_threshold": 80,
    "max_file_scan_bytes": 3_000_000,
}

SECRET_PATTERNS = [
    (
        r"(?i)\b(api[_-]?key|secret[_-]?key|access[_-]?token|auth[_-]?token|client[_-]?secret|password|passwd|db_password)\b\s*[:=]\s*['\"][^'\"]{8,}['\"]",
        "Credencial ou segredo literal no código",
    ),
    (r"\b(sk_(live|test)_[0-9a-zA-Z]{10,}|rk_(live|test)_[0-9a-zA-Z]{10,})\b", "Chave Stripe aparente"),
    (r"\bAIza[0-9A-Za-z\-_]{20,}\b", "Chave Google API aparente"),
    (r"\bghp_[0-9A-Za-z]{20,}\b", "Token GitHub aparente"),
    (r"-----BEGIN (RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----", "Chave privada embutida"),
]

RISK_TEXT_PATTERNS = [
    (r"\b(TODO|FIXME|XXX|HACK)\b", "Marcador de pendência/ajuste"),
    (r"\b(mock|dummy|fake|stub|placeholder|not implemented)\b", "Referência a mock/stub/placeholder"),
    (r"\bverify\s*=\s*False\b", "Desabilitação de verificação SSL/TLS"),
    (r"\b(md5|sha1)\b", "Algoritmo hash fraco (verificar se é para segurança/senha)"),
]

STDLIB_MODULES = set(getattr(sys, "stdlib_module_names", ()))


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def compute_cyclomatic_complexity(node: ast.AST) -> int:
    complexity = 1
    branch_nodes = (
        ast.If,
        ast.For,
        ast.AsyncFor,
        ast.While,
        ast.ExceptHandler,
        ast.With,
        ast.AsyncWith,
        ast.IfExp,
        ast.Match,
    )
    for child in ast.walk(node):
        if isinstance(child, branch_nodes):
            complexity += 1
        elif isinstance(child, ast.BoolOp):
            complexity += max(0, len(child.values) - 1)
        elif isinstance(child, ast.comprehension):
            complexity += 1 + len(child.ifs)
    return complexity


def is_stub_function(node: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    body = list(node.body)
    if (
        body
        and isinstance(body[0], ast.Expr)
        and isinstance(body[0].value, ast.Constant)
        and isinstance(body[0].value.value, str)
    ):
        body = body[1:]
    if not body:
        return True
    if len(body) == 1:
        stmt = body[0]
        if isinstance(stmt, ast.Pass):
            return True
        if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant) and stmt.value.value is Ellipsis:
            return True
        if isinstance(stmt, ast.Raise):
            exc = stmt.exc
            if exc is None:
                return True
            if isinstance(exc, ast.Call) and isinstance(exc.func, ast.Name) and exc.func.id == "NotImplementedError":
                return True
            if isinstance(exc, ast.Name) and exc.id == "NotImplementedError":
                return True
    return False


def normalized_ast_signature(node: ast.AST) -> str:
    """Gera assinatura estrutural ignorando nomes de variáveis/argumentos/docstrings."""
    dumped = ast.dump(node, annotate_fields=False, include_attributes=False)
    return hashlib.sha256(dumped.encode("utf-8")).hexdigest()[:16]


def inspect_python_deep(path: Path, rel_path: str, cfg: dict) -> dict:
    result = {
        "file": rel_path,
        "syntax_ok": True,
        "syntax_error": None,
        "lines_total": 0,
        "lines_code": 0,
        "lines_comment": 0,
        "lines_blank": 0,
        "classes": 0,
        "functions": 0,
        "async_functions": 0,
        "stub_functions": 0,
        "max_complexity": 0,
        "high_complexity_functions": [],
        "long_functions": [],
        "bare_excepts": 0,
        "security_issues": [],
        "text_markers": [],
        "imports_stdlib": [],
        "imports_third_party_or_local": [],
        "routes": [],
        "function_signatures": [],
    }

    try:
        raw = path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        result["syntax_ok"] = False
        result["syntax_error"] = f"Erro de leitura: {exc}"
        return result

    lines = raw.splitlines()
    result["lines_total"] = len(lines)
    for ln in lines:
        stripped = ln.strip()
        if not stripped:
            result["lines_blank"] += 1
        elif stripped.startswith("#"):
            result["lines_comment"] += 1
        else:
            result["lines_code"] += 1

    if path.stat().st_size <= cfg["max_file_scan_bytes"]:
        for idx, ln in enumerate(lines, start=1):
            for pat, label in SECRET_PATTERNS:
                if re.search(pat, ln):
                    result["security_issues"].append({"line": idx, "type": "secret", "detail": label})
            for pat, label in RISK_TEXT_PATTERNS:
                if re.search(pat, ln, flags=re.IGNORECASE):
                    result["text_markers"].append({"line": idx, "detail": label})

    try:
        tree = ast.parse(raw, filename=str(path))
    except SyntaxError as exc:
        result["syntax_ok"] = False
        result["syntax_error"] = {
            "line": exc.lineno,
            "col": exc.offset,
            "msg": exc.msg,
        }
        return result

    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            result["classes"] += 1

        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if isinstance(node, ast.AsyncFunctionDef):
                result["async_functions"] += 1
            else:
                result["functions"] += 1

            is_stub = is_stub_function(node)
            if is_stub:
                result["stub_functions"] += 1

            end_lineno = getattr(node, "end_lineno", node.lineno) or node.lineno
            fn_len = max(1, end_lineno - node.lineno + 1)
            comp = compute_cyclomatic_complexity(node)
            result["max_complexity"] = max(result["max_complexity"], comp)

            if fn_len >= cfg["long_function_lines_threshold"]:
                result["long_functions"].append(
                    {"name": node.name, "line": node.lineno, "lines": fn_len, "complexity": comp}
                )

            if comp >= cfg["high_complexity_threshold"]:
                result["high_complexity_functions"].append(
                    {"name": node.name, "line": node.lineno, "complexity": comp, "lines": fn_len}
                )

            if not is_stub and fn_len >= 8:
                result["function_signatures"].append(
                    {
                        "name": node.name,
                        "line": node.lineno,
                        "lines": fn_len,
                        "sig": normalized_ast_signature(node),
                    }
                )

            for dec in node.decorator_list:
                dec_src = ast.unparse(dec) if hasattr(ast, "unparse") else ""
                if any(k in dec_src for k in (".get(", ".post(", ".put(", ".delete(", ".patch(", "@app.", "@router.")):
                    result["routes"].append({"route": f"{dec_src} -> {node.name}", "line": node.lineno})

        elif isinstance(node, ast.ExceptHandler):
            if node.type is None:
                result["bare_excepts"] += 1
                result["security_issues"].append(
                    {"line": node.lineno, "type": "code_quality", "detail": "Bloco except: genérico sem tipo de exceção"}
                )

        elif isinstance(node, ast.Call):
            fn_name = ""
            if isinstance(node.func, ast.Name):
                fn_name = node.func.id
            elif isinstance(node.func, ast.Attribute):
                fn_name = node.func.attr

            if fn_name in {"eval", "exec"}:
                result["security_issues"].append(
                    {"line": node.lineno, "type": "dangerous_call", "detail": f"Uso de {fn_name}()"}
                )
            elif fn_name == "loads" and isinstance(node.func, ast.Attribute):
                if isinstance(node.func.value, ast.Name) and node.func.value.id == "pickle":
                    result["security_issues"].append(
                        {"line": node.lineno, "type": "deserialization", "detail": "Uso de pickle.loads()"}
                    )
            elif fn_name in {"Popen", "run", "call", "check_output"}:
                for kw in node.keywords:
                    if kw.arg == "shell" and isinstance(kw.value, ast.Constant) and kw.value.value is True:
                        result["security_issues"].append(
                            {"line": node.lineno, "type": "command_execution", "detail": f"subprocess.{fn_name} com shell=True"}
                        )

        elif isinstance(node, ast.Import):
            for alias in node.names:
                root_pkg = alias.name.split(".")[0]
                if root_pkg in STDLIB_MODULES:
                    result["imports_stdlib"].append(root_pkg)
                else:
                    result["imports_third_party_or_local"].append(root_pkg)

        elif isinstance(node, ast.ImportFrom) and node.module:
            if node.level > 0:
                continue
            root_pkg = node.module.split(".")[0]
            if root_pkg in STDLIB_MODULES:
                result["imports_stdlib"].append(root_pkg)
            else:
                result["imports_third_party_or_local"].append(root_pkg)

    return result


def run_deep_audit(root_dir: Path, cfg: dict) -> dict:
    ext_file_counts = Counter()
    ext_code_lines = Counter()
    ext_total_lines = Counter()
    external_imports = Counter()
    stdlib_imports = Counter()

    syntax_errors = []
    security_findings = []
    text_marker_findings = []
    high_complexity_items = []
    long_function_items = []
    stub_function_items = []
    all_routes = []
    modules = []
    manifest = []
    sig_buckets = defaultdict(list)

    total_files = 0
    py_files = 0
    total_classes = 0
    total_funcs = 0
    total_async_funcs = 0
    total_stub_funcs = 0
    total_bare_excepts = 0

    for current_root, dirs, files in os.walk(root_dir):
        dirs[:] = [d for d in dirs if d not in IGNORED_DIRS]
        cur_path = Path(current_root)

        for fname in sorted(files):
            if fname == Path(__file__).name:
                continue
            fpath = cur_path / fname
            rel = fpath.relative_to(root_dir).as_posix()
            ext = fpath.suffix.lower() or "<sem_ext>"
            size_bytes = fpath.stat().st_size
            digest = sha256_file(fpath)

            total_files += 1
            ext_file_counts[ext] += 1

            c_lines = 0
            t_lines = 0

            if ext == ".py":
                py_files += 1
                py = inspect_python_deep(fpath, rel, cfg)
                c_lines = py["lines_code"]
                t_lines = py["lines_total"]
                ext_code_lines[ext] += c_lines
                ext_total_lines[ext] += t_lines

                total_classes += py["classes"]
                total_funcs += py["functions"]
                total_async_funcs += py["async_functions"]
                total_stub_funcs += py["stub_functions"]
                total_bare_excepts += py["bare_excepts"]

                for imp in py["imports_stdlib"]:
                    stdlib_imports[imp] += 1
                for imp in py["imports_third_party_or_local"]:
                    external_imports[imp] += 1

                if not py["syntax_ok"]:
                    syntax_errors.append({"file": rel, "error": py["syntax_error"]})

                for sec in py["security_issues"]:
                    security_findings.append({"file": rel, **sec})

                for tm in py["text_markers"]:
                    text_marker_findings.append({"file": rel, **tm})

                for hc in py["high_complexity_functions"]:
                    high_complexity_items.append({"file": rel, **hc})

                for lf in py["long_functions"]:
                    long_function_items.append({"file": rel, **lf})

                if py["stub_functions"] > 0:
                    stub_function_items.append({"file": rel, "stub_functions": py["stub_functions"]})

                for r in py["routes"]:
                    all_routes.append({"file": rel, **r})

                for item in py["function_signatures"]:
                    sig_buckets[item["sig"]].append({"file": rel, **item})

                modules.append(
                    {
                        "file": rel,
                        "code_lines": c_lines,
                        "total_lines": t_lines,
                        "classes": py["classes"],
                        "functions": py["functions"] + py["async_functions"],
                        "stub_functions": py["stub_functions"],
                        "max_complexity": py["max_complexity"],
                        "security_issues_count": len(py["security_issues"]),
                        "syntax_ok": py["syntax_ok"],
                    }
                )

            elif ext in CODE_EXTENSIONS or ext in TEXT_EXTENSIONS:
                try:
                    raw_txt = fpath.read_text(encoding="utf-8", errors="replace")
                    lines = raw_txt.splitlines()
                    t_lines = len(lines)
                    c_lines = sum(1 for ln in lines if ln.strip())
                    if size_bytes <= cfg["max_file_scan_bytes"]:
                        for idx, ln in enumerate(lines, start=1):
                            for pat, label in SECRET_PATTERNS:
                                if re.search(pat, ln):
                                    security_findings.append({"file": rel, "line": idx, "type": "secret", "detail": label})
                except OSError:
                    c_lines = 0
                    t_lines = 0

                if ext in CODE_EXTENSIONS:
                    ext_code_lines[ext] += c_lines
                    ext_total_lines[ext] += t_lines

            manifest.append(
                {
                    "path": rel,
                    "ext": ext,
                    "size_bytes": size_bytes,
                    "total_lines": t_lines,
                    "code_lines": c_lines,
                    "sha256": digest,
                }
            )

    duplicate_groups = []
    duplicated_lines_estimate = 0
    for sig, occurrences in sig_buckets.items():
        if len(occurrences) >= 2:
            extra = occurrences[1:]
            duplicated_lines_estimate += sum(x["lines"] for x in extra)
            duplicate_groups.append(
                {
                    "signature": sig,
                    "count": len(occurrences),
                    "occurrences": occurrences,
                }
            )

    total_code_lines = sum(ext_code_lines.values())
    total_all_funcs = total_funcs + total_async_funcs
    real_funcs = max(0, total_all_funcs - total_stub_funcs)
    effective_code_lines = max(0, total_code_lines - int(duplicated_lines_estimate * 0.5))

    penalties = 0.0
    if py_files > 0 and syntax_errors:
        penalties += min(0.30, (len(syntax_errors) / py_files) * 1.5)
    if total_all_funcs > 0 and total_stub_funcs:
        penalties += min(0.20, (total_stub_funcs / total_all_funcs) * 0.6)
    if total_code_lines > 0 and duplicated_lines_estimate:
        dup_ratio = duplicated_lines_estimate / total_code_lines
        penalties += min(0.18, dup_ratio * 0.8)
    if security_findings:
        secret_hits = sum(1 for s in security_findings if s.get("type") == "secret")
        penalties += min(0.22, len(security_findings) * 0.01 + secret_hits * 0.05)
    if len(text_marker_findings) > 0:
        penalties += min(0.10, len(text_marker_findings) * 0.002)

    quality_index = round(max(0.25, 1.0 - penalties), 3)

    estimated_hours = round(effective_code_lines / cfg["loc_per_hour_effective"], 1)
    base_cost = round(estimated_hours * cfg["hourly_dev_cost_brl"] * quality_index, 2)

    def make_band(factor: float) -> dict:
        ref = round(base_cost * factor, 2)
        return {
            "min_brl": round(ref * 0.75, 2),
            "reference_brl": ref,
            "max_brl": round(ref * 1.30, 2),
        }

    pricing = {
        "categoria_normal_operacao_ou_uso_proprio": make_band(cfg["normal_category_factor"]),
        "categoria_comercial_licenca_ou_entrega": make_band(cfg["commercial_category_factor"]),
        "categoria_anjo_referencia_tecnica": make_band(cfg["angel_technical_factor"]),
    }

    return {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "project_root": str(root_dir.resolve()),
        "config": cfg,
        "summary": {
            "total_files": total_files,
            "python_files": py_files,
            "total_code_lines": total_code_lines,
            "duplicated_lines_estimate": duplicated_lines_estimate,
            "effective_code_lines": effective_code_lines,
            "classes": total_classes,
            "total_functions": total_all_funcs,
            "real_functions": real_funcs,
            "stub_functions": total_stub_funcs,
            "detected_routes": len(all_routes),
            "syntax_errors_count": len(syntax_errors),
            "security_findings_count": len(security_findings),
            "bare_excepts_count": total_bare_excepts,
            "high_complexity_functions_count": len(high_complexity_items),
            "long_functions_count": len(long_function_items),
            "duplicate_function_groups_count": len(duplicate_groups),
            "text_markers_count": len(text_marker_findings),
            "quality_and_readiness_index": quality_index,
            "estimated_hours": estimated_hours,
            "base_engineering_cost_brl": base_cost,
        },
        "pricing_by_category_brl": pricing,
        "code_lines_by_extension": dict(ext_code_lines.most_common()),
        "files_by_extension": dict(ext_file_counts.most_common()),
        "top_external_or_local_imports": dict(external_imports.most_common(35)),
        "top_stdlib_imports": dict(stdlib_imports.most_common(20)),
        "syntax_errors": syntax_errors,
        "security_findings": security_findings[:100],
        "high_complexity_functions": sorted(high_complexity_items, key=lambda x: x["complexity"], reverse=True)[:30],
        "long_functions": sorted(long_function_items, key=lambda x: x["lines"], reverse=True)[:30],
        "duplicate_function_groups": sorted(duplicate_groups, key=lambda x: x["count"], reverse=True)[:30],
        "stub_function_files": stub_function_items[:40],
        "text_markers_sample": text_marker_findings[:80],
        "detected_routes": all_routes[:100],
        "largest_python_modules": sorted(modules, key=lambda x: x["code_lines"], reverse=True)[:25],
        "manifest": manifest,
    }


def write_markdown_summary(report: dict, md_path: Path) -> None:
    s = report["summary"]
    pr = report["pricing_by_category_brl"]
    lines = [
        "# Relatório de Varredura Profunda e Precificação Paramétrica",
        f"- **Gerado em (UTC):** {report['generated_at_utc']}",
        f"- **Projeto:** `{report['project_root']}`",
        "",
        "## 1. Resumo Técnico",
        f"- Arquivos totais / `.py`: **{s['total_files']}** / **{s['python_files']}**",
        f"- Linhas de código brutas / estimativa duplicada / efetivas: **{s['total_code_lines']}** / **{s['duplicated_lines_estimate']}** / **{s['effective_code_lines']}**",
        f"- Classes / Funções totais / Funções reais / Stubs: **{s['classes']}** / **{s['total_functions']}** / **{s['real_functions']}** / **{s['stub_functions']}**",
        f"- Rotas detectadas: **{s['detected_routes']}**",
        f"- Erros de sintaxe: **{s['syntax_errors_count']}**",
        f"- Alertas de segurança/qualidade: **{s['security_findings_count']}** (`except:` genérico: **{s['bare_excepts_count']}**)",
        f"- Funções complexas / longas / grupos duplicados: **{s['high_complexity_functions_count']}** / **{s['long_functions_count']}** / **{s['duplicate_function_groups_count']}**",
        f"- Marcadores de texto (`TODO`/`mock`/etc.): **{s['text_markers_count']}**",
        f"- **Índice de Qualidade e Prontidão:** **{s['quality_and_readiness_index']}** (0.25 a 1.00)",
        f"- **Horas estimadas / Custo base:** **{s['estimated_hours']}h** / **R$ {s['base_engineering_cost_brl']:,.2f}**",
        "",
        "## 2. Faixas por Categoria (Modelo Paramétrico)",
    ]
    for cat, band in pr.items():
        lines.append(
            f"- **{cat}:** Mínimo R$ {band['min_brl']:,.2f} | Referência R$ {band['reference_brl']:,.2f} | Teto R$ {band['max_brl']:,.2f}"
        )

    if report["syntax_errors"]:
        lines.extend(["", "## 3. Erros de Sintaxe (Primeiros 25)"])
        for item in report["syntax_errors"][:25]:
            err = item["error"]
            if isinstance(err, dict):
                lines.append(f"- `{item['file']}` (linha {err.get('line')}, col {err.get('col')}): {err.get('msg')}")
            else:
                lines.append(f"- `{item['file']}`: {err}")

    if report["security_findings"]:
        lines.extend(["", "## 4. Alertas de Segurança e Qualidade (Primeiros 30)"])
        for item in report["security_findings"][:30]:
            lines.append(f"- `{item['file']}` (linha {item['line']}): [{item['type']}] {item['detail']}")

    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    root = Path(".").resolve()
    report = run_deep_audit(root, CONFIG)

    json_out = root / "valuation_audit.json"
    md_out = root / "valuation_audit.md"

    json_out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    write_markdown_summary(report, md_out)

    s = report["summary"]
    pr = report["pricing_by_category_brl"]

    print("=== VARREDURA PROFUNDA — RESUMO EXECUTIVO ===")
    print(f"Arquivos / .py             : {s['total_files']} / {s['python_files']}")
    print(f"Linhas (bruta/dup/efetiva) : {s['total_code_lines']} / {s['duplicated_lines_estimate']} / {s['effective_code_lines']}")
    print(f"Classes / Funções reais    : {s['classes']} / {s['real_functions']} (stubs: {s['stub_functions']})")
    print(f"Rotas / Erros sintaxe      : {s['detected_routes']} / {s['syntax_errors_count']}")
    print(f"Segurança / except: gen.   : {s['security_findings_count']} / {s['bare_excepts_count']}")
    print(f"Func. complexas / longas   : {s['high_complexity_functions_count']} / {s['long_functions_count']}")
    print(f"Grupos duplicados / TODOs  : {s['duplicate_function_groups_count']} / {s['text_markers_count']}")
    print(f"Índice qualidade/prontidão : {s['quality_and_readiness_index']} (0.25 a 1.00)")
    print(f"Horas / Custo base         : {s['estimated_hours']}h / R$ {s['base_engineering_cost_brl']:,.2f}")

    print("\n=== FAIXAS POR CATEGORIA (MODELO PARAMÉTRICO) ===")
    for cat, band in pr.items():
        print(
            f"- {cat}: "
            f"R$ {band['min_brl']:,.2f} | Ref: R$ {band['reference_brl']:,.2f} | Teto: R$ {band['max_brl']:,.2f}"
        )

    print(f"\nRelatórios gerados: {json_out} e {md_out}")
    