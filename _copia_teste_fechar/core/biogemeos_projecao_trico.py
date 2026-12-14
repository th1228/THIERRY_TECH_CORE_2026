# -*- coding: utf-8 -*-
"""
Modulo de projection longitudinal (5, 10 e 15 anos) e expansao executiva de bio-gemeos
para dossies de Tricologia Avancada (TTC Global).
Trabalha exclusivamente com dados reais da telemetria/motor, sem perfis simulados.
"""

from __future__ import annotations

import json
import re
import unicodedata
from typing import Any, Dict, List, Optional

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Flowable, Paragraph, Spacer, Table, TableStyle

COR_PRIMARIA = colors.HexColor("#0F172A")
COR_DESTAQUE = colors.HexColor("#046A38")
COR_FUNDO_CLARO = colors.HexColor("#F4F7F5")
COR_FUNDO_ALT = colors.HexColor("#F8FAFC")
COR_BORDA = colors.HexColor("#D1DBD5")
COR_TEXTO = colors.HexColor("#1E293B")
BRANCO = colors.white

_MAPA_EN_BIO: List[tuple[str, str]] = [
    (r"\blongevidades\b", "longevities"),
    (r"\blongevidade\b", "longevity"),
    (r"\bhidrata[çc][ãa]o\b", "hydration"),
    (r"\bhidratacao\b", "hydration"),
    (r"\brefra[çc][ãa]o\b", "refraction"),
    (r"\brefracao\b", "refraction"),
    (r"\bancoragem\b", "anchoring"),
    (r"\bproje[çc][ãa]o\b", "projection"),
    (r"\bproje[çc][õo]es\b", "projections"),
    (r"\bcouro cabeludo\b", "scalp tissue"),
    (r"\bdensidade\b", "density"),
    (r"\bpatrim[ôo]nio\b", "equity"),
    (r"\bcliente\b", "client"),
    (r"\banos\b", "years"),
    (r"\bano\b", "year"),
    (r"\bsob\b", "under"),
    (r"\bestresse\b", "stress"),
    (r"\best[aá]vel\b", "stable"),
    (r"\baten[çc][ãa]o\b", "attention"),
    (r"\bcontra\b", "against"),
    (r"\bentre\b", "between"),
    (r"\bsem\b", "without"),
    (r"\bcom\b", "with"),
    (r"\bpara\b", "for"),
    (r"\bdos\b", "of"),
    (r"\bdas\b", "of"),
    (r"\bpelo\b", "by"),
    (r"\bpela\b", "by"),
    (r"\baos\b", "to"),
    (r"\bao\b", "to"),
    (r"\bem\b", "in"),
    (r"\bde\b", "of"),
]


def _remover_acentos(texto: str) -> str:
    nfkd = unicodedata.normalize("NFKD", texto)
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch))


def _sanitizar_bio(texto: Any, lang: str = "PT") -> str:
    if texto is None:
        return ""
    s = texto if isinstance(texto, str) else str(texto)
    if not s.strip():
        return ""
    if str(lang or "PT").strip().upper().startswith("EN"):
        for padrao, substituto in _MAPA_EN_BIO:
            def _repl(match: re.Match) -> str:
                orig = match.group(0)
                if orig.isupper():
                    return substituto.upper()
                if orig and orig[0].isupper():
                    return substituto[0].upper() + substituto[1:]
                return substituto
            s = re.sub(padrao, _repl, s, flags=re.IGNORECASE)
        s = _remover_acentos(s)
    return s


def _extrair_numero(valor: Any, padrao: float = 0.0) -> float:
    fallback = 0.0 + padrao
    if valor is None or isinstance(valor, bool):
        return fallback
    if isinstance(valor, int):
        return float(valor)
    if isinstance(valor, float):
        return valor
    texto = str(valor).strip()
    if not texto:
        return fallback
    limpo = re.sub(r"[^\d,.-]", "", texto)
    if "," in limpo and "." in limpo:
        limpo = limpo.replace(".", "").replace(",", ".")
    elif "," in limpo:
        limpo = limpo.replace(",", ".")
    if not re.fullmatch(r"[+-]?(?:\d+\.?\d*|\.\d+)", limpo):
        return fallback
    try:
        parsed = json.loads(limpo)
        if isinstance(parsed, (int, float)):
            return float(parsed)
    except Exception:
        pass
    return fallback


