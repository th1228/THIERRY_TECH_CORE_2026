from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import sys
from typing import Any, Dict, List, Optional, Tuple


IGNORED_DIRS = {
    "__pycache__",
    ".git",
    ".hg",
    ".svn",
    ".venv",
    "venv",
    "env",
    "node_modules",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    "dist",
    "build",
}

IGNORED_PREFIXES = ("_", "backups_")

EXPECTED_ROUTES: List[Tuple[str, str]] = [
    ("/api/v1/health", "CORE_OPERACAO"),
    ("/api/v1/jurisdiction/resolve", "CORE_OPERACAO"),
    ("/api/v1/consent/record", "CORE_OPERACAO"),
    ("/api/v1/trichology/assessment", "CORE_OPERACAO"),
    ("/api/v1/telemedicine/session", "CORE_OPERACAO"),
    ("/api/v1/billing/checkout", "CORE_OPERACAO"),
    ("/api/v1/audit/integrity", "CORE_OPERACAO"),
    ("/api/v1/interop/fhir/export-ready", "INTEROP_FHIR_HL7"),
    ("/api/v1/interop/fhir/metadata", "INTEROP_FHIR_HL7"),
    ("/api/v1/interop/fhir/Patient", "INTEROP_FHIR_HL7"),
    ("/api/v1/interop/fhir/Observation", "INTEROP_FHIR_HL7"),
    ("/api/v1/interop/hl7/ingest", "INTEROP_FHIR_HL7"),
]

ROUTE_DECORATOR_RE = re.compile(
    r"""^\s*@(?:app|router)\.(get|post|put|patch|delete|options|head|api_route|websocket)\(\s*["']([^"']+)["'][^\n]*""",
    re.MULTILINE,
)


class TerminalStyle:

  def __init__(self) -> None:
    self.enabled = self._detect_support()

  def _detect_support(self) -> bool:
    if os.environ.get("NO_COLOR"):
      return False
    if not hasattr(sys.stdout, "isatty") or not sys.stdout.isatty():
      return False
    if os.name == "nt":
      try:
        import ctypes

        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-11)
        mode = ctypes.c_ulong()
        if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
          kernel32.SetConsoleMode(handle, mode.value | 0x0004)
          return True
      except Exception:
        return False
    return True

  def paint(self, text: str, code: str) -> str:
    if not self.enabled:
      return text
    return f"\033[{code}m{text}\033[0m"

  def cyan(self, text: str) -> str:
    return self.paint(text, "1;36")

  def gold(self, text: str) -> str:
    return self.paint(text, "1;33")

  def green(self, text: str) -> str:
    return self.paint(text, "1;32")

  def dim(self, text: str) -> str:
    return self.paint(text, "2")


STYLE = TerminalStyle()


def find_project_root(start_path: Path) -> Path:
  current = start_path.resolve()
  if current.is_file():
    current = current.parent
  for candidate in [current, *current.parents]:
    if (candidate / "config" / "paises").exists() or (
        candidate / "main.py"
    ).exists():
      return candidate
  return current


def is_ignored_dir(name: str) -> bool:
  if name in IGNORED_DIRS:
    return True
  return any(name.startswith(prefix) for prefix in IGNORED_PREFIXES)


