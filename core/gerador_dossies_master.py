def _ttc_normalizar_horizonte(valor, padrao=10):
    if isinstance(valor, (list, tuple)):
        nums = [int(x) for x in valor if isinstance(x, (int, float, str)) and str(x).strip().isdigit()]
        return max(1, max(nums)) if nums else int(padrao)
    try:
        return max(1, int(valor))
    except Exception:
        return int(padrao)# -*- coding: utf-8 -*-
"""
Modulo Mestre: gerador_dossies_master.py
Sistema: Thierry Technology Concept Global - Sovereign C2 Defense Engine
Versao: 6.9.10 - DINAMICO, SOBERANO, ROTEADO POR DOMINIO E BILINGUE (PT / EN)
"""

from concurrent.futures import ThreadPoolExecutor, as_completed
import copy
import datetime
import hashlib
import io
import json
import os
from pathlib import Path
import re
import sys
import traceback
from typing import Any, Callable, Dict, List, Optional

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.abspath(os.path.join(CURRENT_DIR, ".."))

for _caminho in (ROOT_DIR, CURRENT_DIR):
    if _caminho and os.path.isdir(_caminho) and _caminho not in sys.path:
        sys.path.insert(0, _caminho)

def _ttc_importar_pacote_tricologia():
    try:
        from gerar_graficos_tricologia import gerar_pacote_tricologia as _fn
        return _fn
    except Exception:
        try:
            from gerar_graficos_tricologia import gerar_pacote_tricologia as _fn
            return _fn
        except Exception:
            return None


gerar_pacote_tricologia = _ttc_importar_pacote_tricologia()


try:
    from memoria_comum import instancia_memoria as memoria
except ImportError:
    try:
        from core.memoria_comum import instancia_memoria as memoria
    except ImportError:

        class MemoriaMock:
            def __init__(self) -> None:
                self._dados: Dict[str, Any] = {}

            def salvar_dados(self, chave: str, valor: Any) -> bool:
                self._dados[chave] = valor
                return True

            def registrar(self, chave: str, valor: Any) -> bool:
                self._dados[chave] = valor
                return True

            def ler_dados(self, chave: Optional[str] = None) -> Any:
                if chave is None:
                    return copy.deepcopy(self._dados)
                return copy.deepcopy(self._dados.get(chave))

            def obter_para_destino(self, destino: str, chave: Optional[str] = None) -> Any:
                return self.ler_dados(chave)

        memoria = MemoriaMock()

try:
    from core.i18n_catalogo import obter_texto as _i18n_obter_texto  # type: ignore
except ImportError:
    try:
        from i18n_catalogo import obter_texto as _i18n_obter_texto  # type: ignore
    except ImportError:
        _i18n_obter_texto = None

_AVISO_PREVENTIVO_FALLBACK: Dict[str, str] = {
    "PT": (
        "Aviso preventivo: análise técnica e de governança; "
        "não substitui avaliação clínica, financeira, contábil ou jurídica especializada."
    ),
    "EN": (
        "Preventive notice: technical and governance analysis for informational purposes; "
        "does not replace specialized clinical, financial, accounting, or legal advice."
    ),
}


def _obter_aviso_preventivo_master(lang: str = "PT") -> str:
    idioma = "EN" if str(lang or "PT").strip().upper().startswith("EN") else "PT"
    padrao = _AVISO_PREVENTIVO_FALLBACK[idioma]
    if callable(_i18n_obter_texto):
        for fn_args in (("rodape.aviso_preventivo", idioma),):
            try:
                val = _i18n_obter_texto(*fn_args, default=padrao)
                if isinstance(val, str) and val.strip():
                    return val.strip()
            except TypeError:
                try:
                    val = _i18n_obter_texto(*fn_args)
                    if isinstance(val, str) and val.strip():
                        return val.strip()
                except Exception:
                    pass
            except Exception:
                pass
    return padrao


MOTORES_STATUS: Dict[str, str] = {}

obter_evolucao_titular: Any = None
try:
    from core.diagnostico_evolucao import obter_evolucao_titular as _obt_evo_titular  # type: ignore
    obter_evolucao_titular = _obt_evo_titular
except ImportError:
    obter_evolucao_titular = None

try:
    from core.c2_sovereign_intelligence import C2SovereignIntelligenceEngine  # type: ignore
    MOTORES_STATUS["Motor 1"] = "OK"
except ImportError as e:
    MOTORES_STATUS["Motor 1"] = f"Indisponível ({e})"

try:
    from core.super_retorno_financeiro import C2SovereignROIEngine  # type: ignore
    MOTORES_STATUS["Motor 2"] = "OK"
except ImportError as e:
    MOTORES_STATUS["Motor 2"] = f"Indisponível ({e})"

try:
    from core.tricologia_ultra_avancada import C2UltraAdvancedTrichologyEngine  # type: ignore
    MOTORES_STATUS["Motor 3"] = "OK"
except ImportError as e:
    MOTORES_STATUS["Motor 3"] = f"Indisponível ({e})"

try:
    from core.carta_internacional_engine import CartaInternacionalEngine  # type: ignore
    MOTORES_STATUS["Motor 4"] = "OK"
except ImportError as e:
    MOTORES_STATUS["Motor 4"] = f"Indisponível ({e})"

try:
    from core.monaco_modelagem_engine import C2MonacoModelingEngine  # type: ignore
    MOTORES_STATUS["Motor 5"] = "OK"
except ImportError as e:
    MOTORES_STATUS["Motor 5"] = f"Indisponível ({e})"

try:
    from legal.contrato_global_engine import C2GlobalContractEngine  # type: ignore
    MOTORES_STATUS["Motor 6"] = "OK (Via /legal)"
except ImportError:
    try:
        from core.contrato_global_engine import C2GlobalContractEngine  # type: ignore
        MOTORES_STATUS["Motor 6"] = "OK (Via /core)"
    except ImportError as e:
        MOTORES_STATUS["Motor 6"] = f"Indisponível ({e})"

PALAVRAS_TRICOLOGIA = (
    "tricologia", "hair", "cabelo", "strands", "density hair",
    "área t", "area t", "couro cabeludo", "folículo", "foliculo",
    "alopecia", "eflúvio", "efluvio", "micropigmentação",
    "micropigmentacao", "sealing de strands", "queda hair",
)

PALAVRAS_FINANCEIRO = (
    "financeiro", "retorno", "roi", "valuation", "valuación",
    "orçamento", "orcamento", "custo", "receita", "margem",
    "patrimônio", "patrimonio", "licenciamento", "investimento",
    "econômic", "economic",
)

CHAVES_LLM_E_SECOES = (
    "analise_gemini", "analise_gemini_recente", "analise_gemini_carta",
    "parecer_carta", "secoes_dossie_json", "secoes_json",
    "diagnostico_estrutural", "analise_dermica_hsv", "projecao_temporal",
    "recomendacao_tecnica", "secao_tricologia", "dados_tricologia_isolados",
    "secao_financeiro", "contexto_biometrico_parametrico",
    "evolucao_longitudinal", "projecao_ciclos",
)

_REGEX_REMOVER_HERPES = re.compile(
    r"[^.!?\n\r;]*\b(?:herpes|simplex\s+vir(?:al|ale))\b[^.!?\n\r;]*[.!?;]?",
    flags=re.IGNORECASE,
)

_MAPA_TRADUCAO_EN = (
    (r"\bsuper financial return\b", "Executive ROI & Capital Valuation"),
    (r"\bsuper retorno financeiro\b", "Executive ROI & Capital Valuation"),
    (r"\bretorno financeiro\b", "Executive ROI"),
    (r"\blicenciamento\b", "licensing"),
    (r"\bcouro cabeludo\b", "scalp tissue"),
    (r"\bqueda capilar\b", "hair shedding"),
    (r"\bdensidade capilar\b", "follicular density"),
    (r"\bselamento de fios\b", "cuticle sealing"),
    (r"\bdiagn[óo]stico\b", "assessment"),
    (r"\bproje[çc][ãa]o\b", "projection"),
    (r"\brecomenda[çc][ãa]o\b", "recommendation"),
    (r"\bhidrata[çc][ãa]o\b", "hydration"),
    (r"\brefra[çc][ãa]o\b", "refraction"),
    (r"\bancoragem\b", "anchoring"),
    (r"\blongevidade\b", "longevity"),
    (r"\bdensidade\b", "density"),
    (r"\bor[çc]amento\b", "budget"),
    (r"\bpatrim[ôo]nio\b", "equity"),
    (r"\brelat[óo]rio\b", "report"),
    (r"\btitular\b", "holder"),
    (r"\bemiss[ãa]o\b", "issuance"),
    (r"\bcapilar\b", "hair"),
    (r"\bfios\b", "strands"),
    (r"\befl[úu]vio\b", "effluvium"),
    (r"\bperfus[ãa]o\b", "perfusion"),
    (r"\bperfusao\b", "perfusion"),
    (r"\bestresse\b", "stress"),
    (r"\bsob\b", "under"),
    (r"\best[áa]vel\b", "stable"),
    (r"\baten[çc][ãa]o\b", "attention"),
    (r"\bconten[çc][ãa]o\b", "containment"),
    (r"\bmeta\b", "target"),
    (r"\bp/\b", "for"),
    (r"\bcom\b", "with"),
    (r"\bsem\b", "without"),
    (r"\bpara\b", "for"),
)

