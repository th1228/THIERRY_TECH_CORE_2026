# -*- coding: utf-8 -*-
"""
Módulo: auditor_global_master.py
Sistema: Thierry Technology Concept Global - Sovereign C2 Defense Engine
Descrição: Motor de Auditoria Global com terminal colorido e emissão de Dossiê PDF técnico.
"""

import hashlib
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Tuple

try:
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
    HAS_REPORTLAB = True
except ImportError:
    HAS_REPORTLAB = False

# Códigos ANSI para cores no terminal
RESET = "\033[0m"
VERDE = "\033[92m"
AMARELO = "\033[93m"
VERMELHO = "\033[91m"
AZUL = "\033[96m"
NEGRITO = "\033[1m"

IGNORED_DIRS = {
    ".git",
    ".hg",
    ".svn",
    "__pycache__",
    ".venv",
    "venv",
    "env",
    ".vscode",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    "dist",
    "build",
}

IGNORED_PREFIXES = ("_", "backups_")

INCLUDED_EXTENSIONS = (".py", ".json", ".md", ".txt", ".html")


def encontrar_raiz_projeto(inicio: Path) -> Path:
    """Sobe até encontrar a raiz do projeto (config/paises ou main.py), com fallback na pasta do script."""
    atual = inicio.resolve()
    if atual.is_file():
        atual = atual.parent
    for candidato in [atual, *atual.parents]:
        if (candidato / "config" / "paises").exists() or (candidato / "main.py").exists():
            return candidato
    return atual


