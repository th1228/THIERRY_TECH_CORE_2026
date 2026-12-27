import hashlib, json, re
from datetime import datetime
from pathlib import Path
root = Path(".")
html_path = root / "index.html"
raw = html_path.read_text(encoding="utf-8", errors="replace")
lines = raw.splitlines()
raw_bytes = html_path.read_bytes()
def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest().upper()
# 1. Backups disponiveis (mais recentes primeiro)
backups = []
for p in sorted(root.glob("index.html.bak_*"), key=lambda x: x.stat().st_mtime, reverse=True):
    st = p.stat()
    backups.append({
        "arquivo": p.name,
        "tamanho_bytes": st.st_size,
        "modificado": datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M:%S"),
        "sha256": sha256_bytes(p.read_bytes()),
    })
# 2. Blocos de <style> e duplicatas de patches / IDs / funcoes
styles = []
for m in re.finditer(r"<style\b([^>]*)>(.*?)</style>", raw, flags=re.S | re.I):
    attrs, body = m.group(1), m.group(2)
    line_start = raw[:m.start()].count("\n") + 1
    line_end = raw[:m.end()].count("\n") + 1
    id_m = re.search(r'id=["\']([^"\']+)["\']', attrs, re.I)
    styles.append({
        "id": id_m.group(1) if id_m else "(sem-id)",
        "linhas": f"{line_start}-{line_end}",
        "bytes": len(body.encode("utf-8")),
        "sha256_curto": sha256_bytes(body.encode("utf-8"))[:12],
        "tem_media_mobile": bool(re.search(r"@media[^{]*max-width\s*:\s*(480|600|768|900|1024|1180)px", body, re.I)),
        "tem_important": body.count("!important"),
    })
patches_ttc = [s for s in styles if "ttc" in s["id"].lower() or "biogen" in s["id"].lower() or "mobile" in s["id"].lower()]
# 3. IDs duplicados no HTML
ids = re.findall(r'\bid=["\']([^"\']+)["\']', raw, flags=re.I)
id_counts = {}
for i in ids:
    id_counts[i] = id_counts.get(i, 0) + 1
dup_ids = sorted([(k, v) for k, v in id_counts.items() if v > 1], key=lambda x: -x[1])
# 4. Regras criticas de layout/sobreposicao com numero de linha
padroes = {
    "fixed_sticky": r"\bposition\s*:\s*(fixed|sticky)\b",
    "absolute": r"\bposition\s*:\s*absolute\b",
    "z_index_alto": r"\bz-index\s*:\s*([2-9]\d|\d{3,})",
    "altura_travada": r"\b(height\s*:\s*calc\(100vh|min-height\s*:\s*100dvh|max-height\s*:\s*\d+px)",
    "overflow_clip_hidden": r"\boverflow(-[xy])?\s*:\s*(hidden|clip)\b",
    "grid_5_colunas": r"grid-template-columns\s*:\s*repeat\(\s*5\s*,",
    "render_grid_js": r"\bfunction\s+renderGrid\b|biogen-grid-container",
    "telemetria_1618": r"1\.618|telemetry-oxi|telemetry-gov|telemetry-nodes-val",
}
achados = {}
for nome, rx in padroes.items():
    hits = []
    for idx, line in enumerate(lines, 1):
        if re.search(rx, line, re.I):
            hits.append({"linha": idx, "trecho": line.strip()[:150]})
    achados[nome] = {"total": len(hits), "amostra": hits[:25]}
# 5. Scripts temporarios de patch na raiz
scripts_temp = sorted([p.name for p in root.glob("_*.py")])
relatorio = {
    "gerado_em": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "index_html": {
        "linhas": len(lines),
        "bytes": len(raw_bytes),
        "sha256": sha256_bytes(raw_bytes),
    },
    "scripts_temporarios_raiz": scripts_temp,
    "total_blocos_style": len(styles),
    "patches_mobile_detectados": patches_ttc,
    "todos_styles_resumo": styles,
    "ids_duplicados_top30": dup_ids[:30],
    "achados_layout": achados,
}
out_json = root / "diag_mobile_checkmate.json"
out_json.write_text(json.dumps(relatorio, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"INDEX SHA256 : {relatorio['index_html']['sha256']}")
print(f"LINHAS/BYTES : {len(lines)} / {len(raw_bytes)}")
print(f"STYLES TOTAL : {len(styles)} | PATCHES MOBILE: {len(patches_ttc)}")
for p in patches_ttc:
    print(f"  - style#{p['id']} linhas {p['linhas']} !important={p['tem_important']} hash={p['sha256_curto']}")
print(f"IDS DUPLICADOS: {len(dup_ids)} -> {dup_ids[:8]}")
for k, v in achados.items():
    print(f"  [{k}]: {v['total']} ocorrencias")
print("BACKUPS RECENTES (top 5):")
for b in backups[:5]:
    print(f"  - {b['arquivo']} | {b['modificado']} | {b['sha256'][:12]}...")
print(f"RELATORIO SALVO: {out_json.resolve()}")
