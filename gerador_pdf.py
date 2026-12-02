# -*- coding: utf-8 -*-
"""
Módulo: gerador_pdf.py
Sistema: Thierry Technology Concept Global - Sovereign C2 Defense Engine
Descrição: Orquestrador de PDFs soberanos com suporte bilíngue (PT / EN),
           marca d'água diagonal de 3 faixas na cor #046A38, sanitização
           automática e geração de dossiê de modelagem.
"""

from __future__ import annotations

import hashlib
import os
import re
import sys
from datetime import datetime
from typing import Any, Dict, List, Optional

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
for _path in (CURRENT_DIR, os.path.join(CURRENT_DIR, "core"), os.path.join(CURRENT_DIR, "legal")):
    if os.path.isdir(_path) and _path not in sys.path:
        sys.path.insert(0, _path)


def _sanitizar_texto(texto: Any) -> str:
    """Remove termos restritos (ex.: herpes) e normaliza espaços."""
    if texto is None:
        return ""
    limpo = str(texto)
    limpo = re.sub(r"\bherpes(?:\s+simplex)?\b", "[registro sanitizado]", limpo, flags=re.IGNORECASE)
    return limpo.strip()


def _sanitizar_estrutura(dado: Any) -> Any:
    if isinstance(dado, dict):
        return {k: _sanitizar_estrutura(v) for k, v in dado.items()}
    if isinstance(dado, list):
        return [_sanitizar_estrutura(item) for item in dado]
    if isinstance(dado, str):
        return _sanitizar_texto(dado)
    return dado


def _normalizar_idioma(lang: Optional[str]) -> str:
    codigo = str(lang or "PT").strip().upper()
    return "EN" if codigo.startswith("EN") else "PT"


def _desenhar_marca_dagua_3_faixas(canvas_obj: Any, largura: float, altura: float, cor_hex: str = "#046A38", texto: str = "THIERRY TECHNOLOGY CONCEPT GLOBAL") -> None:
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

    # 3 faixas diagonais distribuídas ao longo da página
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

    def _montar_secoes(self, idioma: str, anos_horizonte: int) -> List[tuple[str, str]]:
        if idioma == "EN":
            return [
                (
                    "1. Executive & Sovereign Overview",
                    f"Prepared for {self.nome_cliente} under {self.company_name} "
                    f"(Operator: {self.operador}). Segment: {self.market_segment}. "
                    f"Strategic modeling horizon: {anos_horizonte} years.",
                ),
                (
                    "2. Biometric & Optical Telemetry",
                    f"Oximetry: {self.telemetria.get('oximetria', '98.6%')} | "
                    f"Diaphragmatic rhythm: {self.telemetria.get('ritmo_diafragma', '14 RPM')}. "
                    f"Structural assessment: {self.telemetria.get('diagnostico_estrutural', 'Preserved symmetry and stability.')} "
                    f"Dermal/HSV profile: {self.telemetria.get('analise_dermica_hsv', 'Stable hydration and chromatic uniformity.')}",
                ),
                (
                    "3. Temporal Projection & Technical Protocol",
                    f"Projection ({anos_horizonte}y): {self.telemetria.get('projecao_temporal', 'Long-term ROI and continuity modeling.')} "
                    f"Recommended protocol: {self.telemetria.get('recomendacao_tecnica', 'Local-first custody and structured follow-up.')}",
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
                f"Ritmo diafragmático: {self.telemetria.get('ritmo_diafragma', '14 RPM')}. "
                f"Diagnóstico estrutural: {self.telemetria.get('diagnostico_estrutural', 'Simetria e estabilidade estrutural preservadas.')} "
                f"Análise dérmica/HSV: {self.telemetria.get('analise_dermica_hsv', 'Uniformidade cromática e hidratação estáveis.')}",
            ),
            (
                "3. Projeção Temporal e Protocolo Técnico",
                f"Projeção ({anos_horizonte} anos): {self.telemetria.get('projecao_temporal', 'Projeção de retorno e continuidade operacional.')} "
                f"Recomendação técnica: {self.telemetria.get('recomendacao_tecnica', 'Custódia local-first e acompanhamento contínuo.')}",
            ),
        ]

    def gerar_modelagem_pdf(
        self,
        caminho_salvamento: Optional[str] = None,
        lang: Optional[str] = None,
        horizon_years: Optional[int] = None,
    ) -> str:
        """Gera o PDF de modelagem e retorna o caminho completo do arquivo."""
        idioma = _normalizar_idioma(lang if lang is not None else self.lang)
        anos = int(horizon_years if horizon_years is not None else self.horizon_years)

        os.makedirs(self.pasta_saida, exist_ok=True)
        destino = caminho_salvamento or os.path.join(
            self.pasta_saida, f"modelagem_soberana_{idioma}.pdf"
        )
        os.makedirs(os.path.dirname(os.path.abspath(destino)), exist_ok=True)

        secoes = self._montar_secoes(idioma, anos)
        carimbo = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        assinatura_hash = hashlib.sha256(
            f"{self.company_name}|{self.nome_cliente}|{idioma}|{anos}|{carimbo}".encode("utf-8")
        ).hexdigest()

        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.pdfgen import canvas

            largura, altura = A4
            c = canvas.Canvas(destino, pagesize=A4)
            c.setTitle(f"{self.company_name} - Modelagem ({idioma})")
            c.setAuthor(self.operador)

            _desenhar_marca_dagua_3_faixas(
                c,
                largura=largura,
                altura=altura,
                cor_hex=self.cor_marca_dagua,
                texto=self.company_name.upper(),
            )

            # Cabeçalho
            c.setFont("Helvetica-Bold", 15)
            titulo = (
                f"{self.company_name} — MODELAGEM COMPUTACIONAL ({idioma})"
                if idioma == "PT"
                else f"{self.company_name} — COMPUTATIONAL MODELING ({idioma})"
            )
            c.drawString(48, altura - 56, _sanitizar_texto(titulo))

            c.setFont("Helvetica", 9)
            subtitulo = (
                f"Titular: {self.nome_cliente} | Operador: {self.operador} | Emissão: {carimbo}"
                if idioma == "PT"
                else f"Holder: {self.nome_cliente} | Operator: {self.operador} | Issued: {carimbo}"
            )
            c.drawString(48, altura - 74, _sanitizar_texto(subtitulo))

            y = altura - 108
            for cabecalho, corpo in secoes:
                c.setFont("Helvetica-Bold", 11)
                c.drawString(48, y, _sanitizar_texto(cabecalho))
                y -= 16

                c.setFont("Helvetica", 10)
                palavras = _sanitizar_texto(corpo).split()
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
                                texto=self.company_name.upper(),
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
                            texto=self.company_name.upper(),
                        )
                        y = altura - 60
                        c.setFont("Helvetica", 10)
                    c.drawString(48, y, linha_atual)
                    y -= 22

            c.setFont("Helvetica-Oblique", 8)
            c.drawString(48, 42, f"SHA-256: {assinatura_hash}")
            c.save()
        except ImportError:
            # Fallback PDF mínimo válido se reportlab não estiver instalado
            linhas_texto = [f"{self.company_name} ({idioma})"] + [f"{h}: {b}" for h, b in secoes]
            conteudo_stream = "\n".join(_sanitizar_texto(x) for x in linhas_texto)
            with open(destino, "wb") as f:
                f.write(
                    b"%PDF-1.4\n1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj\n"
                    b"2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj\n"
                    b"3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] >> endobj\n"
                    b"%%EOF\n" + conteudo_stream.encode("utf-8", errors="ignore")
                )

        return destino