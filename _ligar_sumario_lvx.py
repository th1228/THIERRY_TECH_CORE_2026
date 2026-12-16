from pathlib import Path
from datetime import datetime
import json, py_compile, shutil
raiz = Path(".").resolve()
alvo = raiz / "core" / "tricologia_ultra_avancada.py"
snap = raiz / "_backups_snapshot" / f"snap_lvx_sec00_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
snap.mkdir(parents=True, exist_ok=True)
shutil.copy2(alvo, snap / "tricologia_ultra_avancada.py")
(snap / "manifest.json").write_text(json.dumps({"criado_em": datetime.now().isoformat()}), encoding="utf-8")
linhas = alvo.read_text(encoding="utf-8", errors="replace").splitlines()
idx_sec = None
for i, ln in enumerate(linhas):
    if 'txt["sec_00"]' in ln or "txt['sec_00']" in ln:
        idx_sec = i
        break
inserido = False
if idx_sec is not None:
    for j in range(idx_sec, min(len(linhas), idx_sec + 35)):
        if linhas[j].strip() == ")":
            # Procura o proximo ")" que fecha o story.extend(...)
            for k in range(j + 1, min(len(linhas), j + 8)):
                if linhas[k].strip() == ")":
                    indent = linhas[k][: len(linhas[k]) - len(linhas[k].lstrip())]
                    bloco = [
                        f"{indent}if 'story' in locals() and isinstance(story, list) and 'ttc_anexar_no_sumario_executivo' in globals():",
                        f"{indent}    ttc_anexar_no_sumario_executivo(self, story, lang=getattr(self, 'lang', getattr(self, '_trico_lang', 'PT')))",
                    ]
                    viz = "\n".join(linhas[max(0, k - 2) : min(len(linhas), k + 5)])
                    if "ttc_anexar_no_sumario_executivo" not in viz:
                        linhas[k + 1 : k + 1] = bloco
                        inserido = True
                    break
            if inserido:
                break
alvo.write_text("\n".join(linhas) + "\n", encoding="utf-8")
try:
    py_compile.compile(str(alvo), doraise=True)
    print(f"[SUCESSO] Ligado no sec_00: {inserido} | Backup: {snap}")
except Exception as e:
    shutil.copy2(snap / "tricologia_ultra_avancada.py", alvo)
    print("[ROLLBACK]", e)