_CACHE_COMPILACAO: Dict[str, Dict[str, str]] = {}


def _calcular_assinatura_cache(payload: Dict[str, Any]) -> str:
    serializado = json.dumps(payload, sort_keys=True, default=str, ensure_ascii=False)
    return hashlib.sha256(serializado.encode("utf-8")).hexdigest()


def _carregar_manifesto_cache(pasta_finais: str) -> Dict[str, Any]:
    manifesto_path = os.path.join(pasta_finais, ".cache_dossies_manifest.json")
    if not os.path.isfile(manifesto_path):
        return {}
    try:
        with open(manifesto_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _salvar_manifesto_cache(pasta_finais: str, assinatura: str, arquivos: Dict[str, str]) -> None:
    manifesto_path = os.path.join(pasta_finais, ".cache_dossies_manifest.json")
    try:
        with open(manifesto_path, "w", encoding="utf-8") as f:
            json.dump({"assinatura": assinatura, "arquivos": arquivos}, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def _arquivos_existem_e_validos(arquivos: Dict[str, str]) -> bool:
    if not arquivos:
        return False
    for caminho in arquivos.values():
        if not caminho or not os.path.isfile(caminho) or os.path.getsize(caminho) <= 0:
            return False
    return True


def _ler_memoria_segura(chave: Optional[str] = None, destino: Optional[str] = None) -> Any:
    try:
        if destino and hasattr(memoria, "obter_para_destino"):
            val = memoria.obter_para_destino(destino, chave)
            if val not in (None, {}):
                return val
        if hasattr(memoria, "ler_dados"):
            return memoria.ler_dados(chave)
        if chave and hasattr(memoria, "obter_dados"):
            return memoria.obter_dados(chave)
    except Exception:
        pass
    return {} if chave is None else None


def _sanitizar_sem_herpes(texto: str) -> str:
    if not isinstance(texto, str) or not texto.strip():
        return texto
    limpo = _REGEX_REMOVER_HERPES.sub("", texto)
    limpo = re.sub(r"\b(?:herpes|simplex\s+vir(?:al|ale))\b", "", limpo, flags=re.IGNORECASE)
    limpo = re.sub(r"([A-Za-zÀ-ÿ])\1{2,}", r"\1\1", limpo)
    limpo = re.sub(r"\s*-\s*-\s*", " - ", limpo)
    limpo = re.sub(r"[ \t]{2,}", " ", limpo)
    limpo = re.sub(r"\n{3,}", "\n\n", limpo)
    return limpo.strip()


def _normalizar_idioma_en_texto(texto: str) -> str:
    if not isinstance(texto, str) or not texto.strip():
        return texto
    out = texto
    for padrao, substituto in _MAPA_TRADUCAO_EN:
        def _repl(match: re.Match) -> str:
            orig = match.group(0)
            if orig.isupper():
                return substituto.upper()
            if orig[0].isupper():
                return substituto[0].upper() + substituto[1:]
            return substituto
        out = re.sub(padrao, _repl, out, flags=re.IGNORECASE)
    return out


def _sanitizar_estrutura_recursiva(obj: Any, lang: str = "PT") -> Any:
    if isinstance(obj, str):
        limpo = _sanitizar_sem_herpes(obj)
        if lang.upper() == "EN":
            limpo = _normalizar_idioma_en_texto(limpo)
        return limpo
    if isinstance(obj, dict):
        return {k: _sanitizar_estrutura_recursiva(v, lang=lang) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_sanitizar_estrutura_recursiva(item, lang=lang) for item in obj]
    if isinstance(obj, tuple):
        return tuple(_sanitizar_estrutura_recursiva(item, lang=lang) for item in obj)
    return obj


def limpar_markdown_para_pdf(texto_cru: str) -> str:
    if not isinstance(texto_cru, str):
        texto_cru = str(texto_cru)
    texto = re.sub(r"#{1,6}\s*", "", texto_cru)
    texto = re.sub(r"\*\*|\*+|---+", "", texto)
    return _sanitizar_sem_herpes(texto).strip()


def _filtrar_sentencas_por_palavras(texto: str, termos_alvo: tuple, excluir_termos: tuple = ()) -> str:
    if not texto or not isinstance(texto, str):
        return ""
    partes = re.split(r"(?<=[.!?])\s+|\n+", limpar_markdown_para_pdf(texto))
    selecionadas = [
        p.strip() for p in partes
        if p.strip()
        and any(t in p.lower() for t in termos_alvo)
        and not any(ex in p.lower() for ex in excluir_termos)
    ]
    return " ".join(selecionadas).strip()


def _extrair_secoes_json_seguras(contexto: Dict[str, Any]) -> Dict[str, str]:
    chaves_4 = ("diagnostico_estrutural", "analise_dermica_hsv", "projecao_temporal", "recomendacao_tecnica")
    origem: Dict[str, Any] = {}
    for cand in ("secoes_dossie_json", "secoes_json"):
        if isinstance(contexto.get(cand), dict):
            origem.update(contexto[cand])
    for chave in chaves_4:
        if chave in contexto and contexto[chave] is not None:
            origem[chave] = contexto[chave]
    return {
        k: limpar_markdown_para_pdf(origem[k])
        for k in chaves_4
        if isinstance(origem.get(k), str) and origem[k].strip()
    }


def _clonar_sem_chaves_llm(session_data: Dict[str, Any]) -> Dict[str, Any]:
    return {k: copy.deepcopy(v) for k, v in session_data.items() if k not in CHAVES_LLM_E_SECOES}


def _blindar_pacotes_sem_expansao_100x(pacotes: Dict[str, Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    for chave_motor, pct in pacotes.items():
        if chave_motor != "motor_3" and isinstance(pct, dict):
            pct.pop("expansao_100x", None)
    return pacotes


def _montar_pacotes_por_motor(session_data: Dict[str, Any], lang: str) -> Dict[str, Dict[str, Any]]:
    secoes_4 = _extrair_secoes_json_seguras(session_data)

    blocos_trico: List[str] = []
    for chave_extra in ("dados_tricologia", "tricologia", "secao_tricologia", "analise_capilar"):
        val_extra = session_data.get(chave_extra)
        if isinstance(val_extra, str) and val_extra.strip():
            blocos_trico.append(limpar_markdown_para_pdf(val_extra))
        elif isinstance(val_extra, dict) and val_extra:
            blocos_trico.append(limpar_markdown_para_pdf(str(val_extra)))

    for chave_sec in ("diagnostico_estrutural", "projecao_temporal", "recomendacao_tecnica"):
        trecho_trico = _filtrar_sentencas_por_palavras(secoes_4.get(chave_sec, ""), PALAVRAS_TRICOLOGIA)
        if trecho_trico:
            blocos_trico.append(trecho_trico)

    if not blocos_trico:
        for chave_llm in ("analise_gemini_recente", "analise_gemini"):
            val_llm = session_data.get(chave_llm)
            if isinstance(val_llm, str) and val_llm.strip():
                trecho_llm_trico = _filtrar_sentencas_por_palavras(val_llm, PALAVRAS_TRICOLOGIA)
                if trecho_llm_trico:
                    blocos_trico.append(trecho_llm_trico)

    texto_tricologia = "\n\n".join(dict.fromkeys([b for b in blocos_trico if b])).strip()

    blocos_fin: List[str] = []
    for chave_fin in ("dados_financeiros", "financeiro", "secao_financeiro", "roi"):
        val_fin = session_data.get(chave_fin)
        if isinstance(val_fin, str) and val_fin.strip():
            blocos_fin.append(limpar_markdown_para_pdf(val_fin))
        elif isinstance(val_fin, dict) and val_fin:
            blocos_fin.append(limpar_markdown_para_pdf(str(val_fin)))

    for chave_sec in ("projecao_temporal", "recomendacao_tecnica", "diagnostico_estrutural"):
        trecho_fin = _filtrar_sentencas_por_palavras(
            secoes_4.get(chave_sec, ""), PALAVRAS_FINANCEIRO, excluir_termos=PALAVRAS_TRICOLOGIA
        )
        if trecho_fin:
            blocos_fin.append(trecho_fin)

    texto_financeiro = "\n\n".join(dict.fromkeys([b for b in blocos_fin if b])).strip()

    secoes_motor_1: Dict[str, str] = {}
    for chave_sec, valor_sec in secoes_4.items():
        if chave_sec == "analise_dermica_hsv":
            secoes_motor_1[chave_sec] = valor_sec
        else:
            sem_trico = _filtrar_sentencas_por_palavras(valor_sec, (" ",), excluir_termos=PALAVRAS_TRICOLOGIA)
            secoes_motor_1[chave_sec] = sem_trico or valor_sec

    pacote_m1 = copy.deepcopy(session_data)
    pacote_m1["secoes_dossie_json"] = secoes_motor_1
    pacote_m1["secoes_json"] = secoes_motor_1
    pacote_m1.update(secoes_motor_1)
    for chave_llm in ("analise_gemini_recente", "analise_gemini"):
        if isinstance(pacote_m1.get(chave_llm), str) and pacote_m1[chave_llm].strip():
            limpo_llm = _filtrar_sentencas_por_palavras(pacote_m1[chave_llm], (" ",), excluir_termos=PALAVRAS_TRICOLOGIA)
            pacote_m1[chave_llm] = limpo_llm or pacote_m1[chave_llm]
    pacote_m1.pop("secao_tricologia", None)
    pacote_m1.pop("resumo_diplomatico", None)

    pacote_m2 = _clonar_sem_chaves_llm(session_data)
    pacote_m2["secao_financeiro"] = texto_financeiro
    pacote_m2.pop("resumo_diplomatico", None)

    pacote_m3 = _clonar_sem_chaves_llm(session_data)
    pacote_m3["secao_tricologia"] = texto_tricologia
    pacote_m3["dados_tricologia_isolados"] = texto_tricologia
    secoes_m3: Dict[str, str] = {}
    for k_sec, v_sec in secoes_4.items():
        filtrado = _filtrar_sentencas_por_palavras(v_sec, PALAVRAS_TRICOLOGIA)
        if filtrado:
            secoes_m3[k_sec] = filtrado
    pacote_m3["secoes_dossie_json"] = secoes_m3
    pacote_m3["secoes_json"] = secoes_m3
    for k_sec in ("diagnostico_estrutural", "analise_dermica_hsv", "projecao_temporal", "recomendacao_tecnica"):
        if k_sec in secoes_m3:
            pacote_m3[k_sec] = secoes_m3[k_sec]
        else:
            pacote_m3.pop(k_sec, None)
    if texto_tricologia:
        pacote_m3["analise_gemini_recente"] = texto_tricologia
        pacote_m3["analise_gemini"] = texto_tricologia
    else:
        pacote_m3.pop("analise_gemini_recente", None)
        pacote_m3.pop("analise_gemini", None)

    pacote_m4 = _clonar_sem_chaves_llm(session_data)
    pacote_m4["anexo_diplomatico_limpo"] = True

    pacotes = {
        "motor_1": pacote_m1,
        "motor_2": pacote_m2,
        "motor_3": pacote_m3,
        "motor_4": pacote_m4,
        "motor_5": _clonar_sem_chaves_llm(session_data),
        "motor_6": _clonar_sem_chaves_llm(session_data),
    }
    _blindar_pacotes_sem_expansao_100x(pacotes)
    return _sanitizar_estrutura_recursiva(pacotes, lang=lang)


def _garantir_marca_agua_integral(
    caminho_pdf: str,
    cor_marca_dagua: str = "#046A38",
    lang: str = "PT",
) -> None:
    if not caminho_pdf or not os.path.exists(caminho_pdf):
        return
    try:
        try:
            from pypdf import PdfReader, PdfWriter
        except ImportError:
            from PyPDF2 import PdfReader, PdfWriter  # type: ignore
        from reportlab.lib import colors as rl_colors
        from reportlab.pdfgen import canvas as rl_canvas

        reader: Any = PdfReader(caminho_pdf)
        if not reader.pages:
            return
        idioma_en = str(lang or "PT").strip().upper().startswith("EN")
        idioma_sigla = "EN" if idioma_en else "PT"
        subtitulo_wm = (
            "• FACIAL LEADERSHIP ANALYSIS & TIER-1 ELITE •"
            if idioma_en else "• ANÁLISE DE LIDERANÇA FACIAL E ELITE TIER-1 •"
        )
        aviso_txt = _obter_aviso_preventivo_master(idioma_sigla)
        if idioma_en:
            aviso_txt = _normalizar_idioma_en_texto(aviso_txt)

        cor_hex = str(cor_marca_dagua or "#046A38").strip()
        eh_ouro = cor_hex.lower() in ("#8c6d3f", "#b89b5e", "#b8860b", "#a16207", "ouro", "ouro_champanhe")
        cor_base = rl_colors.HexColor("#8C6D3F" if eh_ouro else cor_hex)
        alpha_titulo = 0.070 if eh_ouro else 0.060
        alpha_sub = 0.085 if eh_ouro else 0.075
        writer: Any = PdfWriter()
        for page in reader.pages:
            txt = (page.extract_text() or "").lower()
            tem_wm = ("global thierry" in txt or "thierry technology" in txt)
            vazou_pt = idioma_en and ("análise" in txt or "liderança" in txt)
            falta_aviso = ("aviso preventivo" not in txt and "preventive notice" not in txt and "does not replace" not in txt and "não substitu" not in txt)
            if not tem_wm or vazou_pt or falta_aviso:
                largura, altura = float(page.mediabox.width), float(page.mediabox.height)
                buf = io.BytesIO()
                c = rl_canvas.Canvas(buf, pagesize=(largura, altura))
                if not tem_wm or vazou_pt:
                    for pos_y in (altura * 0.77, altura * 0.50, altura * 0.23):
                        c.saveState()
                        c.translate(largura * 0.5, pos_y)
                        c.rotate(35)
                        c.setFillColor(cor_base)
                        try:
                            c.setFillAlpha(alpha_titulo)
                        except Exception:
                            pass
                        c.setFont("Helvetica-Bold", 16)
                        c.drawCentredString(0, 8, "THIERRY TECHNOLOGY CONCEPT GLOBAL")
                        try:
                            c.setFillAlpha(alpha_sub)
                        except Exception:
                            pass
                        c.setFont("Helvetica-Bold", 9)
                        c.drawCentredString(0, -7, subtitulo_wm)
                        c.restoreState()
                if falta_aviso:
                    c.saveState()
                    c.setFont("Helvetica-Oblique", 6.0)
                    c.setFillColor(rl_colors.HexColor("#475569"))
                    c.drawString(42.0, 14.0, aviso_txt[:145])
                    c.restoreState()
                c.save()
                buf.seek(0)
                wm_reader: Any = PdfReader(buf)
                page.merge_page(wm_reader.pages[0])
            writer.add_page(page)
        tmp_path = caminho_pdf + ".wm.tmp"
        with open(tmp_path, "wb") as f_out:
            writer.write(f_out)
        os.replace(tmp_path, caminho_pdf)
    except Exception as e:
        print(f"[AVISO MARCA D'ÁGUA] {os.path.basename(caminho_pdf)}: {e}")


def _montar_contexto_memoria_e_llm(
    telemetria_dinamica: Optional[Dict[str, Any]] = None,
    destino: str = "motor_1",
) -> Dict[str, Any]:
    contexto: Dict[str, Any] = {}
    for chave_mem in (None, "motor_biometrico_atual", "dados_tricologia", "tricologia", "telemetria_tricologia", "estado"):
        val_mem = _ler_memoria_segura(chave=chave_mem, destino=destino)
        if isinstance(val_mem, dict) and val_mem:
            for k, v in val_mem.items():
                contexto.setdefault(k, v)
    dados_mem = _ler_memoria_segura(destino=destino)
    if isinstance(dados_mem, dict):
        contexto.update(dados_mem)
    if isinstance(telemetria_dinamica, dict):
        contexto.update(telemetria_dinamica)
    for chave_analise in ("analise_gemini_recente", "analise_gemini"):
        if chave_analise in contexto and isinstance(contexto[chave_analise], str):
            contexto[chave_analise] = limpar_markdown_para_pdf(contexto[chave_analise])
    return contexto


def _anexar_evolucao_longitudinal(contexto: Dict[str, Any], titular: str, empresa: str) -> None:
    if not callable(obter_evolucao_titular):
        return
    try:
        dados_evo = obter_evolucao_titular(titular=titular, empresa=empresa)
        if isinstance(dados_evo, dict) and dados_evo.get("execucoes"):
            execucoes = dados_evo["execucoes"]
            ultimo = execucoes[-1] if isinstance(execucoes, list) else {}
            contexto["evolucao_longitudinal"] = {
                "holder": titular,
                "empresa": empresa,
                "total_execucoes": dados_evo.get("total_execucoes", len(execucoes)),
                "historico_ciclos": execucoes,
                "projecao_ciclos": ultimo.get("projecao_ciclos", {}),
                "comparativo_snapshot_anterior": ultimo.get("comparativo_snapshot_anterior"),
            }
            if isinstance(ultimo.get("projecao_ciclos"), dict):
                contexto["projecao_ciclos"] = ultimo["projecao_ciclos"]
            if isinstance(ultimo.get("comparativo_snapshot_anterior"), dict):
                contexto.setdefault("comparativo_snapshot_anterior", ultimo["comparativo_snapshot_anterior"])
    except Exception as e:
        print(f"[AVISO EVOLUÇÃO MASTER] Falha ao carregar histórico: {e}")


def _num_sistema(dados: Dict[str, Any], chaves: List[str], padrao: Optional[float] = None) -> Optional[float]:
    for sub in ("motor_biometrico_atual", "dados_tricologia", "tricologia", "telemetria_tricologia", "estado"):
        bloco = dados.get(sub)
        if isinstance(bloco, dict):
            for c in chaves:
                v = bloco.get(c)
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    return float(v)
                if isinstance(v, str) and v.strip():
                    m = re.search(r"(\d+(?:[.,]\d+)?)", v)
                    if m:
                        return float(m.group(1).replace(",", "."))
    for c in chaves:
        v = dados.get(c)
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            return float(v)
        if isinstance(v, str) and v.strip():
            m = re.search(r"(\d+(?:[.,]\d+)?)", v)
            if m:
                return float(m.group(1).replace(",", "."))
    return padrao


def _normalizar_icr_base(dados: Dict[str, Any]) -> float:
    val_num = _num_sistema(dados, ["icr", "icr_score", "indice_icr", "score_icr", "longevity", "indice_longevidade"])
    if val_num is not None:
        return round(max(0.0, min(100.0, val_num * 100.0 if 0.0 <= val_num <= 1.0 else val_num)), 1)

    texto_ref = " ".join(
        str(dados.get(k, ""))
        for k in ("secao_tricologia", "dados_tricologia_isolados", "analise_gemini_recente", "contexto_biometrico_parametrico")
    )
    m_txt = re.search(r"\bICR\b[^0-9]{0,12}(\d+(?:[.,]\d+)?)", texto_ref, flags=re.IGNORECASE)
    if m_txt:
        num = float(m_txt.group(1).replace(",", "."))
        return round(max(0.0, min(100.0, num * 100.0 if 0.0 <= num <= 1.0 else num)), 1)

    return 68.0


def _projecao_por_gap(
    score: float,
    meta: float,
    janela_curta: str,
    janela_longa: str,
    foco_curto: str,
    foco_longo: str,
    conduta_estavel: str,
) -> tuple[str, str]:
    gap = round(meta - score, 1)
    if gap <= 0.0:
        margem_extra = round(abs(gap), 1)
        return (
            "ESTAVEL",
            f"Score {score:.1f}/100 na meta ({meta:.0f}/100, margem +{margem_extra:.1f}). {conduta_estavel}",
        )

    ganho_ciclo = round(min(gap, max(1.5, gap * 0.45)), 1)
    proj_curta = round(min(99.0, score + ganho_ciclo), 1)
    proj_longa = round(min(99.0, score + min(gap, gap * 0.78)), 1)

    if gap >= 22.0:
        estado = "CONTENCAO"
        texto = (
            f"Gap {gap:.1f} pts p/ meta {meta:.0f}. Contenção ativa: {foco_curto} "
            f"(meta {janela_curta}: ~{proj_curta:.1f}/100) e {foco_longo} (meta {janela_longa}: ~{proj_longa:.1f}/100)."
        )
    else:
        estado = "ATENCAO"
        texto = (
            f"Gap {gap:.1f} pts p/ meta {meta:.0f}. Projeção {janela_curta}: ~{proj_curta:.1f}/100 "
            f"({foco_curto}); {janela_longa}: ~{proj_longa:.1f}/100 ({foco_longo})."
        )
    return estado, texto


def _enriquecer_pacote_motor_3_100x(pacote: Dict[str, Any], lang: str = "PT") -> Dict[str, Any]:
    dados = dict(pacote) if isinstance(pacote, dict) else {}
    icr = _normalizar_icr_base(dados)
    fator = round(icr / 100.0, 4)

    densidade = _num_sistema(dados, ["densidade_fios_estimada", "densidade_atual", "densidade_capilar"], 128.0) or 128.0
    miniaturizacao = _num_sistema(dados, ["miniaturizacao_pct", "miniaturizacao"], 18.5) or 18.5
    hidratacao = _num_sistema(dados, ["hydration", "hidratacao_pct", "agua_estimada"], 74.0) or 74.0
    refracao = _num_sistema(dados, ["refracao", "indice_refracao", "refletancia_pele"], 82.0) or 82.0
    ancoragem = _num_sistema(dados, ["ancoragem", "ancoragem_folicular"], 79.0) or 79.0
    estresse = _num_sistema(dados, ["fator_estresse_biologico", "estresse_biologico"], 1.18) or 1.18

    delta_snapshot = dados.get("comparativo_snapshot_anterior")
    if not isinstance(delta_snapshot, dict) or not delta_snapshot:
        delta_snapshot = {
            "status": "BASELINE_SISTEMA_ICR",
            "variacao_icr": round((icr - 65.0) * 0.25, 2),
            "variacao_densidade_pct": round((fator - 0.5) * 12.0, 1),
            "resumo": f"Sem snapshot anterior: baseline derivado de ICR {icr:.1f} e densidade {densidade:.1f} fios/cm².",
        }

    rppg_raw = dados.get("rppg") if isinstance(dados.get("rppg"), dict) else {}
    perfusao_idx = round(max(35.0, min(98.0, 42.0 + fator * 48.0 - (estresse - 1.0) * 18.0)), 1)
    rppg_seguro = {
        "status": str(rppg_raw.get("status") or "ESTIMADO_VIA_ICR"),
        "indice_perfusao_capilar": float(rppg_raw.get("indice_perfusao_capilar") or perfusao_idx),
        "frequencia_pulso_estimada_bpm": int(rppg_raw.get("frequencia_pulso_estimada_bpm") or round(64 + (1.0 - fator) * 18)),
        "estabilidade_sinal": str(rppg_raw.get("estabilidade_sinal") or ("ALTA" if icr >= 70 else "MODERADA")),
    }

    elasticidade_score = round(max(20.0, min(98.0, refracao * 0.60 + hidratacao * 0.40)), 1)
    biodisp_score = round(max(20.0, min(98.0, icr * 0.65 + hidratacao * 0.35)), 1)

    especificacoes_bg = [
        ("BG-01", "Density Folicular Ativa", "Anágena/Telógena",
         round(max(20.0, min(98.0, (densidade / 160.0) * 82.0 + (icr * 0.18) - (miniaturizacao * 0.45))), 1),
         80.0, f"Densidade {densidade:.1f} fios/cm² e miniaturização {miniaturizacao:.1f}%.",
         "M+3", "M+6", "peptídeos biomiméticos", "controle de miniaturização e retenção anágena",
         "Densidade preservada; manter protocolo de preservação anágena."),
        ("BG-02", "Microcirculação Dérmica", "Perfusão e Oxigenação",
         round(max(20.0, min(98.0, perfusao_idx * 0.85 + icr * 0.15)), 1),
         80.0, f"Perfusão {perfusao_idx:.1f} pts sob estresse {estresse:.2f}x.",
         "45d", "M+3", "estímulo vasodilatador suave", "consolidação da oxigenação papilar",
         "Perfusão estável; manter suporte circulatório periódico."),
        ("BG-03", "Barreira Cuticular & Lipídica", "Integridade da Haste",
         round(max(20.0, min(98.0, hidratacao * 0.65 + refracao * 0.35)), 1),
         80.0, f"Hidratação {hidratacao:.1f}% e refletância {refracao:.1f} pts.",
         "30d", "60d", "selamento em pH ácido", "reposição do filme lipídico cuticular",
         "Barreira íntegra; manter higienização suave e selamento."),
        ("BG-04", "Inflamação Perifolicular", "Tônus Imune Local",
         round(max(20.0, min(98.0, 88.0 - (estresse - 1.0) * 65.0 - (miniaturizacao * 0.35))), 1),
         80.0, f"Estresse {estresse:.2f}x e miniaturização {miniaturizacao:.1f}%.",
         "30d", "60d", "ativos calmantes locais", "redução da reatividade perifolicular",
         "Sem sobrecarga inflamatória; protocolo liberado."),
        ("BG-05", "Hidratação & Refletância", "Equilíbrio Hídrico",
         round(max(20.0, min(98.0, hidratacao)), 1),
         80.0, f"Hidratação atual {hidratacao:.1f}% (meta >=80.0%).",
         "30d", "60d", "reposição hídrica e proteção térmica", "estabilização da retenção e brilho",
         "Equilíbrio hídrico e brilho dentro da meta."),
        ("BG-06", "Ancoragem Bulbar", "Sustentação Estrutural",
         round(max(20.0, min(98.0, ancoragem)), 1),
         80.0, f"Ancoragem bulbar em {ancoragem:.1f}%.",
         "M+3", "M+6", "suporte à bainha radicular", "reforço de matriz perifolicular",
         "Ancoragem folicular sólida; manter suporte contínuo."),
        ("BG-07", "Estresse Oxidativo Local", "Defesa Redox",
         round(max(20.0, min(98.0, icr * 0.72 + (100.0 - estresse * 25.0) * 0.28)), 1),
         80.0, f"ICR {icr:.1f} e fator de estresse {estresse:.2f}x.",
         "30d", "60d", "antioxidantes tópicos direcionados", "elevação da defesa redox dérmica",
         "Defesa antioxidante equilibrada; manter proteção preventiva."),
        ("BG-08", "Ritmo de Crescimento (Ciclo)", "Velocidade de Reposição",
         round(max(20.0, min(98.0, icr * 0.80 + (100.0 - miniaturizacao) * 0.20)), 1),
         80.0, f"ICR {icr:.1f} e miniaturização em {miniaturizacao:.1f}%.",
         "M+3", "M+6", "estímulo de fase anágena", "sincronização do ritmo de reposição",
         "Ritmo de ciclo dentro do esperado; seguir cronograma."),
        ("BG-09", "Elasticidade & Tração do Fio", "Resistência Mecânica",
         elasticidade_score,
         80.0, f"Índice mecânico {elasticidade_score:.1f} pts (refração {refracao:.1f} / hidratação {hidratacao:.1f}%).",
         "30d", "45d", "aminoácidos e peptídeos estruturais", "ganho de resistência à tração",
         "Resistência mecânica preservada; manter proteção térmica."),
        ("BG-10", "Resposta a Ativos & Co-fatores", "Biodisponibilidade",
         biodisp_score,
         80.0, f"Biodisponibilidade {biodisp_score:.1f} pts (ICR {icr:.1f} / hidratação {hidratacao:.1f}%).",
         "30d", "M+3", "preparo de permeabilidade local", "otimização da entrega de ativos",
         "Boa receptividade folicular; manter dosagem de referência."),
    ]

    bio_gemeos_10 = []
    for codigo, nome, eixo, score, meta, motivo, j1, j2, f1, f2, cond_est in especificacoes_bg:
        estado, proj_txt = _projecao_por_gap(score, meta, j1, j2, f1, f2, cond_est)
        bio_gemeos_10.append({
            "id": codigo,
            "nome": nome,
            "eixo": eixo,
            "score": score,
            "meta": meta,
            "gap": round(max(0.0, meta - score), 1),
            "estado": estado,
            "leitura_icr": motivo,
            "impacto_plano": f"{motivo} {proj_txt}",
        })

    camadas_anatomicas = {
        "superficial": {
            "alvo": "Cutícula, filme hidrolipídico e estrato córneo do couro cabeludo",
            "leitura": f"Hidratação {hidratacao:.1f}% e refletância {refracao:.1f} pts (ICR {icr:.1f}).",
            "conduta": "Higiene equilibrada, selamento cuticular e proteção da barreira lipídica.",
        },
        "media": {
            "alvo": "Derme papilar/reticular, plexo vascular e porção média do folículo",
            "leitura": f"Perfusão {rppg_seguro['indice_perfusao_capilar']:.1f} pts e miniaturização {miniaturizacao:.1f}%.",
            "conduta": "Modulação inflamatória e estímulo trófico graduado para fase anágena.",
        },
        "profunda": {
            "alvo": "Bulbo piloso, papila dérmica e ancoragem hipodérmica",
            "leitura": f"Ancoragem {ancoragem:.1f}% calibrada por ICR {icr:.1f} ({delta_snapshot['status']}).",
            "conduta": "Reforço estrutural profundo respeitando o teto de segurança do Gatekeeper.",
        },
    }

    dose_base_ml = round(max(1.0, min(5.0, 1.5 + fator * 2.5)), 2)
    travas_dosagem = {
        "dose_referencia_ml": dose_base_ml,
        "teto_seguranca_ml": round(min(5.0, dose_base_ml * 1.25), 2),
        "piso_contencao_ml": round(max(0.5, dose_base_ml * 0.5), 2),
        "regra_ajuste": "Reduzir 30% se houver sensibilidade dérmica ou queda de ICR; nunca ultrapassar o teto.",
        "criterio_bloqueio": "Suspender aplicação intensiva se Gatekeeper estiver em VERMELHO.",
    }

    if icr >= 72.0 and rppg_seguro["estabilidade_sinal"] == "ALTA":
        estado_gk = "VERDE"
        motivo_gk = f"ICR {icr:.1f} na faixa favorável com estabilidade {rppg_seguro['estabilidade_sinal']}."
        regra_gk = "Liberado para execução integral do plano dentro das travas de dosagem."
    elif icr >= 48.0:
        estado_gk = "AMARELO"
        motivo_gk = f"ICR {icr:.1f} em zona intermediária (miniaturização {miniaturizacao:.1f}% / estresse {estresse:.2f}x)."
        regra_gk = "Liberado com cautela: aplicar doses moderadas nos eixos com gap aberto e reavaliar em 30–90 dias."
    else:
        estado_gk = "VERMELHO"
        motivo_gk = f"ICR {icr:.1f} abaixo do limiar seguro para carga plena."
        regra_gk = "Contenção ativa: bloquear estímulos agressivos e manter apenas suporte base."

    produtos_intangiveis_b2b = [
        {"produto": "Triagem Automatizada e Leitura", "modelo": "B2B / Clínicas", "escopo": "Leitura estruturada de ICR, sinais ópticos e classificação pelo Gatekeeper."},
        {"produto": "Protocolos Digitais em Camadas", "modelo": "B2B / Operação", "escopo": "Diretrizes segmentadas por camadas superficial, média e profunda com travas de dosagem."},
        {"produto": "Telemonitoramento Contínuo", "modelo": "B2B / Evolução", "escopo": "Acompanhamento longitudinal por ciclos, comparativo de snapshots e dossiês auditáveis."},
        {"produto": "Licenciamento de Inteligência", "modelo": "B2B / Governança", "escopo": "Uso licenciado do modelo analítico sob contrato/NDA sem expor o núcleo soberano."},
    ]

    dados["icr_base"] = icr
    dados["comparativo_snapshot_anterior"] = delta_snapshot
    dados["rppg"] = rppg_seguro
    dados["expansao_100x"] = {
        "versao": "100x_motor_3",
        "icr_base": icr,
        "comparativo_snapshot_anterior": delta_snapshot,
        "rppg": rppg_seguro,
        "bio_gemeos_10": bio_gemeos_10,
        "camadas_anatomicas": camadas_anatomicas,
        "travas_dosagem": travas_dosagem,
        "gatekeeper": {"estado": estado_gk, "motivo": motivo_gk, "regra": regra_gk},
        "produtos_intangiveis_b2b": produtos_intangiveis_b2b,
    }
    return _sanitizar_estrutura_recursiva(dados, lang=lang)


def _preparar_pacote_motor_3(pacote: Dict[str, Any], pasta_finais: str, lang: str = "PT") -> Dict[str, Any]:
    dados = _enriquecer_pacote_motor_3_100x(pacote, lang=lang)
    pasta_graficos = Path(pasta_finais) / "tricologia"
    pasta_graficos.mkdir(parents=True, exist_ok=True)

    try:
        from core.tricologia_ultra_avancada import anexar_graficos_tricologia as _anexar  # type: ignore
        if callable(_anexar):
            try:
                dados = _anexar(dados, pasta_saida=pasta_graficos, lang=lang)
            except TypeError:
                dados = _anexar(dados, pasta_saida=pasta_graficos)
    except Exception as e:
        print(f"[AVISO ANEXAR TRICOLOGIA] {e}")

    graficos_atuais = dados.get("graficos_tricologia") if isinstance(dados, dict) else None
    arquivos_ok = (
        isinstance(graficos_atuais, dict)
        and {"radar", "curva", "nutraceutica"}.issubset(graficos_atuais.keys())
        and all(graficos_atuais.get(k) and Path(str(graficos_atuais[k])).is_file() for k in ("radar", "curva", "nutraceutica"))
    )

    if not arquivos_ok:
        try:
            from gerar_graficos_tricologia import gerar_pacote_tricologia  # type: ignore
            try:
                caminhos = gerar_pacote_tricologia(pasta_saida=pasta_graficos, lang=lang)  # retorna radar, curva, nutraceutica e circadiano_decisao
            except TypeError:
                caminhos = gerar_pacote_tricologia(pasta_saida=pasta_graficos)
            if isinstance(dados, dict):
                dados["graficos_tricologia"] = {k: str(v) for k, v in caminhos.items()}
        except Exception as e:
            print(f"[AVISO GRÁFICOS TRICOLOGIA] {e}")
            traceback.print_exc()

    dados_retorno: dict = dados if isinstance(dados, dict) else {}
    try:
        gt = dados_retorno.get("graficos_tricologia")
        if not isinstance(gt, dict):
            gt = {}
            dados_retorno["graficos_tricologia"] = gt
        if not gt.get("circadiano_decisao"):
            img_circ = ttc_anexar_circadiano_ao_pdf(
                None,
                pasta_saida=str(pasta_graficos),
                lang=lang,
                leitura_clinica=dados_retorno,
            )
            if img_circ and Path(str(img_circ)).is_file():
                gt["circadiano_decisao"] = str(img_circ)
    except Exception as _exc_circ:
        print(f"[AVISO CIRCADIANO] {_exc_circ}")
    return dados_retorno


def _executar_motor_1(
    nome_titular_efetivo: str, company_name: str, market_segment: str,
    horizon_years: int, pacote: Dict[str, Any], idioma_limpo: str,
    pasta_finais: str, cor_marca_dagua: str = "#046A38",
) -> Optional[tuple]:
    try:
        print(f"[1/6] Compilando Inteligência Soberana C2 [{idioma_limpo}]...")
        try:
            engine_1 = C2SovereignIntelligenceEngine(  # type: ignore
                ceo_name=nome_titular_efetivo, company_name=company_name,
                market_segment=market_segment, horizon_years=_ttc_normalizar_horizonte(horizon_years),
                telemetria=pacote, lang=idioma_limpo, cor_marca_dagua=cor_marca_dagua,
            )
        except TypeError:
            engine_1 = C2SovereignIntelligenceEngine(  # type: ignore
                ceo_name=nome_titular_efetivo, company_name=company_name,
                market_segment=market_segment, horizon_years=_ttc_normalizar_horizonte(horizon_years),
                telemetria=pacote, lang=idioma_limpo,
            )
        caminho_1 = os.path.join(pasta_finais, "01_Dossie_Sovereign_Intelligence.pdf")
        if hasattr(engine_1, "gerar_pdf_defensivo_soberano"):
            try:
                engine_1.gerar_pdf_defensivo_soberano(caminho_1, lang=idioma_limpo)
            except TypeError:
                engine_1.gerar_pdf_defensivo_soberano(caminho_1)
        elif hasattr(engine_1, "gerar_dossie"):
            try:
                engine_1.gerar_dossie(caminho_1, lang=idioma_limpo)
            except TypeError:
                engine_1.gerar_dossie(caminho_1)
        return ("01_Sovereign_Intelligence", caminho_1)
    except Exception as e:
        print(f" -> Erro na execução do Motor 1: {e}")
        traceback.print_exc()
        return None


def _executar_motor_2(
    nome_titular_efetivo: str, market_segment: str, horizon_years: int,
    pacote: Dict[str, Any], idioma_limpo: str, pasta_finais: str,
    cor_marca_dagua: str = "#046A38",
) -> Optional[tuple]:
    try:
        print(f"[2/6] Compilando Super Retorno Financeiro [{idioma_limpo}]...")
        dados_m2 = dict(pacote or {})
        dados_m2.setdefault("holder", nome_titular_efetivo)
        dados_m2.setdefault("holder", nome_titular_efetivo)
        dados_m2.setdefault("market_segment", market_segment)
        dados_m2.setdefault("horizon_years", horizon_years)
        dados_m2.setdefault("lang", idioma_limpo)
        dados_m2.setdefault("cor_marca_dagua", cor_marca_dagua)
        try:
            engine_2 = C2SovereignROIEngine(  # type: ignore
                holder=nome_titular_efetivo, titular=nome_titular_efetivo,
                market_segment=market_segment, horizon_years=_ttc_normalizar_horizonte(horizon_years),
                dados_caso=dados_m2, telemetria=dados_m2, lang=idioma_limpo,
                cor_marca_dagua=cor_marca_dagua,
            )
        except TypeError:
            engine_2 = C2SovereignROIEngine(  # type: ignore
                holder=nome_titular_efetivo, market_segment=market_segment,
                dados_caso=dados_m2, lang=idioma_limpo,
            )
        caminho_2 = os.path.join(pasta_finais, "02_Super_Retorno_Financeiro.pdf")
        if hasattr(engine_2, "gerar_dossie"):
            try:
                engine_2.gerar_dossie(caminho_2, lang=idioma_limpo)
            except TypeError:
                engine_2.gerar_dossie(caminho_2)
        elif hasattr(engine_2, "gerar_pdf"):
            try:
                engine_2.gerar_pdf(caminho_2, lang=idioma_limpo)
            except TypeError:
                engine_2.gerar_pdf(caminho_2)
        return ("02_Super_Retorno_Financeiro", caminho_2)
    except Exception as e:
        print(f" -> Erro na execução do Motor 2: {e}")
        traceback.print_exc()
        return None


def _executar_motor_3(
    nome_titular_efetivo: str, company_name: str, pacote: Dict[str, Any],
    idioma_limpo: str, pasta_finais: str, cor_marca_dagua: str = "#046A38",
) -> Optional[tuple]:
    try:
        print(f"[3/6] Compilando Tricologia Ultra Avançada [{idioma_limpo}]...")
        pacote_com_graficos = _preparar_pacote_motor_3(pacote, pasta_finais, lang=idioma_limpo)
        try:
            engine_3 = C2UltraAdvancedTrichologyEngine(  # type: ignore
                ceo_name=nome_titular_efetivo, company_name=company_name,
                telemetria=pacote_com_graficos, lang=idioma_limpo,
                cor_marca_dagua=cor_marca_dagua,
            )
        except TypeError:
            engine_3 = C2UltraAdvancedTrichologyEngine(  # type: ignore
                ceo_name=nome_titular_efetivo, company_name=company_name,
                telemetria=pacote_com_graficos, lang=idioma_limpo,
            )
        caminho_3 = os.path.join(pasta_finais, "03_Dossie_Tricologia_Avancada.pdf")
        if hasattr(engine_3, "gerar_dossie"):
            try:
                engine_3.gerar_dossie(caminho_3, lang=idioma_limpo)
            except TypeError:
                engine_3.gerar_dossie(caminho_3)
        elif hasattr(engine_3, "gerar_pdf"):
            try:
                engine_3.gerar_pdf(caminho_3, lang=idioma_limpo)
            except TypeError:
                engine_3.gerar_pdf(caminho_3)
        return ("03_Tricologia_Avancada", caminho_3)
    except Exception as e:
        print(f" -> Erro na execução do Motor 3: {e}")
        traceback.print_exc()
        return None


def _executar_motor_4(
    nome_titular_efetivo: str, operador: str, pacote: Dict[str, Any],
    idioma_limpo: str, pasta_finais: str, cor_marca_dagua: str = "#046A38",
) -> Optional[tuple]:
    try:
        print(f"[4/6] Compilando Carta Internacional UHNW [{idioma_limpo}]...")
        try:
            engine_4 = CartaInternacionalEngine(  # type: ignore
                nome_cliente=nome_titular_efetivo, operador=operador,
                telemetria=pacote, lang=idioma_limpo, cor_marca_dagua=cor_marca_dagua,
            )
        except TypeError:
            engine_4 = CartaInternacionalEngine(  # type: ignore
                nome_cliente=nome_titular_efetivo, operador=operador,
                telemetria=pacote, lang=idioma_limpo,
            )
        caminho_4 = os.path.join(pasta_finais, "04_Carta_Internacional_UHNW.pdf")
        if hasattr(engine_4, "gerar_carta_apresentacao"):
            try:
                engine_4.gerar_carta_apresentacao(caminho_salvamento=caminho_4, lang=idioma_limpo)
            except TypeError:
                engine_4.gerar_carta_apresentacao(caminho_salvamento=caminho_4)
        elif hasattr(engine_4, "gerar_dossie"):
            try:
                engine_4.gerar_dossie(caminho_4, lang=idioma_limpo)
            except TypeError:
                engine_4.gerar_dossie(caminho_4)
        return ("04_Carta_UHNW", caminho_4)
    except Exception as e:
        print(f" -> Erro na execução do Motor 4: {e}")
        traceback.print_exc()
        return None


def _executar_motor_5(
    nome_titular_efetivo: str, company_name: str, market_segment: str,
    horizon_years: int, operador: str, pacote: Dict[str, Any],
    idioma_limpo: str, pasta_finais: str, cor_marca_dagua: str = "#046A38",
) -> Optional[tuple]:
    try:
        print(f"[5/6] Compilando Modelagem Computacional & Valuación Mônaco [{idioma_limpo}]...")
        try:
            engine_5 = C2MonacoModelingEngine(  # type: ignore
                ceo_name=nome_titular_efetivo, company_name=company_name,
                market_segment=market_segment, horizon_years=_ttc_normalizar_horizonte(horizon_years),
                operador=operador, telemetria=pacote, lang=idioma_limpo,
                cor_marca_dagua=cor_marca_dagua,
            )
        except TypeError:
            engine_5 = C2MonacoModelingEngine(  # type: ignore
                ceo_name=nome_titular_efetivo, company_name=company_name,
                market_segment=market_segment, horizon_years=_ttc_normalizar_horizonte(horizon_years),
                operador=operador, telemetria=pacote, lang=idioma_limpo,
            )
        caminho_5 = os.path.join(pasta_finais, "05_Dossie_Modelagem_Computacional.pdf")
        if hasattr(engine_5, "gerar_dossie_modelagem"):
            try:
                engine_5.gerar_dossie_modelagem(caminho_5, lang=idioma_limpo)
            except TypeError:
                engine_5.gerar_dossie_modelagem(caminho_5)
        elif hasattr(engine_5, "gerar_dossie"):
            try:
                engine_5.gerar_dossie(caminho_5, lang=idioma_limpo)
            except TypeError:
                engine_5.gerar_dossie(caminho_5)
        return ("05_Modelagem_Computacional", caminho_5)
    except Exception as e:
        print(f" -> Erro na execução do Motor 5: {e}")
        traceback.print_exc()
        return None


def _executar_motor_6(
    licenciado_alvo: str, pacote: Dict[str, Any], idioma_limpo: str,
    pasta_finais: str, cor_marca_dagua: str = "#046A38",
) -> Optional[tuple]:
    try:
        print(f"[6/6] Compilando Contrato de Licenciamento Global [{idioma_limpo}]...")
        try:
            engine_contrato = C2GlobalContractEngine(  # type: ignore
                licenciado_nome=licenciado_alvo, pais_destino="MC",
                plano_escolhido="Monaco_Supremacy", lang=idioma_limpo,
                telemetria=pacote, cor_marca_dagua=cor_marca_dagua,
            )
        except TypeError:
            engine_contrato = C2GlobalContractEngine(  # type: ignore
                licenciado_nome=licenciado_alvo, pais_destino="MC",
                plano_escolhido="Monaco_Supremacy", lang=idioma_limpo,
                telemetria=pacote,
            )
        caminho_contrato = os.path.join(pasta_finais, "06_Contrato_Licenciamento_Global.pdf")
        if hasattr(engine_contrato, "gerar_pdf"):
            try:
                engine_contrato.gerar_pdf(caminho_contrato, lang=idioma_limpo)
            except TypeError:
                engine_contrato.gerar_pdf(caminho_contrato)
        elif hasattr(engine_contrato, "gerar_contrato"):
            try:
                engine_contrato.gerar_contrato(caminho_contrato, lang=idioma_limpo)
            except TypeError:
                engine_contrato.gerar_contrato(caminho_contrato)
        return ("06_Contrato_Licenciamento_Global", caminho_contrato)
    except Exception as e:
        print(f" -> Erro na execução do Contrato Global: {e}")
        traceback.print_exc()
        return None


def compilar_dossies_master(
    ceo_name: Optional[str] = None,
    company_name: str = "Thierry Technology Concept Global",
    market_segment: str = "Tecnologia e Inovação",
    horizon_years: int = 10,
    operador: str = "THIERRY (TCC SOBERANO)",
    telemetria_dinamica: Optional[Dict[str, Any]] = None,
    lang: str = "PT",
    cor_marca_dagua: str = "#046A38",
    force_rebuild: bool = False,
) -> Dict[str, str]:
    idioma_limpo = str(lang).upper() if lang and isinstance(lang, str) else "PT"
    if idioma_limpo not in ("PT", "EN"):
        idioma_limpo = "PT"

    session_data: Dict[str, Any] = _montar_contexto_memoria_e_llm(telemetria_dinamica, destino="motor_1")
    session_data = _sanitizar_estrutura_recursiva(session_data, lang=idioma_limpo)
    cor_wm = str(
        cor_marca_dagua
        or session_data.get("cor_marca_dagua")
        or _ler_memoria_segura(chave="cor_marca_dagua", destino="motor_1")
        or "#046A38"
    ).strip()

    nome_titular_efetivo: str = (
        str(ceo_name or "")
        or str(session_data.get("nome_cliente") or "")
        or str(session_data.get("nome") or "")
        or str(session_data.get("holder") or _ler_memoria_segura(chave="holder", destino="motor_1") or "")
        or "CLIENTE UHNW"
    )
    _anexar_evolucao_longitudinal(session_data, titular=nome_titular_efetivo, empresa=company_name)

    pasta_finais = os.path.join(ROOT_DIR, "pdfs_finais")
    os.makedirs(pasta_finais, exist_ok=True)
    licenciado_alvo = str(session_data.get("licenciado_nome") or nome_titular_efetivo)

    assinatura = _calcular_assinatura_cache({
        "lang": idioma_limpo,
        "holder": nome_titular_efetivo,
        "company_name": company_name,
        "market_segment": market_segment,
        "horizon_years": horizon_years,
        "operador": operador,
        "cor_wm": cor_wm,
        "licenciado_alvo": licenciado_alvo,
        "motores_status": MOTORES_STATUS,
        "session_data": session_data,
    })

    if not force_rebuild:
        cached_mem = _CACHE_COMPILACAO.get(assinatura)
        if cached_mem and _arquivos_existem_e_validos(cached_mem):
            return dict(cached_mem)
        manifesto = _carregar_manifesto_cache(pasta_finais)
        arq_man = manifesto.get("arquivos") if manifesto.get("assinatura") == assinatura else None
        if isinstance(arq_man, dict) and _arquivos_existem_e_validos(arq_man):
            _CACHE_COMPILACAO[assinatura] = dict(arq_man)
            return dict(arq_man)

    pacotes_motor = _montar_pacotes_por_motor(session_data, lang=idioma_limpo)
    timestamp_autentico = datetime.datetime.now().strftime("%d/%m/%Y às %H:%M:%S")
    resultados_geracao: Dict[str, str] = {}
    tarefas = []
    max_workers = min(4, max(1, os.cpu_count() or 2))

    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        if "OK" in MOTORES_STATUS.get("Motor 1", ""):
            tarefas.append(pool.submit(_executar_motor_1, nome_titular_efetivo, company_name, market_segment, horizon_years, pacotes_motor["motor_1"], idioma_limpo, pasta_finais, cor_wm))
        if "OK" in MOTORES_STATUS.get("Motor 2", ""):
            tarefas.append(pool.submit(_executar_motor_2, nome_titular_efetivo, market_segment, horizon_years, pacotes_motor["motor_2"], idioma_limpo, pasta_finais, cor_wm))
        if "OK" in MOTORES_STATUS.get("Motor 3", ""):
            tarefas.append(pool.submit(_executar_motor_3, nome_titular_efetivo, company_name, pacotes_motor["motor_3"], idioma_limpo, pasta_finais, cor_wm))
        if "OK" in MOTORES_STATUS.get("Motor 4", ""):
            tarefas.append(pool.submit(_executar_motor_4, nome_titular_efetivo, operador, pacotes_motor["motor_4"], idioma_limpo, pasta_finais, cor_wm))
        if "OK" in MOTORES_STATUS.get("Motor 5", ""):
            tarefas.append(pool.submit(_executar_motor_5, nome_titular_efetivo, company_name, market_segment, horizon_years, operador, pacotes_motor["motor_5"], idioma_limpo, pasta_finais, cor_wm))
        if "OK" in MOTORES_STATUS.get("Motor 6", ""):
            tarefas.append(pool.submit(_executar_motor_6, licenciado_alvo, pacotes_motor["motor_6"], idioma_limpo, pasta_finais, cor_wm))

        for futuro in as_completed(tarefas):
            item = futuro.result()
            if item:
                chave_res, caminho_res = item
                _garantir_marca_agua_integral(caminho_res, cor_marca_dagua=cor_wm, lang=idioma_limpo)
                resultados_geracao[chave_res] = caminho_res

    try:
        if hasattr(memoria, "salvar_dados"):
            memoria.salvar_dados("ultimo_dossie_gerado", {
                "holder": nome_titular_efetivo,
                "idioma": idioma_limpo,
                "emitido_em": timestamp_autentico,
                "arquivos": resultados_geracao,
            })
    except Exception:
        pass

    if idioma_limpo == "EN":
        try:
            from core.copias_en_dossies import gerar_copias_en_pdfs
            try:
                copias_en = gerar_copias_en_pdfs(resultados_geracao, lang=idioma_limpo)
            except TypeError:
                copias_en = gerar_copias_en_pdfs(resultados_geracao)
            if copias_en:
                resultados_geracao.update(copias_en)
                for caminho_en in copias_en.values():
                    _garantir_marca_agua_integral(caminho_en, cor_marca_dagua=cor_wm, lang=idioma_limpo)
        except Exception as e_copias:
            print(f"[AVISO CÓPIAS EN] {e_copias}")

    if _arquivos_existem_e_validos(resultados_geracao):
        _CACHE_COMPILACAO[assinatura] = dict(resultados_geracao)
        _salvar_manifesto_cache(pasta_finais, assinatura, resultados_geracao)

    return resultados_geracao


def compilar_dossies_bilingue(
    ceo_name: Optional[str] = None,
    company_name: str = "Thierry Technology Concept Global",
    market_segment: str = "Tecnologia e Inovação",
    horizon_years: int = 10,
    operador: str = "THIERRY (TCC SOBERANO)",
    telemetria_dinamica: Optional[Dict[str, Any]] = None,
    cor_marca_dagua: str = "#046A38",
) -> Dict[str, Dict[str, str]]:
    return {
        "PT": compilar_dossies_master(
            ceo_name=ceo_name, company_name=company_name,
            market_segment=market_segment, horizon_years=_ttc_normalizar_horizonte(horizon_years),
            operador=operador, telemetria_dinamica=telemetria_dinamica,
            lang="PT", cor_marca_dagua=cor_marca_dagua,
        ),
        "EN": compilar_dossies_master(
            ceo_name=ceo_name, company_name=company_name,
            market_segment=market_segment, horizon_years=_ttc_normalizar_horizonte(horizon_years),
            operador=operador, telemetria_dinamica=telemetria_dinamica,
            lang="EN", cor_marca_dagua=cor_marca_dagua,
        ),
    }


def _montar_contexto_biometrico_seguro() -> str:
    for mod_name in ("contexto_biometrico", "core.contexto_biometrico"):
        try:
            mod = __import__(mod_name, fromlist=["montar_contexto_biometrico"])
            fn = getattr(mod, "montar_contexto_biometrico", None)
            if callable(fn):
                return _sanitizar_sem_herpes(str(fn(memoria)))
        except Exception:
            continue

    dados_motor: Any = _ler_memoria_segura(chave="motor_biometrico_atual", destino="motor_1")
    if not isinstance(dados_motor, dict) or not dados_motor:
        raise ValueError("Motor biométrico sem frame válido processado em memória.")

    phi = float(dados_motor.get("phi_global") or 0.0)
    proj = dados_motor.get("projecoes_anos") if isinstance(dados_motor.get("projecoes_anos"), dict) else {}
    p5 = proj.get("5_anos") if isinstance(proj.get("5_anos"), dict) else {}
    p10 = proj.get("10_anos") if isinstance(proj.get("10_anos"), dict) else {}
    p15 = proj.get("15_anos") if isinstance(proj.get("15_anos"), dict) else {}

    return f"""
DADOS DO MOTOR BIOMÉTRICO (MODELO PARAMÉTRICO):
- Proporção Áurea Global (Phi): {phi:.3f}
- Refletância: {float(dados_motor.get("refletancia_pele") or 0.0):.1f}%
- Água Estimada: {float(dados_motor.get("agua_estimada") or 0.0):.1f}% | Reposição Sugerida: {int(float(dados_motor.get("agua_necessaria_ml") or 0))} mL
- 5 Anos: Queda {float(p5.get("dist_descolamento_mm") or 0.0):.2f} mm | Grau Envelhecimento: {float(p5.get("grau_envelhecimento") or 0.0):.1f}/10
- 10 Anos: Queda {float(p10.get("dist_descolamento_mm") or 0.0):.2f} mm | Grau Envelhecimento: {float(p10.get("grau_envelhecimento") or 0.0):.1f}/10
- 15 Anos: Queda {float(p15.get("dist_descolamento_mm") or 0.0):.2f} mm | Grau Envelhecimento: {float(p15.get("grau_envelhecimento") or 0.0):.1f}/10
""".strip()


def compilar_dossies_com_biometria_e_json(
    chamar_llm: Optional[Callable[[str], str]] = None,
    ceo_name: Optional[str] = None,
    company_name: str = "Thierry Technology Concept Global",
    market_segment: str = "Tecnologia e Inovação",
    horizon_years: int = 10,
    operador: str = "THIERRY (TCC SOBERANO)",
    lang: str = "PT",
    telemetria_dinamica: Optional[Dict[str, Any]] = None,
    cor_marca_dagua: str = "#046A38",
) -> Dict[str, Any]:
    idioma_limpo = str(lang).upper() if lang and isinstance(lang, str) else "PT"
    if idioma_limpo not in ("PT", "EN"):
        idioma_limpo = "PT"

    try:
        contexto_bio: Optional[str] = _montar_contexto_biometrico_seguro()
    except Exception as e_bio:
        contexto_bio = None
        print(f"[AVISO BIOMETRIA MASTER] Sem frame em memória no momento: {e_bio}")

    telemetria_extra: Dict[str, Any] = {}
    if isinstance(telemetria_dinamica, dict):
        telemetria_extra.update(telemetria_dinamica)
    if contexto_bio:
        telemetria_extra["contexto_biometrico_parametrico"] = contexto_bio

    secoes_json: Optional[Dict[str, Any]] = None
    for mod_name in ("orquestrador_json", "core.orquestrador_json"):
        try:
            mod_json: Any = __import__(mod_name, fromlist=["gerar_secoes_dossie", "gerar_secoes_dossie_json"])
            fn_secoes: Any = getattr(mod_json, "gerar_secoes_dossie", None)
            if callable(chamar_llm) and callable(fn_secoes):
                try:
                    raw_secoes: Any = fn_secoes(memoria, chamar_llm=chamar_llm, lang=idioma_limpo)
                except TypeError:
                    raw_secoes = fn_secoes(memoria, chamar_llm=chamar_llm)
                if isinstance(raw_secoes, dict):
                    secoes_json = raw_secoes
                break
            fn_json: Any = getattr(mod_json, "gerar_secoes_dossie_json", None)
            if callable(fn_json):
                res_json: Any
                res_json, _ = fn_json(lang=idioma_limpo)
                if isinstance(res_json, dict):
                    secoes_json = res_json
                break
        except Exception as e_json:
            print(f"[AVISO JSON MASTER ({mod_name})] {e_json}")

    if isinstance(secoes_json, dict) and secoes_json:
        secoes_limpas = {
            k: limpar_markdown_para_pdf(v) if isinstance(v, str) else v
            for k, v in secoes_json.items()
        }
        secoes_json = secoes_limpas
        telemetria_extra["secoes_dossie_json"] = secoes_limpas
        telemetria_extra["secoes_json"] = secoes_limpas
        telemetria_extra.update(secoes_limpas)

    pdfs = compilar_dossies_master(
        ceo_name=ceo_name, company_name=company_name,
        market_segment=market_segment, horizon_years=_ttc_normalizar_horizonte(horizon_years),
        operador=operador,
        telemetria_dinamica=telemetria_extra if telemetria_extra else None,
        lang=idioma_limpo, cor_marca_dagua=cor_marca_dagua,
    )

    return {"pdfs": pdfs, "secoes_json": secoes_json, "contexto_biometrico": contexto_bio}


if __name__ == "__main__":
    compilar_dossies_master(lang="PT", force_rebuild=True)

# === TTC_CONEXAO_GERADOR_MASTER_GRAFICOS ===
def _ttc_garantir_graficos_master(pasta_saida=None, lang='PT', leitura=None):
    try:
        from gerar_graficos_tricologia import gerar_pacote_tricologia
        destino = pasta_saida or 'pdfs_finais/tricologia'
        return gerar_pacote_tricologia(destino, lang=lang, leitura_clinica=leitura)
    except Exception:
        return {}
# === TTC_CONEXAO_GERADOR_MASTER_GRAFICOS_FIM ===
# === TTC_ANEXO_CIRCADIANO_DOSSIE_MASTER ===
def ttc_anexar_circadiano_ao_pdf(
    destino_story_ou_html=None,
    pasta_saida="pdfs_finais/tricologia",
    lang="PT",
    leitura_clinica=None,
    largura_util=460,
):
    """
    Gera trico_circadiano_decisao.png (incluindo tom de voz, velocidade,
    sistema límbico, parassimpático, dias de ápice/decisão, fala do médico
    e lado prioritário) e anexa em uma lista ReportLab (story) ou string HTML.
    """
    try:
        raiz_proj = Path(__file__).resolve().parent
        if raiz_proj.name.lower() == "core":
            raiz_proj = raiz_proj.parent

        pasta = Path(pasta_saida)
        if not pasta.is_absolute():
            pasta = (raiz_proj / pasta).resolve()
        pasta.mkdir(parents=True, exist_ok=True)

        img_path = pasta / "trico_circadiano_decisao.png"
        fn_gerar = globals().get("gerar_pacote_tricologia") or _ttc_importar_pacote_tricologia()
        if callable(fn_gerar):
            res = fn_gerar(pasta, lang=lang, leitura_clinica=leitura_clinica)
            if isinstance(res, dict) and res.get("circadiano_decisao"):
                cand = Path(res["circadiano_decisao"])
                if cand.exists():
                    img_path = cand

        if not img_path.exists():
            return destino_story_ou_html

        is_en = str(lang or "PT").strip().upper().startswith("EN")
        titulo = (
            "CIRCADIAN REGENERATION, AUTONOMIC & DECISION WINDOW"
            if is_en
            else "CICLO CIRCADIANO, SISTEMA AUTÔNOMO E JANELA DE DECISÃO"
        )

        if isinstance(destino_story_ou_html, list):
            try:
                from reportlab.lib.styles import getSampleStyleSheet
                from reportlab.lib.utils import ImageReader
                from reportlab.platypus import Image as RLImage, PageBreak, Paragraph, Spacer

                estilos = getSampleStyleSheet()
                destino_story_ou_html.append(PageBreak())
                destino_story_ou_html.append(Paragraph(f"<b>{titulo}</b>", estilos["Heading3"]))
                destino_story_ou_html.append(Spacer(1, 6))

                img_reader = ImageReader(str(img_path))
                img_w, img_h = img_reader.getSize()
                max_w = float(largura_util)
                max_h = max_w * 0.62
                escala = min(max_w / max(img_w, 1), max_h / max(img_h, 1), 1.0)
                larg_final = max(img_w * escala, 1.0)
                alt_final = max(img_h * escala, 1.0)

                img_rl = RLImage(str(img_path), width=larg_final, height=alt_final)
                destino_story_ou_html.append(img_rl)
            except Exception as exc_rl:
                print(f"[AVISO] Falha ao anexar circadiano no ReportLab: {exc_rl}")
            return destino_story_ou_html

        if isinstance(destino_story_ou_html, str):
            uri = img_path.resolve().as_uri()
            folha_html = (
                '<div style="page-break-before: always; break-before: page; padding: 12px 0;">'
                f'<h3 style="margin: 0 0 6px 0; font-size: 13px; color: #0F172A;">{titulo}</h3>'
                f'<img src="{uri}" style="width: 100%; max-height: 220mm; object-fit: contain; border: 1px solid #E2E8F0;" />'
                "</div>"
            )
            return destino_story_ou_html + folha_html

        return str(img_path)
    except Exception as exc:
        print(f"[AVISO] Falha geral em ttc_anexar_circadiano_ao_pdf: {exc}")
        return destino_story_ou_html
# === TTC_ANEXO_CIRCADIANO_DOSSIE_MASTER_FIM ===

