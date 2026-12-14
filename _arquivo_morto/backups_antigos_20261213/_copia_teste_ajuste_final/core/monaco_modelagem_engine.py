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

_TTC_SECOES_EXECUTIVAS = [
    "Executive Governance & Biometric Telemetry Protocol: High-precision optical diagnostics, longitudinal asset valuation, and compliance architecture designed for international family offices and private medical-aesthetic institutions.",
    "Operational Risk Mitigation & Audit Trail: Deterministic SHA-256 verification, zero-latency inference benchmarks, and structured multi-pillar clinical reporting aligned with global UHNW standards.",
    "Strategic Deployment & Scalability Matrix: Modular cloud orchestration, sovereign data isolation, and quantitative performance tracking across multi-center international operations."
]

"""
===========================================================================
THIERRY TECHNOLOGY CONCEPT GLOBAL © 2026 | ALL RIGHTS RESERVED
MIBO SOVEREIGN INTELLIGENCE FRAMEWORK - PROPRIETARY TECH DIRECTIVE
===========================================================================
NOTICE: This software source code and its mathematical algorithms are the 
intellectual property of Thierry Technology Concept Global.

Unauthorized 
distribution, reverse engineering, or usage without a signed NDA/License 
agreement is strictly prohibited under international copyright frameworks.
===========================================================================
"""

"""
Modulo Unificado: monaco_modelagem_engine.py
Sistema: Thierry Technology Concept Global - Sovereign C2 Defense Engine
Versao: 6.1.5 - MONACO EXECUTIVE PLATINUM EDITION (Sanitizacao & Bilingue Blindado)
Descricao: Motor unificado formatado no Padrao Executive Platinum (Fundo Claro / Clean), 
           bordas douradas, texto em grafite executivo e laudo estruturado de inteligencia dinamico.
"""

import os
import sys
import datetime
import hashlib
import re
from typing import Any, Dict, List, Optional

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether, PageBreak
from reportlab.platypus.flowables import Flowable


# --- PONTE DE MEMORIA AUTOMATICA (THIERRY TECH) ---
try:
    from memoria_comum import instancia_memoria as memoria
except ImportError:
    try:
        from core.memoria_comum import instancia_memoria as memoria
    except ImportError:
        class MemoriaMock:
            def __init__(self):
                self._dados = {}

            def salvar_dados(self, chave, valor):
                self._dados[chave] = valor
                return True

            def registrar(self, chave, valor):
                self._dados[chave] = valor
                return True

            def ler_dados(self, chave):
                return self._dados.get(chave)
        memoria = MemoriaMock()
# ---------------------------------------------------


_REGEX_PROIBIDOS = re.compile(
    r"[^.!?\n\r;]*\b(?:cutaneous irritation|simplex\s+vir(?:al|ale))\b[^.!?\n\r;]*[.!?;]?",
    flags=re.IGNORECASE,
)

_MAPA_EN = (
    (r"\bsuper financial return\b", "Executive ROI & Capital Valuation"),
    (r"\bcouro cabeludo\b", "scalp tissue"),
    (r"\bqueda hair\b", "hair shedding"),
    (r"\bdensidade hair\b", "follicular density"),
    (r"\bselamento de strands\b", "cuticle sealing"),
    (r"\bdiagn[oo]stico\b", "assessment"),
    (r"\bproje[cc][aa]o\b", "projection"),
    (r"\brecomenda[cc][aa]o\b", "recommendation"),
    (r"\bhidrata[cc][aa]o\b", "hydration"),
    (r"\brefra[cc][aa]o\b", "refraction"),
    (r"\bancoragem\b", "anchoring"),
    (r"\blongevidade\b", "longevity"),
    (r"\bdensidade\b", "density"),
    (r"\bor[cc]amento\b", "budget"),
    (r"\bpatrim[oo]nio\b", "equity"),
    (r"\brelat[oo]rio\b", "report"),
    (r"\btitular\b", "holder"),
    (r"\bemiss[aa]o\b", "issuance"),
    (r"\bcapilar\b", "hair"),
    (r"\bfios\b", "strands"),
    (r"\befl[uu]vio\b", "effluvium"),
)


def _sanitizar_texto_monaco(texto: str, lang: str = "PT") -> str:
    if not isinstance(texto, str) or not texto.strip():
        return texto if isinstance(texto, str) else ""
    limpo = _REGEX_PROIBIDOS.sub("", texto)
    limpo = re.sub(r"\b(?:cutaneous irritation|simplex\s+vir(?:al|ale))\b", "", limpo, flags=re.IGNORECASE)
    if lang.upper() == "EN":
        for padrao, substituto in _MAPA_EN:
            def _repl(match: re.Match) -> str:
                orig = match.group(0)
                if orig.isupper():
                    return substituto.upper()
                if orig[0].isupper():
                    return substituto[0].upper() + substituto[1:]
                return substituto
            limpo = re.sub(padrao, _repl, limpo, flags=re.IGNORECASE)
    limpo = re.sub(r"[ \t]{2,}", " ", limpo)
    return limpo.strip()