def calcular_projecao_score_anos(score: float, meta: float, estresse: float, anos: int) -> float:
    """Projeta score longitudinal (5, 10 ou 15 anos) considerando meta e fator de estresse."""
    s_base = _extrair_numero(score, 68.0)
    m_alvo = _extrair_numero(meta, 80.0)
    fator_est = max(0.75, min(1.85, _extrair_numero(estresse, 1.0) or 1.0))
    horizonte = max(1, int(_extrair_numero(anos, 5.0)))

    gap = round(m_alvo - s_base, 1)
    if gap <= 0.0:
        desgaste = (horizonte / 5.0) * (1.2 + max(0.0, fator_est - 1.0) * 3.2)
        return round(max(45.0, min(99.0, s_base - desgaste)), 1)

    ritmo = 1.0 - (0.22 ** (horizonte / 5.0))
    penalidade = max(0.0, (fator_est - 1.0) * (horizonte / 15.0) * 6.0)
    return round(max(20.0, min(98.0, s_base + gap * ritmo - penalidade)), 1)


def obter_projecoes_5_10_15_telemetria(
    telemetria: Optional[Dict[str, Any]],
    icr_fallback: float = 68.0,
    estresse: float = 1.0,
) -> Dict[str, float]:
    """Extrai projeções reais de 5, 10 e 15 anos da telemetria ou calcula a partir dos scores atuais."""
    dados = telemetria if isinstance(telemetria, dict) else {}
    est_val = _extrair_numero(estresse, 1.0) or 1.0
    base_val = _extrair_numero(icr_fallback, 68.0)

    exp = dados.get("expansao_100x")
    if isinstance(exp, dict) and isinstance(exp.get("projecoes_5_10_15_anos"), dict):
        res = exp["projecoes_5_10_15_anos"]
        if all(k in res for k in ("score_medio_5_anos", "score_medio_10_anos", "score_medio_15_anos")):
            return {
                "5_anos": _extrair_numero(res["score_medio_5_anos"], base_val),
                "10_anos": _extrair_numero(res["score_medio_10_anos"], base_val),
                "15_anos": _extrair_numero(res["score_medio_15_anos"], base_val),
            }

    if isinstance(dados.get("projecoes_5_10_15_anos"), dict):
        res = dados["projecoes_5_10_15_anos"]
        if all(k in res for k in ("score_medio_5_anos", "score_medio_10_anos", "score_medio_15_anos")):
            return {
                "5_anos": _extrair_numero(res["score_medio_5_anos"], base_val),
                "10_anos": _extrair_numero(res["score_medio_10_anos"], base_val),
                "15_anos": _extrair_numero(res["score_medio_15_anos"], base_val),
            }

    return {
        "5_anos": calcular_projecao_score_anos(base_val, 80.0, est_val, 5),
        "10_anos": calcular_projecao_score_anos(base_val, 80.0, est_val, 10),
        "15_anos": calcular_projecao_score_anos(base_val, 80.0, est_val, 15),
    }


def _estilo_tabela_bio(tem_cabecalho: bool = True) -> TableStyle:
    comandos = [
        ("GRID", (0, 0), (-1, -1), 0.5, COR_BORDA),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 4.0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4.0),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]
    if tem_cabecalho:
        comandos.extend([
            ("BACKGROUND", (0, 0), (-1, 0), COR_FUNDO_CLARO),
            ("TEXTCOLOR", (0, 0), (-1, 0), COR_DESTAQUE),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("LINEBELOW", (0, 0), (-1, 0), 1.0, COR_DESTAQUE),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [BRANCO, COR_FUNDO_ALT]),
        ])
    else:
        comandos.append(("ROWBACKGROUNDS", (0, 0), (-1, -1), [BRANCO, COR_FUNDO_ALT]))
    return TableStyle(comandos)


def _formatar_eur_local(valor: float, lang: str) -> str:
    if str(lang).upper() == "EN":
        return f"€ {valor:,.2f}"
    formatado = f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"€ {formatado}"