def audit_paises_json(paises_dir: Optional[Path]) -> Dict[str, Any]:
  if paises_dir is None or not paises_dir.exists():
    return {
        "found": False,
        "folder": str(paises_dir) if paises_dir else None,
        "files_count": 0,
        "items": [],
        "incomplete_items": [],
    }

  items: List[Dict[str, Any]] = []
  incomplete_items: List[Dict[str, Any]] = []
  eu_or_uk_mc = {
      "DE",
      "FR",
      "MC",
      "UK",
      "IT",
      "ES",
      "PT",
      "NL",
      "BE",
      "AT",
      "SE",
      "NO",
      "IE",
      "CH",
  }

  for json_file in sorted(
      paises_dir.glob("*.json"), key=lambda p: p.name.lower()
  ):
    try:
      raw_obj = json.loads(json_file.read_text(encoding="utf-8-sig"))
      raw: Dict[str, Any] = raw_obj if isinstance(raw_obj, dict) else {}
    except Exception as exc:
      entry: Dict[str, Any] = {
          "file": json_file.name,
          "tipo": "invalido",
          "codigo_iso": "",
          "nome_pais": "",
          "moeda": "",
          "idioma": "",
          "lei_privacidade": "",
          "issues": [f"json_invalido: {exc}"],
      }
      items.append(entry)
      incomplete_items.append(entry)
      continue

    iso = str(raw.get("codigo_iso") or "").strip()
    enclave = str(raw.get("nome_enclave") or "").strip()
    estado = str(raw.get("estado") or "").strip()
    matriz = str(raw.get("pais_matriz") or "").strip()
    tier = str(raw.get("nivel_uhnw") or "").strip()
    pais_label = str(
        raw.get("nome_pais") or raw.get("pais") or matriz or ""
    ).strip()
    moeda = str(raw.get("moeda") or "").strip()
    idioma = str(raw.get("idioma") or "").strip()
    lei = str(raw.get("lei_privacidade") or "").strip()

    is_enclave = bool(enclave) or (
        iso.upper().startswith("US-") and iso.upper() != "US"
    )
    has_country_schema = bool(
        str(raw.get("nome_pais") or "").strip() or idioma or lei
    )

    issues: List[str] = []
    if not iso:
      issues.append("codigo_iso")

    if is_enclave:
      tipo = "enclave"
      for field_name, val in [
          ("nome_enclave", enclave),
          ("estado", estado),
          ("pais_matriz", matriz),
      ]:
        if not val:
          issues.append(field_name)
    elif has_country_schema:
      tipo = "pais"
      for field_name, val in [
          ("nome_pais", pais_label),
          ("moeda", moeda),
          ("idioma", idioma),
          ("lei_privacidade", lei),
      ]:
        if not val:
          issues.append(field_name)
      if (
          lei.upper().startswith("GDPR")
          and iso.upper()
          and iso.upper() not in eu_or_uk_mc
      ):
        issues.append(f"revisar_lei_privacidade({lei})")
    else:
      tipo = "parametro_regional"
      for field_name, val in [("pais", pais_label), ("moeda", moeda)]:
        if not val:
          issues.append(field_name)

    entry = {
        "file": json_file.name,
        "tipo": tipo,
        "codigo_iso": iso,
        "nome_pais": pais_label,
        "moeda": moeda,
        "idioma": idioma,
        "lei_privacidade": lei,
        "issues": issues,
    }
    if is_enclave:
      entry["nome_enclave"] = enclave
      entry["estado"] = estado
      entry["nivel_uhnw"] = tier

    items.append(entry)
    if issues:
      incomplete_items.append(entry)

  return {
      "found": True,
      "folder": str(paises_dir),
      "files_count": len(items),
      "items": items,
      "incomplete_items": incomplete_items,
  }


def scan_real_routes(root_dir: Path) -> List[Dict[str, Any]]:
  routes: List[Dict[str, Any]] = []

  for py_file in sorted(root_dir.rglob("*.py"), key=lambda p: str(p).lower()):
    rel_parts = py_file.relative_to(root_dir).parts[:-1]
    if any(is_ignored_dir(part) for part in rel_parts):
      continue

    try:
      content = py_file.read_text(encoding="utf-8-sig", errors="replace")
    except Exception:
      continue

    for match in ROUTE_DECORATOR_RE.finditer(content):
      route_path = match.group(2).strip()
      line_no = content.count("\n", 0, match.start()) + 1
      line_text = match.group(0).strip()
      routes.append({
          "file": py_file.relative_to(root_dir).as_posix(),
          "line": line_no,
          "route": route_path,
          "definition": line_text,
      })

  return routes


def cross_expected_routes(
    real_routes: List[Dict[str, Any]]
) -> Dict[str, Any]:
  present: List[Dict[str, Any]] = []
  missing: List[Dict[str, Any]] = []

  for expected_path, category in EXPECTED_ROUTES:
    matches = [r for r in real_routes if r.get("route") == expected_path]
    if matches:
      present.append({"route": expected_path, "matches": matches})
    else:
      missing.append({"route": expected_path, "category": category})

  return {"present": present, "missing": missing}


