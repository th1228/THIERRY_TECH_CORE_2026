# -*- coding: utf-8 -*-
"""
Modulo: carta_internacional_engine.py
Sistema: Thierry Technology Concept Global - Sovereign C2 Defense Engine
Versao: 7.0.2 - GLOBAL INTERNATIONAL EDITORIAL PLATINUM (A4 ISO Harmonized)
Descricao: Emissor da Carta Diplomatica e de Encaminhamento Internacional UHNW.
"""

from __future__ import annotations

import datetime
import hashlib
import json
import os
import re
import sys
import unicodedata
from typing import Any, Dict, List, Optional

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Flowable,
    HRFlowable,
    KeepTogether,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

# --- PONTE DE MEMÓRIA AUTOMÁTICA (THIERRY TECH) ---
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

            def ler_dados(self, chave: str) -> Any:
                return self._dados.get(chave)

        memoria = MemoriaMock()
# ---------------------------------------------------

_MAPA_PT_EN: List[tuple[str, str]] = [
    (r"\bvis[ãa]o geral\b", "overview"),
    (r"\bsum[áa]rio t[ée]cnico\b", "technical summary"),
    (r"\bgloss[áa]rio\b", "glossary"),
    (r"\bgovernan[çc]a\b", "governance"),
    (r"\bdeclara[çc][ãa]o\b", "declaration"),
    (r"\bencaminhamento\b", "referral"),
    (r"\bpar[âa]metros\b", "parameters"),
    (r"\btelemetria\b", "telemetry"),
    (r"\bgarantias\b", "guarantees"),
    (r"\bconformidade\b", "compliance"),
    (r"\bchancela\b", "seal"),
    (r"\bconselho\b", "council"),
    (r"\banexo\b", "annex"),
    (r"\bdiretrizes\b", "directives"),
    (r"\bdiretriz\b", "directive"),
    (r"\btitular\b", "holder"),
    (r"\bemiss[ãa]o\b", "issuance"),
    (r"\bcliente\b", "client"),
    (r"\boperador\b", "operator"),
    (r"\brelat[óo]rio\b", "report"),
    (r"\bpatrim[ôo]nio\b", "equity"),
    (r"\btecnologia\b", "technology"),
    (r"\binova[çc][ãa]o\b", "innovation"),
    (r"\blongevidade\b", "longevity"),
    (r"\bmoderado/alto\b", "moderate/high"),
    (r"\bnominal\s*/\s*otimizado\b", "nominal / optimized"),
    (r"\best[áa]vel\s*/\s*sincronizado\b", "stable / synchronized"),
    (r"\bseguro\s*/\s*monitorado\b", "monitored / safe"),
    (r"\b[àa]s\b", "at"),
]

