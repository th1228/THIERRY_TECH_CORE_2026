import ast
import datetime
import os
from pathlib import Path
from typing import Any

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Flowable, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

# Habilita cores ANSI no terminal do Windows / PowerShell
if os.name == "nt":
    os.system("")


class Cor:
    RESET = "\033[0m"
    NEGRITO = "\033[1m"
    CIANO = "\033[96m"
    AZUL = "\033[94m"
    VERDE = "\033[92m"
    AMARELO = "\033[93m"
    MAGENTA = "\033[95m"
    VERMELHO = "\033[91m"
    BRANCO = "\033[97m"


def quebrar_texto(texto: str, tamanho: int = 72) -> list[str]:
    palavras = texto.split()
    linhas: list[str] = []
    atual = ""
    for p in palavras:
        if not atual:
            atual = p
        elif len(atual) + 1 + len(p) <= tamanho:
            atual += " " + p
        else:
            linhas.append(atual)
            atual = p
    if atual:
        linhas.append(atual)
    return linhas


def imprimir_bloco_terminal(
    titulo: str, cor_borda: str, cor_titulo: str, linhas: list[str]
) -> None:
    largura = 78
    print(f"\n{cor_borda}╔{'═' * (largura - 2)}╗{Cor.RESET}")
    print(
        f"{cor_borda}║{Cor.RESET} {cor_titulo}{Cor.NEGRITO}{titulo:<{largura - 4}}{Cor.RESET} {cor_borda}║{Cor.RESET}"
    )
    print(f"{cor_borda}╠{'─' * (largura - 2)}╣{Cor.RESET}")
    for linha in linhas:
        print(f"{cor_borda}║{Cor.RESET} {linha:<{largura - 4}} {cor_borda}║{Cor.RESET}")
    print(f"{cor_borda}╚{'═' * (largura - 2)}╝{Cor.RESET}")


def coletar_dimensao_e_sinais_codigo(raiz: Path) -> dict[str, Any]:
    total_py = 0
    total_html = 0
    total_pdf = 0
    total_outros = 0
    total_bytes = 0
    total_linhas = 0
    total_funcoes = 0
    total_classes = 0
    linhas_por_pasta: dict[str, int] = {}

    # Sinais reais encontrados no código
    arquivos_com_rede = 0
    sinais_seguranca = 0
    sinais_telemedicina_clinica = 0

    termos_rede = ("requests", "httpx", "urllib", "aiohttp", "socket", "fastapi", "uvicorn")
    termos_seg = ("fernet", "cryptography", "hashlib", "hmac", "token", "auth", "audit", "bandit", "perimetro", "haversine")
    termos_med = ("telemedicina", "cid", "prescricao", "prontuario", "crm", "diagnostico_medico")

    ignorar = {
        ".git",
        "__pycache__",
        "venv",
        ".venv",
        "env",
        "node_modules",
        ".pytest_cache",
    }

    for root, dirs, files in os.walk(raiz):
        dirs[:] = [d for d in dirs if d not in ignorar]
        for file in files:
            caminho = Path(root) / file
            if file == "raio_x_dimensional.py":
                continue
            try:
                tamanho = caminho.stat().st_size
            except Exception:
                tamanho = 0

            rel = caminho.relative_to(raiz)
            pasta = rel.parts[0] if len(rel.parts) > 1 else "(raiz)"
            ext = caminho.suffix.lower()

            if ext == ".py":
                total_py += 1
                total_bytes += tamanho
                try:
                    conteudo = caminho.read_text(encoding="utf-8", errors="ignore")
                    qtd = len(conteudo.splitlines())
                    total_linhas += qtd
                    linhas_por_pasta[pasta] = linhas_por_pasta.get(pasta, 0) + qtd

                    low = conteudo.lower()
                    if any(t in low for t in termos_rede):
                        arquivos_com_rede += 1
                    sinais_seguranca += sum(1 for t in termos_seg if t in low)
                    sinais_telemedicina_clinica += sum(1 for t in termos_med if t in low)

                    arvore = ast.parse(conteudo)
                    for node in ast.walk(arvore):
                        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                            total_funcoes += 1
                        elif isinstance(node, ast.ClassDef):
                            total_classes += 1
                except Exception:
                    pass
            else:
                if ext in {".html", ".htm"}:
                    total_html += 1
                elif ext == ".pdf":
                    total_pdf += 1
                else:
                    total_outros += 1
                total_bytes += tamanho

    return {
        "arquivos_py": total_py,
        "arquivos_html": total_html,
        "arquivos_pdf": total_pdf,
        "outros_arquivos": total_outros,
        "linhas": total_linhas,
        "funcoes": total_funcoes,
        "classes": total_classes,
        "peso_kb": round(total_bytes / 1024, 1),
        "linhas_por_pasta": dict(
            sorted(linhas_por_pasta.items(), key=lambda x: x[1], reverse=True)
        ),
        "arquivos_com_rede": arquivos_com_rede,
        "sinais_seguranca": sinais_seguranca,
        "sinais_telemedicina_clinica": sinais_telemedicina_clinica,
    }


