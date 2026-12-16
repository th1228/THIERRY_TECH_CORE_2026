from pathlib import Path
from datetime import datetime
import json, py_compile, shutil, re
raiz = Path(".").resolve()
alvo = raiz / "core" / "tricologia_ultra_avancada.py"
snap = raiz / "_backups_snapshot" / f"snap_lvx_tabela_desc_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
snap.mkdir(parents=True, exist_ok=True)
shutil.copy2(alvo, snap / "tricologia_ultra_avancada.py")
(snap / "manifest.json").write_text(json.dumps({"criado_em": datetime.now().isoformat()}), encoding="utf-8")
cod = alvo.read_text(encoding="utf-8", errors="replace")
helper = '''
def _ttc_formatar_campos_sec00(raw_dados, lang="PT"):
    is_en = str(lang or "PT").strip().upper().startswith("EN")
    d = raw_dados if isinstance(raw_dados, dict) else {}
    lim_raw = str(d.get("status_limbico") or "").strip()
    par_raw = str(d.get("tonus_parassimpatico") or "").strip()
    voz_raw = str(d.get("tom_voz") or "").strip()
    dia_raw = str(d.get("dia_x") or "").strip()
    lim_u = lim_raw.upper()
    if not lim_raw or "MONITORED" in lim_u or "MONITORADO" in lim_u or "EQUILIBR" in lim_u or "BALANCED" in lim_u:
        if is_en:
            lim_txt = f"Balanced and monitored baseline ({lim_raw or 'Monitored / Balanced'}): limbic reactivity is within a regulated range for technical evaluation."
        else:
            lim_txt = f"Em equilíbrio e sob monitoramento ({lim_raw or 'Monitorado / Equilibrado'}): a reatividade límbica encontra-se dentro de uma faixa regulada para avaliação técnica."
    else:
        lim_txt = f"{lim_raw} — {'limbic status recorded in current telemetry.' if is_en else 'estado límbico registrado na leitura atual do sistema.'}"
    par_u = par_raw.upper()
    if not par_raw or "COHERENT" in par_u or "COERENTE" in par_u or "PARASYMPATHETIC" in par_u or "PARASSIMPATICO" in par_u:
        if is_en:
            par_txt = f"Coherent vagal recovery ({par_raw or 'Coherent / Parasympathetic Active'}): parasympathetic response supports steady physiological adaptation."
        else:
            par_txt = f"Resposta vagal coerente ({par_raw or 'Coerente / Parassimpático Ativo'}): o tônus parassimpático favorece recuperação e estabilidade na leitura atual."
    else:
        par_txt = f"{par_raw} — {'parasympathetic tone recorded in current session.' if is_en else 'tônus parassimpático registrado na sessão atual.'}"
    voz_u = voz_raw.upper()
    if not voz_raw or "STANDBY" in voz_u or "ESPERA" in voz_u or "UNRECORDED" in voz_u or "SEM LEITURA" in voz_u or "NEUTRO" in voz_u:
        if is_en:
            voz_txt = f"No active voice capture ({voz_raw or 'Neutral / Standby'}): vocal telemetry is on standby without acoustic deviations detected."
        else:
            voz_txt = f"Sem captura vocal ativa ({voz_raw or 'Neutro / Em Espera'}): o módulo de voz está em espera, sem alteração acústica registrada."
    else:
        voz_txt = f"{voz_raw} — {'vocal pattern recorded in current session.' if is_en else 'padrão vocal registrado na leitura atual.'}"
    dia_u = dia_raw.upper()
    m_dia = re.search(r"\\b(?:DIA|DAY)\\s*([0-9]+)\\b", dia_u)
    if m_dia:
        num_d = m_dia.group(1)
        if is_en:
            dia_txt = f"Decision Day {num_d} ({dia_raw}): recommended day for strategic decision-making based on current telemetry."
        else:
            dia_txt = f"Dia {num_d} ({dia_raw}): dia indicado para a tomada de decisão estratégica com base na leitura atual."
    elif "48-72" in dia_u or "PROXIMA JANELA" in dia_u or "NEXT OPTIMAL" in dia_u or not dia_raw:
        if is_en:
            dia_txt = f"Day 2 recommended (window {dia_raw or '48-72h / Days 2-3'}): ideal decision point on Day 2, within the Day 2 to Day 3 stabilization window."
        else:
            dia_txt = f"Dia 2 recomendado (janela {dia_raw or '48-72h / Dias 2 a 3'}): ponto ideal de tomada de decisão no Dia 2, dentro da janela de estabilização entre Dia 2 e Dia 3."
    else:
        dia_txt = f"{dia_raw} — {'decision window indicated by current analysis.' if is_en else 'janela de tomada de decisão indicada pela análise atual.'}"
    return lim_txt, par_txt, voz_txt, dia_txt
'''
if "def _ttc_formatar_campos_sec00(" not in cod:
    cod = cod.rstrip() + "\n" + helper.strip() + "\n"
linhas = cod.splitlines()
idx_sec = None
for i, ln in enumerate(linhas):
    if 'txt["sec_00"]' in ln or "txt['sec_00']" in ln:
        idx_sec = i
        break
atualizado = False
if idx_sec is not None:
    start_scan = idx_sec
    end_scan = min(len(linhas), idx_sec + 45)
    limpas = []
    for k in range(start_scan, end_scan):
        if any(tag in linhas[k] for tag in ("limbico_lbl", "parassimpatico_lbl", "tom_voz_lbl", "dia_x_lbl", "_ttc_formatar_campos_sec00")):
            limpas.append(k)
    for k in sorted(limpas, reverse=True):
        del linhas[k]
    for j in range(idx_sec, min(len(linhas), idx_sec + 40)):
        if linhas[j].strip() == "],":
            indent = linhas[j][: len(linhas[j]) - len(linhas[j].lstrip())]
            bloco = [
                f"{indent}    *lambda _d=(telemetria_com_graficos if isinstance(telemetria_com_graficos, dict) else {{}}), _f=_ttc_formatar_campos_sec00((globals()['ttc_consolidar_limbico_voz_dia_x'](getattr(self, 'memoria', None), _d, getattr(self, 'lang', 'PT')) if 'ttc_consolidar_limbico_voz_dia_x' in globals() and callable(globals()['ttc_consolidar_limbico_voz_dia_x']) else _d), getattr(self, 'lang', 'PT')):",
                f"{indent}        [",
                f"{indent}            [txt.get('limbico_lbl', 'Estado Límbico'), _f[0]],",
                f"{indent}            [txt.get('parassimpatico_lbl', 'Tônus Parassimpático'), _f[1]],",
                f"{indent}            [txt.get('tom_voz_lbl', 'Tom de Voz'), _f[2]],",
                f"{indent}            [txt.get('dia_x_lbl', 'Dia X (Decisão)'), _f[3]],",
                f"{indent}        ]",
                f"{indent}    ),",
            ]
            linhas[j:j] = bloco
            atualizado = True
            break
alvo.write_text("\n".join(linhas) + "\n", encoding="utf-8")
try:
    py_compile.compile(str(alvo), doraise=True)
    print(f"[OK TABELA DESC] Atualizado: {atualizado} | Backup: {snap}")
except Exception as e:
    shutil.copy2(snap / "tricologia_ultra_avancada.py", alvo)
    print("[ROLLBACK TABELA DESC]", e)
