from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal, ROUND_HALF_UP
from typing import Any, Dict


class ErroParidadeI18n(RuntimeError):
    """Disparado quando há divergência de chaves entre PT e EN no catálogo."""


class ErroChaveI18n(KeyError):
    """Disparado quando uma chave não existe no catálogo ou está vazia."""


class ErroIdiomaI18n(ValueError):
    """Disparado quando o idioma informado não é 'PT' nem 'EN'."""


CATALOGO: Dict[str, Dict[str, str]] = {
    "PT": {
        "marca.nome": "Thierry Technology Concept Global",
        "marca.submarca": "Thierry Global / MIBO",
        "capa.kicker": "GOVERNANÇA SOBERANA & ENGENHARIA BIOMÉTRICA",
        "capa.enclave_label": "Enclave / Praça",
        "capa.slot_label": "Governança de Slot",
        "capa.hash_label": "Hash de Integridade",
        "rodape.pagina": "Página {atual} de {total}",
        "rodape.hash": "SHA-256: {hash_doc}",
        "rodape.aviso_preventivo": (
            "Leitura técnica, biométrica e preventiva de apoio. Não constitui ato médico, "
            "diagnóstico clínico ou prescrição; a avaliação médica cabe exclusivamente ao médico."
        ),
        "matriz.titulo": "MATRIZ DE IMPACTO FINANCEIRO: VALUATION X IEP",
        "matriz.subtitulo": "Projeção baseada na mitigação de WACC via IEP de {iep} e oximetria de {oximetria}",
        "matriz.serie_mitigada": "IEP Mitigado",
        "matriz.serie_referencia": "Referência",
        "matriz.serie_risco": "Erosão / Risco",
        "matriz.eixo_x": "Horizonte",
        "matriz.eixo_y_percentual": "Índice (%)",
        "matriz.col_horizonte": "Horizonte",
        "matriz.col_iep": "IEP Otimizado",
        "matriz.col_wacc": "WACC",
        "matriz.col_ganho_liquido": "Ganho Líquido",
        "matriz.col_valuation": "Valuation",
    },
    "EN": {
        "marca.nome": "Thierry Technology Concept Global",
        "marca.submarca": "Thierry Global / MIBO",
        "capa.kicker": "SOVEREIGN GOVERNANCE & BIOMETRIC ENGINEERING",
        "capa.enclave_label": "Enclave / Jurisdiction",
        "capa.slot_label": "Slot Governance",
        "capa.hash_label": "Integrity Hash",
        "rodape.pagina": "Page {atual} of {total}",
        "rodape.hash": "SHA-256: {hash_doc}",
        "rodape.aviso_preventivo": (
            "Technical, biometric, and preventive decision-support reading. Does not constitute "
            "medical practice, clinical diagnosis, or prescription; physician evaluation remains sole authority."
        ),
        "matriz.titulo": "FINANCIAL IMPACT MATRIX: VALUATION VS. IEP",
        "matriz.subtitulo": "Projection based on WACC mitigation through IEP of {iep} and oximetry of {oximetria}",
        "matriz.serie_mitigada": "Mitigated IEP",
        "matriz.serie_referencia": "Baseline",
        "matriz.serie_risco": "Erosion / Risk",
        "matriz.eixo_x": "Horizon",
        "matriz.eixo_y_percentual": "Index (%)",
        "matriz.col_horizonte": "Horizon",
        "matriz.col_iep": "Optimized IEP",
        "matriz.col_wacc": "WACC",
        "matriz.col_ganho_liquido": "Net Gain",
        "matriz.col_valuation": "Valuation",
    },
}


def normalizar_lang(lang: str) -> str:
    codigo = (lang or "").strip().upper()
    if codigo not in ("PT", "EN"):
        raise ErroIdiomaI18n(f"Idioma inválido '{lang}'. Esperado 'PT' ou 'EN'.")
    return codigo


def validar_paridade_chaves() -> None:
    """Compara as chaves de CATALOGO['PT'] e CATALOGO['EN'] e bloqueia falhas de paridade."""
    chaves_pt = set(CATALOGO.get("PT", {}).keys())
    chaves_en = set(CATALOGO.get("EN", {}).keys())

    faltando_en = sorted(chaves_pt - chaves_en)
    faltando_pt = sorted(chaves_en - chaves_pt)

    vazias: list[str] = []
    for idioma in ("PT", "EN"):
        for chave, texto in CATALOGO[idioma].items():
            if not isinstance(texto, str) or not texto.strip():
                vazias.append(f"{idioma}:{chave}")

    if faltando_en or faltando_pt or vazias:
        mensagens: list[str] = []
        if faltando_en:
            mensagens.append(f"Faltando em EN: {faltando_en}")
        if faltando_pt:
            mensagens.append(f"Faltando em PT: {faltando_pt}")
        if vazias:
            mensagens.append(f"Chaves vazias: {vazias}")
        raise ErroParidadeI18n("Falha na paridade do catálogo i18n -> " + " | ".join(mensagens))


def t(chave: str, lang: str = "PT", **kwargs: Any) -> str:
    """Retorna a tradução da chave no idioma solicitado ('PT' ou 'EN') com formatação opcional."""
    idioma = normalizar_lang(lang)
    mapa = CATALOGO[idioma]
    if chave not in mapa:
        raise ErroChaveI18n(f"Chave '{chave}' não encontrada no catálogo '{idioma}'.")
    texto = mapa[chave]
    if kwargs:
        return texto.format(**kwargs)
    return texto


def fmt_numero(valor: float | int | Decimal, lang: str = "PT", casas: int = 1) -> str:
    """Formata número decimal conforme o idioma ('PT' -> vírgula, 'EN' -> ponto)."""
    idioma = normalizar_lang(lang)
    quant = Decimal("1") if casas == 0 else Decimal("1." + "0" * casas)
    num = Decimal(str(valor)).quantize(quant, rounding=ROUND_HALF_UP)

    base_str = f"{num:,.{casas}f}"
    if idioma == "PT":
        return base_str.replace(",", "_").replace(".", ",").replace("_", ".")
    return base_str


def fmt_moeda(
    valor: float | int | Decimal,
    lang: str = "PT",
    moeda: str = "USD",
    casas: int = 0,
) -> str:
    """Formata valor monetário conforme o idioma e a moeda ('USD', 'BRL', 'EUR', etc.)."""
    idioma = normalizar_lang(lang)
    codigo_moeda = (moeda or "USD").strip().upper()
    quant = Decimal("1") if casas == 0 else Decimal("1." + "0" * casas)
    num = Decimal(str(valor)).quantize(quant, rounding=ROUND_HALF_UP)

    numero_fmt = fmt_numero(num, lang=idioma, casas=casas)
    if codigo_moeda == "USD":
        prefixo = "US$" if idioma == "PT" else "$"
    elif codigo_moeda == "BRL":
        prefixo = "R$"
    elif codigo_moeda == "EUR":
        prefixo = "€"
    else:
        prefixo = codigo_moeda
    return f"{prefixo} {numero_fmt}"


def fmt_data(
    data_ref: date | datetime,
    lang: str = "PT",
    formato: str = "long",
) -> str:
    """Formata data conforme o idioma ('PT' -> pt_BR, 'EN' -> en_US)."""
    idioma = normalizar_lang(lang)
    alvo = data_ref.date() if isinstance(data_ref, datetime) else data_ref
    if idioma == "PT":
        return alvo.strftime("%d/%m/%Y")
    if formato == "short":
        return alvo.strftime("%m/%d/%Y")
    return alvo.strftime("%Y-%m-%d")


validar_paridade_chaves()