def build_checklist(
    paises_audit: Dict[str, Any], cross_routes: Dict[str, Any]
) -> List[str]:
  incomplete_raw = paises_audit.get("incomplete_items")
  incomplete: List[Dict[str, Any]] = (
      incomplete_raw if isinstance(incomplete_raw, list) else []
  )

  missing_raw = cross_routes.get("missing")
  missing_routes: List[Dict[str, Any]] = (
      missing_raw if isinstance(missing_raw, list) else []
  )

  core_missing = [
      str(m.get("route"))
      for m in missing_routes
      if isinstance(m, dict) and m.get("category") == "CORE_OPERACAO"
  ]

  checklist: List[str] = []
  if incomplete:
    arquivos = ", ".join(
        str(item.get("file"))
        for item in incomplete
        if isinstance(item, dict)
    )
    checklist.append(
        f"Revisar pendencias/rotulos em config/paises ({len(incomplete)}"
        f" arquivo(s)): {arquivos}."
    )
  if core_missing:
    checklist.append(
        "Verificar equivalentes ja existentes com outro nome ou implementar no"
        f" nucleo apenas o que faz sentido agora: {', '.join(core_missing)}."
    )
  checklist.append(
      "Manter rotas FHIR/HL7 fora do nucleo imediato e so criar/ativar"
      " quando houver integracao clinica real exigindo."
  )
  checklist.append(
      "Validar com apoio juridico e contabil o escopo"
      " (tricologia/estetica vs. telemedicina), dados sensiveis/biometricos e"
      " cobranca por praca antes de operar."
  )
  return checklist


def render_markdown_report(report: Dict[str, Any]) -> str:
  paises_raw = report.get("paises_audit")
  paises: Dict[str, Any] = paises_raw if isinstance(paises_raw, dict) else {}

  items_raw = paises.get("items")
  items: List[Dict[str, Any]] = items_raw if isinstance(items_raw, list) else []

  incomplete_raw = paises.get("incomplete_items")
  incomplete: List[Dict[str, Any]] = (
      incomplete_raw if isinstance(incomplete_raw, list) else []
  )

  routes_raw = report.get("real_routes")
  routes: List[Dict[str, Any]] = (
      routes_raw if isinstance(routes_raw, list) else []
  )

  cross_raw = report.get("expected_routes_cross")
  cross: Dict[str, Any] = cross_raw if isinstance(cross_raw, dict) else {}

  checklist_raw = report.get("checklist")
  checklist: List[str] = (
      [str(c) for c in checklist_raw]
      if isinstance(checklist_raw, list)
      else []
  )

  lines: List[str] = [
      "# Auditoria Completa — 17 Praças, Rotas Reais e Checklist",
      f"Gerado em (UTC): {report.get('generated_at_utc', '')}",
      f"- **Arquivos JSON em `config/paises`:** {paises.get('files_count', 0)}",
      f"- **JSONs com pendência/revisão:** {len(incomplete)}",
      f"- **Rotas reais encontradas no código ativo:** {len(routes)}",
      "",
      "## 1. Checklist Prioritário",
  ]
  for idx, step in enumerate(checklist, start=1):
    lines.append(f"{idx}. {step}")

  lines.extend(["", "## 2. Arquivos em `config/paises`"])
  for entry in items:
    if not isinstance(entry, dict):
      continue
    iso = str(entry.get("codigo_iso") or "")
    tipo = str(entry.get("tipo") or "")
    if tipo == "enclave":
      desc = (
          f"Enclave: `{entry.get('nome_enclave', '')}` | Estado:"
          f" `{entry.get('estado', '')}` | Matriz: `{entry.get('nome_pais', '')}`"
      )
    else:
      desc = (
          f"Nome: `{entry.get('nome_pais', '')}` | Moeda:"
          f" `{entry.get('moeda', '')}` | Idioma: `{entry.get('idioma', '')}`"
          f" | Lei: `{entry.get('lei_privacidade', '')}`"
      )
    issues_raw = entry.get("issues")
    issues: List[str] = (
        [str(x) for x in issues_raw] if isinstance(issues_raw, list) else []
    )
    pendencias_str = (
        f" | **Pendências:** {', '.join(issues)}" if issues else ""
    )
    lines.append(
        f"- `{entry.get('file', '')}` — ISO: `{iso}` | Tipo: `{tipo}` |"
        f" {desc}{pendencias_str}"
    )

  lines.extend(["", "## 3. Rotas Reais Encontradas no Código Ativo"])
  for r in routes:
    if not isinstance(r, dict):
      continue
    lines.append(
        f"- `{r.get('file', '')}:{r.get('line', '')}` ->"
        f" `{r.get('definition', '')}`"
    )

  lines.extend(["", "## 4. Cruzamento com Rotas de Referência", "### Já presentes"])
  present_raw = cross.get("present")
  present_list: List[Dict[str, Any]] = (
      present_raw if isinstance(present_raw, list) else []
  )
  if present_list:
    for p in present_list:
      if not isinstance(p, dict):
        continue
      matches_raw = p.get("matches")
      matches_count = len(matches_raw) if isinstance(matches_raw, list) else 0
      lines.append(f"- `{p.get('route', '')}` ({matches_count} ocorrência(s))")
  else:
    lines.append("- Nenhuma rota exata encontrada.")

  lines.append("### Ainda não definidas com esse nome exato")
  missing_raw = cross.get("missing")
  missing_list: List[Dict[str, Any]] = (
      missing_raw if isinstance(missing_raw, list) else []
  )
  for m in missing_list:
    if isinstance(m, dict):
      lines.append(f"- `{m.get('route', '')}` *[{m.get('category', '')}]*")

  return "\n".join(lines) + "\n"