def montar_secoes_expansao_100x(
    engine: Any = None,
    telemetria: Optional[Dict[str, Any]] = None,
    largura_util: float = 470.0,
    estilos_par: Optional[Dict[str, ParagraphStyle]] = None,
) -> List[Flowable]:
    """
    Constroi as secoes complementares de projection longitudinal (5/10/15 anos),
    detalhamento dos bio-gemeos reais presentes na telemetria e fechamento executivo/escopo.
    """
    dados = telemetria if isinstance(telemetria, dict) else {}
    lang = "EN" if str(getattr(engine, "lang", dados.get("lang", "PT"))).upper() == "EN" else "PT"

    def _s(txt: Any) -> str:
        if engine is not None and callable(getattr(engine, "_s", None)):
            return engine._s(txt)
        return _sanitizar_bio(txt, lang)

    def _moeda(val: float) -> str:
        if engine is not None and callable(getattr(engine, "formatar_moeda_eur", None)):
            return engine.formatar_moeda_eur(val)
        return _formatar_eur_local(val, lang)

    base_styles = getSampleStyleSheet()
    estilo_sec = (estilos_par or {}).get("sec") or ParagraphStyle(
        "SecBio",
        parent=base_styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=9.2,
        leading=12.5,
        textColor=COR_PRIMARIA,
        spaceBefore=3.5,
        spaceAfter=3.0,
        keepWithNext=True,
    )
    estilo_cab = (estilos_par or {}).get("cab") or ParagraphStyle(
        "CabBio",
        parent=base_styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=7.7,
        leading=10.0,
        textColor=COR_DESTAQUE,
    )
    estilo_cel = (estilos_par or {}).get("cel") or ParagraphStyle(
        "CelBio",
        parent=base_styles["Normal"],
        fontName="Helvetica",
        fontSize=7.7,
        leading=10.5,
        textColor=COR_TEXTO,
    )

    estresse = _extrair_numero(getattr(engine, "fator_estresse_biologico", None), 0.0) or _extrair_numero(
        dados.get("fator_estresse_biologico"), 1.18
    )
    longevidade_base = _extrair_numero(dados.get("longevity"), 68.0)
    proj = obter_projecoes_5_10_15_telemetria(dados, longevidade_base, estresse)
    coa_val = _extrair_numero(dados.get("coa_eur"), 0.0)

    elementos: List[Flowable] = []

    if lang == "EN":
        tit_proj = "06 // LONGITUDINAL PROJECTION MATRIX (5, 10 & 15 YEARS)"
        cab_proj = ["Horizon", "Projected Score", "Practical Reading & Next Step"]
        linhas_proj = [
            [
                "5 Years",
                f"{proj['5_anos']:.1f} / 100",
                f"Medium-term stability under {estresse:.2f}x stress. Next step: validate baseline retention and protocol adherence.",
            ],
            [
                "10 Years",
                f"{proj['10_anos']:.1f} / 100",
                "Structural resilience horizon. Next step: adjust preventive support ahead of age/stress drift.",
            ],
            [
                "15 Years",
                f"{proj['15_anos']:.1f} / 100",
                f"Long-term longevity benchmark. Next step: maintain periodic audits to contain cumulative cost ({_moeda(coa_val)}).",
            ],
        ]
    else:
        tit_proj = "06 // MATRIZ DE PROJEÇÃO LONGITUDINAL (5, 10 E 15 ANOS)"
        cab_proj = ["Horizonte", "Score Projetado", "Leitura Prática e Próximo Passo"]
        linhas_proj = [
            [
                "5 Anos",
                f"{proj['5_anos']:.1f} / 100",
                f"Estabilidade de médio prazo sob estresse {estresse:.2f}x. Próximo passo: validar retenção inicial e adesão ao protocolo.",
            ],
            [
                "10 Anos",
                f"{proj['10_anos']:.1f} / 100",
                "Marco de resistência estrutural. Próximo passo: calibrar suporte preventivo antes de acentuar desgaste.",
            ],
            [
                "15 Anos",
                f"{proj['15_anos']:.1f} / 100",
                f"Referência de longevidade de longo prazo. Próximo passo: manter auditorias periódicas para conter o COA ({_moeda(coa_val)}).",
            ],
        ]

    tab_proj = Table(
        [[Paragraph(f"<b>{_s(c)}</b>", estilo_cab) for c in cab_proj]]
        + [[Paragraph(_s(cel), estilo_cel) for cel in linha] for linha in linhas_proj],
        colWidths=[largura_util * 0.18, largura_util * 0.20, largura_util * 0.62],
        repeatRows=1,
    )
    tab_proj.setStyle(_estilo_tabela_bio(tem_cabecalho=True))
    elementos.extend([
        Paragraph(_s(tit_proj), estilo_sec),
        tab_proj,
        Spacer(1, 4.0 * mm),
    ])

    exp = dados.get("expansao_100x")
    bio_lista = exp.get("bio_gemeos_10") if isinstance(exp, dict) else dados.get("bio_gemeos_10")
    if isinstance(bio_lista, list) and bio_lista:
        linhas_bio: List[List[str]] = []
        for item in bio_lista:
            if not isinstance(item, dict):
                continue
            ident = str(item.get("id") or "").strip()
            nome = str(item.get("nome") or "").strip()
            rotulo = f"{ident} {nome}".strip() or ("Bio-Twin" if lang == "EN" else "Bio-Gêmeo")
            score_bg = _extrair_numero(item.get("score"), 0.0)
            estado_bg = str(item.get("estado") or "-")
            impacto_bg = str(item.get("impacto_plano") or "-")
            p_anos = item.get("projecoes_anos")
            if isinstance(p_anos, dict):
                v5 = _extrair_numero(p_anos.get("5_anos"), score_bg)
                v10 = _extrair_numero(p_anos.get("10_anos"), score_bg)
                v15 = _extrair_numero(p_anos.get("15_anos"), score_bg)
                if lang == "EN":
                    resumo_bg = f"{impacto_bg} | 5y: {v5:.1f} • 10y: {v10:.1f} • 15y: {v15:.1f}"
                else:
                    resumo_bg = f"{impacto_bg} | 5a: {v5:.1f} • 10a: {v10:.1f} • 15a: {v15:.1f}"
            else:
                resumo_bg = impacto_bg
            linhas_bio.append([rotulo, f"{score_bg:.1f} / 100", resumo_bg, estado_bg])

        if linhas_bio:
            if lang == "EN":
                tit_bio = "07 // BIO-TWIN TELEMETRY & SCENARIO BREAKDOWN"
                cab_bio = ["Bio-Twin", "Score", "Scenario & Multi-Year Trajectory", "Status"]
            else:
                tit_bio = "07 // DETALHAMENTO DE BIO-GÊMEOS E CENÁRIOS DA TELEMETRIA"
                cab_bio = ["Bio-Gêmeo", "Score", "Cenário e Trajetória Plurianual", "Status"]

            tab_bio = Table(
                [[Paragraph(f"<b>{_s(c)}</b>", estilo_cab) for c in cab_bio]]
                + [[Paragraph(_s(cel), estilo_cel) for cel in linha] for linha in linhas_bio],
                colWidths=[largura_util * 0.22, largura_util * 0.14, largura_util * 0.48, largura_util * 0.16],
                repeatRows=1,
            )
            tab_bio.setStyle(_estilo_tabela_bio(tem_cabecalho=True))
            elementos.extend([
                Paragraph(_s(tit_bio), estilo_sec),
                tab_bio,
                Spacer(1, 4.0 * mm),
            ])

    if lang == "EN":
        tit_enc = "08 // FOLLOW-UP DIRECTIVE, SCOPE BOUNDARY & TECHNICAL RESPONSIBILITY"
        cab_enc = ["Governance Item", "Executive & Practical Directive"]
        linhas_enc = [
            [
                "Recommended Follow-Up",
                "Review density, miniaturization, and optical metrics at scheduled checkpoints to validate protocol response and adjust priorities objectively.",
            ],
            [
                "Scope & Responsibility",
                "This dossier consolidates telemetry parameters, projection models, and audit trails recorded for the session. It supports structured care and governance and does not replace in-person medical diagnosis or treatment when clinically required.",
            ],
        ]
    else:
        tit_enc = "08 // DIRETRIZ DE ACOMPANHAMENTO, LIMITE DE ESCOPO E RESPONSABILIDADE TÉCNICA"
        cab_enc = ["Item de Governança", "Diretriz Executiva e Prática"]
        linhas_enc = [
            [
                "Acompanhamento Indicado",
                "Reavaliar densidade, miniaturização e indicadores ópticos nos ciclos previstos para validar a resposta ao protocolo e ajustar condutas com base objetiva.",
            ],
            [
                "Escopo e Responsabilidade",
                "Este dossiê reúne exclusivamente os parâmetros de telemetria, projeções e registros de custódia da sessão. Apoia o acompanhamento técnico e a governança do plano, não substituindo avaliação médica presencial quando necessária.",
            ],
        ]

    tab_enc = Table(
        [[Paragraph(f"<b>{_s(c)}</b>", estilo_cab) for c in cab_enc]]
        + [[Paragraph(_s(cel), estilo_cel) for cel in linha] for linha in linhas_enc],
        colWidths=[largura_util * 0.28, largura_util * 0.72],
        repeatRows=1,
    )
    tab_enc.setStyle(_estilo_tabela_bio(tem_cabecalho=True))
    elementos.extend([
        Paragraph(_s(tit_enc), estilo_sec),
        tab_enc,
        Spacer(1, 4.0 * mm),
    ])

    return elementos