# -*- coding: utf-8 -*-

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

"""Vocabulario tecnico padronizado para tricoscopia, tricologia e visagismo."""

from typing import Dict

GLOSSARIO_TECNICO: Dict[str, str] = {
    "tricoscopia": (
        "Evaluation ampliada do scalp tissue e das unidades foliculares para "
        "identificar sinais inflamatorios, descamacao, ostios integros ou obstruidos."
    ),
    "miniaturizacao": (
        "Afinamento progressivo da haste hair e reducao do calibre do fio, "
        "indicando perda de vigor folicular e necessidade de suporte trofico/nutraceutico."
    ),
    "rarefacao": (
        "Diminuicao perceptivel da density dos strands por centimetro quadrado, "
        "exigindo estrategia de preservacao de density e estimulo de ancoragem."
    ),
    "ciclo_folicular": (
        "Dinamica entre as fases anagena (crescimento ativo), catagena (regressao) "
        "e telogena (repouso e renovacao), sensivel a estresse oxidativo e cortisol."
    ),
    "morfo_visagismo": (
        "Harmonia entre proporcoes faciais/osteometricas, arquitetura de corte e "
        "colorimetria para valorizar tracos e equilibrar volumes."
    ),
}

ROTULOS_MATRIZ_PADRAO = [
    "Biodisponibilidade (+)",
    "Defesa Antioxidante (+)",
    "Aderencia / Resposta (+)",
    "Miniaturizacao / Folicular (-)",
    "Carga Oxidativa (-)",
    "Pressao Higrometrica (-)",
]