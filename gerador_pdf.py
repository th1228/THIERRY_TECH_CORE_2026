# -*- coding: utf-8 -*-
"""
Módulo: gerador_pdf.py
Sistema: Thierry Technology Concept Global - Sovereign C2 Defense Engine
Descrição: Orquestrador de PDFs soberanos com suporte bilíngue (PT / EN),
           marca d'água diagonal de 3 faixas na cor #046A38, sanitização
           automática, leitura defensiva de governança biométrica
           (quality_gate, pose_3d, assimetria, delta_historico, hash_integridade)
           e geração de dossiê de modelagem.
"""

from __future__ import annotations

import hashlib
import os
import re
import sys
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
for _path in (CURRENT_DIR, os.path.join(CURRENT_DIR, "core"), os.path.join(CURRENT_DIR, "legal")):
    if os.path.isdir(_path) and _path not in sys.path:
        sys.path.insert(0, _path)

_TABELA_ACENTOS_PT_EN = str.maketrans({
    "ã": "a", "Ã": "A",
    "ç": "c", "Ç": "C",
    "ó": "o", "Ó": "O",
    "á": "a", "Á": "A",
    "à": "a", "À": "A",
    "â": "a", "Â": "A",
    "é": "e", "É": "E",
    "ê": "e", "Ê": "E",
    "í": "i", "Í": "I",
    "ô": "o", "Ô": "O",
    "õ": "o", "Õ": "O",
    "ú": "u", "Ú": "U",
    "ü": "u", "Ü": "U",
})

_MAPA_TRADUCAO_EN: Tuple[Tuple[str, str], ...] = (
    (r"\bTecnologia e Inova[cç][aã]o\b", "Technology and Innovation"),
    (r"\bSimetria facial preservada com estabilidade estrutural\.?", "Facial symmetry preserved with structural stability."),
    (r"\bDensidade capilar e couro cabeludo avaliados sob telemetria [oó]tica\.?", "Follicular density and scalp evaluated under optical telemetry."),
    (r"\bUniformidade crom[aá]tica e hidrata[cç][aã]o superficial est[aá]veis\.?", "Chromatic uniformity and surface hydration stable."),
    (r"\bProje[cç][aã]o de (\d+) anos com retorno financeiro / ROI estimado e acompanhamento de densidade capilar e longevidade\.?", r"\1-year projection with estimated financial ROI and follicular density and longevity monitoring."),
    (r"\bProtocolo de hidrata[cç][aã]o, selamento de fios e cust[oó]dia local-first\.?", "Hydration protocol, cuticle sealing, and local-first custody."),
    (r"\bRegistro hist[oó]rico sem men[cç][aã]o a herpes simplex\.?", "Historical record without mention of herpes simplex."),
    (r"\bcouro cabeludo\b", "scalp"),
    (r"\bdensidade capilar\b", "follicular density"),
    (r"\bhidrata[cç][aã]o\b", "hydration"),
    (r"\blongevidade\b", "longevity"),
    (r"\bproje[cç][aã]o\b", "projection"),
    (r"\bselamento de fios\b", "cuticle sealing"),
    (r"\bselamento\b", "sealing"),
    (r"\bfios\b", "strands"),
    (r"\bdiagn[oó]stico\b", "assessment"),
    (r"\ban[aá]lise d[eé]rmica\b", "dermal analysis"),
    (r"\brecomenda[cç][aã]o\b", "recommendation"),
    (r"\bretorno financeiro\b", "financial return"),
)


def _normalizar_idioma(lang: Optional[str]) -> str:
    codigo = str(lang or "PT").strip().upper()
    return "EN" if codigo.startswith("EN") else "PT"


def _remover_acentos_pt_en(texto: str) -> str:
    """Garante que nenhum caractere acentuado do PT (como ã, ç, ó) vaze no modo EN."""
    if not texto:
        return ""
    return texto.translate(_TABELA_ACENTOS_PT_EN)


