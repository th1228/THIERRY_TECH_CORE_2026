from pathlib import Path
ign = {
    ".git", "__pycache__", ".venv", "venv", "dist", "build",
    ".backup_correcao_erros", "_archive", "_snapshot_antes_reparo",
    "_copia_teste_tricologia"
}
toks = (
    "\ufffd",
    "\u00c3\u00a7", "\u00c3\u00a3", "\u00c3\u00a9", "\u00c3\u00b3",
    "\u00c3\u00ba", "\u00c3\u00aa", "\u00c3\u00b4", "\u00c3\u00a1",
    "\u00c3\u00a2", "\u00c2\u00a7", "\u00c2\u00b0"
)
alvos = ("deprecia", "inacao", "ttc global", "5.310", "3.750")
for p in sorted(Path(".").rglob("*.py")):
    if any(x in ign for x in p.parts):
        continue
    txt = p.read_text(encoding="utf-8", errors="replace")
    for i, l in enumerate(txt.splitlines(), 1):
        if any(t in l for t in toks) or any(a in l.lower() for a in alvos):
            print(f"{p}:{i}: {l.strip()[:120]}")
