# -*- coding: utf-8 -*-
"""
import re as _re_raiz_tric_en

def _normalizar_decimal_raiz_en(texto: str, idioma:

str = 'EN') -> str:
    if not isinstance(texto, str) or not texto:
        return

texto
    if not (idioma or '').strip().upper().startswith('EN'):
        return

texto
    protegido = _re_raiz_tric_en.sub(r'\b(\d{1.3}),(\d{3})(?!,\d{3})\b',

r'\1__RMIL__\2', texto)
    sem_data =

_re_raiz_tric_en.sub(r'\b(\d{1.2})\.(\d{1.2})\.(\d{2.4})\b',

r'\1__RDT__\2__RDT__\3', protegido)
    convertido =

_re_raiz_tric_en.sub(r'(?<![A-Za-z0-9_.])(\d+),(\d+)(?![A-Za-z0-9_])', r'\1.\2',

sem_data)
    return convertido.replace('__RDT__', '.').replace('__RMIL__', ',')Script: gerar_dossie_advogado.py
Finalidade: Gera um dossiê técnico-jurídico para apoiar a revisão de um
            advogado em dois formatos simultâneos:
            - PDF em formato A4 em `pdfs_finais/Dossie_Tecnico_Advogado.pdf`
            - Markdown em `docs/05_DOSSIE_JURIDICO_ADVOGADO.md`
            Sincronizado com as métricas de PIB (base US$ 50.000, EUR/USD),
            17 praças/enclaves, 10 vagas globais, 1 nó por vaga, perímetro de
            100 km e tolerância de 15 dias sem multa automática.
"""

import hashlib
import logging
import os
import re
import sys
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Set, Tuple, TypedDict

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (
    Flowable,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)

TITULAR_RESPONSAVEL: str = "Genilson Rodrigues"
ALIAS_PROFISSIONAL: str = "Thiêrry"
MARCA_PLATAFORMA: str = "Thierry Technology Concept Global (TCC Global)"

PASTAS_IGNORADAS: Set[str] = {
    ".git",
    "__pycache__",
    ".venv",
    "venv",
    "env",
    "node_modules",
    ".mypy_cache",
    ".pytest_cache",
    "_reserva_segura",
    "_cofre_recuperacao_zerados",
    "pdfs_finais",
    "docs",
}

EXTENSOES_TEXTO: Set[str] = {
    ".py",
    ".html",
    ".css",
    ".js",
    ".json",
    ".md",
    ".txt",
}

GLOSSARIO_TECNICO: List[Tuple[str, str]] = [
    (
        "Local-First / On-Premise",
        "Execução do software e guarda de dados no ambiente/hardware local, sem depender de nuvem externa para funcionar ou armazenar registros.",
    ),
    (
        "Zero-Retention",
        "Política/prática de não reter dados brutos ou sessões após o processamento, descartando ou limpando resíduos conforme o fluxo definido.",
    ),
    (
        "EULA / Licença B2B",
        "Contrato/condições de licença comercial de software (B2B) que regulam uso, limite de 10 vagas globais (1 nó por vaga), perímetro de 100 km, tolerância de 15 dias sem multa automática e propriedade intelectual, sem substituir o consentimento prévio do usuário final.",
    ),
    (
        "Consentimento Prévio do Usuário Final",
        "Autorização prévia, livre, informada, específica e revogável obtida do titular/avaliado antes de qualquer captura, varredura, ação clínica ou registro de dados.",
    ),
    (
        "FHIR / HL7 (Escopo Condicional)",
        "Padrões de interoperabilidade/troca de dados em saúde; quando presentes ou referenciados, aplicam-se apenas de forma condicional e quando habilitados e operados por profissional ou instituição legalmente habilitada.",
    ),
    (
        "SHA-256",
        "Função criptográfica de resumo (hash) usada para verificar integridade e gerar identificação única de arquivos ou payloads.",
    ),
    (
        "Hardware ID (HWID)",
        "Identificador associado ao hardware/máquina onde a instância é executada ou vinculada.",
    ),
    (
        "LGPD / GDPR Art. 9 / CCPA",
        "Marcos normativos de proteção de dados pessoais (Brasil, União Europeia — incluindo categorias especiais — e Califórnia, EUA), a serem conferidos conforme a operação.",
    ),
    (
        "APDP / Lei nº 1.565",
        "Autoridade/regime de proteção de dados de Mônaco citados no motor contratual; exige conferência de aplicabilidade e foro perante a lei local.",
    ),
]

ENCLAVES_17_BASE: List[Tuple[str, str, str, str, List[str]]] = [
    (
        "Mônaco",
        "Mônaco",
        "MC",
        "Enclave soberano (EUR) e referência regulatória/contratual (APDP / Lei nº 1.565)",
        ["mc", "mônaco", "monaco", "apdp", "1.565"],
    ),
    (
        "Luxemburgo",
        "Luxemburgo",
        "LU",
        "Praça financeira europeia (EUR) sob regime da UE",
        ["lu", "luxemburgo", "luxembourg"],
    ),
    (
        "Zurique / Genebra",
        "Suíça",
        "CH",
        "Praça internacional de referência (USD)",
        ["ch", "zurique", "zurich", "genebra", "suíça", "suica"],
    ),
    (
        "NY / NJ",
        "Estados Unidos (US)",
        "US",
        "Núcleo de mercado norte-americano (USD)",
        ["us", "estados unidos", "new york", "ny"],
    ),
    (
        "Oslo / Noruega",
        "Noruega",
        "NO",
        "Praça europeia fora da UE (USD)",
        ["no", "noruega", "norway"],
    ),
    (
        "Singapura",
        "Singapura",
        "SG",
        "Praça financeira e tecnológica na Ásia (USD)",
        ["sg", "singapura", "singapore"],
    ),
    (
        "Frankfurt",
        "Alemanha",
        "DE",
        "Praça europeia (EUR / GDPR)",
        ["de", "frankfurt", "alemanha", "gdpr"],
    ),
    (
        "Londres",
        "Reino Unido",
        "UK",
        "Praça no Reino Unido (USD)",
        ["uk", "londres", "london", "reino unido"],
    ),
    (
        "Paris",
        "França",
        "FR",
        "Praça europeia (EUR / GDPR)",
        ["fr", "paris", "frança", "franca"],
    ),
    (
        "Sydney",
        "Austrália",
        "AU",
        "Praça na Oceania (USD)",
        ["au", "sydney", "austrália", "australia"],
    ),
    (
        "Doha",
        "Catar",
        "QA",
        "Praça no Oriente Médio (USD)",
        ["qa", "doha", "catar", "qatar"],
    ),
    (
        "Dubai",
        "Emirados Árabes Unidos",
        "AE",
        "Praça internacional no Oriente Médio (USD)",
        ["ae", "dubai", "emirados"],
    ),
    (
        "Hong Kong",
        "China / Hong Kong",
        "HK",
        "Praça financeira asiática (USD)",
        ["hk", "hong kong"],
    ),
    (
        "União Europeia (Hub Euro)",
        "União Europeia",
        "EU",
        "Bloco econômico europeu (EUR / GDPR)",
        ["eu", "união europeia", "euro hub", "gdpr"],
    ),
    (
        "Tóquio",
        "Japão",
        "JP",
        "Praça asiática de referência (USD)",
        ["jp", "tóquio", "tokyo", "japão", "japan"],
    ),
    (
        "Seul",
        "Coreia do Sul",
        "KR",
        "Praça asiática de referência (USD)",
        ["kr", "seul", "seoul", "coreia do sul"],
    ),
    (
        "São Paulo / Matriz",
        "Brasil",
        "BR",
        "Mercado nacional (USD / LGPD)",
        ["br", "são paulo", "sao paulo", "brasil", "lgpd"],
    ),
]