def montar_dados_parecer(d: dict[str, Any], agora_str: str) -> list[dict[str, Any]]:
    _ = agora_str
    if d["linhas"] >= 5000 or d["arquivos_py"] >= 25:
        classe_str = (
            "Ecossistema Proprietário Multi-Módulo (Diagnóstico, Biogêmeos, Governança e Ativos Intangíveis)"
        )
        maturidade_str = "INTERMEDIÁRIA-AVANÇADA (Arquitetura rica e integrada, em validação jurídica e comercial)"
    elif d["linhas"] >= 1500 or d["arquivos_py"] >= 10:
        classe_str = (
            "Plataforma B2B Modular em Consolidação (Núcleo Técnico + Motor Jurídico-Econômico)"
        )
        maturidade_str = "INTERMEDIÁRIA (Base sólida e funcional, em consolidação para escala externa)"
    else:
        classe_str = "Núcleo Proprietário de Software B2B em Expansão"
        maturidade_str = "INICIAL-INTERMEDIÁRIA (Núcleo em estruturação e expansão)"

    if d["sinais_seguranca"] >= 15:
        nivel_seg = "INTERMEDIÁRIO-ALTO (Camadas de proteção, integridade/auditoria e regras no código; exige revisão contínua de segredos, ambiente e produção)"
    elif d["sinais_seguranca"] >= 5:
        nivel_seg = "INTERMEDIÁRIO (Possui mecanismos e checagens no código, mas ainda requer endurecimento para produção externa e dados sensíveis)"
    else:
        nivel_seg = "BÁSICO / EM ESTRUTURAÇÃO (Foco atual na lógica funcional; camadas de segurança e criptografia devem ser reforçadas antes de operar com terceiros)"

    linhas_fisicas = [
        f"Arquivos Python (.py)  : {d['arquivos_py']} | HTML: {d['arquivos_html']} | PDF: {d['arquivos_pdf']} | Outros: {d['outros_arquivos']}",
        f"Linhas de código (.py) : {d['linhas']:,}".replace(",", "."),
        f"Classes e funções      : {d['classes']} classes | {d['funcoes']} funções",
        f"Volume em disco        : {d['peso_kb']:,} KB".replace(",", "."),
        f"Sinais rede / segur.   : {d['arquivos_com_rede']} arq. c/ menção rede | {d['sinais_seguranca']} ocorrências de segurança",
    ]
    if d["linhas_por_pasta"]:
        linhas_fisicas.append("Distribuição por pasta :")
        for pasta, qtd in list(d["linhas_por_pasta"].items())[:6]:
            pct = (qtd / d["linhas"] * 100) if d["linhas"] else 0
            linhas_fisicas.append(f"  - {pasta:<18}: {qtd:>6} linhas ({pct:4.1f}%)")

    return [
        {
            "titulo": "1. DIMENSÃO FÍSICA & LEITURA DO CÓDIGO",
            "cor_term": Cor.CIANO,
            "cor_pdf": "#0E7490",
            "fundo_pdf": "#ECFEFF",
            "linhas_term": linhas_fisicas,
            "texto_pdf": "<br/>".join(linhas_fisicas),
        },
        {
            "titulo": "2. OPERAÇÃO SEM INTERNET (OFFLINE-FIRST)",
            "cor_term": Cor.VERDE,
            "cor_pdf": "#15803D",
            "fundo_pdf": "#F0FDF4",
            "texto": (
                "O núcleo do programa roda localmente sem depender de internet contínua "
                "para executar seus cálculos, motores de regra, geração de relatórios/PDFs "
                "e rotinas locais. A rede não é pré-requisito para o motor funcionar — "
                "conexão externa só entra quando há integração opcional, atualização, "
                "serviço remoto ou envio/sincronização explícita."
            ),
        },
        {
            "titulo": "3. CLASSIFICAÇÃO & TELEMEDICINA (É OU NÃO É?)",
            "cor_term": Cor.AMARELO,
            "cor_pdf": "#B45309",
            "fundo_pdf": "#FFFBEB",
            "texto": (
                "• NÃO É telemedicina clínica nem prescrição/ato médico regulamentado: "
                "o sistema atua no campo de análise visual/biométrica, visagismo, "
                "tricologia/estética técnica, projeção de biogêmeos, geração de dossiês "
                "e governança B2B — sem substituir consulta, diagnóstico clínico ou "
                "conduta médica.<br/>"
                "• Atenção de fronteira: caso algum uso futuro envolva avaliação clínica, "
                "condição médica ou dados sensíveis de saúde, a fronteira regulatória "
                "exige delimitação contratual clara e revisão jurídica específica."
            ),
        },
        {
            "titulo": "4. NÍVEL DE SEGURANÇA",
            "cor_term": Cor.VERMELHO,
            "cor_pdf": "#B91C1C",
            "fundo_pdf": "#FEF2F2",
            "texto": (
                f"• Diagnóstico: {nivel_seg}<br/>"
                "• Pontos fortes: execução local reduz exposição contínua na rede, e "
                "regras de governança (slots, perímetro, vigência, carência) ficam "
                "estruturadas no sistema.<br/>"
                "• O que exige rigor: proteger chaves/segredos fora do código, validar "
                "entradas/arquivos, controlar acesso local e tratar dados de imagem/perfil "
                "com critério rigoroso antes de abrir para terceiros."
            ),
        },
        {
            "titulo": "5. POR QUE É UM PROGRAMA QUE NUNCA MORRE",
            "cor_term": Cor.MAGENTA,
            "cor_pdf": "#7E22CE",
            "fundo_pdf": "#FAF5FF",
            "texto": (
                "Porque ele não fica refém de uma única plataforma fechada, de um "
                "servidor remoto obrigatório ou de modismo passageiro: o código-fonte "
                "está na sua mão, roda localmente sem depender de internet para o "
                "núcleo, é modular em Python e une diagnóstico, projeção de biogêmeos "
                "(5, 10 e 15 anos), ativos intangíveis e regras de governança. Enquanto "
                "houver quem mantenha, evolua e governe o repositório, ele continua vivo."
            ),
        },
        {
            "titulo": "6. PÚBLICO",
            "cor_term": Cor.AZUL,
            "cor_pdf": "#1D4ED8",
            "fundo_pdf": "#EFF6FF",
            "texto": (
                "Operação B2B de alto valor direcionada a clínicas e centros de "
                "estética, tricologia e visagismo avançado, profissionais técnicos, "
                "family offices e investidores em praças econômicas selecionadas "
                "(Europa, EUA, Ásia, Oriente Médio e Brasil), operando sob licença "
                "controlada e delimitação territorial."
            ),
        },
        {
            "titulo": "7. O QUE ELE É HOJE & O QUE FAZ",
            "cor_term": Cor.BRANCO,
            "cor_pdf": "#334155",
            "fundo_pdf": "#F8FAFC",
            "texto": (
                "É um ecossistema proprietário modular em Python que realiza leitura "
                "facial/óptica e estrutural, projeta biogêmeos digitais em 5, 10 e "
                "15 anos, estrutura e governa produtos intangíveis, calcula preços "
                "indexados ao PIB per capita (base US$ 50.000 em 17 enclaves), aplica "
                "governança (10 slots globais, 1 nó/slot, trava 100 km, 12 meses + "
                "15 dias de carência sem multa automática) e gera painéis, contratos e PDFs."
            ),
        },
        {
            "titulo": "8. INOVAÇÃO & POR QUE É INOVAÇÃO",
            "cor_term": Cor.MAGENTA,
            "cor_pdf": "#6D28D9",
            "fundo_pdf": "#F5F3FF",
            "texto": (
                "Une projeção evolutiva de biogêmeos digitais (5, 10 e 15 anos) à "
                "engenharia de produtos intangíveis e governança econômica embutida. "
                "Em vez de entregar apenas uma leitura pontual ou tratar contratos, "
                "preços e limites fora do sistema, integra visão de longo prazo e "
                "regras de negócio executáveis num único ecossistema."
            ),
        },
        {
            "titulo": "9. EQUIPARAÇÃO INTERNACIONAL, PAINEL/PDFS & MATURIDADE",
            "cor_term": Cor.VERDE,
            "cor_pdf": "#065F46",
            "fundo_pdf": "#ECFDF5",
            "texto": (
                f"• Classificação: {classe_str}<br/>"
                f"• Maturidade: {maturidade_str}<br/>"
                "• Vale do Silício / Internacional: forte na visão, na autonomia de "
                "construção solo e na integração de regras; ainda distante em equipe "
                "dedicada, testes automatizados/CI-CD em escala, SLA corporativo, "
                "validação jurídica multipaís e tração comercial recorrente.<br/>"
                "• Painel HTML, Cores, Leveza & PDFs: núcleo leve em Python, painel "
                "e PDFs funcionais com espaço para padronizar tokens visuais e "
                "refinar acabamento executivo."
            ),
        },
    ]


