# -*- coding: utf-8 -*-

# _TTC_HOOK_SANITIZADOR_V2
import re as _ttc_re

def _ttc_limpar_texto(txt, lang="EN"):
    if not isinstance(txt, str):
        return txt
    subs_bloq = [
        (r"cutaneous irritation\s*sensitivity\s*virale?", "cutaneous sensitivity"),
        (r"sensitivity\s*virale?", "viral sensitivity"),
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

'===========================================================================\nTHIERRY\n\nTECHNOLOGY CONCEPT GLOBAL © 2026 | ALL RIGHTS RESERVED\nMIBO SOVEREIGN INTELLIGENCE\n\nFRAMEWORK - PROPRIETARY TECH\n\nDIRECTIVE\n===========================================================================\n\nModulo: memoria_tricologia_helper.py\nSistema: Thierry Technology Concept Global -\n\nTrichology & Longevity Engine\nDescricao: Helper centralizado para gravar e\n\nconsolidar dados de todos os\n           modulos do pilar Tricologia & Saude na\n\nmemoria_comum, garantindo\n           que o motor de PDF\n\n(tricologia_ultra_avancada.py) puxe\n\ntudo.\n==========================================================================='

import datetime
from typing import Any, Dict, List, Optional
from .memoria_tricologia_helper import registrar_na_memoria_comum


CHAVE_CONSOLIDADO = "tricologia_dossie_consolidado"
CHAVE_INDICE = "tricologia_indice_secoes"


def obter_memoria_comum(memoria_instancia: Optional[Any] = None) -> Any:
    'Retorna a instancia compartilhada de memoria_comum.\n    Se nao estiver acessivel no\n\nambiente atual, retorna um fallback local seguro\n    para nao interromper a execucao\n\ndos modulos.'
    if memoria_instancia is not None:
        return memoria_instancia

    for caminho in ("memoria_comum", "core.memoria_comum"):
        try:
            modulo = __import__(caminho, fromlist=["instancia_memoria"])
            instancia = getattr(modulo, "instancia_memoria", None)
            if instancia is not None:
                return instancia
        except Exception:
            continue

    class _MemoriaFallbackLocal:
        modo_fallback = True
        _dados: Dict[str, Any] = {}

        def salvar_dados(self, chave: str, valor: Any) -> None:
            self._dados[chave] = valor

        def ler_dados(self, chave: str) -> Any:
            return self._dados.get(chave)

        def registrar(self, chave: str, valor: Any = None) -> None:
            self._dados[chave] = valor

    return _MemoriaFallbackLocal()


def _normalizar_payload(valor: Any) -> Dict[str, Any]:
    """Converte dicionarios ou objetos com para_dict() em um dict limpo."""
    if isinstance(valor, dict):
        return dict(valor)
    if hasattr(valor, "para_dict") and callable(getattr(valor, "para_dict")):
        resultado = valor.para_dict()
        if isinstance(resultado, dict):
            return dict(resultado)
    return {"valor": valor}


def registrar_na_memoria_comum(
    secao: str,
    payload: Any,
    cliente: str = "Paciente / Cliente",
    memoria_instancia: Optional[Any] = None,
) -> Dict[str, Any]:
    "Grava o resultado de um modulo de tricologia na memoria_comum:\n      - Salva na\n\nchave da secao (ex.: 'tricologia_fibra')\n      - Salva na chave por cliente (ex.:\n\n'tricologia_fibra_Nome do Cliente')\n      - Atualiza o dossie consolidado\n\n('tricologia_dossie_consolidado')\n      - Atualiza o indice de secoes\n\n('tricologia_indice_secoes')"
    mem = obter_memoria_comum(memoria_instancia)
    secao_limpa = (secao or "modulo").strip().lower().replace(" ", "_")
    cliente_limpo = (str(cliente).strip() if cliente else "") or "Paciente / Cliente"
    dados_dict = _normalizar_payload(payload)

    timestamp_utc = datetime.datetime.now(datetime.timezone.utc).isoformat()
    registro_meta = {
        "secao": secao_limpa,
        "cliente": cliente_limpo,
        "atualizado_em_utc": timestamp_utc,
        "dados": dados_dict,
    }

    chave_secao = f"tricologia_{secao_limpa}"
    chave_cliente = f"{chave_secao}_{cliente_limpo}"

    try:
        if hasattr(mem, "salvar_dados"):
            mem.salvar_dados(chave_secao, dados_dict)
            mem.salvar_dados(f"{chave_secao}_meta", registro_meta)
            mem.salvar_dados(chave_cliente, dados_dict)

        consolidado_atual = mem.ler_dados(CHAVE_CONSOLIDADO) if hasattr(mem, "ler_dados") else None
        if not isinstance(consolidado_atual, dict):
            consolidado_atual = {}

        secoes_map = consolidado_atual.get("secoes")
        if not isinstance(secoes_map, dict):
            secoes_map = {}

        secoes_map[secao_limpa] = dados_dict
        consolidado_atual["cliente"] = cliente_limpo
        consolidado_atual["atualizado_em_utc"] = timestamp_utc
        consolidado_atual["secoes"] = secoes_map
        consolidado_atual[secao_limpa] = dados_dict

        if hasattr(mem, "salvar_dados"):
            mem.salvar_dados(CHAVE_CONSOLIDADO, consolidado_atual)

        indice_atual = mem.ler_dados(CHAVE_INDICE) if hasattr(mem, "ler_dados") else None
        if not isinstance(indice_atual, list):
            indice_atual = []

        secoes_registradas: List[str] = [str(item) for item in indice_atual]
        if secao_limpa not in secoes_registradas:
            secoes_registradas.append(secao_limpa)

        if hasattr(mem, "salvar_dados"):
            mem.salvar_dados(CHAVE_INDICE, secoes_registradas)

        if hasattr(mem, "registrar"):
            try:
                mem.registrar(chave_secao, registro_meta)
            except TypeError:
                mem.registrar(chave_secao)
    except Exception:
        pass

    return dados_dict


def ler_dossie_tricologia_memoria(
    cliente: Optional[str] = None,
    memoria_instancia: Optional[Any] = None,
) -> Dict[str, Any]:
    """
    Recupera os dados consolidados de tricologia da memoria_comum,
    fazendo fallback para as chaves individuais caso necessario.
    """
    mem = obter_memoria_comum(memoria_instancia)
    consolidado = mem.ler_dados(CHAVE_CONSOLIDADO) if hasattr(mem, "ler_dados") else None
    resultado: Dict[str, Any] = dict(consolidado) if isinstance(consolidado, dict) else {}

    secoes_conhecidas = [
        "assessment",
        "reconstrucao",
        "plasma_fadiga",
        "cronograma",
        "queda",
        "fibra",
        "minerais_impurezas",
        "eletricidade_volume",
        "projecao_clima_rosto",
    ]

    secoes_dict = resultado.get("secoes")
    if not isinstance(secoes_dict, dict):
        secoes_dict = {}

    if hasattr(mem, "ler_dados"):
        for sec in secoes_conhecidas:
            if sec in secoes_dict and isinstance(secoes_dict[sec], dict):
                continue

            dados_sec = None
            if cliente:
                dados_sec = mem.ler_dados(f"tricologia_{sec}_{cliente}")
            if dados_sec is None:
                dados_sec = mem.ler_dados(f"tricologia_{sec}")

            if isinstance(dados_sec, dict):
                secoes_dict[sec] = dados_sec
                resultado[sec] = dados_sec

    resultado["secoes"] = secoes_dict
    if cliente and not resultado.get("cliente"):
        resultado["cliente"] = cliente
    return resultado

# === INICIO QUEBRA MAXIMA TRICOLOGIA ULTRA (REPARAR_TRICOLOGIA_ULTRA_AVANCADA) ===
import re as _re_trico_ultra
from typing import List as _List_trico_ultra


def _quebrar_maximo_tricologia_ultra(
    texto: object,
    max_chars: int = 85,
    respiro_duplo: bool = True,
) -> str:
    """
    Fragmenta ao máximo textos densos de tricologia em blocos curtos com respiro
    visual para eliminar alertas de densidade textual e melhorar Visual/Espaco.
    """
    if texto is None:
        return ""
    raw = str(texto).strip()
    if not raw:
        return ""

    normalizado = _re_trico_ultra.sub(r"[ \t]+", " ", raw)

    segmentos = _re_trico_ultra.split(
        r"(?<=[.!?;:])\s+|\s+(?=[•\-–—|])\s*|,\s+(?=.{25,})",
        normalizado,
    )

    pedacos: _List_trico_ultra[str] = []
    for seg in segmentos:
        trecho = seg.strip()
        if not trecho:
            continue

        while len(trecho) > max_chars:
            corte = trecho.rfind(" ", 18, max_chars)
            if corte == -1:
                corte = max_chars
            parte = trecho[:corte].strip()
            if parte:
                pedacos.append(parte)
            trecho = trecho[corte:].strip()

        if trecho:
            pedacos.append(trecho)

    if not pedacos:
        return raw

    sep = "<br/><br/>" if respiro_duplo else "<br/>"
    return sep.join(pedacos)
# === FIM QUEBRA MAXIMA TRICOLOGIA ULTRA (REPARAR_TRICOLOGIA_ULTRA_AVANCADA) ===