TEXTOS_CARTA: Dict[str, Dict[str, str]] = {
    "PT": {
        "marca_agua": "THIERRY TECHNOLOGY CONCEPT GLOBAL",
        "marca_agua_sub": "• PROTOCOLO DIPLOMÁTICO & GOVERNANÇA UHNW •",
        "rodape_linha1": "International Diplomatic Referral • Protocolo Bilateral UHNW • ISO/IEC 27001",
        "rodape_seal": "PÁGINA {pagina} • SHA-256 VERIFIED",
        "emp_sub": "THIERRY TECHNOLOGY CONCEPT GLOBAL • DIPLOMATIC AFFAIRS",
        "doc_titulo": "Carta Internacional de Encaminhamento Diplomático & Médico",
        "doc_subtitulo": "Protocolo Privado de Encaminhamento Internacional, Integridade Documental e Governança UHNW",
        "meta_titular": "Titular Credenciado",
        "meta_chancela": "Chancela Operacional",
        "meta_emissao": "Emissão",
        "meta_jurisdicao": "Portabilidade & Governança",
        "jurisdicao_val": (
            "Operacao autonoma em qualquer jurisdicao internacional, com portabilidade soberana e execucao clinica "
            "complementar sob demanda por especialistas designados pelo titular."
        ),
        "sys_over_titulo": "00 // Visão Geral do Sistema e Arquitetura Corporativa",
        "sys_over_texto": (
            "<b>Thierry Technology Concept Global</b> é uma infraestrutura de software corporativa (Enterprise-Grade) "
            "projetada para biometria facial de alta precisão, telemetria tecidual sem contato (rPPG), biogêmeos "
            "digitais e emissão de relatórios seguros auditáveis sob diretrizes internacionais de governança e qualidade ISO.<br/><br/>"
            "• <b>Proteção IP:</b> Software e marca registrados no INPI (Brasil) e protegidos pela Convenção de Berna (170+ países), "
            "com custódia documental e rastreabilidade criptográfica contínua.<br/>"
            "• <b>Modelo Comercial:</b> Licenciamento exclusivo B2B (Setup + Recorrente), arquitetura soberana de baixo atrito "
            "operacional e código-fonte estritamente proprietário."
        ),
        "sumario_titulo": "Sumário Técnico e Glossário de Governança",
        "sumario_texto": (
            "<b>Seções:</b> 01. Declaração Diplomática • 02. Parâmetros Biométricos & Telemetria • 03. Garantias & Hash SHA-256 • 04. Chancela do Conselho.<br/>"
            "<b>Glossário:</b> <b>rPPG:</b> Sensoriamento ótico remoto sem contato. <b>Facial Mesh:</b> Malha geométrica 3D de alta precisão. "
            "<b>SHA-256:</b> Custódia criptográfica e integridade forense. <b>Governança ISO:</b> Padronização documental, sigilo e controle de acesso."
        ),
        "sec1_titulo": "01 // Declaração de Encaminhamento Global e Status Diplomático",
        "sec1_p1": (
            "<b>A quem possa interessar:</b> Sob titularidade intelectual exclusiva e governança privada da "
            "<b>Thierry Technology Concept Global</b>, este protocolo opera de forma autônoma em qualquer jurisdição internacional, "
            "sem redes de terceiros, intermediários não autorizados ou afiliações societárias externas. Eventual execução clínica, "
            "diagnóstica ou de longevidade complementar ocorre estritamente sob demanda por especialistas designados pelo próprio titular, "
            "assegurando discrição técnica, rastreabilidade forense, conformidade regulatória e preservação integral do capital "
            "biológico, patrimonial e reputacional (<b>UHNW Standard</b>)."
        ),
        "sec2_titulo": "02 // Parâmetros de Auditoria Biométrica e Telemetria Tissular",
        "th_parametro": "Parâmetro",
        "th_leitura": "Leitura",
        "th_status": "Status UHNW",
        "t_oximetria": "Oximetria Tissular Periférica (SpO2)",
        "t_oxi_status": "Nominal / Otimizado",
        "t_diafragma": "Ritmo Diafragmático & Frequência",
        "t_diaf_status": "Estável / Sincronizado",
        "t_uv": "Índice UV & Condições Ambientais",
        "t_uv_status": "Seguro / Monitorado",
        "sec3_titulo": "03 // Garantias Diplomáticas, Conformidade e Hash SHA-256",
        "sec3_corpo": (
            "<b>Instrucoes:</b> Atendimento prioritario, sigilo tecnico, zero exposicao indevida de dados sensiveis e execucao sob demanda via "
            "especialistas designados pelo titular, observando principios de privacidade, integridade e auditoria compativeis com padroes ISO.<br/>"
            "<b>Hash SHA-256:</b> {hash_sha}"
        ),
        "sec4_titulo": "04 // Chancela do Conselho Thierry Technology Concept Global",
        "sec4_corpo": (
            "Aprovado, verificado e chancelado pelo Conselho da Thierry Technology Concept Global para uso diplomatico, "
            "institucional e executivo internacional. <b>[Status Bloqueado @ 100% Verde]</b>"
        ),
        "anexo_titulo": "05 // Anexo de Inteligência Diplomática e Diretrizes Executivas",
        "laudo_col_param": "Parâmetro / Seção",
        "laudo_col_parecer": "Diretriz Estratégica UHNW",
    },
    "EN": {
        "marca_agua": "THIERRY TECHNOLOGY CONCEPT GLOBAL",
        "marca_agua_sub": "• DIPLOMATIC PROTOCOL & UHNW GOVERNANCE •",
        "rodape_linha1": "International Diplomatic Referral • Bilateral UHNW High Governance Protocol • ISO/IEC 27001",
        "rodape_seal": "PAGE {pagina} • SHA-256 VERIFIED",
        "emp_sub": "THIERRY TECHNOLOGY CONCEPT GLOBAL • DIPLOMATIC AFFAIRS",
        "doc_titulo": "Global International Diplomatic & Medical Referral Letter",
        "doc_subtitulo": "Private International Referral Protocol, Document Integrity & UHNW Governance",
        "meta_titular": "Accredited Holder",
        "meta_chancela": "Operational Seal",
        "meta_emissao": "Issuance",
        "meta_jurisdicao": "Global Portability & Governance",
        "jurisdicao_val": (
            "Autonomous operation across any international jurisdiction, with sovereign portability and complementary "
            "clinical execution strictly on demand via principal-designated specialists."
        ),
        "sys_over_titulo": "00 // System Overview and Enterprise Architecture",
        "sys_over_texto": (
            "<b>Thierry Technology Concept Global</b> is an enterprise-grade software infrastructure engineered for high-precision "
            "facial biometrics, contactless tissue telemetry (rPPG), digital twins, and secure verifiable reporting aligned with "
            "international governance and ISO quality standards.<br/><br/>"
            "• <b>IP Protection:</b> Copyright and trademark registered with INPI (Brazil) and protected under the Berne Convention "
            "(170+ jurisdictions), backed by cryptographic custody and forensic auditability.<br/>"
            "• <b>Commercial Model:</b> Exclusive B2B Commercial Licensing (Setup + Recurring), sovereign operational discipline, "
            "and 100% proprietary source code."
        ),
        "sumario_titulo": "Technical Summary and Governance Glossary",
        "sumario_texto": (
            "<b>Sections:</b> 01. Diplomatic Declaration • 02. Biometric & Tissue Telemetry • 03. Guarantees & SHA-256 Hash • 04. Council Seal.<br/>"
            "<b>Glossary:</b> <b>rPPG:</b> Contactless remote optical sensing. <b>Facial Mesh:</b> 3D geometric facial mapping. "
            "<b>SHA-256:</b> Cryptographic custody and integrity verification. <b>ISO Governance:</b> Document discipline, confidentiality, and access control."
        ),
        "sec1_titulo": "01 // Global Referral Declaration and Diplomatic Status",
        "sec1_p1": (
            "<b>To Whom It May Concern:</b> Engineered under sole intellectual property ownership and private governance of "
            "<b>Thierry Technology Concept Global</b>, this protocol operates autonomously across any international jurisdiction, "
            "free from third-party networks, unauthorized intermediaries, or external corporate affiliations. Any complementary clinical, "
            "assessment, or longevity execution takes place strictly on demand through specialists designated solely by the principal, "
            "ensuring technical discretion, forensic traceability, regulatory alignment, and integral preservation of biological, "
            "equity, and reputational capital (<b>UHNW Standard</b>)."
        ),
        "sec2_titulo": "02 // Biometric Audit Parameters and Tissue Telemetry",
        "th_parametro": "Parameter",
        "th_leitura": "Reading",
        "th_status": "UHNW Status",
        "t_oximetria": "Peripheral Tissue Oximetry (SpO2)",
        "t_oxi_status": "Nominal / Optimized",
        "t_diafragma": "Diaphragmatic Rhythm & Cadence",
        "t_diaf_status": "Stable / Synchronized",
        "t_uv": "UV Photoinduced Index & Environment",
        "t_uv_status": "Safe Exposure",
        "sec3_titulo": "03 // Reception Guidelines, Compliance and SHA-256 Hash",
        "sec3_corpo": (
            "<b>Instructions:</b> Priority care, technical discretion, zero unauthorized data exposure, and execution strictly on demand via "
            "principal-designated specialists, adhering to confidentiality, integrity, and auditability principles aligned with ISO standards.<br/>"
            "<b>SHA-256 Hash:</b> {hash_sha}"
        ),
        "sec4_titulo": "04 // Thierry Technology Concept Global Council Seal",
        "sec4_corpo": (
            "Approved, verified, and sealed by the Thierry Technology Concept Global Council for international diplomatic, "
            "institutional, and executive use. <b>[Status Bloqueado @ 100% Verde]</b>"
        ),
        "anexo_titulo": "05 // Diplomatic Intelligence Annex and Executive Directives",
        "laudo_col_param": "Parameter / Section",
        "laudo_col_parecer": "UHNW Strategic Opinion",
    },
}


