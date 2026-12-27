from datetime import datetime
from pathlib import Path
import hashlib, re
src = Path("index.html")
raw = src.read_text(encoding="utf-8", errors="replace")
stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
bak = Path(f"index.html.bak_{stamp}")
bak.write_bytes(src.read_bytes())
def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest().upper()
h_antes = sha(src.read_bytes())
base = re.sub(r'<style[^>]*id=["\']ttc-mobile-biogen-fix["\'][^>]*>.*?</style>\s*', "", raw, flags=re.S | re.I)
fix_css = """
<style id="ttc-mobile-biogen-fix">
@media (max-width: 1180px) {
  body, .dashboard-grid-master, .viewport-central-master, #viewportCentralMasterBox {
    display: block !important;
    width: 100% !important;
    height: auto !important;
    min-height: 0 !important;
    max-height: none !important;
    overflow-x: clip !important;
    overflow-y: visible !important;
  }
  .dashboard-grid-master > * {
    grid-column: auto !important;
    position: static !important;
    transform: none !important;
    max-width: 100% !important;
  }
  #biogen-grid-container, .biogen-imperial-grid {
    display: grid !important;
    grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
    grid-template-rows: none !important;
    gap: 10px !important;
    width: 100% !important;
    height: auto !important;
    overflow: visible !important;
    position: static !important;
  }
  .grid-cell, .d-cell {
    position: static !important;
    min-width: 0 !important;
    width: 100% !important;
    height: auto !important;
    overflow: visible !important;
  }
}
</style>
"""
preview = base.replace("</body>", fix_css + "\n</body>", 1) if "</body>" in base else base + fix_css
out = Path("index.html.preview")
out.write_text(preview, encoding="utf-8")
print(f"BACKUP={bak.name}")
print(f"SHA_ANTES={h_antes}")
print(f"SHA_PREVIEW={sha(out.read_bytes())}")
