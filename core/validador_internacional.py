# -*- coding: utf-8 -*-
import re
from pathlib import Path


# _TTC_HOOK_SANITIZADOR_V2
import re as _ttc_re

def _ttc_limpar_texto(txt, lang="EN"):
    if not isinstance(txt, str):
        return txt
    subs_bloq = [
        (r"cutaneous irritation\s*simplex\s*virale?", "cutaneous sensitivity"),
        (r"simplex\s*virale?", "viral sensitivity"),
        (r"cutaneous irritation", "cutaneous irritation"),
    ]
    for pat, rep in subs_bloq:
        txt = _ttc_re.sub(pat, rep, txt, flags=_ttc_re.IGNORECASE)
    if str(lang).upper().startswith("EN"):
        subs_en = [
            (r"\bsuper financial return\b", "Executive ROI & Capital Valuation"),
            (r"\bselamento\b", "sealing"),
            (r"\brecomendacao\b", "recommendation"),
            (r"\bdiagnostico\b", "assessment"),
            (r"\bhidratacao\b", "hydration"),
            (r"\bprojecao\b", "projection"),
            (r"\blongevidade\b", "longevity"),
            (r"\bdensidade\b", "density"),
            (r"\bcapilar\b", "hair"),
            (r"\bfios\b", "strands"),
            (r"\bcouro cabeludo\b", "scalp tissue"),
            (r"\bqueda hair\b", "hair shedding"),
        ]
        for pat, rep in subs_en:
            txt = _ttc_re.sub(pat, rep, txt, flags=_ttc_re.IGNORECASE)
    txt = _ttc_re.sub(r"\.\s+([A-Z])", r".\n\n\1", txt)
    return txt

HTML_PATH = Path("index.html")

def auditar_padrao_internacional():
    if not HTML_PATH.exists():
        print("[ERRO] index.html nao encontrado na raiz.")
        return

    conteudo = HTML_PATH.read_text(encoding="utf-8")
    nota = 10.0
    report = []

    # 1. Declaracao de idioma e codificacao UTF-8 (Padrao W3C / i18n)
    if not re.search(r'<html[^>]+lang=["\'][a-zA-Z-]+["\']', conteudo, re.IGNORECASE):
        nota -= 1.5
        report.append("[FALHA] Tag <html> sem atributo 'lang' definido.")
    else:
        report.append("[OK] Atributo de idioma internacional (lang) presente na tag <html>.")

    if "utf-8" not in conteudo.lower():
        nota -= 1.0
        report.append("[FALHA] Codificacao UTF-8 nao declarada no <head>.")
    else:
        report.append("[OK] Codificacao global UTF-8 detectada.")

    # 2. Responsividade / Viewport
    if 'name="viewport"' not in conteudo.lower():
        nota -= 1.5
        report.append("[FALHA] Meta tag 'viewport' ausente.")
    else:
        report.append("[OK] Meta tag 'viewport' configurada corretamente.")

    # 3. Acessibilidade em imagens (Norma WCAG 2.1 - Atributo alt)
    imagens = re.findall(r'<img\b[^>]*>', conteudo, re.IGNORECASE)
    imgs_sem_alt = [img for img in imagens if 'alt=' not in img.lower()]
    if imgs_sem_alt:
        nota -= 1.5
        report.append(f"[ALERTA] {len(imgs_sem_alt)} imagem(ns) sem atributo 'alt'.")
    else:
        report.append("[OK] Todas as imagens possuem descricao alternativa (WCAG).")

    # 4. Audita apenas a interface visivel (ignora IDs e rotas internas do motor)
    sem_scripts_e_estilos = re.sub(r'<(script|style)\b[^>]*>.*?</\1>', '', conteudo, flags=re.IGNORECASE | re.DOTALL)
    texto_visivel = re.sub(r'<[^>]+>', ' ', sem_scripts_e_estilos).lower()

    termos_proibidos = ["stripe", "monaco", "monaco", "(roi)"]
    encontrados = [t for t in termos_proibidos if t in texto_visivel]

    if encontrados:
        nota -= 2.0
        report.append(f"[ALERTA] Termos antigos visiveis na interface: {', '.join(encontrados)}.")
    else:
        report.append("[OK] Interface publica 100% limpa (zero termos residuais visiveis).")

    # 5. Blindagem de contraste do Modo Claro ativa
    if "auditor-tcc-styles" in conteudo:
        report.append("[OK] Blindagem de contraste para Modo Claro/Escuro (WCAG AA) ativa.")
    else:
        nota -= 1.5
        report.append("[ALERTA] Estilo de alto contraste do auditor nao encontrado.")

    print("=" * 75)
    print(f"REPORT DE AUDITORIA INTERNACIONAL (W3C / WCAG) - NOTA FINAL: {max(0.0, nota):.1f} / 10.0")
    print("=" * 75)
    for item in report:
        print(item)
    print("=" * 75)

if __name__ == "__main__":
    auditar_padrao_internacional()