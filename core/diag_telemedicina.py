from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import sys
from typing import Any, Dict, List, Optional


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

KEYWORDS_RE = re.compile(
    r"\b(telemedicin\w*|fhir|hl7|consent\w*|triage|prontuari\w*|session\w*)\b",
    re.IGNORECASE,
)

EXPECTED_TELE_INTEROP_ROUTES = [
    "/api/v1/consent/record",
    "/api/v1/telemedicine/session",
    "/api/v1/interop/fhir/export-ready",
    "/api/v1/interop/fhir/metadata",
    "/api/v1/interop/fhir/Patient",
    "/api/v1/interop/fhir/Observation",
    "/api/v1/interop/hl7/ingest",
]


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


def scan_code_references(root_dir: Path) -> List[Dict[str, Any]]:
  findings: List[Dict[str, Any]] = []
  this_file = Path(__file__).resolve()

  for py_file in sorted(root_dir.rglob("*.py"), key=lambda p: str(p).lower()):
    if py_file.resolve() == this_file:
      continue
    rel_parts = py_file.relative_to(root_dir).parts[:-1]
    if any(is_ignored_dir(part) for part in rel_parts):
      continue

    try:
      content = py_file.read_text(encoding="utf-8-sig", errors="replace")
    except Exception:
      continue

    for idx, line in enumerate(content.splitlines(), start=1):
      matches = sorted({m.group(0).lower() for m in KEYWORDS_RE.finditer(line)})
      if matches:
        findings.append({
            "file": py_file.relative_to(root_dir).as_posix(),
            "line": idx,
            "terms": matches,
            "snippet": line.strip()[:140],
        })

  return findings


def check_jurisdictions(paises_dir: Optional[Path]) -> Dict[str, Any]:
  if paises_dir is None or not paises_dir.exists():
    return {"total": 0, "with_privacy_law": 0, "files": []}

  files_info: List[Dict[str, Any]] = []
  with_law = 0
  for json_file in sorted(
      paises_dir.glob("*.json"), key=lambda p: p.name.lower()
  ):
    try:
      data = json.loads(json_file.read_text(encoding="utf-8-sig"))
    except Exception:
      continue
    if not isinstance(data, dict):
      continue
    lei = str(data.get("lei_privacidade") or "").strip()
    if lei:
      with_law += 1
    files_info.append({
        "file": json_file.name,
        "iso": str(data.get("codigo_iso") or ""),
        "lei_privacidade": lei,
    })

  return {
      "total": len(files_info),
      "with_privacy_law": with_law,
      "files": files_info,
  }


def main() -> None:
  root_dir = find_project_root(Path(__file__))
  findings = scan_code_references(root_dir)
  paises_info = check_jurisdictions(
      root_dir / "config" / "paises"
      if (root_dir / "config" / "paises").exists()
      else None
  )

  all_text = "\n".join(f["snippet"] for f in findings)
  present_routes = [r for r in EXPECTED_TELE_INTEROP_ROUTES if r in all_text]
  missing_routes = [
      r for r in EXPECTED_TELE_INTEROP_ROUTES if r not in all_text
  ]

  print("=" * 64)
  print("DIAGNÓSTICO — TELEMEDICINA & INTEROPERABILIDADE (FHIR / HL7)")
  print("=" * 64)
  print(f"Data/Hora (UTC): {datetime.now(timezone.utc).isoformat()}")
  print(f"Jurisdições mapeadas: {paises_info['total']}")
  print(
      "Ocorrências de termos/rotas no código ativo:"
      f" {len(findings)}"
  )
  print(f"Rotas alvo já presentes: {len(present_routes)}")
  for r in present_routes:
    print(f"  [OK] {r}")
  print(f"Rotas alvo ainda não implementadas: {len(missing_routes)}")
  for r in missing_routes:
    print(f"  [PENDENTE] {r}")

  if findings:
    print("\nAmostra de ocorrências encontradas (até 15):")
    for item in findings[:15]:
      print(
          f"  - {item['file']}:{item['line']} "
          f"[{', '.join(item['terms'])}] -> {item['snippet']}"
      )
  else:
    print(
        "\nNenhuma implementação ou menção ativa de telemedicina/FHIR/HL7"
        " encontrada no código varrido."
    )

  print("\nPlano recomendado para deixar pronto sem quebrar o núcleo:")
  print(
      "  1. Manter o núcleo atual (biometria, visagismo, tricologia,"
      " relatórios e cobrança) estável."
  )
  print(
      "  2. Criar um módulo separado (ex.: core/telemedicina_base.py) com"
      " contratos de dados e modelos (consentimento, sessão, payload"
      " FHIR/HL7) sem registrar rotas ativas até a validação jurídica/clínica."
  )
  print(
      "  3. Ativar ou plugar no FastAPI apenas quando o fluxo ou parceiro"
      " exigir."
  )
  print("=" * 64)


if __name__ == "__main__":
  main()