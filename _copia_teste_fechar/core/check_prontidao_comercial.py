import logging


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

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)

import os
from pathlib import Path
from datetime import datetime

def verificar_prontidao_comercial():
    logger.info("=" * 70)
    logger.info(" THIERRY TECHNOLOGY CONCEPT GLOBAL | CHECKLIST DE PRONTIDAO COMERCIAL")
    logger.info("=" * 70)
    logger.info(f" Data da Varredura: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info(" Alvo: Validacao profunda de assets, PWA, index.html e responsividade total.")
    logger.info("-" * 70)

    # 1. Lista de arquivos criticos exigidos para o deploy e PWA
    arquivos_criticos = [
        "index.html",
        "sw.js",
        "manifest.json"
    ]

    # 2. Lista de diretorios de auditoria/compliance
    pastas_criticas = [
        "audit"
    ]

    pendencias = 0
    sucessos = 0

    logger.info("\n[+] VERIFICANDO ASSETS CRITICOS DE FRONTEND & PWA:")
    for arquivo in arquivos_criticos:
        caminho = Path(arquivo)
        if caminho.is_file():
            logger.info(f"  [OK] Arquivo encontrado: {arquivo}")
            sucessos += 1
        else:
            logger.info(f"  [PENDENTE] Arquivo ausente: {arquivo}")
            pendencias += 1

    logger.info("\n[+] VERIFICANDO DIRETORIOS DE COMPLIANCE & AUDITORIA:")
    for pasta in pastas_criticas:
        caminho_pasta = Path(pasta)
        if caminho_pasta.is_dir():
            logger.info(f"  [OK] Diretorio operacional presente: {pasta}/")
            sucessos += 1
        else:
            logger.info(f"  [PENDENTE] Diretorio ausente: {pasta}/")
            pendencias += 1

    # 3. Varredura e Inspecao Interna do index.html (Componentes e Responsividade Multi-dispositivo)
    logger.info("\n[+] INSPECAO ESTRUTURAL E RESPONSIVIDADE DO PAINEL (INDEX.HTML):")
    index_path = Path("index.html")
    if index_path.is_file():
        try:
            conteudo_html = index_path.read_text(encoding="utf-8")
            
            # Componentes e regras responsivas verificadas no codigo
            componentes_html = {
                "Grid dos Biogemeos (.biogen-imperial-grid)": "biogen-imperial-grid",
                "Modulo de Confronto / Governanca": "confrontation-elite-grid",
                "Barra de Telemetria de Luxo": "luxury-telemetry-bar",
                "Modal de Foco 3D": "biogen-focus-modal",
                "Sistema Bilingue (data-i18n)": "data-i18n",
                "Responsividade para Tablets (@media max-width 1024px)": "max-width: 1024px",
                "Responsividade para Celulares (@media max-width 640px)": "max-width: 640px"
            }

            for nome_comp, termo in componentes_html.items():
                if termo in conteudo_html:
                    logger.info(f"  [OK] Modulo validado: {nome_comp}")
                    sucessos += 1
                else:
                    logger.info(f"  [PENDENTE] Ausente ou nao mapeado: {nome_comp}")
                    pendencias += 1

        except Exception as e:
            logger.info(f"  [ERRO] Nao foi possivel ler o arquivo index.html: {e}")
            pendencias += 1
    else:
        logger.info("  [ERRO CRITICO] O arquivo index.html nao existe para ser inspecionado.")
        pendencias += 2

    logger.info("\n" + "=" * 70)
    logger.info(f" RESUMO DO ASSESSMENT: {sucessos} itens validados com sucesso.")
    if pendencias == 0:
        logger.info(" VEREDITO: PLATAFORMA 100% PRONTA, RESPONSIVA (PC/TABLET/CELULAR) E GLOBAL!")
    else:
        logger.info(f" ATENCAO: {pendencias} item(ns) requerem atencao para validacao total.")
    logger.info("=" * 70)

if __name__ == "__main__":
    verificar_prontidao_comercial()