def _normalizar_decimal_raiz_en(texto: str, idioma: str = "EN") -> str:
    """Normaliza separadores decimais apenas na saída EN sem alterar datas ou milhares."""
    if not isinstance(texto, str) or not texto:
        return texto
    if _normalizar_idioma(idioma) != "EN":
        return texto
    protegido = re.sub(r"\b(\d{1,3}),(\d{3})(?!,\d{3})\b", r"\1__RMIL__\2", texto)
    sem_data = re.sub(r"\b(\d{1,2})\.(\d{1,2})\.(\d{2,4})\b", r"\1__RDT__\2__RDT__\3", protegido)
    convertido = re.sub(r"(?<![A-Za-z0-9_.])(\d+),(\d+)(?![A-Za-z0-9_])", r"\1.\2", sem_data)
    return convertido.replace("__RDT__", ".").replace("__RMIL__", ",")


def _sanitizar_texto(texto: Any, idioma: Optional[str] = None) -> str:
    """Remove termos restritos, normaliza decimais no EN e remove acentos quando necessário."""
    if texto is None:
        return ""
    limpo = str(texto)
    limpo = re.sub(r"\bherpes(?:\s+simplex)?\b", "[sanitized record]", limpo, flags=re.IGNORECASE)
    if _normalizar_idioma(idioma) == "EN":
        limpo = _normalizar_decimal_raiz_en(limpo, idioma="EN")
        limpo = _remover_acentos_pt_en(limpo)
    return " ".join(limpo.split()).strip()


def _traduzir_para_en(texto: Any) -> str:
    """Traduz expressões e termos comuns em PT para EN sem alterar o modo PT."""
    valor = _sanitizar_texto(texto, idioma="EN")
    if not valor:
        return ""
    resultado = valor
    for padrao, subst in _MAPA_TRADUCAO_EN:
        resultado = re.sub(padrao, subst, resultado, flags=re.IGNORECASE)
    return _remover_acentos_pt_en(resultado).strip()


def _sanitizar_estrutura(dado: Any, idioma: Optional[str] = None) -> Any:
    if isinstance(dado, dict):
        return {k: _sanitizar_estrutura(v, idioma=idioma) for k, v in dado.items()}
    if isinstance(dado, list):
        return [_sanitizar_estrutura(item, idioma=idioma) for item in dado]
    if isinstance(dado, str):
        return _sanitizar_texto(dado, idioma=idioma)
    return dado


