# -*- coding: utf-8 -*-
import hashlib
import json
import shutil
import subprocess
from datetime import datetime
from pathlib import Path
BASE_DIR = Path("andamento_de_ajuste")
SNAP_DIR = BASE_DIR / "snapshots"
INDEX_JSON = BASE_DIR / "estado_geral.json"
def git(cmd):
    return subprocess.check_output(cmd, shell=True, text=True, encoding="utf-8", errors="ignore").strip()
def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest().upper()
def main():
    SNAP_DIR.mkdir(parents=True, exist_ok=True)
    commit_hash = git("git rev-parse --short HEAD")
    branch = git("git rev-parse --abbrev-ref HEAD")
    mensagem = git('git log -1 --pretty=%s')
    data_iso = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    pasta_nome = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{commit_hash}"
    destino = SNAP_DIR / pasta_nome
    destino.mkdir(parents=True, exist_ok=True)
    arquivos_raw = git("git diff-tree --no-commit-id --name-only -r HEAD").splitlines()
    arquivos_salvos = []
    for rel in arquivos_raw:
        rel = rel.strip()
        if not rel or rel.startswith("andamento_de_ajuste/"):
            continue
        origem = Path(rel)
        if origem.is_file():
            alvo = destino / rel
            alvo.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(origem, alvo)
            arquivos_salvos.append({
                "arquivo": rel,
                "sha256": sha256(origem),
                "copia": str(alvo).replace("\\", "/")
            })
    registro = {
        "commit": commit_hash,
        "branch": branch,
        "data": data_iso,
        "mensagem": mensagem,
        "pasta_snapshot": str(destino).replace("\\", "/"),
        "arquivos": arquivos_salvos,
    }
    if INDEX_JSON.exists():
        try:
            historico = json.loads(INDEX_JSON.read_text(encoding="utf-8"))
        except Exception:
            historico = {"projeto": "THIERRY_TECH_CORE_2026", "registros": []}
    else:
        historico = {"projeto": "THIERRY_TECH_CORE_2026", "registros": []}
    historico["atualizado_em"] = data_iso
    historico["ultimo_commit"] = commit_hash
    historico["registros"].append(registro)
    INDEX_JSON.write_text(json.dumps(historico, indent=2, ensure_ascii=False), encoding="utf-8")
    VERDE = "\033[92m"
    RESET = "\033[0m"
    print(f"{VERDE}[OK - ANDAMENTO DE AJUSTE] Commit {commit_hash} salvo em {destino}{RESET}")
    for item in arquivos_salvos:
        print(f"{VERDE}  + {item['arquivo']} (SHA-256: {item['sha256'][:12]}...){RESET}")
if __name__ == "__main__":
    main()