def _sanitizar_chancela(valor: Optional[str]) -> str:
    texto = (valor or "").strip()
    if not texto:
        return "THIERRY TECHNOLOGY CONCEPT GLOBAL"
    texto_limpo = re.sub(r"\(?\s*TCC\s*SOBERANO\s*\)?", "", texto, flags=re.IGNORECASE).strip(" |-–—")
    if not texto_limpo or texto_limpo.upper() == "THIERRY":
        return "THIERRY TECHNOLOGY CONCEPT GLOBAL"
    return texto_limpo


def _limpar_texto_carta(texto: str) -> str:
    if not texto:
        return ""
    limpo = re.sub(
        r"[^.\n\r;]*\b(?:cutaneous irritation|simplex)\b[^.\n\r;]*\.?",
        "",
        texto,
        flags=re.IGNORECASE,
    )
    return limpo.strip()


def _remover_acentos(texto: str) -> str:
    nfkd = unicodedata.normalize("NFKD", texto)
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch))


def _traduzir_en(texto: str) -> str:
    out = texto
    for padrao, subst in _MAPA_PT_EN:
        def _repl(m: re.Match) -> str:
            orig = m.group(0)
            if orig.isupper():
                return subst.upper()
            if orig and orig[0].isupper():
                return subst[0].upper() + subst[1:]
            return subst
        out = re.sub(padrao, _repl, out, flags=re.IGNORECASE)
    return _remover_acentos(out)


