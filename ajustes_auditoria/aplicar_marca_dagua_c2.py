# -*- coding: utf-8 -*-
"""
Aumenta a visibilidade da marca d'água 'Global Thierry' em todas as páginas
de c2_sovereign_intelligence.py (idempotente e com backup .bak).
"""

from pathlib import Path
import re
import shutil
import sys


def localizar_alvo() -> Path:
    if len(sys.argv) > 1:
        p = Path(sys.argv[1])
        if p.exists():
            return p.resolve()
        raise FileNotFoundError(f"Arquivo não encontrado: {p}")

    for cand in (Path("core/c2_sovereign_intelligence.py"), Path("c2_sovereign_intelligence.py")):
        if cand.exists():
            return cand.resolve()
    raise FileNotFoundError("Não encontrei c2_sovereign_intelligence.py em core/ nem na pasta atual.")


MARCA_VISIVEL = "# --- PATCH MARCA DAGUA GLOBAL THIERRY VISIVEL ---"

NOVO_BLOCO = f"""        {MARCA_VISIVEL}
        def _desenhar_elementos_pagina(canvas, doc):
            canvas.saveState()
            canvas.translate(A4[0] / 2.0, A4[1] / 2.0)
            canvas.rotate(35)
            canvas.setFont("Helvetica-Bold", 44)
            # Verde #15803D com alpha=0.18: visível com clareza sem cobrir a leitura
            canvas.setFillColor(colors.Color(0.082, 0.502, 0.239, alpha=0.18))
            canvas.drawCentredString(0, 18, "Global Thierry")
            canvas.setFont("Helvetica-Bold", 11)
            canvas.setFillColor(colors.Color(0.722, 0.525, 0.043, alpha=0.20))
            canvas.drawCentredString(0, -10, "THIERRY TECHNOLOGY CONCEPT GLOBAL")
            canvas.restoreState()

            canvas.saveState()
            canvas.setStrokeColor(colors.HexColor('#B8860B'))
            canvas.setLineWidth(0.75)
            canvas.line(42, 36, A4[0] - 42, 36)

            canvas.setFont("Helvetica", 7)
            canvas.setFillColor(colors.HexColor('#0A1128'))
            canvas.drawString(42, 24, "Classificado • C2 Quantum Intelligence & UHNW Nexus (528Hz Active)")
            pagina_atual = canvas._pageNumber
            canvas.drawRightString(A4[0] - 42, 24, f"GLOBAL SEAL • PÁGINA {{pagina_atual}} • PQC SECURED")
            canvas.restoreState()"""


def aplicar() -> None:
    alvo = localizar_alvo()
    codigo = alvo.read_text(encoding="utf-8")

    backup = alvo.with_suffix(alvo.suffix + ".bak_wm_vis")
    shutil.copy2(alvo, backup)

    padrao = re.compile(
        r"        def _desenhar_elementos_pagina\(canvas, doc\):.*?\n        doc = SimpleDocTemplate\(",
        re.DOTALL,
    )
    if not padrao.search(codigo):
        raise RuntimeError("Não foi possível localizar _desenhar_elementos_pagina em c2_sovereign_intelligence.py.")

    codigo_atualizado = padrao.sub(NOVO_BLOCO + "\n\n        doc = SimpleDocTemplate(", codigo, count=1)
    alvo.write_text(codigo_atualizado, encoding="utf-8")
    print(f"Marca d'água atualizada com visibilidade reforçada em: {alvo}")
    print(f"Backup salvo em: {backup}")


if __name__ == "__main__":
    aplicar()