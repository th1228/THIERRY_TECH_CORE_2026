from pathlib import Path
from datetime import datetime
import json, py_compile, shutil
raiz = Path(".").resolve()
alvo = raiz / "core" / "tricologia_ultra_avancada.py"
snap = raiz / "_backups_snapshot" / f"snap_lvx2_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
snap.mkdir(parents=True, exist_ok=True)
shutil.copy2(alvo, snap / "tricologia_ultra_avancada.py")
(snap / "manifest.json").write_text(json.dumps({"criado_em": datetime.now().isoformat()}), encoding="utf-8")
cod = alvo.read_text(encoding="utf-8", errors="replace")
helper = '''
def ttc_anexar_no_sumario_executivo(engine_obj, story_obj, lang="PT"):
    payload = ttc_bloco_sumario_executivo_lvx(engine_obj=engine_obj, lang=lang)
    if isinstance(story_obj, list):
        try:
            from reportlab.platypus import Paragraph, Spacer
            from reportlab.lib.styles import getSampleStyleSheet
            estilos = getSampleStyleSheet()
            story_obj.append(Spacer(1, 10))
            story_obj.append(Paragraph(payload["html"], estilos["BodyText"]))
            story_obj.append(Spacer(1, 10))
        except Exception:
            story_obj.append(payload["texto"])
    return payload
'''
if "def ttc_anexar_no_sumario_executivo(" not in cod:
    cod = cod.rstrip() + "\n" + helper.strip() + "\n"
linhas = cod.splitlines()
insercoes = []
for idx, ln in enumerate(linhas, start=1):
    low = ln.lower()
    if any(k in low for k in ("sumario executivo", "escopo tecnico", "executive summary", "technical scope")):
        for offset, jln in enumerate(linhas[idx : min(len(linhas), idx + 10)], start=1):
            if ".append(" in jln:
                var_lista = jln.split(".append(", 1)[0].strip().split()[-1]
                indent = jln[: len(jln) - len(jln.lstrip())]
                chamada = (
                    f"{indent}if '{var_lista}' in locals() and isinstance({var_lista}, list):\n"
                    f"{indent}    ttc_anexar_no_sumario_executivo(self if 'self' in locals() else None, {var_lista}, lang=lang if 'lang' in locals() else 'PT')"
                )
                insercoes.append((idx + offset + 1, chamada))
                break
for ln_pos, chamada in sorted(insercoes, key=lambda x: x[0], reverse=True):
    viz = "\n".join(linhas[max(0, ln_pos - 3) : min(len(linhas), ln_pos + 3)])
    if "ttc_anexar_no_sumario_executivo" not in viz:
        linhas.insert(ln_pos - 1, chamada)
alvo.write_text("\n".join(linhas) + "\n", encoding="utf-8")
try:
    py_compile.compile(str(alvo), doraise=True)
    print("[OK P2] Insercoes:", len(insercoes), "| Backup:", snap)
except Exception as e:
    shutil.copy2(snap / "tricologia_ultra_avancada.py", alvo)
    print("[ROLLBACK P2]", e)
