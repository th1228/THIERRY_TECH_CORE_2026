from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Set
import json
import re


IGNORED_DIRS: Set[str] = {
    ".git",
    ".venv",
    "venv",
    "env",
    "__pycache__",
    "node_modules",
    "backups_video_local",
    "docs",
    ".idea",
    ".vscode",
}

TARGET_EXTENSIONS: Set[str] = {".py", ".js", ".ts", ".jsx", ".tsx", ".html"}

# Rotas/caminhos base esperados na aplicação
EXPECTED_ROUTES: List[str] = [
    "/api/v1/health",
    "/api/v1/jurisdiction/resolve",
    "/api/v1/consent/record",
    "/api/v1/trichology/assessment",
    "/api/v1/telemedicine/session",
    "/api/v1/billing/checkout",
    "/api/v1/audit/integrity",
    "/api/v1/interop/fhir/export-ready",
    "/api/v1/interop/fhir/metadata",
    "/api/v1/interop/fhir/Patient",
    "/api/v1/interop/fhir/Observation",
    "/api/v1/interop/hl7/ingest",
]

# Padrões típicos de definição de rota no código (evita contar simples menção solta)
ROUTE_DEF_REGEX = re.compile(
    r"""(@\w+\.(get|post|put|patch|delete|api_route|websocket)|router\.(get|post|put|patch|delete)|path\(|route\()""",
    re.IGNORECASE,
)


def find_countries_folder(project_root: Path) -> Path | None:
    for candidate in ("países", "paises"):
        folder = project_root / candidate
        if folder.exists() and folder.is_dir():
            return folder
    return None


def inspect_countries_folder(countries_dir: Path | None) -> Dict[str, object]:
    if not countries_dir:
        return {
            "found": False,
            "folder_name": None,
            "items_count": 0,
            "items": [],
        }

    items: List[str] = []
    for entry in sorted(countries_dir.iterdir(), key=lambda p: p.name.lower()):
        if entry.name.startswith("."):
            continue
        items.append(str(entry.relative_to(countries_dir.parent)).replace("\\", "/"))

    return {
        "found": True,
        "folder_name": countries_dir.name,
        "items_count": len(items),
        "items": items,
    }


def scan_active_code_files(project_root: Path, countries_dir: Path | None) -> List[Path]:
    files: List[Path] = []
    excluded_script_names = {
        "audit_17_cities.py",
        "audit_17_cites.py",
        "audit_codebase_gap.py",
        "audit_paises_gap.py",
        "hl7_fhir_readiness.py",
    }

    for item in project_root.rglob("*"):
        if any(part in IGNORED_DIRS for part in item.parts):
            continue
        if countries_dir and countries_dir in item.parents:
            continue
        if not item.is_file():
            continue
        if item.name in excluded_script_names:
            continue
        if item.suffix.lower() in TARGET_EXTENSIONS:
            files.append(item)

    return sorted(files)


def audit_routes(project_root: Path, files: List[Path], routes: List[str]) -> Dict[str, object]:
    present_routes = []
    missing_routes = []

    for route in routes:
        hits = []
        for file_path in files:
            try:
                content = file_path.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue

            rel_path = str(file_path.relative_to(project_root)).replace("\\", "/")
            for line_no, line in enumerate(content.splitlines(), start=1):
                if route in line:
                    is_route_def = bool(ROUTE_DEF_REGEX.search(line))
                    hits.append({
                        "file": rel_path,
                        "line": line_no,
                        "is_route_definition": is_route_def,
                        "snippet": line.strip()[:140],
                    })

        has_real_def = any(h["is_route_definition"] for h in hits)
        item = {
            "route": route,
            "occurrences": len(hits),
            "has_route_definition": has_real_def,
            "coordinates": hits,
        }
        if has_real_def:
            present_routes.append(item)
        else:
            missing_routes.append(item)

    return {
        "present_count": len(present_routes),
        "missing_count": len(missing_routes),
        "present_routes": present_routes,
        "missing_routes": missing_routes,
    }


def run_paises_audit(project_root: str = ".", output_dir: str = "docs/compliance") -> Dict[str, object]:
    root = Path(project_root).resolve()
    countries_dir = find_countries_folder(root)
    countries_info = inspect_countries_folder(countries_dir)
    code_files = scan_active_code_files(root, countries_dir)
    route_audit = audit_routes(root, code_files, EXPECTED_ROUTES)

    report = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "countries_folder": countries_info,
        "scanned_active_code_files": len(code_files),
        "expected_routes_checked": len(EXPECTED_ROUTES),
        **route_audit,
    }

    out_path = root / output_dir
    out_path.mkdir(parents=True, exist_ok=True)
    json_out = out_path / "paises_gap_report.json"
    md_out = out_path / "paises_gap_report.md"

    json_out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    md_lines = [
        "# Auditoria de Países / Cidades e Rotas no Código",
        f"Gerado em (UTC): {report['generated_at_utc']}",
        f"- **Pasta de países encontrada:** `{countries_info['folder_name']}` ({countries_info['items_count']} itens)",
        f"- **Arquivos de código ativos analisados:** {report['scanned_active_code_files']}",
        f"- **Rotas com definição real no código:** {report['present_count']}",
        f"- **Rotas ainda pendentes de definição no código:** {report['missing_count']}",
        "",
        "## Itens encontrados na pasta de países",
    ]
    if countries_info["items"]:
        for it in countries_info["items"]:
            md_lines.append(f"- `{it}`")
    else:
        md_lines.append("- Nenhum item listado na pasta de países.")

    md_lines.append("")
    md_lines.append("## Rotas JÁ DEFINIDAS no código")
    if not route_audit["present_routes"]:
        md_lines.append("- Nenhuma rota definida encontrada.")
    else:
        for r in route_audit["present_routes"]:
            md_lines.append(f"### `{r['route']}`")
            for c in r["coordinates"]:
                md_lines.append(f"- **{c['file']}** — linha **{c['line']}**: `{c['snippet']}`")

    md_lines.append("")
    md_lines.append("## Rotas NÃO DEFINIDAS no código")
    for r in route_audit["missing_routes"]:
        extra = ""
        if r["occurrences"] > 0:
            extra = f" *(aparece {r['occurrences']}x como texto/referência, mas sem definição de rota)*"
        md_lines.append(f"- `{r['route']}`{extra}")

    md_out.write_text("\n".join(md_lines), encoding="utf-8")

    return {
        "countries_folder_found": countries_info["found"],
        "countries_items_count": countries_info["items_count"],
        "scanned_active_code_files": len(code_files),
        "present_count": report["present_count"],
        "missing_count": report["missing_count"],
        "markdown_report": str(md_out.relative_to(root)),
        "json_report": str(json_out.relative_to(root)),
    }


if __name__ == "__main__":
    summary = run_paises_audit()
    print(json.dumps(summary, ensure_ascii=False, indent=2))