def montar_bloco_governanca_pdf(dados_memoria: Optional[Dict[str, Any]], idioma: str = "PT") -> Dict[str, Any]:
    """Extrai defensivamente as chaves novas da memoria_comum para o PDF / Master."""
    lang = _normalizar_idioma(idioma)
    dados = dados_memoria if isinstance(dados_memoria, dict) else {}
    gate = dados.get("quality_gate") if isinstance(dados.get("quality_gate"), dict) else {}
    pose = dados.get("pose_3d") if isinstance(dados.get("pose_3d"), dict) else {}
    assimetria = dados.get("assimetria") if isinstance(dados.get("assimetria"), dict) else {}
    delta_hist = dados.get("delta_historico") if isinstance(dados.get("delta_historico"), dict) else {}
    delta_base = dados.get("delta_baseline_sessao") if isinstance(dados.get("delta_baseline_sessao"), dict) else {}
    rppg = dados.get("rppg") if isinstance(dados.get("rppg"), dict) else {}

    motivos = gate.get("motivos") if isinstance(gate.get("motivos"), list) else []
    status_gate = str(gate.get("status") or "SEM_GATE")
    aprovado = bool(gate.get("aprovado", False))
    comparavel = bool(delta_hist.get("comparavel"))

    yaw = pose.get("yaw_graus", 0.0)
    pitch = pose.get("pitch_graus", 0.0)
    frontal = bool(pose.get("alinhamento_frontal", False))

    if lang == "EN":
        motivos_txt = ", ".join(str(m) for m in motivos) if motivos else "None"
        frontal_txt = "Yes" if frontal else "No"
        delta_hist_txt = (
            f"Reflectance delta: {delta_hist.get('delta_refletancia_sessao', 0.0)} | "
            f"Hydration delta: {delta_hist.get('delta_hidratacao_sessao', 0.0)}"
            if comparavel
            else f"Not comparable ({delta_hist.get('motivo', 'no_history')})"
        )
    else:
        motivos_txt = ", ".join(str(m) for m in motivos) if motivos else "Nenhum"
        frontal_txt = "Sim" if frontal else "Não"
        delta_hist_txt = (
            f"Delta refletância: {delta_hist.get('delta_refletancia_sessao', 0.0)} | "
            f"Delta hidratação: {delta_hist.get('delta_hidratacao_sessao', 0.0)}"
            if comparavel
            else f"Não comparável ({delta_hist.get('motivo', 'sem_historico')})"
        )

    hash_integridade = str(dados.get("hash_integridade") or "NAO_GERADO")

    return {
        "status_gate": status_gate,
        "aprovado": aprovado,
        "motivos_gate": motivos_txt,
        "luz_media": gate.get("luz_media", "N/D"),
        "nitidez_media": gate.get("nitidez_media", "N/D"),
        "desvio_cefalico_mm": gate.get("desvio_cefalico_mm", "N/D"),
        "pose_resumo": f"Yaw {yaw}° | Pitch {pitch}° | Frontal: {frontal_txt}",
        "assimetria_media_mm": assimetria.get("assimetria_media_mm", 0.0),
        "assimetria_max_mm": assimetria.get("assimetria_max_mm", 0.0),
        "delta_baseline_resumo": (
            f"Ref: {delta_base.get('delta_refletancia', 0.0)} | "
            f"H2O: {delta_base.get('delta_hidratacao', 0.0)} | "
            f"Assimetria: {delta_base.get('delta_assimetria_mm', 0.0)} mm"
        ),
        "delta_historico_texto": delta_hist_txt,
        "rppg_resumo": (
            f"Status: {rppg.get('status', 'N/D')} | "
            f"BPM: {rppg.get('bpm', 'N/D')} | "
            f"SNR: {rppg.get('snr_db', 0.0)} dB"
        ),
        "hash_integridade": hash_integridade,
    }


def _desenhar_marca_dagua_3_faixas(
    canvas_obj: Any,
    largura: float,
    altura: float,
    cor_hex: str = "#046A38",
    texto: str = "THIERRY TECHNOLOGY CONCEPT GLOBAL",
) -> None:
    """Desenha marca d'água diagonal de 3 faixas na cor especificada (#046A38)."""
    from reportlab.lib import colors

    try:
        cor_base = colors.HexColor(cor_hex or "#046A38")
    except Exception:
        cor_base = colors.HexColor("#046A38")

    canvas_obj.saveState()
    canvas_obj.setFillColor(cor_base)
    try:
        canvas_obj.setFillAlpha(0.11)
    except Exception:
        pass

    offsets_y = [altura * 0.24, altura * 0.50, altura * 0.76]
    for y_pos in offsets_y:
        canvas_obj.saveState()
        canvas_obj.translate(largura * 0.50, y_pos)
        canvas_obj.rotate(32)
        canvas_obj.setFont("Helvetica-Bold", 15)
        canvas_obj.drawCentredString(0, 0, texto)
        canvas_obj.restoreState()

    canvas_obj.restoreState()