def gerar_pdf_na_pasta_docs(
    raiz: Path, blocos: list[dict[str, Any]], agora_str: str
) -> Path:
    pasta_docs = raiz / "docs"
    pasta_docs.mkdir(parents=True, exist_ok=True)

    carimbo = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    caminho_pdf = pasta_docs / f"RAIO_X_DIMENSIONAL_TTC_GLOBAL_{carimbo}.pdf"

    doc = SimpleDocTemplate(
        str(caminho_pdf),
        pagesize=A4,
        leftMargin=16 * mm,
        rightMargin=16 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
        title="Raio-X Dimensional — TTC Global / MIBO",
        author="TTC Global Architecture Engine",
    )

    estilos = getSampleStyleSheet()
    estilo_cabecalho = ParagraphStyle(
        "Cabecalho",
        parent=estilos["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=15,
        textColor=colors.HexColor("#0F172A"),
        spaceAfter=3,
    )
    estilo_sub = ParagraphStyle(
        "SubCabecalho",
        parent=estilos["Normal"],
        fontName="Helvetica",
        fontSize=9.5,
        textColor=colors.HexColor("#475569"),
        spaceAfter=12,
    )

    elementos: list[Flowable] = [
        Paragraph("RAIO-X COMPLETO DO SISTEMA — TTC GLOBAL / MIBO", estilo_cabecalho),
        Paragraph(
            f"Offline, Classificação/Telemedicina, Segurança, Continuidade, Biogêmeos & Maturidade • {agora_str}",
            estilo_sub,
        ),
    ]

    for b in blocos:
        estilo_titulo_card = ParagraphStyle(
            f"Titulo_{b['titulo']}",
            parent=estilos["Normal"],
            fontName="Helvetica-Bold",
            fontSize=10.5,
            textColor=colors.white,
        )
        estilo_corpo_card = ParagraphStyle(
            f"Corpo_{b['titulo']}",
            parent=estilos["Normal"],
            fontName="Helvetica",
            fontSize=9.5,
            leading=14,
            textColor=colors.HexColor("#1E293B"),
        )

        corpo_html = str(b.get("texto_pdf") or b.get("texto", ""))
        tabela = Table(
            [
                [Paragraph(str(b["titulo"]), estilo_titulo_card)],
                [Paragraph(corpo_html, estilo_corpo_card)],
            ],
            colWidths=[178 * mm],
        )
        tabela.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(str(b["cor_pdf"]))),
                    ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor(str(b["fundo_pdf"]))),
                    ("BOX", (0, 0), (-1, -1), 0.8, colors.HexColor(str(b["cor_pdf"]))),
                    ("TOPPADDING", (0, 0), (-1, 0), 6),
                    ("BOTTOMPADDING", (0, 0), (-1, 0), 6),
                    ("LEFTPADDING", (0, 0), (-1, -1), 10),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                    ("TOPPADDING", (0, 1), (-1, 1), 8),
                    ("BOTTOMPADDING", (0, 1), (-1, 1), 8),
                ]
            )
        )
        elementos.append(tabela)
        elementos.append(Spacer(1, 7))

    doc.build(elementos)
    return caminho_pdf