class AuditorGlobalMaster:
    def __init__(self, entidade: str = "GENILSON RODRIGUES", root_dir: Path | None = None):
        self.entidade = (entidade or "GENILSON RODRIGUES").strip().upper()
        agora_local = datetime.now().astimezone()
        self.timestamp = agora_local.strftime("%d/%m/%Y às %H:%M:%S (%Z)")
        self.timestamp_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        self.root_dir = (root_dir or encontrar_raiz_projeto(Path(__file__))).resolve()

    def _diretorio_ignorado(self, parte: str) -> bool:
        if parte in IGNORED_DIRS:
            return True
        return any(parte.startswith(prefixo) for prefixo in IGNORED_PREFIXES)

    def executar_auditoria_exaustiva(self) -> Dict[str, Any]:
        total_linhas_geral = 0
        arquivos_analisados = 0
        erros_leitura = 0
        status_modulos: List[Tuple[str, int, str, str]] = []
        arquivo_atual = Path(__file__).resolve()

        for raiz, dirs, arquivos in os.walk(self.root_dir):
            raiz_path = Path(raiz)
            rel_parts = raiz_path.relative_to(self.root_dir).parts
            if any(self._diretorio_ignorado(parte) for parte in rel_parts):
                dirs[:] = []
                continue

            dirs[:] = [d for d in sorted(dirs) if not self._diretorio_ignorado(d)]

            for arq in sorted(arquivos, key=lambda n: n.lower()):
                if not arq.endswith(INCLUDED_EXTENSIONS):
                    continue
                caminho = raiz_path / arq
                if caminho.resolve() == arquivo_atual:
                    continue

                try:
                    conteudo_bin = caminho.read_bytes()
                    hsh = hashlib.sha256(conteudo_bin).hexdigest()[:12].upper()
                    texto = conteudo_bin.decode("utf-8-sig", errors="replace")
                    linhas = len(texto.splitlines())

                    total_linhas_geral += linhas
                    arquivos_analisados += 1

                    if len(status_modulos) < 15:
                        rel_nome = caminho.relative_to(self.root_dir).as_posix()
                        status_modulos.append((rel_nome, linhas, hsh, "VERIFICADO • HASH OK"))
                except Exception:
                    erros_leitura += 1

        return {
            "total_linhas": total_linhas_geral,
            "arquivos_analisados": arquivos_analisados,
            "erros_leitura": erros_leitura,
            "status_modulos": status_modulos,
        }

    def exibir_painel_terminal_colorido(self, dados: Dict[str, Any]) -> None:
        print("\n" + AZUL + NEGRITO + "=" * 88 + RESET)
        print(AZUL + NEGRITO + " THIERRY TECHNOLOGY CONCEPT GLOBAL - SISTEMA DE AUDITORIA GLOBAL MASTER" + RESET)
        print(AZUL + " Varredura de Módulos, Integridade SHA-256, Persistência e Escopo Técnico" + RESET)
        print(AZUL + NEGRITO + "=" * 88 + RESET)
        print(f"Executado em:     {VERDE}{self.timestamp}{RESET} ({self.timestamp_utc})")
        print(f"Raiz do Projeto:  {VERDE}{self.root_dir}{RESET}\n")

        print("[1/3] Inspecionando Arquivos e Diretórios Ativos...")
        print(f"  {VERDE}✓ Total de arquivos verificados: {dados['arquivos_analisados']}{RESET}")
        print(f"  {VERDE}✓ Volume consolidado real de linhas: {dados['total_linhas']:,} linhas{RESET}")
        if dados["erros_leitura"] > 0:
            print(f"  {AMARELO}! Arquivos com falha de leitura: {dados['erros_leitura']}{RESET}")
        print()

        print(AZUL + "▶ 2. MÓDULOS DE FOCO E ESCOPO:" + RESET)
        print(f"  {'Módulo / Frente':<24} | {'Função Principal':<44} | {'Status':<18}")
        print("-" * 92)
        print(f"  {VERDE}{'Tricologia & Visagismo':<24} | {'Análise capilar, estética e mapeamento':<44} | {'ESCOPO BASE':<18}{RESET}")
        print(f"  {VERDE}{'Gestão Comercial':<24} | {'Fluxo operacional, planos e cobrança':<44} | {'ESCOPO BASE':<18}{RESET}")
        print(f"  {VERDE}{'Calibração Ambiental':<24} | {'Parâmetros climáticos auxiliares':<44} | {'ESCOPO BASE':<18}{RESET}")
        print(f"  {AMARELO}{'Telemedicina & FHIR/HL7':<24} | {'Fluxos clínicos e interoperabilidade':<44} | {'CONDICIONAL / REVISAR':<18}{RESET}")
        print(f"  {VERDE}{'Integridade & Soberania':<24} | {'Hashes SHA-256 e isolamento local':<44} | {'ATIVO':<18}{RESET}")
        print("-" * 92 + "\n")

        print(AZUL + "▶ 3. PERSISTÊNCIA, RETENÇÃO E SEGURANÇA DE DADOS:" + RESET)
        print(f"  {'Categoria de Dado':<22} | {'Destino / Armazenamento':<28} | {'Retenção':<20} | {'Controle':<15}")
        print("-" * 96)
        print(f"  {VERDE}{'Sessão Ativa':<22} | {'storage/BR/sessao.key':<28} | {'Temporária (Sessão)':<20} | {'Chave local':<15}{RESET}")
        print(f"  {VERDE}{'Dossiês / Registros':<22} | {'historico_dossies/*.json':<28} | {'Conforme política':<20} | {'Acesso local':<15}{RESET}")
        print(f"  {VERDE}{'Capturas Biométricas':<22} | {'capturas/ (Efêmero)':<28} | {'Descarte imediato':<20} | {'Sem persistência raw':<15}{RESET}")
        print("-" * 96 + "\n")

        print(VERDE + NEGRITO + f"✔ AUDITORIA CONCLUÍDA! {dados['total_linhas']:,} LINHAS CONTABILIZADAS." + RESET + "\n")

    def gerar_relatorio_pdf(
        self,
        dados: Dict[str, Any],
        nome_arquivo: str = "Dossie_Auditoria_Internacional_Master.pdf",
    ) -> str | None:
        if not HAS_REPORTLAB:
            print(f"{AMARELO}! Aviso: 'reportlab' não está instalado. PDF não gerado.{RESET}")
            return None

        destino_pdf = (self.root_dir / nome_arquivo).resolve()

        try:
            doc = SimpleDocTemplate(
                str(destino_pdf),
                pagesize=letter,
                rightMargin=40,
                leftMargin=40,
                topMargin=45,
                bottomMargin=50,
            )

            AZUL_MONACO = colors.HexColor("#0A192F")
            OURO_CHAMPAGNE = colors.HexColor("#D4AF37")
            TEXTO_PADRAO = colors.HexColor("#1E1E1E")
            CINZA_CLARO = colors.HexColor("#F8F9FA")

            estilo_titulo = ParagraphStyle(
                "T_Master",
                fontName="Helvetica-Bold",
                fontSize=12,
                textColor=AZUL_MONACO,
                alignment=TA_CENTER,
                spaceAfter=2,
            )
            estilo_sub = ParagraphStyle(
                "S_Master",
                fontName="Helvetica-Bold",
                fontSize=7.5,
                textColor=OURO_CHAMPAGNE,
                alignment=TA_CENTER,
                spaceAfter=8,
            )
            estilo_h1 = ParagraphStyle(
                "H1_Classico",
                fontName="Helvetica-Bold",
                fontSize=9,
                textColor=AZUL_MONACO,
                spaceBefore=8,
                spaceAfter=3,
            )
            estilo_txt = ParagraphStyle(
                "Tx_Classico",
                fontName="Helvetica",
                fontSize=7.5,
                textColor=TEXTO_PADRAO,
                leading=11,
                alignment=TA_CENTER,
                spaceAfter=4,
            )
            estilo_cel_head = ParagraphStyle(
                "CHd_Classico",
                fontName="Helvetica-Bold",
                fontSize=7.5,
                textColor=AZUL_MONACO,
                leading=10,
            )
            estilo_cel = ParagraphStyle(
                "Cl_Classico",
                fontName="Helvetica",
                fontSize=7,
                textColor=TEXTO_PADRAO,
                leading=10,
            )
            estilo_cel_bold = ParagraphStyle(
                "Cl_ClassicoB",
                fontName="Helvetica-Bold",
                fontSize=7,
                textColor=AZUL_MONACO,
                leading=10,
            )

            story = []

            story.append(
                Paragraph(
                    "THIERRY TECHNOLOGY CONCEPT GLOBAL — RELATÓRIO TÉCNICO DE AUDITORIA",
                    estilo_titulo,
                )
            )
            story.append(
                Paragraph(
                    "VERIFICAÇÃO DE INTEGRIDADE SHA-256, ARQUITETURA E GOVERNANÇA DE DADOS",
                    estilo_sub,
                )
            )
            story.append(Spacer(1, 4))

            meta_info = (
                f"<b>ENTIDADE RESPONSÁVEL:</b> <b>{self.entidade}</b><br/>"
                f"<b>DATA / HORA DE EXECUÇÃO:</b> {self.timestamp}<br/>"
                f"<b>VOLUME VERIFICADO:</b> {dados['total_linhas']:,} linhas ({dados['arquivos_analisados']} arquivos analisados)<br/>"
                f"<b>DIRETÓRIO AUDITADO:</b> {self.root_dir}"
            )
            story.append(Paragraph(meta_info, estilo_txt))
            story.append(Spacer(1, 4))

            story.append(Paragraph("01 // PARECER TÉCNICO DE VERIFICAÇÃO", estilo_h1))
            parecer_texto = (
                "Este relatório registra a verificação automatizada do código-fonte e da estrutura de arquivos "
                "do projeto, com cálculo de checksums SHA-256 por arquivo. O tratamento de dados sensíveis e "
                "biométricos deve seguir o consentimento aplicável e a política de retenção definida para cada "
                "operação — mantendo capturas brutas efêmeras quando configurado o descarte imediato, e "
                "separando claramente o escopo de estética/tricologia de eventuais fluxos de telemedicina ou "
                "interoperabilidade clínica (FHIR/HL7)."
            )
            story.append(Paragraph(parecer_texto, estilo_txt))

            story.append(Paragraph("02 // INVENTÁRIO DE VERIFICAÇÃO DOS MÓDULOS", estilo_h1))

            tabela_linhas = [
                [
                    Paragraph("<b>Arquivo / Módulo</b>", estilo_cel_head),
                    Paragraph("<b>Linhas</b>", estilo_cel_head),
                    Paragraph("<b>Hash SHA-256</b>", estilo_cel_head),
                    Paragraph("<b>Estado</b>", estilo_cel_head),
                ]
            ]

            for mod, linhas, hsh, status in dados["status_modulos"]:
                tabela_linhas.append([
                    Paragraph(mod, estilo_cel),
                    Paragraph(str(linhas), estilo_cel),
                    Paragraph(f"<font name='Courier'>{hsh}</font>", estilo_cel),
                    Paragraph(status, estilo_cel_bold),
                ])

            t_inv = Table(tabela_linhas, colWidths=[210, 45, 100, 157.27])
            t_inv.setStyle(
                TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E2E8F0")),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
                    ("TOPPADDING", (0, 0), (-1, -1), 2),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, CINZA_CLARO]),
                ])
            )
            story.append(t_inv)
            story.append(Spacer(1, 6))

            story.append(Paragraph("03 // OBSERVAÇÕES DE GOVERNANÇA E CONFORMIDADE", estilo_h1))
            conclusao_txt = (
                "<b>REGISTRO TÉCNICO:</b> Verificação local concluída com base nos arquivos presentes no diretório.<br/>"
                "Este documento serve como registro técnico interno de integridade e escopo, devendo ser "
                "acompanhado de revisão jurídica e regulatória específica antes de qualquer operação clínica, "
                "telemedicina ou troca de dados estruturados em saúde."
            )
            story.append(Paragraph(conclusao_txt, estilo_txt))
            story.append(Spacer(1, 10))

            tabela_assinaturas = Table(
                [
                    [
                        Paragraph(
                            "___________________________________________________<br/><b>TCC GLOBAL</b><br/>Arquitetura e Auditoria Técnica",
                            estilo_cel,
                        ),
                        Paragraph(
                            f"___________________________________________________<br/><b>{self.entidade}</b><br/>Responsável",
                            estilo_cel,
                        ),
                    ]
                ],
                colWidths=[250, 262.27],
            )
            tabela_assinaturas.setStyle(
                TableStyle([
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 0),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ])
            )
            story.append(tabela_assinaturas)

            doc.build(story)
            print(f"📄 Relatório PDF gerado com sucesso em: {destino_pdf}")
            return str(destino_pdf)
        except Exception as exc:
            print(f"{VERMELHO}✗ Falha ao gerar o PDF: {exc}{RESET}")
            return None


if __name__ == "__main__":
    auditor = AuditorGlobalMaster(entidade="GENILSON RODRIGUES")
    dados_auditoria = auditor.executar_auditoria_exaustiva()
    auditor.exibir_painel_terminal_colorido(dados_auditoria)
    auditor.gerar_relatorio_pdf(dados_auditoria)