class ModuloInfo(TypedDict):
    caminho: str
    linhas: int
    sha256_12: str


class PdfResumo(TypedDict):
    arquivo: str
    tamanho_kb: float
    paginas: int
    chars: int
    observacao: str


class CidadeJurisdicaoItem(TypedDict):
    indice: int
    cidade: str
    pais_jurisdicao: str
    codigo: str
    moeda: str
    pib_per_capita_usd: float
    fator_pib: float
    valor_unitario_fmt: str
    funcao: str
    no_programa: str


def _normalizar_rel(rel: str) -> str:
    return str(rel).replace("\\", "/").strip().lower()


def _carregar_metricas_oficiais(raiz: str) -> Dict[str, Any]:
    """Carrega métricas de legal/licenca.py ou contrato_global_engine.py quando disponíveis."""
    caminhos_add = [raiz, os.path.join(raiz, "legal"), os.path.join(raiz, "core")]
    for p in caminhos_add:
        if os.path.isdir(p) and p not in sys.path:
            sys.path.insert(0, p)

    pib_base = 50000.0
    val_usd = 1000000.0
    val_eur = 999999.0
    taxa_eur_usd = 0.92
    tolerancia_dias = 15
    limite_vagas = 10
    raio_km = 100
    pracas_cfg: Optional[Dict[str, Dict[str, Any]]] = None

    try:
        import legal.licenca as lic  # type: ignore

        pracas_cfg = getattr(lic, "PRACAS_17_CONFIG", None)
        tolerancia_dias = int(getattr(lic, "PRAZO_BLOQUEIO_ATRASO_DIAS", tolerancia_dias))
        cfg_global = getattr(lic, "CONFIGURACAO", {}) or {}
        tiers = cfg_global.get("GLOBAL_SOVEREIGN_TIERS", {}) or {}
        limite_vagas = int(tiers.get("limite_total_vagas_mundo", limite_vagas))
        raio_km = int(tiers.get("raio_exclusividade_km", raio_km))
    except Exception:
        pass

    try:
        import contrato_global_engine as ctr  # type: ignore

        pib_base = float(getattr(ctr, "PIB_BASE_REFERENCIA_USD", pib_base))
        val_usd = float(getattr(ctr, "VALOR_BASE_UNITARIO_USD", val_usd))
        val_eur = float(getattr(ctr, "VALOR_BASE_UNITARIO_EUR", val_eur))
        taxa_eur_usd = float(getattr(ctr, "TAXA_EUR_USD", taxa_eur_usd))
        tolerancia_dias = int(getattr(ctr, "PRAZO_BLOQUEIO_ATRASO_DIAS", tolerancia_dias))
        if not pracas_cfg:
            pracas_cfg = getattr(ctr, "PRACAS_17_CONFIG", None)
    except Exception:
        pass

    return {
        "pib_base_usd": pib_base,
        "valor_base_usd": val_usd,
        "valor_base_eur": val_eur,
        "taxa_eur_usd": taxa_eur_usd,
        "tolerancia_dias": tolerancia_dias,
        "limite_vagas": limite_vagas,
        "raio_km": raio_km,
        "pracas_cfg": pracas_cfg or {},
    }


def _extrair_texto_pdf(caminho_pdf: str) -> Tuple[int, str]:
    if not os.path.isfile(caminho_pdf) or os.path.getsize(caminho_pdf) == 0:
        return 0, ""

    for mod_nome in ("pypdf", "PyPDF2"):
        try:
            mod: Any = __import__(mod_nome)
            reader = mod.PdfReader(caminho_pdf)
            paginas: int = len(reader.pages)
            texto: str = "\n".join(str(p.extract_text() or "") for p in reader.pages)
            return paginas, texto
        except Exception:
            continue

    try:
        import fitz  # type: ignore

        doc = fitz.open(caminho_pdf)
        paginas = len(doc)
        texto = "\n".join(str(page.get_text("text") or "") for page in doc)
        doc.close()
        return paginas, texto
    except Exception:
        pass

    try:
        with open(caminho_pdf, "rb") as f:
            raw: bytes = f.read()
        trechos: List[bytes] = re.findall(rb"\(([^()]{3,200})\)", raw)
        texto_limpo: str = re.sub(
            r"\s+", " ", " ".join(t.decode("latin-1", errors="ignore") for t in trechos)
        ).strip()
        return (1 if raw.startswith(b"%PDF") else 0), texto_limpo
    except Exception:
        return 0, ""


