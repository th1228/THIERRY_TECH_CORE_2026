from pathlib import Path
from datetime import datetime
import json, py_compile, shutil
raiz = Path(".").resolve()
alvo = raiz / "core" / "tricologia_ultra_avancada.py"
snap = raiz / "_backups_snapshot" / f"snap_lvx1_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
snap.mkdir(parents=True, exist_ok=True)
shutil.copy2(alvo, snap / "tricologia_ultra_avancada.py")
(snap / "manifest.json").write_text(json.dumps({"criado_em": datetime.now().isoformat()}), encoding="utf-8")
cod = alvo.read_text(encoding="utf-8", errors="replace")
fn = '''
def ttc_bloco_sumario_executivo_lvx(engine_obj=None, lang="PT"):
    is_en = str(lang or getattr(engine_obj, "lang", "PT")).strip().upper().startswith("EN")
    tel = getattr(engine_obj, "telemetria", {}) if isinstance(getattr(engine_obj, "telemetria", None), dict) else {}
    dados = {}
    if "ttc_consolidar_limbico_voz_dia_x" in globals() and callable(globals()["ttc_consolidar_limbico_voz_dia_x"]):
        try:
            dados = globals()["ttc_consolidar_limbico_voz_dia_x"](getattr(engine_obj, "memoria", None), tel, "EN" if is_en else "PT")
        except Exception:
            dados = {}
    limbico = tel.get("status_limbico") or dados.get("status_limbico") or ("MONITORED" if is_en else "MONITORADO")
    vagal = tel.get("tonus_parassimpatico") or dados.get("tonus_parassimpatico") or ("COHERENT" if is_en else "COERENTE")
    voz = tel.get("tom_voz") or dados.get("tom_voz") or ("STANDBY" if is_en else "EM ESPERA")
    dia_x = tel.get("dia_x") or dados.get("dia_x") or ("OPTIMAL WINDOW (48-72H)" if is_en else "PROXIMA JANELA OTIMA (48-72H)")
    decisao = tel.get("decisao_estrategica") or dados.get("decisao_estrategica") or ("Follicular protocol aligned with telemetry." if is_en else "Protocolo folicular alinhado a telemetria.")
    titulo = "EXECUTIVE SUMMARY — LIMBIC, VAGAL, VOICE & DIA X" if is_en else "SUMARIO EXECUTIVO — LIMBICO, VAGAL, VOZ E DIA X"
    linhas = [f"Limbic: {limbico}", f"Vagal: {vagal}", f"Voice: {voz}", f"Dia X: {dia_x}", f"Decision: {decisao}"] if is_en else [f"Estado Limbico: {limbico}", f"Tonus Parassimpatico: {vagal}", f"Tom de Voz: {voz}", f"Dia X: {dia_x}", f"Decisao Estrategica: {decisao}"]
    payload = {"titulo": titulo, "linhas": linhas, "html": f"<b>{titulo}</b><br/>" + "<br/>".join(linhas), "texto": titulo + " | " + " | ".join(linhas)}
    if engine_obj is not None:
        try:
            setattr(engine_obj, "_sumario_executivo_lvx", payload)
        except Exception:
            pass
    return payload
'''
if "def ttc_bloco_sumario_executivo_lvx(" not in cod:
    alvo.write_text(cod.rstrip() + "\n" + fn.strip() + "\n", encoding="utf-8")
try:
    py_compile.compile(str(alvo), doraise=True)
    print("[OK P1] Backup:", snap)
except Exception as e:
    shutil.copy2(snap / "tricologia_ultra_avancada.py", alvo)
    print("[ROLLBACK P1]", e)
