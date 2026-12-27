from pathlib import Path
import re
html = Path("index.html").read_text(encoding="utf-8", errors="replace")
for term in ["1.618", "biogen-grid-container", "ttc-mobile-biogen-fix", "dashboard-grid-master"]:
    hits = [m.start() for m in re.finditer(re.escape(term), html, re.I)]
    print(f"{term}: {len(hits)} ocorrencias")
    for pos in hits[:3]:
        snippet = html[max(0, pos-180):pos+260].replace("\r", " ").replace("\n", " ")
        print("  ->", snippet)