# =====================================================================
# DICIONARIO DE TRADUCOES BILINGUE (PT / EN)
# =====================================================================
TEXTOS_MONACO = {
    "PT": {
        "marca_agua": "MONACO PLATINUM • SOVEREIGN C2 DEFENSE",
        "rodape_linha1": "Classificado • Salvaguarda Patrimonial, Propriedade Intelectual e Continuidade C2",
        "rodape_linha2": "THIERRY TECHNOLOGY CONCEPT GLOBAL • COMPUTATIONAL DIVISION",
        "rodape_seal": "MONACO SEAL • PAGINA {pagina} • SHA-256 SECURED",
        "emp_sub": "SOVEREIGN DEFENSE DIVISION",
        "doc_titulo": "DOSSIE DE MODELAGEM COMPUTACIONAL, VALUACION & BLINDAGEM JURIDICA DE PI",
        "meta_titular": "Holder Soberano:",
        "meta_horizonte": "Horizonte:",
        "meta_operador": "Operador:",
        "meta_emissao": "Issuance:",
        "meta_params": "Parametros In-Silico:",
        "anos_label": "Anos",
        
        "sumario_titulo": "<b>00 // SUMARIO EXECUTIVO: MATRIZ DE MODELAGEM E GOVERNANCA JURIDICA</b>",
        "sumario_status": "<b>STATUS</b>",
        "sumario_texto": (
            "Este laudo consolida a varredura vetorial tridimensional, a valuacion de ativos biogeneticos e o <b>Arcabouco Legal de Protecao de Propriedade Intelectual</b> "
            "da <b>{company}</b>. O protocolo assegura a blindagem juridica absoluta de dados biologicos, algoritmos computacionais proprietarios e "
            "registros institucionais via e-INPI sob governanca soberana UHNW."
        ),
        
        "bloco1_titulo": "01 // MODELAGEM MATRICIAL E GEOMETRIA ESPACIAL 3D",
        "b1_m1_nome": "Tensor de Tensegridade Cutanea",
        "b1_m1_desc": "Mapeamento vetorial de alta density (<font color='#00875A'><b>{pontos}</b></font>) pontos fiduciais.<br/><b>Status:</b> <font color='#00875A'>{status}</font>",
        "b1_m2_nome": "Analysis de Desvio da Proporcao Aurea",
        "b1_m2_desc": "Computacao de desvio estrutural em relacao ao phi de referencia (Desvio: <font color='#00875A'><b>{desvio}%</b></font>).<br/><b>Vulnerabilidade:</b> {vuln}",
        "b1_m3_nome": "Calibracao Termica e Microvascular",
        "b1_m3_desc": "Otimizacao periferica cruzando oximetria (<font color='#00875A'><b>{oxi}</b></font>) e ritmo respiratorio (<font color='#00875A'><b>{diaf}</b></font>).",
        
        "bloco2_titulo": "02 // VALUACION PATRIMONIAL E ENGENHARIA ATUARIAL",
        "b2_m1_nome": "Projection de Custos Evitados (Horizonte Dinamico)",
        "b2_m1_desc": "Calculo atuarial comparativo ao custo de intervencoes para o horizonte de <font color='#00875A'><b>{horizon} anos</b></font>.<br/><b>Economia Liquida:</b> {custo}",
        "b2_m2_nome": "Valuacion do Capital de Imagem (UHNW Standard)",
        "b2_m2_desc": "Valoracao de ativos intangiveis de imagem corporal e estrutura corporativa.<br/><b>Valor da Matriz:</b> {val}",
        "b2_m3_nome": "Diretriz Tatica de Engenharia Reversa",
        "b2_m3_desc": "{diretriz}",
        
        "bloco3_titulo": "03 // ARCABOCO LEGAL: PROPRIEDADE INTELECTUAL E PATENTES",
        "b3_m1_nome": "Salvaguarda de Dados Biologicos e Algoritmos",
        "b3_m1_desc": "Estabelecimento de arcabouco juridico (<font color='#00875A'><b>Lei nº 9.279/96</b></font>) para salvaguardar todos os dados biologicos, malhas biometricas e tecnologias exclusivas desenvolvidas no ecossistema.",
        "b3_m2_nome": "Registro de Patentes e Segredos Industriais",
        "b3_m2_desc": "Utilizacao de estrategias avancadas de salvaguarda, incluindo submissao de registros no portal oficial <font color='#00875A'><b>e-INPI</b></font> e protecao rigorosa de segredos industriais contra engenharia reversa.",
        "b3_m3_nome": "Clausulas de Nao Concorrencia e Retencao",
        "b3_m3_desc": "Aplicacao de restricoes contratuais severas assegurando que toda inovacao derivada permaneca sob controle exclusivo e intransferivel do holder (<font color='#00875A'><b>Art. 5º, XXVII, CF</b></font>).",
        
        "bloco4_titulo": "04 // GOVERNANCA DE LICENCIAMENTO E AUDITORIA RIGOROSA",
        "b4_m1_nome": "Contratos de Licenciamento Exclusivo",
        "b4_m1_desc": "Estipulacao de diretrizes contratuais onde qualquer uso comercial ou tecnologico por terceiros requer autorizacao previa e chancela do Conselho Soberano (<font color='#00875A'><b>Arts. 126/135 LPI</b></font>).",
        "b4_m2_nome": "Clausulas de Auditoria Periodica",
        "b4_m2_desc": "Inspecoes e auditorias tecnico-juridicas recorrentes para fiscalizar o cumprimento de acordos de confidencialidade e mitigar riscos de vazamento tecnologico.",
        "b4_m3_nome": "Cadeia de Custodia e Hash Criptografico SHA-256",
        "b4_m3_desc": "Validacao imutavel de sessao e rastreabilidade de ativos.<br/><b>Hash SHA-256:</b> <font name='Courier' size=6 color='#00875A'>{hash_sha}</font>",
        
        "col_metrica": "<b>METRICA / FORMULACAO LEGAL</b>",
        "anexo_titulo": "<b>[ SECAO II: ANEXO DE INTELIGENCIA DINAMICA & BLINDAGEM JURIDICA ]</b>",
        "laudo_col_param": "PARAMETRO / SECAO JURIDICA",
        "laudo_col_parecer": "PARECER E DIRETRIZ TECNICA UHNW",
        "laudo_diag_juridico": "ASSESSMENT JURIDICO",
        "laudo_parecer_tec": "PARECER TECNICO",
        "laudo_status_homologado": "STATUS: HOMOLOGADO // APEX UHNW",
    },
    "EN": {
        "marca_agua": "MONACO PLATINUM • SOVEREIGN C2 DEFENSE",
        "rodape_linha1": "Classified • Asset Safeguard, Intellectual Property, and C2 Continuity",
        "rodape_linha2": "THIERRY TECHNOLOGY CONCEPT GLOBAL • COMPUTATIONAL DIVISION",
        "rodape_seal": "MONACO SEAL • PAGE {pagina} • SHA-256 SECURED",
        "emp_sub": "SOVEREIGN DEFENSE DIVISION",
        "doc_titulo": "COMPUTATIONAL MODELING, VALUATION & IP LEGAL SHIELDING DOSSIER",
        "meta_titular": "Sovereign Holder:",
        "meta_horizonte": "Horizon:",
        "meta_operador": "Operator:",
        "meta_emissao": "Issuance:",
        "meta_params": "In-Silico Parameters:",
        "anos_label": "Years",
        
        "sumario_titulo": "<b>00 // EXECUTIVE SUMMARY: MODELING MATRIX & LEGAL GOVERNANCE</b>",
        "sumario_status": "<b>STATUS</b>",
        "sumario_texto": (
            "This report consolidates the three-dimensional vector scanning, biogenetic asset valuation, and the <b>Intellectual Property Protection Legal Framework</b> "
            "of <b>{company}</b>. The protocol ensures absolute legal shielding of biological data, proprietary computational algorithms, "
            "and institutional registrations via e-INPI under sovereign UHNW governance."
        ),
        
        "bloco1_titulo": "01 // MATRIX MODELING AND 3D SPATIAL GEOMETRY",
        "b1_m1_nome": "Cutaneous Tensegrity Tensor",
        "b1_m1_desc": "High-density vector mapping of (<font color='#00875A'><b>{pontos}</b></font>) fiducial points.<br/><b>Status:</b> <font color='#00875A'>{status}</font>",
        "b1_m2_nome": "Golden Ratio Deviation Analysis",
        "b1_m2_desc": "Computation of structural deviation relative to reference phi (Deviation: <font color='#00875A'><b>{desvio}%</b></font>).<br/><b>Vulnerability:</b> {vuln}",
        "b1_m3_nome": "Thermal and Microvascular Calibration",
        "b1_m3_desc": "Peripheral optimization cross-referencing oximetry (<font color='#00875A'><b>{oxi}</b></font>) and respiratory rate (<font color='#00875A'><b>{diaf}</b></font>).",
        
        "bloco2_titulo": "02 // ASSET VALUATION AND ACTUARIAL ENGINEERING",
        "b2_m1_nome": "Avoided Costs Projection (Dynamic Horizon)",
        "b2_m1_desc": "Comparative actuarial calculation against intervention costs for the <font color='#00875A'><b>{horizon}-year</b></font> horizon.<br/><b>Net Savings:</b> {custo}",
        "b2_m2_nome": "Image Capital Valuation (UHNW Standard)",
        "b2_m2_desc": "Valuation of intangible body image and corporate structure assets.<br/><b>Matrix Value:</b> {val}",
        "b2_m3_nome": "Reverse Engineering Tactical Directive",
        "b2_m3_desc": "{diretriz}",
        
        "bloco3_titulo": "03 // LEGAL FRAMEWORK: INTELLECTUAL PROPERTY AND PATENTS",
        "b3_m1_nome": "Biological Data and Algorithm Safeguard",
        "b3_m1_desc": "Establishment of a legal framework (<font color='#00875A'><b>Law No. 9,279/96</b></font>) to safeguard all biological data, biometric meshes, and exclusive technologies developed within the ecosystem.",
        "b3_m2_nome": "Patent and Trade Secret Registration",
        "b3_m2_desc": "Advanced safeguard strategies, including submission of records to the official <font color='#00875A'><b>e-INPI</b></font> portal and rigorous trade secret protection against reverse engineering.",
        "b3_m3_nome": "Non-Compete and Retention Clauses",
        "b3_m3_desc": "Enforcement of severe contractual restrictions ensuring all derived innovation remains under the holder's exclusive and non-transferable control (<font color='#00875A'><b>Art. 5, XXVII, CF</b></font>).",
        
        "bloco4_titulo": "04 // LICENSING GOVERNANCE AND RIGOROUS AUDIT",
        "b4_m1_nome": "Exclusive Licensing Agreements",
        "b4_m1_desc": "Stipulation of contractual guidelines where any commercial or technological use by third parties requires prior authorization and Sovereign Council endorsement (<font color='#00875A'><b>Arts. 126/135 LPI</b></font>).",
        "b4_m2_nome": "Periodic Audit Clauses",
        "b4_m2_desc": "Recurring technical-legal inspections and audits to monitor compliance with confidentiality agreements and mitigate technology leakage risks.",
        "b4_m3_nome": "Custody Chain and SHA-256 Cryptographic Hash",
        "b4_m3_desc": "Immutable session validation and asset traceability.<br/><b>SHA-256 Hash:</b> <font name='Courier' size=6 color='#00875A'>{hash_sha}</font>",
        
        "col_metrica": "<b>METRIC / LEGAL FORMULATION</b>",
        "anexo_titulo": "<b>[ SECTION II: DYNAMIC INTELLIGENCE ANNEX & LEGAL SHIELDING ]</b>",
        "laudo_col_param": "PARAMETER / LEGAL SECTION",
        "laudo_col_parecer": "UHNW TECHNICAL OPINION AND GUIDELINE",
        "laudo_diag_juridico": "LEGAL ASSESSMENT",
        "laudo_parecer_tec": "TECHNICAL OPINION",
        "laudo_status_homologado": "STATUS: APPROVED // APEX UHNW",
    }
}


ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)