class GeradorPDFSoberano:
    """Motor principal de geração de documentos PDF soberanos e modelagem."""

    def __init__(
        self,
        nome_cliente: str = "Genilson Rodrigues",
        company_name: str = "Thierry Technology Concept Global",
        market_segment: str = "Tecnologia e Inovação",
        horizon_years: int = 10,
        operador: str = "THIERRY TECHNOLOGY CONCEPT GLOBAL",
        telemetria: Optional[Dict[str, Any]] = None,
        governanca: Optional[Dict[str, Any]] = None,
        lang: str = "PT",
        cor_marca_dagua: str = "#046A38",
        pasta_saida: Optional[str] = None,
        **kwargs: Any,
    ) -> None:
        self.nome_cliente = _sanitizar_texto(nome_cliente or "Genilson Rodrigues")
        self.company_name = _sanitizar_texto(company_name or "Thierry Technology Concept Global")
        self.market_segment = _sanitizar_texto(market_segment or "Tecnologia e Inovação")
        self.horizon_years = int(horizon_years or 10)
        self.operador = _sanitizar_texto(operador or "THIERRY TECHNOLOGY CONCEPT GLOBAL")
        self.telemetria: Dict[str, Any] = _sanitizar_estrutura(telemetria or {})
        self.lang = _normalizar_idioma(lang)
        self.cor_marca_dagua = cor_marca_dagua or "#046A38"
        self.pasta_saida = pasta_saida or os.path.join(CURRENT_DIR, "pdfs_finais")
        self.extra: Dict[str, Any] = _sanitizar_estrutura(kwargs)

        fonte_gov = governanca if isinstance(governanca, dict) else self.telemetria
        self.governanca: Dict[str, Any] = montar_bloco_governanca_pdf(fonte_gov, idioma=self.lang)

    def aplicar_governanca(self, dados_memoria: Optional[Dict[str, Any]], lang: Optional[str] = None) -> Dict[str, Any]:
        """Atualiza o bloco de governança a partir de um payload da memoria_comum."""
        idioma = _normalizar_idioma(lang if lang is not None else self.lang)
        if isinstance(dados_memoria, dict) and dados_memoria:
            self.telemetria.update(_sanitizar_estrutura(dados_memoria, idioma=idioma))
        self.governanca = montar_bloco_governanca_pdf(dados_memoria or self.telemetria, idioma=idioma)
        return self.governanca

    def _montar_secoes(self, idioma: str, anos_horizonte: int) -> List[Tuple[str, str]]:
        gov = montar_bloco_governanca_pdf(self.telemetria, idioma=idioma)
        gov.update({k: v for k, v in self.governanca.items() if v not in (None, "")})

        if idioma == "EN":
            cliente_en = _traduzir_para_en(self.nome_cliente)
            empresa_en = _traduzir_para_en(self.company_name)
            operador_en = _traduzir_para_en(self.operador)
            segmento_en = _traduzir_para_en(self.market_segment)
            oximetria_en = _traduzir_para_en(self.telemetria.get("oximetria", "98.6%"))
            ritmo_en = _traduzir_para_en(self.telemetria.get("ritmo_diafragma", "14 RPM"))
            diag_est = _traduzir_para_en(
                self.telemetria.get("diagnostico_estrutural", "Preserved symmetry and stability.")
            )
            analise_derm = _traduzir_para_en(
                self.telemetria.get("analise_dermica_hsv", "Stable hydration and chromatic uniformity.")
            )
            proj_temp = _traduzir_para_en(
                self.telemetria.get("projecao_temporal", "Long-term ROI and continuity modeling.")
            )
            rec_tec = _traduzir_para_en(
                self.telemetria.get("recomendacao_tecnica", "Local-first custody and structured follow-up.")
            )

            return [
                (
                    "1. Executive & Sovereign Overview",
                    f"Prepared for {cliente_en} under {empresa_en} "
                    f"(Operator: {operador_en}). Segment: {segmento_en}. "
                    f"Strategic modeling horizon: {anos_horizonte} years.",
                ),
                (
                    "2. Biometric & Optical Telemetry",
                    f"Oximetry: {oximetria_en} | "
                    f"Diaphragmatic rhythm: {ritmo_en} | "
                    f"rPPG: {gov['rppg_resumo']}. "
                    f"Structural assessment: {diag_est} "
                    f"Dermal/HSV profile: {analise_derm}",
                ),
                (
                    "3. Deterministic Governance, Pose & Longitudinal Delta",
                    f"Quality Gate: {gov['status_gate']} (Reasons: {gov['motivos_gate']}; "
                    f"Light: {gov['luz_media']}; Sharpness: {gov['nitidez_media']}; "
                    f"Head drift: {gov['desvio_cefalico_mm']} mm). "
                    f"Pose 3D: {gov['pose_resumo']}. "
                    f"Bilateral asymmetry: mean {gov['assimetria_media_mm']} mm / max {gov['assimetria_max_mm']} mm. "
                    f"Session baseline: {gov['delta_baseline_resumo']}. "
                    f"Historical delta: {gov['delta_historico_texto']}. "
                    f"Integrity hash: {gov['hash_integridade']}.",
                ),
                (
                    "4. Temporal Projection & Technical Protocol",
                    f"Projection ({anos_horizonte}y): {proj_temp} "
                    f"Recommended protocol: {rec_tec}",
                ),
            ]

        return [
            (
                "1. Visão Executiva e Soberania",
                f"Dossiê emitido para {self.nome_cliente} no ecossistema {self.company_name} "
                f"(Operador: {self.operador}). Segmento: {self.market_segment}. "
                f"Horizonte de modelagem: {anos_horizonte} anos.",
            ),
            (
                "2. Telemetria Biométrica e Ótica",
                f"Oximetria: {self.telemetria.get('oximetria', '98.6%')} | "
                f"Ritmo diafragmático: {self.telemetria.get('ritmo_diafragma', '14 RPM')} | "
                f"rPPG: {gov['rppg_resumo']}. "
                f"Diagnóstico estrutural: {self.telemetria.get('diagnostico_estrutural', 'Simetria e estabilidade estrutural preservadas.')} "
                f"Análise dérmica/HSV: {self.telemetria.get('analise_dermica_hsv', 'Uniformidade cromática e hidratação estáveis.')}",
            ),
            (
                "3. Governança Determinística, Pose 3D e Delta Longitudinal",
                f"Quality Gate: {gov['status_gate']} (Motivos: {gov['motivos_gate']}; "
                f"Luz média: {gov['luz_media']}; Nitidez: {gov['nitidez_media']}; "
                f"Desvio cefálico: {gov['desvio_cefalico_mm']} mm). "
                f"Pose 3D: {gov['pose_resumo']}. "
                f"Assimetria bilateral: média {gov['assimetria_media_mm']} mm / máx {gov['assimetria_max_mm']} mm. "
                f"Baseline da sessão: {gov['delta_baseline_resumo']}. "
                f"Delta histórico: {gov['delta_historico_texto']}. "
                f"Hash de integridade: {gov['hash_integridade']}.",
            ),
            (
                "4. Projeção Temporal e Protocolo Técnico",
                f"Projeção ({anos_horizonte} anos): {self.telemetria.get('projecao_temporal', 'Projeção de retorno e continuidade operacional.')} "
                f"Recomendação técnica: {self.telemetria.get('recomendacao_tecnica', 'Custódia local-first e acompanhamento contínuo.')}",
            ),
        ]

    def gerar_modelagem_pdf(
        self,
        caminho_salvamento: Optional[str] = None,
        lang: Optional[str] = None,
        horizon_years: Optional[int] = None,
        governanca: Optional[Dict[str, Any]] = None,
    ) -> str:
        """Gera o PDF de modelagem e retorna o caminho completo do arquivo."""
        idioma = _normalizar_idioma(lang if lang is not None else self.lang)
        anos = int(horizon_years if horizon_years is not None else self.horizon_years)
        if isinstance(governanca, dict) and governanca:
            self.aplicar_governanca(governanca, lang=idioma)

        os.makedirs(self.pasta_saida, exist_ok=True)
        destino = caminho_salvamento or os.path.join(
            self.pasta_saida, f"modelagem_soberana_{idioma}.pdf"
        )
        os.makedirs(os.path.dirname(os.path.abspath(destino)), exist_ok=True)

        secoes = self._montar_secoes(idioma, anos)
        carimbo = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        hash_doc = self.governanca.get("hash_integridade")
        if not hash_doc or hash_doc == "NAO_GERADO":
            hash_doc = hashlib.sha256(
                f"{self.company_name}|{self.nome_cliente}|{idioma}|{anos}|{carimbo}".encode("utf-8")
            ).hexdigest()

        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.pdfgen import canvas
        except ImportError as exc:
            contingencia = os.path.splitext(destino)[0] + "_contingencia.txt"
            linhas_texto = [f"{self.company_name} ({idioma})"] + [f"{h}: {b}" for h, b in secoes]
            linhas_texto.append(f"SHA-256: {hash_doc}")
            with open(contingencia, "w", encoding="utf-8") as f:
                f.write("\n".join(_sanitizar_texto(x, idioma=idioma) for x in linhas_texto))
            raise RuntimeError(f"ReportLab indisponível; contingência salva em {contingencia}") from exc

        largura, altura = A4
        c = canvas.Canvas(destino, pagesize=A4)
        c.setTitle(_sanitizar_texto(f"{self.company_name} - Modelagem ({idioma})", idioma=idioma))
        c.setAuthor(_sanitizar_texto(self.operador, idioma=idioma))

        _desenhar_marca_dagua_3_faixas(
            c,
            largura=largura,
            altura=altura,
            cor_hex=self.cor_marca_dagua,
            texto=_sanitizar_texto(self.company_name.upper(), idioma=idioma),
        )

        c.setFont("Helvetica-Bold", 15)
        titulo = (
            f"{self.company_name} — MODELAGEM COMPUTACIONAL ({idioma})"
            if idioma == "PT"
            else f"{self.company_name} - COMPUTATIONAL MODELING ({idioma})"
        )
        c.drawString(48, altura - 56, _sanitizar_texto(titulo, idioma=idioma))

        c.setFont("Helvetica", 9)
        subtitulo = (
            f"Titular: {self.nome_cliente} | Operador: {self.operador} | Emissão: {carimbo}"
            if idioma == "PT"
            else f"Holder: {self.nome_cliente} | Operator: {self.operador} | Issued: {carimbo}"
        )
        c.drawString(48, altura - 74, _sanitizar_texto(subtitulo, idioma=idioma))

        y = altura - 108
        for cabecalho, corpo in secoes:
            c.setFont("Helvetica-Bold", 11)
            c.drawString(48, y, _sanitizar_texto(cabecalho, idioma=idioma))
            y -= 16

            c.setFont("Helvetica", 10)
            palavras = _sanitizar_texto(corpo, idioma=idioma).split()
            linha_atual = ""
            for palavra in palavras:
                teste = f"{linha_atual} {palavra}".strip()
                if c.stringWidth(teste, "Helvetica", 10) <= (largura - 96):
                    linha_atual = teste
                else:
                    if y < 90:
                        c.showPage()
                        _desenhar_marca_dagua_3_faixas(
                            c,
                            largura=largura,
                            altura=altura,
                            cor_hex=self.cor_marca_dagua,
                            texto=_sanitizar_texto(self.company_name.upper(), idioma=idioma),
                        )
                        y = altura - 60
                        c.setFont("Helvetica", 10)
                    c.drawString(48, y, linha_atual)
                    y -= 14
                    linha_atual = palavra

            if linha_atual:
                if y < 90:
                    c.showPage()
                    _desenhar_marca_dagua_3_faixas(
                        c,
                        largura=largura,
                        altura=altura,
                        cor_hex=self.cor_marca_dagua,
                        texto=_sanitizar_texto(self.company_name.upper(), idioma=idioma),
                    )
                    y = altura - 60
                    c.setFont("Helvetica", 10)
                c.drawString(48, y, linha_atual)
                y -= 22

        c.setFont("Helvetica-Oblique", 8)
        c.drawString(48, 42, f"SHA-256: {hash_doc}")
        c.save()
        return destino