def coletar_modulos_python(raiz: str) -> Tuple[List[ModuloInfo], int, Dict[str, int]]:
    modulos: List[ModuloInfo] = []
    total_linhas: int = 0
    por_extensao: Dict[str, int] = {}

    for atual, dirs, arquivos in os.walk(raiz):
        dirs[:] = [d for d in sorted(dirs) if d not in PASTAS_IGNORADAS]
        for nome in sorted(arquivos):
            caminho: str = os.path.join(atual, nome)
            if not os.path.isfile(caminho):
                continue
            rel: str = os.path.relpath(caminho, raiz).replace("\\", "/")
            ext: str = os.path.splitext(nome)[1].lower() or "(sem_ext)"
            por_extensao[ext] = por_extensao.get(ext, 0) + 1

            if ext == ".py":
                try:
                    with open(caminho, "rb") as fb:
                        digest: str = hashlib.sha256(fb.read()).hexdigest()[:12].upper()
                    with open(caminho, "r", encoding="utf-8", errors="replace") as ft:
                        linhas: int = sum(1 for _ in ft)
                    total_linhas += linhas
                    modulos.append({"caminho": rel, "linhas": linhas, "sha256_12": digest})
                except OSError:
                    modulos.append(
                        {"caminho": rel, "linhas": 0, "sha256_12": "ERRO_LEITURA"}
                    )

    return modulos, total_linhas, por_extensao


def _coletar_arquivos_e_corpus(raiz: str, ignorar_rels: Set[str]) -> Tuple[Set[str], str]:
    arquivos_rel_low: Set[str] = set()
    partes: List[str] = []
    ignorar_norm: Set[str] = {_normalizar_rel(p) for p in ignorar_rels if p}

    for atual, dirs, arquivos in os.walk(raiz):
        dirs[:] = [d for d in sorted(dirs) if d not in PASTAS_IGNORADAS]
        for nome in sorted(arquivos):
            caminho: str = os.path.join(atual, nome)
            if not os.path.isfile(caminho):
                continue
            rel: str = os.path.relpath(caminho, raiz).replace("\\", "/")
            rel_low: str = _normalizar_rel(rel)
            if rel_low in ignorar_norm:
                continue

            arquivos_rel_low.add(rel_low)
            arquivos_rel_low.add(nome.lower())

            ext: str = os.path.splitext(nome)[1].lower()
            try:
                if ext in EXTENSOES_TEXTO:
                    with open(caminho, "r", encoding="utf-8", errors="replace") as f:
                        partes.append(f.read())
                elif ext == ".pdf":
                    _, txt_pdf = _extrair_texto_pdf(caminho)
                    if txt_pdf:
                        partes.append(txt_pdf)
            except OSError:
                pass

    return arquivos_rel_low, "\n".join(partes)


def mapear_17_cidades_jurisdicoes(
    raiz: str, ignorar_rels: Set[str], metricas: Optional[Dict[str, Any]] = None
) -> List[CidadeJurisdicaoItem]:
    m = metricas or _carregar_metricas_oficiais(raiz)
    pib_base = float(m.get("pib_base_usd", 50000.0))
    val_usd = float(m.get("valor_base_usd", 1000000.0))
    val_eur = float(m.get("valor_base_eur", 999999.0))
    pracas_cfg: Dict[str, Dict[str, Any]] = m.get("pracas_cfg") or {}

    arquivos_low, corpus = _coletar_arquivos_e_corpus(raiz, ignorar_rels)
    corpus_low: str = corpus.lower()

    itens: List[CidadeJurisdicaoItem] = []
    for idx, (cidade_base, pais_base, codigo, funcao, termos) in enumerate(ENCLAVES_17_BASE, start=1):
        cfg = pracas_cfg.get(codigo, {})
        cidade_nome = str(cfg.get("praca") or cidade_base)
        moeda = str(cfg.get("moeda") or ("EUR" if codigo in {"MC", "LU", "DE", "FR", "EU"} else "USD")).upper()
        pib_pc = float(cfg.get("pib_per_capita_usd") or pib_base)
        fator = round(max(1.0, pib_pc / pib_base), 2)
        base_moeda = val_eur if moeda == "EUR" else val_usd
        valor_unit = round(base_moeda * fator, 2)
        simbolo = "€" if moeda == "EUR" else "US$"
        valor_fmt = f"{moeda} {simbolo} {valor_unit:,.2f} ({fator:.2f}x)"

        cod_low: str = codigo.lower()
        existe: bool = (
            bool(cfg)
            or (f"{cod_low}.json" in arquivos_low)
            or any(t in corpus_low for t in termos)
        )

        itens.append(
            {
                "indice": idx,
                "cidade": cidade_nome,
                "pais_jurisdicao": pais_base,
                "codigo": codigo,
                "moeda": moeda,
                "pib_per_capita_usd": pib_pc,
                "fator_pib": fator,
                "valor_unitario_fmt": valor_fmt,
                "funcao": funcao,
                "no_programa": "OK" if existe else "FALTA",
            }
        )

    return itens