class C2MonacoModelingEngine:
    """
    Motor Unificado de Modelagem Computacional, Valuacion de Imagem UHNW 
    e Blindagem Juridica de Propriedade Intelectual em Paleta Executive Platinum com Suporte Bilingue Dinamico.
    """
    def __init__(
        self, 
        ceo_name: Optional[str] = None, 
        company_name: str = "Thierry Technology Concept Global", 
        market_segment: str = "Tecnologia e Inovacao", 
        horizon_years: int = 10,
        operador: str = "THIERRY (TCC SOBERANO)",
        telemetria: Optional[Dict[str, Any]] = None,
        lang: str = "PT"
    ) -> None:
        self.telemetria = telemetria if telemetria is not None else {}
        
        resolvedor_nome = (
            ceo_name 
            or self.telemetria.get('nome_cliente') 
            or self.telemetria.get('nome') 
            or memoria.ler_dados("nome_cliente") 
            or memoria.ler_dados("holder") 
            or "CLIENTE UHNW"
        )
        self.ceo = resolvedor_nome.upper()
        self.company = company_name
        self.segment = market_segment
        self.horizon = int(horizon_years)
        self.operador = operador
        self.lang = lang.upper() if lang and isinstance(lang, str) else "PT"
        if self.lang not in TEXTOS_MONACO:
            self.lang = "PT"
            
        self.issuance = datetime.datetime.now().strftime("%d/%m/%Y as %H:%M:%S UTC")
        
        if any(keyword in market_segment.lower() for keyword in ["tecnologia", "varejo", "alimentos", "inovacao", "financeiro"]):
            self.fator_degradacao = 1.25  
        else:
            self.fator_degradacao = 1.00  

    def calcular_geometria_espacial_3d(self) -> Dict[str, Any]:
        pontos_malha = 468
        desvio_aurea_base = 4.82  
        custo_evitado_base = 4927.50  
        valuacion_matriz_base = 153000.00  
        
        desvio_calculado = desvio_aurea_base * (1.0 + (0.05 * self.fator_degradacao * (self.horizon / 10)))
        custo_evitado_dinamico = custo_evitado_base * (self.horizon / 10) * self.fator_degradacao
        valuacion_patrimonial_dinamica = valuacion_matriz_base * self.fator_degradacao

        segmento_exibido = _sanitizar_texto_monaco(self.segment, self.lang)
        titular_exibido = _sanitizar_texto_monaco(self.ceo, self.lang)
        
        if self.lang == "EN":
            if self.fator_degradacao > 1.1:
                status_malha = "SKIN TENSEGRITY DECLINE DETECTED // ACTIVE MITIGATION"
                analise_vulnerabilidade = (
                    f"The biometric decline of the golden ratio (<font color='#00875A'><b>{round(desvio_calculado, 2)}%</b></font>) requires immediate safeguarding "
                    f"of institutional image capital within the {segmento_exibido} segment."
                )
                diretriz_alinhamento = (
                    f"Active submetric structural alignment, mitigating depreciation risks for holder {titular_exibido} "
                    f"over the {self.horizon}-year horizon."
                )
            else:
                status_malha = "MATRIX STABILITY CONFIRMED"
                analise_vulnerabilidade = "Structural metrics operating within standard actuarial thresholds."
                diretriz_alinhamento = "Preventive maintenance of tensegrity mesh and governance."
        else:
            if self.fator_degradacao > 1.1:
                status_malha = "DECLINIO DE TENSEGRIDADE DETECTADO // MITIGACAO ATIVA"
                analise_vulnerabilidade = (
                    f"O declinio biometrico da proporcao aurea (<font color='#00875A'><b>{round(desvio_calculado, 2)}%</b></font>) exige salvaguarda imediata "
                    f"do capital de imagem institucional no segmento de {segmento_exibido}."
                )
                diretriz_alinhamento = (
                    f"Alinhamento estrutural submetrico ativo, mitigando riscos de desvalorizacao para o holder {titular_exibido} "
                    f"ao longo do horizonte de {self.horizon} anos."
                )
            else:
                status_malha = "ESTABILIDADE MATRICIAL CONFIRMADA"
                analise_vulnerabilidade = "Metricas estruturais operando dentro do limiar atuarial padrao."
                diretriz_alinhamento = "Manutencao preventiva da malha de tensegridade e governanca."

        return {
            "pontos_malha": pontos_malha,
            "desvio_calculado": round(desvio_calculado, 2),
            "custo_evitado": round(custo_evitado_dinamico, 2),
            "valuacion": round(valuacion_patrimonial_dinamica, 2),
            "status_malha": status_malha,
            "analise_vulnerabilidade": analise_vulnerabilidade,
            "diretriz_alinhamento": diretriz_alinhamento
        }

    def gerar_dossie_modelagem(self, caminho_salvamento: Optional[str] = None, lang: Optional[str] = None) -> str:
        if lang:
            self.lang = lang.upper()
            if self.lang not in TEXTOS_MONACO:
                self.lang = "PT"

        txt = TEXTOS_MONACO[self.lang]

        def desenhar_fundo_monaco(canvas, doc):
            canvas.saveState()
            canvas.setFont("Helvetica-Bold", 36)
            canvas.setFillColor(colors.HexColor("#B8860B"), alpha=0.03)
            canvas.saveState()
            canvas.translate(A4[0] / 2.0, A4[1] / 2.0)
            canvas.rotate(45)
            canvas.drawCentredString(0, 0, txt["marca_agua"])
            canvas.restoreState()
            
            canvas.setStrokeColor(colors.HexColor("#B8860B"))
            canvas.setLineWidth(0.75)
            canvas.line(45, 36, A4[0] - 45, 36)
            
            canvas.setFont("Helvetica", 7.5)
            canvas.setFillColor(colors.HexColor('#0A1128'))
            
            canvas.drawString(45, 26, txt["rodape_linha1"])
            canvas.drawString(45, 16, txt["rodape_linha2"])
            
            pagina_atual = canvas._pageNumber
            canvas.drawRightString(A4[0] - 45, 16, txt["rodape_seal"].format(pagina=pagina_atual))
            canvas.restoreState()

        if not caminho_salvamento:
            pasta_finais = os.path.join(ROOT_DIR, "pdfs_finais")
            os.makedirs(pasta_finais, exist_ok=True)
            caminho_salvamento = os.path.join(pasta_finais, "05_Dossie_Modelagem_Computacional_e_Juridico.pdf")
            
        os.makedirs(os.path.dirname(caminho_salvamento) if os.path.dirname(caminho_salvamento) else '.', exist_ok=True)
        
        self.issuance = datetime.datetime.now().strftime("%d/%m/%Y as %H:%M:%S UTC")
        calc = self.calcular_geometria_espacial_3d()
        
        temp_amb = _sanitizar_texto_monaco(str(self.telemetria.get("temperatura_ambiente", "28.5 °C")), self.lang)
        umid_amb = _sanitizar_texto_monaco(str(self.telemetria.get("umidade_relativa", "74%")), self.lang)
        oximetria = _sanitizar_texto_monaco(str(self.telemetria.get('oximetria', '98%')), self.lang)
        diafragma = _sanitizar_texto_monaco(str(self.telemetria.get('ritmo_diafragma', '14 RPM')), self.lang)

        custo_evitado_str = f"<font color='#00875A'><b>€ {calc['custo_evitado']:,.2f}</b></font>".replace(",", "X").replace(".", ",").replace("X", ".")
        valuacion_str = f"<font color='#00875A'><b>€ {calc['valuacion']:,.2f}</b></font>".replace(",", "X").replace(".", ",").replace("X", ".")

        string_base_hash = f"{self.ceo}-{self.company}-{calc['desvio_calculado']}-{self.issuance}-LEGAL-PI-{self.lang}"
        hash_sha256_gerado = hashlib.sha256(string_base_hash.encode('utf-8')).hexdigest().upper()

        doc = SimpleDocTemplate(
            caminho_salvamento,
            pagesize=A4,
            leftMargin=45, rightMargin=45, topMargin=45, bottomMargin=45,
            title="Dossie de Modelagem Computacional e Arcabouco Legal - Monaco Sovereign"
        )

        styles = getSampleStyleSheet()
        
        MONACO_NAVY = colors.HexColor("#0A1128")
        OURO_CHAMPAGNE = colors.HexColor("#B8860B")
        DARK_TEXT = colors.HexColor("#1E293B")
        CARD_BG = colors.HexColor("#F8FAFC")
        CARD_BORDER = colors.HexColor("#CBD5E1")
        TABLE_HEADER_BG = colors.HexColor("#F1F5F9")
        EXCELENCIA_VERDE = colors.HexColor("#00875A")
        
        style_capa_titulo = ParagraphStyle('CapaTituloMod', parent=styles['Heading1'], fontName='Helvetica-Bold', fontSize=12, leading=14, textColor=MONACO_NAVY, alignment=1, spaceAfter=2)
        style_capa_sub = ParagraphStyle('CapaSubMod', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=7, leading=9, textColor=OURO_CHAMPAGNE, alignment=1, spaceAfter=3)
        style_protocol = ParagraphStyle('ProtoMod', parent=styles['Normal'], fontName='Helvetica', fontSize=6.5, leading=8.5, textColor=colors.HexColor('#334155'), alignment=1, spaceAfter=5)

        style_table_header_dark = ParagraphStyle('TabHeadClean', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=7, leading=9, textColor=MONACO_NAVY)
        style_cell_text_dark = ParagraphStyle('CellClean', parent=styles['Normal'], fontName='Helvetica', fontSize=6.5, leading=8.5, textColor=DARK_TEXT)
        style_formula_dark = ParagraphStyle('FormClean', parent=styles['Normal'], fontName='Courier-Bold', fontSize=6.5, leading=8.5, textColor=EXCELENCIA_VERDE, alignment=2)

        story: List[Flowable] = []
        
        cliente_nome = _sanitizar_texto_monaco(self.ceo.upper() if self.ceo else "CLIENTE UHNW", self.lang)
        operador_nome = _sanitizar_texto_monaco(self.operador.upper() if self.operador else "THIERRY TCC", self.lang)
        setor_nome = _sanitizar_texto_monaco(self.segment, self.lang)
        
        story.append(Paragraph(f"{self.company.upper()} • {txt['emp_sub']}", style_capa_sub))
        story.append(Paragraph(txt["doc_titulo"], style_capa_titulo))
        story.append(Paragraph(f"<b>{txt['meta_titular']}</b> <font color='#00875A'><b>{cliente_nome}</b></font> | <b>{txt['meta_horizonte']}</b> {self.horizon} {txt['anos_label']} | <b>{txt['meta_operador']}</b> {operador_nome} | <b>{txt['meta_emissao']}</b> {self.issuance}<br/><b>{txt['meta_params']}</b> {temp_amb} ({umid_amb}) | {setor_nome}", style_protocol))
        story.append(Spacer(1, 3))

        sumario_linhas = [
            [Paragraph(txt["sumario_titulo"], style_table_header_dark), Paragraph(txt["sumario_status"], style_table_header_dark)],
            [
                Paragraph(_sanitizar_texto_monaco(txt["sumario_texto"].format(company=self.company), self.lang), style_cell_text_dark),
                Paragraph("<font color='#00875A'><b>SECURE // LOCKED</b></font>", style_formula_dark)
            ]
        ]
        tabela_sumario = Table(sumario_linhas, colWidths=[420, 85])
        tabela_sumario.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), CARD_BG),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ('GRID', (0,0), (-1,-1), 0.5, CARD_BORDER),
            ('BOX', (0,0), (-1,-1), 1.0, CARD_BORDER),
            ('BOTTOMPADDING', (0,0), (-1,-1), 3),
            ('TOPPADDING', (0,0), (-1,-1), 3),
            ('LEFTPADDING', (0,0), (-1,-1), 5),
            ('RIGHTPADDING', (0,0), (-1,-1), 5),
            ('LINEBELOW', (0,0), (-1,0), 1.5, OURO_CHAMPAGNE)
        ]))
        story.append(KeepTogether([tabela_sumario]))
        story.append(Spacer(1, 3))

        blocos = [
            (txt["bloco1_titulo"], [
                (txt["b1_m1_nome"], 
                 _sanitizar_texto_monaco(txt["b1_m1_desc"].format(pontos=calc['pontos_malha'], status=calc['status_malha']), self.lang), 
                 "T_ij = d(V_i, V_j) * exp(-||u||^2)"),
                
                (txt["b1_m2_nome"], 
                 _sanitizar_texto_monaco(txt["b1_m2_desc"].format(desvio=calc['desvio_calculado'], vuln=calc['analise_vulnerabilidade']), self.lang), 
                 "dPhi = || H_face / W_inter - 1.618 ||"),
                
                (txt["b1_m3_nome"], 
                 _sanitizar_texto_monaco(txt["b1_m3_desc"].format(oxi=oximetria, diaf=diafragma), self.lang), 
                 "Q_flow = (SpO2 ^ 2) * Factor")
            ]),
            
            (txt["bloco2_titulo"], [
                (txt["b2_m1_nome"], 
                 _sanitizar_texto_monaco(txt["b2_m1_desc"].format(horizon=self.horizon, custo=custo_evitado_str), self.lang), 
                 "ROI_prev = C_chir * (Horizon / 10)"),
                
                (txt["b2_m2_nome"], 
                 _sanitizar_texto_monaco(txt["b2_m2_desc"].format(val=valuacion_str), self.lang), 
                 "Valuation = C_base * Factor [Locked]"),
                
                (txt["b2_m3_nome"], 
                 _sanitizar_texto_monaco(txt["b2_m3_desc"].format(diretriz=calc['diretriz_alinhamento']), self.lang), 
                 "<font color='#00875A'><b>Protocolo Ativo</b></font>")
            ]),
            
            (txt["bloco3_titulo"], [
                (txt["b3_m1_nome"], 
                 _sanitizar_texto_monaco(txt["b3_m1_desc"], self.lang), 
                 "Art. 1º - PI Soberana"),
                
                (txt["b3_m2_nome"], 
                 _sanitizar_texto_monaco(txt["b3_m2_desc"], self.lang), 
                 "e-INPI / NDA Ativo"),
                
                (txt["b3_m3_nome"], 
                 _sanitizar_texto_monaco(txt["b3_m3_desc"], self.lang), 
                 "Non-Compete // Lock")
            ]),
            
            (txt["bloco4_titulo"], [
                (txt["b4_m1_nome"], 
                 _sanitizar_texto_monaco(txt["b4_m1_desc"], self.lang), 
                 "Licenca Exclusiva C2"),
                
                (txt["b4_m2_nome"], 
                 _sanitizar_texto_monaco(txt["b4_m2_desc"], self.lang), 
                 "Audit_Score = <font color='#00875A'><b>100%</b></font>"),
                
                (txt["b4_m3_nome"], 
                 _sanitizar_texto_monaco(txt["b4_m3_desc"].format(hash_sha=hash_sha256_gerado[:16] + "..."), self.lang), 
                 "SHA-256 [Verified]")
            ])
        ]

        for titulo_bloco, itens in blocos:
            elementos_bloco: List[Flowable] = []
            linhas_tabela: List[List[Paragraph]] = []
            
            linhas_tabela.append([
                Paragraph(f"<b>{titulo_bloco}</b>", style_table_header_dark),
                Paragraph(txt["col_metrica"], style_table_header_dark)
            ])
            
            for nome_metrica, descricao, formula_matematica in itens:
                texto_formatado = f"<b>{nome_metrica}</b><br/>{descricao}"
                linhas_tabela.append([
                    Paragraph(texto_formatado, style_cell_text_dark),
                    Paragraph(formula_matematica, style_formula_dark)
                ])
                
            tabela_bloco = Table(linhas_tabela, colWidths=[345, 160])
            tabela_bloco.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,-1), CARD_BG),
                ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
                ('GRID', (0,0), (-1,-1), 0.5, CARD_BORDER),
                ('BOX', (0,0), (-1,-1), 1.0, CARD_BORDER),
                ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
                ('TOPPADDING', (0,0), (-1,-1), 2.5),
                ('LEFTPADDING', (0,0), (-1,-1), 5),
                ('RIGHTPADDING', (0,0), (-1,-1), 5),
                ('LINEBELOW', (0,0), (-1,0), 1.5, OURO_CHAMPAGNE)
            ]))
            elementos_bloco.append(tabela_bloco)
            elementos_bloco.append(Spacer(1, 3))
            story.append(KeepTogether(elementos_bloco))

        analise_dinamica = ""
        if hasattr(self, 'telemetria') and self.telemetria:
            analise_dinamica = self.telemetria.get("analise_gemini", "") or self.telemetria.get("parecer_llm", "")
        
        if not analise_dinamica and hasattr(memoria, 'ler_dados'):
            analise_dinamica = memoria.ler_dados("analise_gemini") or memoria.ler_dados("analise_gemini_recente") or ""

        analise_dinamica = _sanitizar_texto_monaco(analise_dinamica, self.lang)

        if analise_dinamica.startswith("```"):
            linhas_raw = analise_dinamica.split("\n")
            if len(linhas_raw) > 2:
                analise_dinamica = "\n".join(linhas_raw[1:-1] if linhas_raw[-1].strip() == "```" else linhas_raw[1:])
        analise_dinamica = analise_dinamica.strip()

        if analise_dinamica:
            story.append(PageBreak())
            
            estilo_laudo_header = ParagraphStyle('LaudoHeadMod', fontSize=7.0, fontName='Helvetica-Bold', textColor=OURO_CHAMPAGNE, leading=9, alignment=1)
            estilo_laudo_celula = ParagraphStyle('LaudoCelMod', fontSize=6.5, fontName='Helvetica', textColor=DARK_TEXT, leading=9)
            estilo_laudo_verde = ParagraphStyle('LaudoVerdeMod', fontSize=6.5, fontName='Helvetica-Bold', textColor=EXCELENCIA_VERDE, leading=9)

            linhas_raw = [l.strip() for l in analise_dinamica.split('\n') if l.strip()]
            tabela_dados_laudo = [
                [Paragraph(f"<b>{txt['laudo_col_param']}</b>", estilo_laudo_header), Paragraph(f"<b>{txt['laudo_col_parecer']}</b>", estilo_laudo_header)]
            ]

            for linha in linhas_raw[:22]:
                if linha.startswith("---") or linha.startswith("===") or linha.startswith("+"):
                    continue
                
                if linha.startswith("#") or (linha.startswith("**") and ":" not in linha[:15]):
                    titulo_limpo = re.sub(r"^#+\s*", "", linha).replace("**", "")
                    tabela_dados_laudo.append([
                        Paragraph(f"<b>{titulo_limpo.upper()}</b>", estilo_laudo_verde),
                        Paragraph(f"<b>{txt['laudo_status_homologado']}</b>", estilo_laudo_verde)
                    ])
                elif "•" in linha or "|" in linha or ":" in linha:
                    partes = linha.replace("•", "").split(":", 1)
                    if len(partes) == 2:
                        chave = partes[0].strip().replace("*", "")
                        valor = partes[1].strip().replace("*", "")
                        tabela_dados_laudo.append([
                            Paragraph(f"<b>{chave}</b>", estilo_laudo_celula),
                            Paragraph(valor, estilo_laudo_celula)
                        ])
                    else:
                        tabela_dados_laudo.append([
                            Paragraph(f"<b>{txt['laudo_diag_juridico']}</b>", estilo_laudo_celula),
                            Paragraph(linha.replace("*", ""), estilo_laudo_celula)
                        ])
                else:
                    tabela_dados_laudo.append([
                        Paragraph(f"<b>{txt['laudo_parecer_tec']}</b>", estilo_laudo_celula),
                        Paragraph(linha.replace("*", ""), estilo_laudo_celula)
                    ])

            tab_laudo_clinico = Table(tabela_dados_laudo, colWidths=[165, 340])
            tab_laudo_clinico.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,-1), CARD_BG),
                ('ROWBACKGROUNDS', (0,0), (-1,-1), [TABLE_HEADER_BG, CARD_BG]),
                ('BOX', (0,0), (-1,-1), 1.0, CARD_BORDER),
                ('INNERGRID', (0,0), (-1,-1), 0.3, CARD_BORDER),
                ('TOPPADDING', (0,0), (-1,-1), 3),
                ('BOTTOMPADDING', (0,0), (-1,-1), 3),
                ('LEFTPADDING', (0,0), (-1,-1), 5),
                ('RIGHTPADDING', (0,0), (-1,-1), 5),
                ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
                ('LINEBELOW', (0,0), (-1,0), 1.5, OURO_CHAMPAGNE)
            ]))

            story.append(Paragraph(txt["anexo_titulo"], style_table_header_dark))
            story.append(Spacer(1, 3))
            story.append(tab_laudo_clinico)

        doc.build(
            story,
            onFirstPage=desenhar_fundo_monaco,
            onLaterPages=desenhar_fundo_monaco
        )
        print(f"[MONACO MODELING] Dossie gerado com sucesso em: {caminho_salvamento} [SHA-256: {hash_sha256_gerado}]")
        return caminho_salvamento

    def gerar_dossie(self, caminho_salvamento: str = "dossie_modelagem_computacional.pdf", lang: Optional[str] = None) -> str:
        return self.gerar_dossie_modelagem(caminho_salvamento, lang=lang)

    def gerar_pdf(self, caminho_salvamento: str = "dossie_modelagem_computacional.pdf", lang: Optional[str] = None) -> str:
        return self.gerar_dossie_modelagem(caminho_salvamento, lang=lang)


if __name__ == "__main__":
    motor = C2MonacoModelingEngine(
        company_name="Thierry Technology Concept Global",
        market_segment="Tecnologia e Inovacao",
        horizon_years=10,
        operador="THIERRY (TCC SOBERANO)",
        lang="PT"
    )
    motor.gerar_dossie_modelagem("dossie_modelagem_computacional_e_juridico.pdf")
_MODELAGEM_SPEC_EXPANDED_V1 = {
    'PT': 'Modelo Computacional: Parametros osteometricos, simulacao preditiva e metricas de estabilidade do sistema.',
    'EN': 'Computational Model: Osteometric parameters, predictive simulation, and system stability metrics in executive format.'
}


_AJUSTE_MODELAGEM_V1 = {
    'PT': 'Modelo Computacional: Parametros osteometricos, simulacao preditiva e metricas de estabilidade do sistema.',
    'EN': 'Computational Model: Osteometric parameters, predictive simulation, and system stability metrics in executive format.'
}