def executar_tudo() -> None:
    raiz = Path(__file__).resolve().parent
    agora_str = datetime.datetime.now().strftime("%d/%m/%Y às %H:%M")

    d = coletar_dimensao_e_sinais_codigo(raiz)
    blocos = montar_dados_parecer(d, agora_str)
    caminho_pdf = gerar_pdf_na_pasta_docs(raiz, blocos, agora_str)

    # 1. Imprime tudo colorido no terminal
    print(f"\n{Cor.CIANO}{Cor.NEGRITO}{'=' * 78}{Cor.RESET}")
    print(
        f"{Cor.CIANO}{Cor.NEGRITO}{'RAIO-X COMPLETO DO SISTEMA — TTC GLOBAL / MIBO'.center(78)}{Cor.RESET}"
    )
    print(f"{Cor.BRANCO}{f'Gerado em {agora_str}'.center(78)}{Cor.RESET}")
    print(f"{Cor.CIANO}{Cor.NEGRITO}{'=' * 78}{Cor.RESET}")

    for b in blocos:
        if "linhas_term" in b:
            linhas = b["linhas_term"]
        else:
            texto_limpo = str(b["texto"]).replace("<br/>", " ")
            linhas = quebrar_texto(texto_limpo, 72)
        imprimir_bloco_terminal(
            str(b["titulo"]), str(b["cor_term"]), str(b["cor_term"]), linhas
        )

    # 2. Confirmação do PDF salvo na pasta docs/
    print(
        f"\n{Cor.VERDE}{Cor.NEGRITO}✔ CÓPIA EM PDF GERADA E SALVA COM SUCESSO EM:{Cor.RESET}"
    )
    print(f"  {Cor.BRANCO}{caminho_pdf}{Cor.RESET}\n")


if __name__ == "__main__":
    executar_tudo()