def auditar_contrato_e_licencas(
    raiz: str, metricas: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    m = metricas or _carregar_metricas_oficiais(raiz)
    pib_base = float(m.get("pib_base_usd", 50000.0))
    tolerancia_dias = int(m.get("tolerancia_dias", 15))
    limite_vagas = int(m.get("limite_vagas", 10))
    raio_km = int(m.get("raio_km", 100))

    caminho_engine: str = os.path.join(raiz, "legal", "contrato_global_engine.py")
    if not os.path.isfile(caminho_engine):
        return {
            "engine_presente": False,
            "presentes": ["legal/contrato_global_engine.py não encontrado na raiz inspecionada."],
            "estrutura_licencas": [
                "Motor contratual não localizado para inspeção automática das cláusulas de licença."
            ],
            "nota_internacional": 2.0,
            "justificativa_nota": (
                "Nota técnica indicativa baixa (2.0/10) porque o motor do contrato não foi "
                "encontrado no caminho esperado para conferência completa."
            ),
            "atencao": [
                f"Localizar ou gerar legal/contrato_global_engine.py e submeter à revisão de advogado "
                f"(titular/responsável: {TITULAR_RESPONSAVEL} — marca/alias: {ALIAS_PROFISSIONAL} / {MARCA_PLATAFORMA})."
            ],
        }

    try:
        with open(caminho_engine, "r", encoding="utf-8", errors="replace") as f:
            codigo: str = f.read()
    except OSError as exc:
        return {
            "engine_presente": False,
            "presentes": [f"Falha ao ler contrato_global_engine.py: {exc}"],
            "estrutura_licencas": ["Não foi possível ler o arquivo do contrato."],
            "nota_internacional": 2.0,
            "justificativa_nota": "Nota técnica indicativa limitada por erro de leitura do arquivo.",
            "atencao": ["Verificar permissões e integridade do arquivo antes da revisão jurídica."],
        }

    low: str = codigo.lower()
    presentes: List[str] = []
    estrutura_licencas: List[str] = []
    atencao: List[str] = []

    pontos_positivos: int = 0
    total_criterios: int = 7

    if "eula" in low:
        presentes.append("EULA estruturado na abertura do contrato")
        pontos_positivos += 1
    if "lgpd" in low or "gdpr" in low or "ccpa" in low:
        presentes.append("Menções normativas de privacidade (LGPD / GDPR / CCPA)")
        pontos_positivos += 1
    if (
        "local-first" in low
        or "zero-retention" in low
        or "on-premise" in low
        or "efêmero" in low
        or "ephemeral" in low
    ):
        presentes.append("Descrição de operação local/controlada e descarte efêmero/retenção")
        pontos_positivos += 1
    if "mônaco" in low or "monaco" in low or "apdp" in low:
        presentes.append("Referências a Mônaco / APDP / Lei nº 1.565")
        pontos_positivos += 1

    if (
        "10 (dez) licenças" in low
        or "10 (ten) active licenses" in low
        or "10 (dez) vagas" in low
        or "10 slots" in low
    ):
        estrutura_licencas.append(
            f"Teto global de {limite_vagas} vagas/licenças (1 nó por vaga, raio de {raio_km} km)"
        )
        pontos_positivos += 1
    if "12 (doze) meses" in low or "12-month" in low:
        estrutura_licencas.append(
            f"Vigência anual de 12 meses e tolerância de {tolerancia_dias} dias sem multa automática"
        )
        pontos_positivos += 1
    if "stripe" in low or "pracas_17_config" in low or "pib_base_referencia_usd" in low:
        estrutura_licencas.append(
            f"Cobrança/gateway Stripe e 17 praças (EUR/USD) com base de PIB em US$ {pib_base:,.0f}"
        )
        pontos_positivos += 1
    if "engenharia reversa" in low or "reverse engineering" in low:
        estrutura_licencas.append(
            "Vedação expressa a cópia, clonagem, sublicenciamento e engenharia reversa"
        )

    nota_internacional: float = round(
        min(10.0, max(1.0, (pontos_positivos / total_criterios) * 8.5)), 1
    )

    justificativa_nota: str = (
        f"Nota técnica/documental indicativa: {nota_internacional:.1f} / 10,0. "
        f"Titular/responsável identificado: {TITULAR_RESPONSAVEL}, atuando sob a marca "
        f"{MARCA_PLATAFORMA} (nome/alias profissional: {ALIAS_PROFISSIONAL}). "
        f"Parâmetros alinhados: teto de {limite_vagas} vagas globais, 1 nó por vaga, bloqueio "
        f"de {raio_km} km, vigência de 12 meses, tolerância de {tolerancia_dias} dias sem multa "
        f"automática e 17 praças (EUR/USD, base de PIB US$ {pib_base:,.0f}). "
        "A validação jurídica formal por advogado continua indispensável para foro, lei "
        "aplicável, enclaves/jurisdições e dados sensíveis/biométricos."
    )

    atencao.append(
        f"Titularidade e enquadramento empresarial: confirmar quem assina e responde formalmente "
        f"({TITULAR_RESPONSAVEL} em pessoa física ou via MEI/CNPJ, sob a marca {MARCA_PLATAFORMA} / "
        f"alias {ALIAS_PROFISSIONAL}) e conferir registros (como INPI/direito autoral)."
    )
    atencao.append(
        "Separação B2B x consentimento do usuário final: validar que o licenciamento comercial B2B "
        "não se confunda com o consentimento prévio, livre, informado e revogável do usuário final "
        "(cliente/avaliado) antes de captura, varredura, ação clínica ou registro de dados."
    )
    atencao.append(
        "Delimitação de escopo (estética/visagismo/tricologia vs. telemedicina/FHIR/HL7): revisar "
        "como o foco principal em estética, visagismo e tricologia se separa de módulos ou fluxos "
        "condicionais de telemedicina e interoperabilidade (FHIR/HL7), exigindo profissional ou "
        "instituição habilitada quando aplicáveis."
    )
    atencao.append(
        "Foro, lei aplicável e exequibilidade internacional: revisar a eleição de Mônaco/APDP "
        "e a prevalência de idioma frente às leis locais do comprador e do Brasil."
    )
    atencao.append(
        "Enclaves e jurisdições: conferir como as 17 praças/enclaves e a regra de PIB (base "
        f"US$ {pib_base:,.0f}, EUR/USD) se relacionam à lei aplicável, proteção de dados e restrição "
        f"territorial de {raio_km} km."
    )
    atencao.append(
        "Dados sensíveis/biometria e responsabilidade: revisar cláusulas de consentimento prévio/"
        "expresso, DPA/responsabilidade do operador e limites de indenização/responsabilidade."
    )
    if "placeholder_licenciado" in low or "[a preencher" in low:
        atencao.append(
            "Campos em aberto: preencher identificação completa do licenciado/comprador e parâmetros "
            "finais antes da assinatura."
        )

    return {
        "engine_presente": True,
        "presentes": presentes,
        "estrutura_licencas": estrutura_licencas,
        "nota_internacional": nota_internacional,
        "justificativa_nota": justificativa_nota,
        "atencao": atencao,
    }


def avaliar_jurisdicao_internacional_1_a_100(
    raiz: str,
    auditoria_lic: Dict[str, Any],
    cidades_17: List[CidadeJurisdicaoItem],
    total_linhas: int,
    metricas: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    m = metricas or _carregar_metricas_oficiais(raiz)
    pib_base = float(m.get("pib_base_usd", 50000.0))
    tolerancia_dias = int(m.get("tolerancia_dias", 15))
    limite_vagas = int(m.get("limite_vagas", 10))
    raio_km = int(m.get("raio_km", 100))

    caminho_engine: str = os.path.join(raiz, "legal", "contrato_global_engine.py")
    codigo_low: str = ""
    if os.path.isfile(caminho_engine):
        try:
            with open(caminho_engine, "r", encoding="utf-8", errors="replace") as f:
                codigo_low = f.read().lower()
        except OSError:
            codigo_low = ""

    enclaves_ok: int = sum(1 for c in cidades_17 if c["no_programa"] == "OK")
    qtd_cidades: int = max(1, len(cidades_17))

    pts_enclaves: float = (enclaves_ok / qtd_cidades) * 25.0
    pts_motor: float = 15.0 if auditoria_lic.get("engine_presente") else 0.0
    pts_privacidade: float = (
        15.0 if any(k in codigo_low for k in ("lgpd", "gdpr", "ccpa", "apdp")) else 0.0
    )
    pts_arquitetura: float = (
        15.0
        if any(
            k in codigo_low
            for k in ("local-first", "zero-retention", "on-premise", "efêmero", "ephemeral")
        )
        else 0.0
    )
    pts_licenca: float = (
        15.0
        if any(
            k in codigo_low
            for k in (
                "10 (dez) licenças",
                "10 (ten) active licenses",
                "10 (dez) vagas",
                "10 slots",
                "12 (doze) meses",
                "stripe",
                "pracas_17_config",
            )
        )
        else 0.0
    )
    pts_pi_eula: float = (
        15.0
        if (
            "eula" in codigo_low
            and ("engenharia reversa" in codigo_low or "reverse engineering" in codigo_low)
        )
        else 0.0
    )

    nota_1_100: int = int(
        round(
            min(
                100.0,
                max(
                    1.0,
                    pts_enclaves
                    + pts_motor
                    + pts_privacidade
                    + pts_arquitetura
                    + pts_licenca
                    + pts_pi_eula,
                ),
            )
        )
    )

    texto_juridico_internacional: str = (
        f"Nota indicativa de prontidão jurisdicional internacional (varredura do sistema): "
        f"{nota_1_100} / 100 (praças/enclaves presentes: {enclaves_ok}/{qtd_cidades}; base inspecionada: "
        f"{total_linhas} linhas em .py; base de PIB US$ {pib_base:,.0f}; teto de {limite_vagas} vagas, "
        f"1 nó/vaga, {raio_km} km e tolerância de {tolerancia_dias} dias sem multa automática). "
        f"Titular/responsável: {TITULAR_RESPONSAVEL} | Marca/alias: {ALIAS_PROFISSIONAL} / {MARCA_PLATAFORMA}. "
        "Do ponto de vista jurídico internacional, este programa é um ecossistema de software "
        "focado em estética, visagismo e tricologia, com mapeamento facial/telemetria, controle "
        "perimetral e suporte condicional a fluxos de telemedicina e interoperabilidade (FHIR/HL7) "
        "quando habilitados e conduzidos por profissional ou instituição habilitada. "
        "O sistema separa licenciamento comercial B2B do consentimento prévio do usuário final e "
        "prioriza processamento local/controlado com descarte efêmero quando configurado. "
        "A execução transfronteiriça, escolha de foro/lei aplicável, adequação a cada jurisdição "
        "e tratamento de dados sensíveis/biométricos exigem revisão e validação de um advogado."
    )

    return {
        "nota_1_100": nota_1_100,
        "enclaves_ok": enclaves_ok,
        "qtd_cidades": qtd_cidades,
        "texto_juridico_internacional": texto_juridico_internacional,
    }


def auditar_pdfs(raiz: str, ignorar_rels: Set[str]) -> List[PdfResumo]:
    resumos: List[PdfResumo] = []
    ignorar_norm: Set[str] = {_normalizar_rel(p) for p in ignorar_rels if p}

    for atual, dirs, arquivos in os.walk(raiz):
        dirs[:] = [d for d in sorted(dirs) if d not in PASTAS_IGNORADAS]
        for nome in sorted(arquivos):
            if not nome.lower().endswith(".pdf"):
                continue
            caminho: str = os.path.join(atual, nome)
            rel: str = os.path.relpath(caminho, raiz).replace("\\", "/")
            if _normalizar_rel(rel) in ignorar_norm or not os.path.isfile(caminho):
                continue

            tam_bytes: int = os.path.getsize(caminho)
            paginas, texto = _extrair_texto_pdf(caminho)
            chars: int = len(texto.strip())

            if tam_bytes == 0:
                obs = "Arquivo vazio (0 bytes)"
            elif chars < 80:
                obs = "Pouco texto extraído (pode ser imagem/escaneado ou incompleto)"
            else:
                obs = "Texto extraído com sucesso"

            resumos.append(
                {
                    "arquivo": rel,
                    "tamanho_kb": round(tam_bytes / 1024.0, 2),
                    "paginas": paginas,
                    "chars": chars,
                    "observacao": obs,
                }
            )

    return resumos


def gerar_markdown_advogado(
    caminho_md: str,
    caminho_pdf: str,
    raiz: str,
    agora_utc: str,
    modulos: List[ModuloInfo],
    total_linhas: int,
    por_ext: Dict[str, int],
    auditoria_lic: Dict[str, Any],
    cidades_17: List[CidadeJurisdicaoItem],
    pdfs_encontrados: List[PdfResumo],
    avaliacao_intl: Dict[str, Any],
) -> str:
    pasta_md: str = os.path.dirname(os.path.abspath(caminho_md))
    if pasta_md:
        os.makedirs(pasta_md, exist_ok=True)

    rel_pdf: str = os.path.relpath(caminho_pdf, raiz).replace("\\", "/")
    rel_md: str = os.path.relpath(caminho_md, raiz).replace("\\", "/")

    linhas_md: List[str] = [
        "# 05 - Dossiê Técnico-Jurídico para Revisão Advocatícia",
        "",
        "> Documento técnico-documental para apoiar a revisão de advogado; não substitui parecer jurídico nem validação formal do profissional.",
        "",
        f"- **Titular / Responsável:** {TITULAR_RESPONSAVEL} (Marca/Alias: {ALIAS_PROFISSIONAL} | Plataforma: {MARCA_PLATAFORMA})",
        f"- **Raiz auditada:** `{raiz}`",
        f"- **Gerado em (UTC):** {agora_utc}",
        f"- **PDF gerado:** `{rel_pdf}`",
        f"- **Markdown gerado:** `{rel_md}`",
        f"- **Módulos `.py` encontrados:** {len(modulos)} | **Total de linhas em `.py`:** {total_linhas} | **PDFs inspecionados:** {len(pdfs_encontrados)}",
        "",
        "## 1. Visão Geral do Programa, Escopo e Arquitetura",
        f"- **Titularidade e marca:** Responsável/titular identificado como **{TITULAR_RESPONSAVEL}**, atuando sob a marca **{MARCA_PLATAFORMA}** (nome/alias profissional: **{ALIAS_PROFISSIONAL}**).",
        "- **Escopo principal e delimitação:** Plataforma voltada a estética, visagismo e tricologia, com mapeamento facial/telemetria, controle e emissão de relatórios/dossiês. Eventuais fluxos ou protocolos de telemedicina e interoperabilidade (como FHIR/HL7) são condicionais e aplicam-se apenas quando habilitados e operados por profissional ou instituição legalmente habilitada.",
        "- **Separação B2B x usuário final e dados:** O licenciamento comercial B2B rege o uso da plataforma pelo licenciado e não substitui o consentimento prévio, livre, informado e revogável do usuário final antes de captura, varredura, ação clínica ou registro, priorizando arquitetura local/controlada e descarte efêmero quando configurado.",
        "",
        "## 2. Bloco de Licenças, Estrutura e Nota de Prontidão Internacional",
        auditoria_lic["justificativa_nota"],
        "",
    ]

    for item_lic in auditoria_lic["estrutura_licencas"]:
        linhas_md.append(f"- **Licenças / Estrutura:** {item_lic}")
    for item_pres in auditoria_lic["presentes"]:
        linhas_md.append(f"- **Consta no motor:** {item_pres}")
    for item_at in auditoria_lic["atencao"]:
        linhas_md.append(f"- **Conferir com advogado:** {item_at}")

    linhas_md.extend(
        [
            "",
            "## 3. Mapeamento das 17 Praças / Enclaves, Métricas de PIB e Status",
            "",
            "| # | Código | País / Jurisdição | Praça / Enclave | Moeda | PIB per Capita (USD) | Fator PIB / Valor Unitário | Status |",
            "|---|---|---|---|---|---|---|---|",
        ]
    )
    for c in cidades_17:
        linhas_md.append(
            f"| {c['indice']} | `{c['codigo']}` | {c['pais_jurisdicao']} | {c['cidade']} | {c['moeda']} | US$ {c['pib_per_capita_usd']:,.0f} | {c['valor_unitario_fmt']} | **{c['no_programa']}** |"
        )

    linhas_md.extend(["", "## 4. Glossário Técnico", ""])
    for termo, definicao in GLOSSARIO_TECNICO:
        linhas_md.append(f"- **{termo}:** {definicao}")

    linhas_md.extend(["", "## 5. PDFs Encontrados no Projeto", ""])
    if pdfs_encontrados:
        for p in pdfs_encontrados[:25]:
            linhas_md.append(
                f"- **`{p['arquivo']}`** ({p['tamanho_kb']} KB, {p['paginas']} pág., {p['chars']} chars): {p['observacao']}"
            )
    else:
        linhas_md.append("- Nenhum outro PDF localizado fora deste relatório no momento.")

    linhas_md.extend(
        [
            "",
            "## 6. Resumo por Extensão",
            "",
            "| Extensão | Qtd. |",
            "|---|---|",
        ]
    )
    for ext, qtd in sorted(por_ext.items(), key=lambda x: (-x[1], x[0]))[:15]:
        linhas_md.append(f"| `{ext}` | {qtd} |")

    linhas_md.extend(
        [
            "",
            "## 7. Inventário de Módulos Python (`.py`)",
            "",
            "| Arquivo | Linhas | SHA-256 (12) |",
            "|---|---|---|",
        ]
    )
    for m in modulos[:120]:
        linhas_md.append(f"| `{m['caminho']}` | {m['linhas']} | `{m['sha256_12']}` |")

    if len(modulos) > 120:
        linhas_md.append(f"\n*Exibindo os primeiros 120 de {len(modulos)} arquivos `.py`.*")

    linhas_md.extend(
        [
            "",
            f"## 8. Ponto de Vista Jurídico Internacional (Nota Indicativa: {avaliacao_intl['nota_1_100']} / 100)",
            "",
            avaliacao_intl["texto_juridico_internacional"],
            "",
        ]
    )

    with open(caminho_md, "w", encoding="utf-8") as f:
        f.write("\n".join(linhas_md))

    return caminho_md


def imprimir_resumo_terminal(
    caminho_pdf: str,
    caminho_md: str,
    raiz: str,
    modulos: List[ModuloInfo],
    total_linhas: int,
    auditoria_lic: Dict[str, Any],
    cidades_17: List[CidadeJurisdicaoItem],
    pdfs_encontrados: List[PdfResumo],
    avaliacao_intl: Dict[str, Any],
) -> None:
    logger.info("=" * 72)
    logger.info("DOSSIÊ TÉCNICO-JURÍDICO PARA REVISÃO ADVOCATÍCIA")
    logger.info("=" * 72)
    logger.info(f"Titular / Responsável : {TITULAR_RESPONSAVEL} (Alias: {ALIAS_PROFISSIONAL})")
    logger.info(f"Marca da Plataforma   : {MARCA_PLATAFORMA}")
    logger.info(f"Raiz auditada         : {raiz}")
    logger.info(f"PDF gerado            : {caminho_pdf}")
    logger.info(f"Markdown gerado       : {caminho_md}")
    logger.info(f"Módulos .py           : {len(modulos)} | Total de linhas: {total_linhas}")
    logger.info(f"PDFs inspecionados   : {len(pdfs_encontrados)}")
    logger.info(f"Nota licenças         : {auditoria_lic['nota_internacional']:.1f} / 10.0 (apoio técnico)")
    logger.info("-" * 72)
    logger.info("17 PRAÇAS / ENCLAVES:")
    for c in cidades_17:
        logger.info(
            f"  {c['indice']:02d}. {c['codigo']:<5} | {c['moeda']:<3} | "
            f"{c['cidade']:<28} | {c['valor_unitario_fmt']:<28} | {c['no_programa']}"
        )
    logger.info("-" * 72)
    logger.info("GLOSSÁRIO TÉCNICO:")
    for termo, definicao in GLOSSARIO_TECNICO:
        logger.info(f"  • {termo}: {definicao}")
    logger.info("-" * 72)
    logger.info("PONTO DE VISTA JURÍDICO INTERNACIONAL (ENCERRAMENTO):")
    logger.info(f"  Nota jurisdição internacional (1 a 100): {avaliacao_intl['nota_1_100']} / 100")
    logger.info(f"  {avaliacao_intl['texto_juridico_internacional']}")
    logger.info("=" * 72)


def gerar_relatorio_advogado(
    caminho_pdf: str,
    raiz: str,
    caminho_md: str | None = None,
) -> Tuple[str, str]:
    pasta_saida: str = os.path.dirname(os.path.abspath(caminho_pdf))
    if pasta_saida:
        os.makedirs(pasta_saida, exist_ok=True)

    destino_md: str = (
        caminho_md
        if caminho_md
        else os.path.join(raiz, "docs", "05_DOSSIE_JURIDICO_ADVOGADO.md")
    )

    ignorar_rels: Set[str] = {
        os.path.relpath(caminho_pdf, raiz).replace("\\", "/"),
        os.path.relpath(destino_md, raiz).replace("\\", "/"),
    }

    metricas = _carregar_metricas_oficiais(raiz)
    modulos, total_linhas, por_ext = coletar_modulos_python(raiz)
    auditoria_lic = auditar_contrato_e_licencas(raiz, metricas=metricas)
    cidades_17 = mapear_17_cidades_jurisdicoes(raiz, ignorar_rels, metricas=metricas)
    pdfs_encontrados = auditar_pdfs(raiz, ignorar_rels)
    avaliacao_intl = avaliar_jurisdicao_internacional_1_a_100(
        raiz=raiz,
        auditoria_lic=auditoria_lic,
        cidades_17=cidades_17,
        total_linhas=total_linhas,
        metricas=metricas,
    )

    agora_utc: str = datetime.now(timezone.utc).strftime("%d/%m/%Y %H:%M:%S UTC")
    largura_util: float = float(A4[0]) - 80.0

    doc = SimpleDocTemplate(
        caminho_pdf,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=45,
        bottomMargin=45,
    )

    azul = colors.HexColor("#0A192F")
    ouro = colors.HexColor("#B8860B")
    cinza = colors.HexColor("#F4F6F9")
    borda = colors.HexColor("#CBD5E1")

    st_titulo = ParagraphStyle(
        "AdvTitulo",
        fontName="Helvetica-Bold",
        fontSize=13,
        textColor=azul,
        alignment=TA_CENTER,
        spaceAfter=3,
    )
    st_sub = ParagraphStyle(
        "AdvSub",
        fontName="Helvetica-Bold",
        fontSize=8,
        textColor=ouro,
        alignment=TA_CENTER,
        spaceAfter=10,
    )
    st_h2 = ParagraphStyle(
        "AdvH2",
        fontName="Helvetica-Bold",
        fontSize=9.5,
        textColor=azul,
        spaceBefore=10,
        spaceAfter=4,
    )
    st_txt = ParagraphStyle(
        "AdvTxt",
        fontName="Helvetica",
        fontSize=8,
        leading=11,
        alignment=TA_JUSTIFY,
        spaceAfter=4,
    )
    st_cel_h = ParagraphStyle(
        "AdvCelH", fontName="Helvetica-Bold", fontSize=7, textColor=azul, leading=9
    )
    st_cel = ParagraphStyle("AdvCel", fontName="Helvetica", fontSize=6.8, leading=8.8)

    story: List[Flowable] = [
        Paragraph("DOSSIÊ TÉCNICO-JURÍDICO PARA REVISÃO ADVOCATÍCIA", st_titulo),
        Paragraph("SISTEMA, 17 PRAÇAS/PIB, LICENÇAS E GLOSSÁRIO TÉCNICO", st_sub),
        Paragraph(
            f"<b>Titular / Responsável:</b> {TITULAR_RESPONSAVEL} "
            f"(Marca/Alias: {ALIAS_PROFISSIONAL} | Plataforma: {MARCA_PLATAFORMA})<br/>"
            f"<b>Raiz auditada:</b> {str(raiz)}<br/>"
            f"<b>Gerado em (UTC):</b> {str(agora_utc)}<br/>"
            f"<b>Módulos .py encontrados:</b> {len(modulos)} | "
            f"<b>Total de linhas em .py:</b> {total_linhas} | "
            f"<b>PDFs inspecionados:</b> {len(pdfs_encontrados)}<br/>"
            f"<b>Aviso:</b> Relatório técnico-documental para apoiar o advogado; não substitui "
            f"parecer jurídico nem validação formal do profissional.",
            st_txt,
        ),
        Paragraph("1. VISÃO GERAL DO PROGRAMA, ESCOPO E ARQUITETURA", st_h2),
        Paragraph(
            f"• <b>Titularidade e marca:</b> Responsável/titular identificado como "
            f"<b>{TITULAR_RESPONSAVEL}</b>, atuando sob a marca <b>{MARCA_PLATAFORMA}</b> "
            f"(nome/alias profissional: <b>{ALIAS_PROFISSIONAL}</b>).",
            st_txt,
        ),
        Paragraph(
            "• <b>Escopo principal e delimitação:</b> Plataforma voltada a estética, visagismo e "
            "tricologia, com mapeamento facial/telemetria, controle e emissão de relatórios/dossiês. "
            "Eventuais fluxos ou protocolos de telemedicina e interoperabilidade (como FHIR/HL7) "
            "são condicionais e aplicam-se apenas quando habilitados e operados por profissional ou "
            "instituição legalmente habilitada.",
            st_txt,
        ),
        Paragraph(
            "• <b>Separação B2B x usuário final e dados:</b> O licenciamento comercial B2B rege o "
            "uso da plataforma pelo licenciado e não substitui o consentimento prévio, livre, "
            "informado e revogável do usuário final antes de captura, varredura, ação clínica ou "
            "registro, priorizando arquitetura local/controlada e descarte efêmero quando configurado.",
            st_txt,
        ),
        Paragraph("2. BLOCO DE LICENÇAS, ESTRUTURA E NOTA DE PRONTIDÃO INTERNACIONAL", st_h2),
        Paragraph(str(auditoria_lic["justificativa_nota"]), st_txt),
    ]

    for item_lic in auditoria_lic["estrutura_licencas"]:
        story.append(Paragraph(f"• <b>Licenças / Estrutura:</b> {str(item_lic)}", st_txt))
    for item_pres in auditoria_lic["presentes"]:
        story.append(Paragraph(f"• <b>Consta no motor:</b> {str(item_pres)}", st_txt))
    for item_at in auditoria_lic["atencao"]:
        story.append(Paragraph(f"• <b>Conferir com advogado:</b> {str(item_at)}", st_txt))

    story.append(Paragraph("3. MAPEAMENTO DAS 17 PRAÇAS, MÉTRICAS DE PIB E STATUS", st_h2))
    story.append(
        Paragraph(
            f"Tabela com as 17 praças/enclaves (base de PIB US$ {float(metricas.get('pib_base_usd', 50000.0)):,.0f}, "
            "moedas EUR/USD, fator de PIB, valor unitário de referência e status no projeto):",
            st_txt,
        )
    )

    cid_rows: List[List[Paragraph]] = [
        [
            Paragraph("<b>#</b>", st_cel_h),
            Paragraph("<b>Cód.</b>", st_cel_h),
            Paragraph("<b>Praça / Enclave</b>", st_cel_h),
            Paragraph("<b>Moeda</b>", st_cel_h),
            Paragraph("<b>PIB per Capita</b>", st_cel_h),
            Paragraph("<b>Fator / Valor Unit.</b>", st_cel_h),
            Paragraph("<b>Status</b>", st_cel_h),
        ]
    ]
    for c in cidades_17:
        cid_rows.append(
            [
                Paragraph(str(c["indice"]), st_cel),
                Paragraph(str(c["codigo"]), st_cel),
                Paragraph(str(c["cidade"]), st_cel),
                Paragraph(str(c["moeda"]), st_cel),
                Paragraph(f"US$ {c['pib_per_capita_usd']:,.0f}", st_cel),
                Paragraph(str(c["valor_unitario_fmt"]), st_cel),
                Paragraph(str(c["no_programa"]), st_cel),
            ]
        )

    t_cid = Table(
        cid_rows,
        colWidths=[
            largura_util * 0.05,
            largura_util * 0.08,
            largura_util * 0.25,
            largura_util * 0.09,
            largura_util * 0.16,
            largura_util * 0.28,
            largura_util * 0.09,
        ],
    )
    t_cid.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E2E8F0")),
                ("GRID", (0, 0), (-1, -1), 0.5, borda),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, cinza]),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("PADDING", (0, 0), (-1, -1), 2.5),
            ]
        )
    )
    story.append(t_cid)

    story.append(Paragraph("4. GLOSSÁRIO TÉCNICO", st_h2))
    for termo, definicao in GLOSSARIO_TECNICO:
        story.append(Paragraph(f"• <b>{termo}:</b> {definicao}", st_txt))

    story.append(Paragraph("5. PDFS ENCONTRADOS NO PROJETO", st_h2))
    if pdfs_encontrados:
        for p in pdfs_encontrados[:25]:
            story.append(
                Paragraph(
                    f"• <b>{str(p['arquivo'])}</b> ({p['tamanho_kb']} KB, {p['paginas']} pág., "
                    f"{p['chars']} chars): {str(p['observacao'])}",
                    st_txt,
                )
            )
    else:
        story.append(
            Paragraph("Nenhum outro PDF localizado fora deste relatório no momento.", st_txt)
        )

    story.append(Paragraph("6. RESUMO POR EXTENSÃO", st_h2))
    ext_rows: List[List[Paragraph]] = [
        [Paragraph("<b>Extensão</b>", st_cel_h), Paragraph("<b>Qtd.</b>", st_cel_h)]
    ]
    for ext, qtd in sorted(por_ext.items(), key=lambda x: (-x[1], x[0]))[:15]:
        ext_rows.append([Paragraph(str(ext), st_cel), Paragraph(str(qtd), st_cel)])

    t_ext = Table(ext_rows, colWidths=[largura_util * 0.70, largura_util * 0.30])
    t_ext.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E2E8F0")),
                ("GRID", (0, 0), (-1, -1), 0.5, borda),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, cinza]),
                ("PADDING", (0, 0), (-1, -1), 3),
            ]
        )
    )
    story.append(t_ext)

    story.append(Paragraph("7. INVENTÁRIO DE MÓDULOS PYTHON (.PY)", st_h2))
    py_rows: List[List[Paragraph]] = [
        [
            Paragraph("<b>Arquivo</b>", st_cel_h),
            Paragraph("<b>Linhas</b>", st_cel_h),
            Paragraph("<b>SHA-256 (12)</b>", st_cel_h),
        ]
    ]
    for m in modulos[:120]:
        py_rows.append(
            [
                Paragraph(str(m["caminho"]), st_cel),
                Paragraph(str(m["linhas"]), st_cel),
                Paragraph(f"<font name='Courier'>{str(m['sha256_12'])}</font>", st_cel),
            ]
        )

    t_py = Table(py_rows, colWidths=[largura_util * 0.62, largura_util * 0.13, largura_util * 0.25])
    t_py.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E2E8F0")),
                ("GRID", (0, 0), (-1, -1), 0.5, borda),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, cinza]),
                ("PADDING", (0, 0), (-1, -1), 2.5),
            ]
        )
    )
    story.append(t_py)

    if len(modulos) > 120:
        story.append(Spacer(1, 4))
        story.append(
            Paragraph(
                f"<i>Exibindo os primeiros 120 de {len(modulos)} arquivos .py.</i>",
                st_txt,
            )
        )

    story.append(
        Paragraph(
            f"8. PONTO DE VISTA JURÍDICO INTERNACIONAL (NOTA INDICATIVA: {avaliacao_intl['nota_1_100']} / 100)",
            st_h2,
        )
    )
    story.append(Paragraph(str(avaliacao_intl["texto_juridico_internacional"]), st_txt))

    doc.build(story)

    gerar_markdown_advogado(
        caminho_md=destino_md,
        caminho_pdf=caminho_pdf,
        raiz=raiz,
        agora_utc=agora_utc,
        modulos=modulos,
        total_linhas=total_linhas,
        por_ext=por_ext,
        auditoria_lic=auditoria_lic,
        cidades_17=cidades_17,
        pdfs_encontrados=pdfs_encontrados,
        avaliacao_intl=avaliacao_intl,
    )

    imprimir_resumo_terminal(
        caminho_pdf=caminho_pdf,
        caminho_md=destino_md,
        raiz=raiz,
        modulos=modulos,
        total_linhas=total_linhas,
        auditoria_lic=auditoria_lic,
        cidades_17=cidades_17,
        pdfs_encontrados=pdfs_encontrados,
        avaliacao_intl=avaliacao_intl,
    )
    return caminho_pdf, destino_md


def executar_dossie_advogado() -> Tuple[str, str]:
    raiz: str = os.path.abspath(os.path.dirname(__file__))
    destino_pdf: str = os.path.join(raiz, "pdfs_finais", "Dossie_Tecnico_Advogado.pdf")
    destino_md: str = os.path.join(raiz, "docs", "05_DOSSIE_JURIDICO_ADVOGADO.md")
    return gerar_relatorio_advogado(destino_pdf, raiz, destino_md)


if __name__ == "__main__":
    executar_dossie_advogado()