def run_audit(root_dir: Path) -> Dict[str, Any]:
  paises_dir = root_dir / "config" / "paises"
  paises_audit = audit_paises_json(paises_dir if paises_dir.exists() else None)
  real_routes = scan_real_routes(root_dir)
  cross_routes = cross_expected_routes(real_routes)
  checklist = build_checklist(paises_audit, cross_routes)

  return {
      "generated_at_utc": datetime.now(timezone.utc).isoformat(),
      "paises_audit": paises_audit,
      "real_routes_count": len(real_routes),
      "real_routes": real_routes,
      "expected_routes_cross": cross_routes,
      "checklist": checklist,
  }


def write_reports(root_dir: Path, report: Dict[str, Any]) -> Tuple[Path, Path]:
  out_dir = root_dir / "docs" / "compliance"
  out_dir.mkdir(parents=True, exist_ok=True)

  json_path = out_dir / "auditoria_completa.json"
  md_path = out_dir / "auditoria_completa.md"

  json_path.write_text(
      json.dumps(report, ensure_ascii=False, indent=2) + "\n",
      encoding="utf-8",
  )
  md_path.write_text(render_markdown_report(report), encoding="utf-8")
  return json_path, md_path


def print_final_opinion(
    report: Dict[str, Any],
    json_path: Path,
    md_path: Path,
) -> None:
  paises_raw = report.get("paises_audit")
  paises: Dict[str, Any] = paises_raw if isinstance(paises_raw, dict) else {}
  incomplete_raw = paises.get("incomplete_items")
  incomplete: List[Dict[str, Any]] = (
      incomplete_raw if isinstance(incomplete_raw, list) else []
  )
  total_pracas = int(paises.get("files_count") or 0)
  total_rotas = int(report.get("real_routes_count") or 0)

  borda = STYLE.cyan("=" * 64)
  print("\n" + borda)
  print(STYLE.gold("PARECER FINAL DA AUDITORIA — THIERRY TECH CORE"))
  print(borda)
  pend_txt = (
      STYLE.green(str(len(incomplete)))
      if len(incomplete) == 0
      else STYLE.gold(str(len(incomplete)))
  )
  print(
      f"- Jurisdições auditadas: {STYLE.cyan(str(total_pracas))} | Pendências"
      f" restantes: {pend_txt}"
  )
  print(
      f"- Rotas reais ativas (sem pastas _/backups):"
      f" {STYLE.cyan(str(total_rotas))}"
  )
  if len(incomplete) == 0 and total_pracas == 17:
    print(
        f"- Status das 17 praças: {STYLE.green('APROVADO')} (nenhuma pendência"
        " estrutural ou de rótulo restante)."
    )
  else:
    print(
        f"- Status das 17 praças: {STYLE.gold('ATENÇÃO')} (existem itens"
        " pendentes para revisão)."
    )
  print(f"- Relatório JSON: {STYLE.dim(str(json_path))}")
  print(f"- Relatório MD:   {STYLE.dim(str(md_path))}")
  print(borda)


def main() -> None:
  root_dir = find_project_root(Path(__file__))
  report = run_audit(root_dir)
  json_path, md_path = write_reports(root_dir, report)
  print_final_opinion(report, json_path, md_path)


if __name__ == "__main__":
  main()