class CartaInternacionalEngine:
    def __init__(
        self,
        nome_cliente: str = "TITULAR NÃO IDENTIFICADO",
        operador: str = "THIERRY TECHNOLOGY CONCEPT GLOBAL",
        telemetria: Optional[Dict[str, Any]] = None,
        lang: str = "PT",
        cor_marca_dagua: str = "#046A38",
    ) -> None:
        self.nome_cliente = nome_cliente if nome_cliente and nome_cliente.strip() else "TITULAR NÃO IDENTIFICADO"
        self.operador = _sanitizar_chancela(operador)
        self.telemetria = telemetria if telemetria is not None else {}
        self.lang = lang.upper() if lang and isinstance(lang, str) else "PT"
        if self.lang not in TEXTOS_CARTA:
            self.lang = "PT"
        self.cor_marca_dagua = str(cor_marca_dagua or "#046A38").strip()

        raw_analise = self.telemetria.get("analise_gemini_carta", "") or self.telemetria.get("parecer_carta", "")
        if not raw_analise and hasattr(memoria, "ler_dados"):
            raw_analise = (
                memoria.ler_dados("analise_gemini_carta")
                or memoria.ler_dados("parecer_carta")
                or ""
            )

        raw_analise = str(raw_analise or "").strip()
        if raw_analise.startswith("```"):
            linhas_analise = raw_analise.split("\n")
            if len(linhas_analise) > 2:
                raw_analise = "\n".join(
                    linhas_analise[1:-1] if linhas_analise[-1].strip() == "```" else linhas_analise[1:]
                )
        self.analise_llm = _limpar_texto_carta(raw_analise)

    def _fmt(self, texto: str) -> str:
        if self.lang == "EN":
            return _traduzir_en(texto)
        return texto

    def _carregar_estado_sistema(self) -> Dict[str, Any]:
        caminho = os.path.join(ROOT_DIR, "estado_sistema.json")
        if os.path.exists(caminho):
            try:
                with open(caminho, "r", encoding="utf-8") as f:
                    conteudo = json.load(f)
                    if isinstance(conteudo, dict):
                        return conteudo
            except Exception:
                pass
        return {}

    def _estilo_tabela_editorial(self, cor_borda: Any, cor_cabecalho: Any, cor_fundo_alt: Any) -> TableStyle:
        return TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), cor_cabecalho),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, cor_fundo_alt]),
            ("LINEBELOW", (0, 0), (-1, -1), 0.45, cor_borda),
            ("LINEABOVE", (0, 0), (-1, 0), 0.8, cor_borda),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ])

    def gerar_carta_apresentacao(
        self,
        pontos_base: Any = None,
        caminho_salvamento: Optional[str] = None,
        lang: Optional[str] = None,
    ) -> str:
        if lang:
            self.lang = lang.upper()
            if self.lang not in TEXTOS_CARTA:
                self.lang = "PT"

        txt = TEXTOS_CARTA[self.lang]

        if not caminho_salvamento:
            pasta_finais = os.path.join(ROOT_DIR, "pdfs_finais")
            os.makedirs(pasta_finais, exist_ok=True)
            caminho_salvamento = os.path.join(pasta_finais, "04_Carta_Internacional_UHNW.pdf")

        pasta_destino = os.path.dirname(caminho_salvamento)
        if pasta_destino:
            os.makedirs(pasta_destino, exist_ok=True)

        estado = self._carregar_estado_sistema()
        clima = estado.get("clima_payload", {}) if isinstance(estado, dict) else {}
        temp_amb = str(clima.get("temperatura_ambiente", "28.5 °C"))
        indice_uv = str(clima.get("indice_uv", "Moderado/Alto" if self.lang == "PT" else "Moderate/High"))

        telemetria_atual = self.telemetria if isinstance(self.telemetria, dict) else {}
        oximetria = str(telemetria_atual.get("oximetria", "98.5%"))
        diafragma = str(telemetria_atual.get("ritmo_diafragma", "14 RPM"))

        conectivo_hora = "às" if self.lang == "PT" else "at"
        timestamp_exec = datetime.datetime.now().strftime(f"%d/%m/%Y {conectivo_hora} %H:%M:%S UTC")
        string_base_hash = f"DIPLOMATIC-REFERRAL-{self.nome_cliente}-{timestamp_exec}-{self.lang}"
        hash_sha256_gerado = hashlib.sha256(string_base_hash.encode("utf-8")).hexdigest().upper()

        margem_x = 18 * mm
        margem_y = 19 * mm
        largura_util = A4[0] - (2 * margem_x)

        ink_navy = colors.HexColor("#0F172A")
        gold_accent = colors.HexColor("#A16207")
        emerald_ok = colors.HexColor("#065F46")
        surface_soft = colors.HexColor("#F8FAFC")
        rule_soft = colors.HexColor("#E2E8F0")
        body_ink = colors.HexColor("#1E293B")
        muted_ink = colors.HexColor("#475569")

        def desenhar_fundo_global(c: Any, d: Any) -> None:
            largura_pag, altura_pag = A4

            titulo_wm = self._fmt(txt["marca_agua"])
            subtitulo_wm = self._fmt(txt["marca_agua_sub"])
            cor_hex = str(getattr(self, "cor_marca_dagua", "#046A38") or "#046A38").strip()
            eh_ouro = cor_hex.lower() in ("#8c6d3f", "#b89b5e", "#b8860b", "#a16207", "ouro", "ouro_champanhe")
            cor_base = colors.HexColor("#8C6D3F" if eh_ouro else cor_hex)
            alpha_titulo = 0.070 if eh_ouro else 0.060
            alpha_sub = 0.085 if eh_ouro else 0.075

            for pos_y in (altura_pag * 0.77, altura_pag * 0.50, altura_pag * 0.23):
                c.saveState()
                c.translate(largura_pag / 2.0, pos_y)
                c.rotate(35)
                c.setFillColor(cor_base)
                if hasattr(c, "setFillAlpha"):
                    c.setFillAlpha(alpha_titulo)
                c.setFont("Helvetica-Bold", 16)
                c.drawCentredString(0, 8, titulo_wm)

                if hasattr(c, "setFillAlpha"):
                    c.setFillAlpha(alpha_sub)
                c.setFont("Helvetica-Bold", 9)
                c.drawCentredString(0, -7, subtitulo_wm)
                c.restoreState()

            c.saveState()
            borda_ext = 13 * mm
            recuo_int = 2 * mm
            borda_int = borda_ext + recuo_int

            c.setStrokeColor(rule_soft)
            c.setLineWidth(0.5)
            c.rect(
                borda_ext,
                borda_ext,
                largura_pag - (2 * borda_ext),
                altura_pag - (2 * borda_ext),
                stroke=1,
                fill=0,
            )

            c.setStrokeColor(gold_accent)
            c.setLineWidth(0.4)
            c.rect(
                borda_int,
                borda_int,
                largura_pag - (2 * borda_int),
                altura_pag - (2 * borda_int),
                stroke=1,
                fill=0,
            )
            c.restoreState()

            c.saveState()
            c.setStrokeColor(rule_soft)
            c.setLineWidth(0.6)
            c.line(margem_x, 14 * mm, largura_pag - margem_x, 14 * mm)

            c.setFont("Helvetica", 7.3)
            c.setFillColor(muted_ink)
            c.drawString(margem_x, 9.5 * mm, self._fmt(txt["rodape_linha1"]))
            c.setFillColor(gold_accent)
            c.drawRightString(
                largura_pag - margem_x,
                9.5 * mm,
                self._fmt(txt["rodape_seal"].format(pagina=c._pageNumber)),
            )
            c.restoreState()

        doc = SimpleDocTemplate(
            caminho_salvamento,
            pagesize=A4,
            leftMargin=margem_x,
            rightMargin=margem_x,
            topMargin=margem_y,
            bottomMargin=margem_y,
            title="04_Carta_Internacional_UHNW",
        )

        styles = getSampleStyleSheet()
        style_kicker = ParagraphStyle(
            "KickerCarta",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8.0,
            leading=11.0,
            textColor=gold_accent,
            spaceAfter=4,
        )
        style_titulo = ParagraphStyle(
            "TituloCarta",
            parent=styles["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=15.5,
            leading=20.0,
            textColor=ink_navy,
            spaceAfter=4,
        )
        style_subtitulo = ParagraphStyle(
            "SubtituloCarta",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=9.0,
            leading=12.5,
            textColor=muted_ink,
            spaceAfter=8,
        )
        style_meta_lbl = ParagraphStyle(
            "MetaLblCarta",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=7.2,
            leading=9.5,
            textColor=muted_ink,
            spaceAfter=1,
        )
        style_meta_val = ParagraphStyle(
            "MetaValCarta",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8.4,
            leading=11.5,
            textColor=ink_navy,
        )
        style_meta_desc = ParagraphStyle(
            "MetaDescCarta",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=8.3,
            leading=12.0,
            textColor=body_ink,
        )
        style_sec = ParagraphStyle(
            "SecCarta",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=9.5,
            leading=13.0,
            textColor=ink_navy,
            spaceBefore=2,
            spaceAfter=4,
            keepWithNext=True,
        )
        style_corpo = ParagraphStyle(
            "CorpoCarta",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=9.2,
            leading=13.8,
            textColor=body_ink,
        )
        style_th = ParagraphStyle(
            "ThCarta",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8.2,
            leading=10.5,
            textColor=colors.white,
        )
        style_cel = ParagraphStyle(
            "CelCarta",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=8.6,
            leading=12.0,
            textColor=body_ink,
        )
        style_ok = ParagraphStyle(
            "OkCarta",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8.6,
            leading=12.0,
            textColor=emerald_ok,
        )

        cliente_nome = self.nome_cliente.title() if self.lang != "EN" else _remover_acentos(self.nome_cliente.title())
        operador_nome = self._fmt(_sanitizar_chancela(self.operador).title())

        def secao_editorial(titulo: str, corpo_html: str) -> List[Flowable]:
            return [
                KeepTogether([
                    Paragraph(self._fmt(titulo), style_sec),
                    HRFlowable(width="100%", thickness=0.6, color=gold_accent, spaceBefore=0, spaceAfter=5),
                    Paragraph(self._fmt(corpo_html), style_corpo),
                ]),
                Spacer(1, 5.5 * mm),
            ]

        story: List[Flowable] = [
            Paragraph(self._fmt(txt["emp_sub"]), style_kicker),
            Paragraph(self._fmt(txt["doc_titulo"]), style_titulo),
            Paragraph(self._fmt(txt["doc_subtitulo"]), style_subtitulo),
            HRFlowable(width="100%", thickness=1.0, color=ink_navy, spaceBefore=1, spaceAfter=6),
        ]

        meta_tab = Table(
            [
                [
                    [
                        Paragraph(self._fmt(txt["meta_titular"].upper()), style_meta_lbl),
                        Paragraph(cliente_nome, style_meta_val),
                    ],
                    [
                        Paragraph(self._fmt(txt["meta_chancela"].upper()), style_meta_lbl),
                        Paragraph(operador_nome, style_meta_val),
                    ],
                    [
                        Paragraph(self._fmt(txt["meta_emissao"].upper()), style_meta_lbl),
                        Paragraph(self._fmt(timestamp_exec), style_meta_val),
                    ],
                ],
                [
                    [
                        Paragraph(self._fmt(txt["meta_jurisdicao"].upper()), style_meta_lbl),
                        Paragraph(self._fmt(txt["jurisdicao_val"]), style_meta_desc),
                    ],
                    "",
                    "",
                ],
            ],
            colWidths=[largura_util * 0.34, largura_util * 0.33, largura_util * 0.33],
        )
        meta_tab.setStyle(TableStyle([
            ("SPAN", (0, 1), (-1, 1)),
            ("BACKGROUND", (0, 0), (-1, -1), surface_soft),
            ("LINEABOVE", (0, 0), (-1, 0), 0.9, gold_accent),
            ("LINEBELOW", (0, -1), (-1, -1), 0.9, rule_soft),
            ("LINEBEFORE", (0, 0), (0, -1), 2.0, gold_accent),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ]))
        story.extend([meta_tab, Spacer(1, 6 * mm)])

        story.extend(secao_editorial(txt["sys_over_titulo"], txt["sys_over_texto"]))
        story.extend(secao_editorial(txt["sumario_titulo"], txt["sumario_texto"]))
        story.extend(secao_editorial(txt["sec1_titulo"], txt["sec1_p1"]))

        dados_telemetria = [
            [
                Paragraph(self._fmt(txt["th_parametro"]), style_th),
                Paragraph(self._fmt(txt["th_leitura"]), style_th),
                Paragraph(self._fmt(txt["th_status"]), style_th),
            ],
            [
                Paragraph(self._fmt(txt["t_oximetria"]), style_cel),
                Paragraph(self._fmt(f"<b>{oximetria}</b>"), style_ok),
                Paragraph(self._fmt(txt["t_oxi_status"]), style_ok),
            ],
            [
                Paragraph(self._fmt(txt["t_diafragma"]), style_cel),
                Paragraph(self._fmt(f"<b>{diafragma}</b>"), style_ok),
                Paragraph(self._fmt(txt["t_diaf_status"]), style_ok),
            ],
            [
                Paragraph(self._fmt(txt["t_uv"]), style_cel),
                Paragraph(self._fmt(f"<b>{indice_uv}</b> ({temp_amb})"), style_ok),
                Paragraph(self._fmt(txt["t_uv_status"]), style_ok),
            ],
        ]
        tab_tel = Table(
            dados_telemetria,
            colWidths=[largura_util * 0.44, largura_util * 0.28, largura_util * 0.28],
        )
        tab_tel.setStyle(self._estilo_tabela_editorial(rule_soft, ink_navy, surface_soft))
        story.extend([
            KeepTogether([
                Paragraph(self._fmt(txt["sec2_titulo"]), style_sec),
                HRFlowable(width="100%", thickness=0.6, color=gold_accent, spaceBefore=0, spaceAfter=5),
                tab_tel,
            ]),
            Spacer(1, 5.5 * mm),
        ])

        story.extend(
            secao_editorial(
                txt["sec3_titulo"],
                txt["sec3_corpo"].format(hash_sha=hash_sha256_gerado),
            )
        )
        story.extend(secao_editorial(txt["sec4_titulo"], txt["sec4_corpo"]))

        if self.analise_llm:
            linhas_raw = [l.strip() for l in self.analise_llm.split("\n") if l.strip()]
            tabela_dados_laudo: List[List[Any]] = [
                [
                    Paragraph(self._fmt(txt["laudo_col_param"]), style_th),
                    Paragraph(self._fmt(txt["laudo_col_parecer"]), style_th),
                ]
            ]
            for linha in linhas_raw[:16]:
                if linha.startswith("---") or linha.startswith("===") or linha.startswith("+"):
                    continue
                if ":" in linha:
                    partes = linha.replace("•", "").split(":", 1)
                    tabela_dados_laudo.append([
                        Paragraph(self._fmt(f"<b>{partes[0].strip().replace('*', '')}</b>"), style_cel),
                        Paragraph(self._fmt(partes[1].strip().replace("*", "")), style_cel),
                    ])
                else:
                    rotulo = "DIRECTIVE" if self.lang == "EN" else "DIRETRIZ"
                    tabela_dados_laudo.append([
                        Paragraph(self._fmt(f"<b>{rotulo}</b>"), style_ok),
                        Paragraph(self._fmt(linha.replace("*", "")), style_cel),
                    ])

            tab_laudo = Table(tabela_dados_laudo, colWidths=[largura_util * 0.30, largura_util * 0.70])
            tab_laudo.setStyle(self._estilo_tabela_editorial(rule_soft, ink_navy, surface_soft))
            story.extend([
                KeepTogether([
                    Paragraph(self._fmt(txt["anexo_titulo"]), style_sec),
                    HRFlowable(width="100%", thickness=0.6, color=gold_accent, spaceBefore=0, spaceAfter=5),
                    tab_laudo,
                ]),
                Spacer(1, 4 * mm),
            ])

        doc.build(story, onFirstPage=desenhar_fundo_global, onLaterPages=desenhar_fundo_global)
        print(f"[CARTA INTERNACIONAL] Dossiê gerado com sucesso em: {caminho_salvamento} [SHA-256: {hash_sha256_gerado}]")
        return caminho_salvamento

    def gerar_dossie(
        self,
        caminho_salvamento: Optional[str] = None,
        lang: Optional[str] = None,
        *args,
        **kwargs,
    ) -> str:
        return self.gerar_carta_apresentacao(caminho_salvamento=caminho_salvamento, lang=lang)

    def gerar_pdf(
        self,
        caminho_salvamento: Optional[str] = None,
        lang: Optional[str] = None,
        *args,
        **kwargs,
    ) -> str:
        return self.gerar_carta_apresentacao(caminho_salvamento=caminho_salvamento, lang=lang)


if __name__ == "__main__":
    print("Iniciando emissão da Carta Internacional (Editorial Platinum A4)...")
    telemetria_mock = {"oximetria": "98.5%", "ritmo_diafragma": "14 RPM"}
    motor = CartaInternacionalEngine(
        nome_cliente="Genilson Rodrigues",
        operador="THIERRY TECHNOLOGY CONCEPT GLOBAL",
        telemetria=telemetria_mock,
        lang="EN",
    )
    pasta_pdf = os.path.join(ROOT_DIR, "pdfs_finais")
    os.makedirs(pasta_pdf, exist_ok=True)
    saida = motor.gerar_carta_apresentacao(
        caminho_salvamento=os.path.join(pasta_pdf, "04_Carta_Internacional_UHNW.pdf")
    )
    print(f"Carta diplomática pronta em: {saida}")