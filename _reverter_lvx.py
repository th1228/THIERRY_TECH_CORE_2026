from pathlib import Path
from datetime import datetime
import json, py_compile, shutil
raiz = Path(".").resolve()
alvo = raiz / "core" / "tricologia_ultra_avancada.py"
base_snap = raiz / "_backups_snapshot"
snaps = sorted([p for p in base_snap.iterdir() if p.is_dir() and (p / "tricologia_ultra_avancada.py").exists()], key=lambda p: p.name, reverse=True)
if not snaps:
    raise FileNotFoundError("Nenhum snapshot encontrado em _backups_snapshot")
ultimo_snap = snaps[0]
pre_revert = base_snap / f"snap_pre_revert_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
pre_revert.mkdir(parents=True, exist_ok=True)
shutil.copy2(alvo, pre_revert / "tricologia_ultra_avancada.py")
(pre_revert / "manifest.json").write_text(json.dumps({"criado_em": datetime.now().isoformat(), "origem_revert": ultimo_snap.name}), encoding="utf-8")
shutil.copy2(ultimo_snap / "tricologia_ultra_avancada.py", alvo)
py_compile.compile(str(alvo), doraise=True)
print(f"[REVERTIDO] Restaurado de: {ultimo_snap.name} | Copia pre-revert: {pre_revert.name}")
