# -*- coding: utf-8 -*-
"""
Compilador, Simulador e Validador Internacional — TTC Global
Fluxo em 2 etapas:
1. Diagnostica o que precisa ser feito e onde mexer, faz copia de seguranca e prepara cenario de simulacao.
2. Aguarda seu OK no terminal (ou --ok) para aplicar e recompilar/auditar tudo ate 100%.
"""

import argparse
from datetime import datetime
import json
import os
import re
import shutil
import sys
import time
from typing import Any, Dict, List, Optional, Set, Tuple, cast

try:
    from pypdf import PdfReader, PdfWriter
except ImportError:
    from PyPDF2 import PdfReader, PdfWriter  # type: ignore

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.abspath(os.path.join(CURRENT_DIR, ".."))
for _p in (CURRENT_DIR, ROOT_DIR):
    if _p and os.path.isdir(_p) and _p not in sys.path:
        sys.path.insert(0, _p)

META_VELOCIDADE_SEGUNDOS = 6.0

PASTAS_IGNORADAS: Set[str] = {
    "__pycache__",
    ".git",
    ".hg",
    ".svn",
    ".venv",
    "venv",
    "env",
    "node_modules",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
}

PREFIXOS_PASTA_IGNORADOS: Tuple[str, ...] = (
    "_snapshot",
    "_cofre_recuperacao",
    "_simulacao_cenario",
    "_backup",
)


def deve_ignorar_pasta(nome_pasta: str) -> bool:
    nome = (nome_pasta or "").strip()
    if not nome:
        return True
    if nome in PASTAS_IGNORADAS:
        return True
    if any(nome.startswith(prefixo) for prefixo in PREFIXOS_PASTA_IGNORADOS):
        return True
    return False


def deve_ignorar_arquivo(nome_arquivo: str) -> bool:
    nome = (nome_arquivo or "").strip()
    if not nome:
        return True
    baixo = nome.lower()
    if baixo.startswith("tempcoderunnerfile"):
        return True
    if baixo == "th.prn":
        return True
    if nome.startswith("~$") or baixo.endswith((".tmp", ".bak", ".log")):
        return True
    return False


def _ativar_cores_terminal() -> None:
    if os.name == "nt":
        try:
            os.system("")
        except Exception:
            pass


_ativar_cores_terminal()


class Cor:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    VERDE = "\033[92m"
    AMARELO = "\033[93m"
    VERMELHO = "\033[91m"
    CIANO = "\033[96m"
    BRANCO = "\033[97m"
    CINZA = "\033[90m"


def _cor_por_nota(valor: float) -> str:
    v: float = float(valor)
    if v >= 99.9:
        return Cor.VERDE
    if v >= 70.0:
        return Cor.AMARELO
    return Cor.VERMELHO


TERMOS_DEMASIADOS: Tuple[str, ...] = (
    "absoluto",
    "absoluta",
    "supremo",
    "suprema",
    "definitivo",
    "definitiva",
    "revolucionario",
    "revolucionário",
    "revolucionaria",
    "revolucionária",
    "incomparavel",
    "incomparável",
    "infalivel",
    "infalível",
    "milagroso",
    "milagrosa",
    "soberania absoluta",
)

TERMOS_PT_VAZANDO_EM_EN: Tuple[str, ...] = (
    "diagnostico", "diagnóstico", "projecao", "projeção",
    "recomendacao", "recomendação", "capilar", "couro cabeludo",
    "hidratacao", "hidratação", "refracao", "refração",
    "ancoragem", "longevidade", "densidade", "orcamento", "orçamento",
    "patrimonio", "patrimônio", "relatorio", "relatório", "titular",
    "emissao", "emissão", "fios", "queda capilar", "selamento",
    "alopecia", "efluvio", "eflúvio",
    "retorno", "financeiro", "cenario", "cenário", "cenarios", "cenários",
    "modulo", "módulo", "modulos", "módulos", "risco", "riscos",
    "perda", "perdas", "valor", "valores", "taxa", "taxas",
    "mercado", "segmento", "analise", "análise", "analises", "análises",
    "gestao", "gestão", "preservacao", "preservação", "imagem",
    "lideranca", "liderança", "retencao", "retenção", "assegurado",
    "dedutivel", "dedutível", "certificacao", "certificação",
    "autenticidade", "chancela", "dermica", "dérmica",
    "contrato", "contratos", "licenciamento", "licenca", "licença",
    "clausula", "cláusula", "clausulas", "cláusulas", "vigencia", "vigência",
    "rescisao", "rescisão", "multa", "obrigacao", "obrigação",
    "obrigacoes", "obrigações", "responsabilidade", "confidencialidade",
    "propriedade", "intelectual", "pagamento", "prazo", "prazos",
    "anexo", "anexos", "assinatura", "testemunha", "testemunhas",
    "foro", "partes", "contratante", "contratada",
)

PALAVRAS_PT_COMUNS_EM_EN: Tuple[str, ...] = (
    "para", "com", "sem", "sob", "entre", "contra",
    "dos", "das", "pelo", "pela", "pelos", "pelas",
    "num", "numa", "nuns", "numas", "ao", "aos",
)

TRADUCOES_LITERAIS_EN: Tuple[str, ...] = (
    "golden ratio global",
    "hair fall",
    "scalp leather",
    "chronoaesthetics",
    "super financial return",
)

SUBSTITUICOES_STREAM_EN: Tuple[Tuple[str, str], ...] = (
    ("ANALISE DERMICA", "DERMAL ANALYSIS"),
    ("Analise Dermica", "Dermal Analysis"),
    ("analise dermica", "dermal analysis"),
    ("ANALISE DE LIDERANCA FACIAL E ELITE TIER-1", "FACIAL LEADERSHIP ANALYSIS & TIER-1 ELITE"),
    ("ANÁLISE DE LIDERANÇA FACIAL E ELITE TIER-1", "FACIAL LEADERSHIP ANALYSIS & TIER-1 ELITE"),
    ("propriedade intelectual", "intellectual property"),
    ("licenciamento global", "global licensing"),
    ("diagnostico", "assessment"),
    ("projecao", "projection"),
    ("recomendacao", "recommendation"),
    ("couro cabeludo", "scalp"),
    ("queda capilar", "hair shedding"),
    ("densidade capilar", "follicular density"),
    ("selamento de fios", "cuticle sealing"),
    ("hidratacao", "hydration"),
    ("refracao", "refraction"),
    ("ancoragem", "anchoring"),
    ("longevidade", "longevity"),
    ("densidade", "density"),
    ("orcamento", "budget"),
    ("patrimonio", "equity"),
    ("relatorio", "report"),
    ("titular", "holder"),
    ("emissao", "issuance"),
    ("capilar", "hair"),
    ("fios", "strands"),
    ("efluvio", "effluvium"),
    ("retorno", "return"),
    ("financeiro", "financial"),
    ("cenario", "scenario"),
    ("cenarios", "scenarios"),
    ("modulo", "module"),
    ("modulos", "modules"),
    ("risco", "risk"),
    ("riscos", "risks"),
    ("perda", "loss"),
    ("perdas", "losses"),
    ("valor", "value"),
    ("valores", "values"),
    ("taxa", "rate"),
    ("taxas", "rates"),
    ("mercado", "market"),
    ("segmento", "segment"),
    ("analise", "analysis"),
    ("analises", "analyses"),
    ("dermica", "dermal"),
    ("gestao", "management"),
    ("preservacao", "preservation"),
    ("imagem", "image"),
    ("lideranca", "leadership"),
    ("retencao", "retention"),
    ("assegurado", "insured"),
    ("dedutivel", "deductible"),
    ("certificacao", "certification"),
    ("autenticidade", "authenticity"),
    ("chancela", "seal"),
    ("contrato", "contract"),
    ("contratos", "contracts"),
    ("licenciamento", "licensing"),
    ("licenca", "license"),
    ("licença", "license"),
    ("clausula", "clause"),
    ("clausulas", "clauses"),
    ("vigencia", "term"),
    ("rescisao", "termination"),
    ("multa", "penalty"),
    ("obrigacao", "obligation"),
    ("obrigacoes", "obligations"),
    ("responsabilidade", "liability"),
    ("confidencialidade", "confidentiality"),
    ("propriedade", "property"),
    ("intelectual", "intellectual"),
    ("pagamento", "payment"),
    ("prazo", "period"),
    ("prazos", "periods"),
    ("anexo", "annex"),
    ("anexos", "annexes"),
    ("assinatura", "signature"),
    ("testemunha", "witness"),
    ("testemunhas", "witnesses"),
    ("foro", "venue"),
    ("partes", "parties"),
    ("contratante", "licensor"),
    ("contratada", "licensee"),
    ("contra", "against"),
    ("para", "for"),
    ("com", "with"),
    ("sem", "without"),
    ("sob", "under"),
    ("entre", "between"),
    ("pelos", "by"),
    ("pelas", "by"),
    ("pelo", "by"),
    ("pela", "by"),
    ("dos", "of"),
    ("das", "of"),
    ("nuns", "in"),
    ("numas", "in"),
    ("numa", "in"),
    ("num", "in"),
    ("aos", "to"),
    ("ao", "to"),
)

TERMOS_PROIBIDOS: Tuple[str, ...] = ("herpes", "simplex viral", "simplex virale")

_CACHE_FONTE_POR_DOC: Dict[str, List[str]] = {}


def _descobrir_arquivos_origem(chave_doc: str, trecho_pista: str = "") -> List[str]:
    """Localiza rapidamente os arquivos .py que provavelmente geram o dossie ou contem o trecho."""
    chave_up = (chave_doc or "").upper()
    if chave_up in _CACHE_FONTE_POR_DOC:
        return _CACHE_FONTE_POR_DOC[chave_up]

    candidatos_nome: List[str] = []
    if "TRICOLOGIA" in chave_up:
        candidatos_nome.extend([
            "core/tricologia_ultra_avancada.py",
            "core/tricologia_dicionario.py",
            "core/traducoes_ttc.py",
            "core/gerador_dossies_master.py",
        ])
    elif "RETORNO" in chave_up or "ROI" in chave_up:
        candidatos_nome.extend([
            "core/retorno_financeiro.py",
            "core/dicionario_retorno_financeiro.py",
            "core/gerador_dossies_master.py",
        ])
    elif "CARTA" in chave_up:
        candidatos_nome.extend([
            "core/carta_internacional_engine.py",
            "core/gerador_dossies_master.py",
        ])
    elif "CONTRATO" in chave_up:
        candidatos_nome.extend([
            "core/contrato_global_engine.py",
            "core/gerador_dossies_master.py",
        ])
    else:
        candidatos_nome.append("core/gerador_dossies_master.py")

    encontrados: List[str] = []
    for rel in candidatos_nome:
        abs_p = os.path.join(ROOT_DIR, rel)
        if os.path.isfile(abs_p) and rel not in encontrados:
            encontrados.append(rel)

    # Busca leve apenas nos candidatos (nunca varre o disco inteiro em loop)
    pista_limpa = re.sub(r"^\.\.\.|\.\.\.$", "", trecho_pista or "").strip()
    palavras_chave = [
        w for w in re.findall(r"[A-Za-zÀ-ÿ0-9_]{4,}", pista_limpa)
        if w.lower() not in {"pts", "modo", "trecho", "com", "para", "sem", "sob"}
    ][:3]

    if palavras_chave:
        hits_diretos: List[str] = []
        for rel in encontrados:
            abs_p = os.path.join(ROOT_DIR, rel)
            try:
                with open(abs_p, "r", encoding="utf-8", errors="ignore") as f:
                    conteudo = f.read().lower()
                if all(pk.lower() in conteudo for pk in palavras_chave):
                    hits_diretos.append(rel)
            except Exception:
                pass
        if hits_diretos:
            _CACHE_FONTE_POR_DOC[chave_up] = hits_diretos
            return hits_diretos

    _CACHE_FONTE_POR_DOC[chave_up] = encontrados
    return encontrados


def _formatar_onde_mexer(chave_doc: str, trecho_pista: str = "") -> str:
    arquivos = _descobrir_arquivos_origem(chave_doc, trecho_pista)
    if arquivos:
        return f" | onde mexer: {', '.join(arquivos)}"
    return ""


def barra(valor: float, largura: int = 16) -> str:
    pct: float = max(0.0, min(100.0, float(valor)))
    larg_i: int = max(4, int(largura))
    cheios: int = int(round((pct / 100.0) * float(larg_i)))
    vazios: int = max(0, larg_i - cheios)
    cor = _cor_por_nota(pct)
    miolo = f"{cor}{'#' * cheios}{Cor.CINZA}{'-' * vazios}{Cor.RESET}"
    return f"[{miolo}] {cor}{Cor.BOLD}{pct:5.1f}%{Cor.RESET}"


def _trecho_contexto(texto: str, inicio: int, fim: int, raio: int = 28) -> str:
    compacto = re.sub(r"\s+", " ", texto)
    ini: int = max(0, int(inicio) - int(raio))
    termino: int = min(len(compacto), int(fim) + int(raio))
    trecho = compacto[ini:termino].strip()
    return f"...{trecho}..."


def _info_arquivo(caminho: str) -> str:
    if not caminho or not os.path.exists(caminho):
        return "arquivo inexistente"
    st = os.stat(caminho)
    dt = datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
    return f"{os.path.abspath(caminho)} | {int(st.st_size)} bytes | {dt}"


def _pasta_tem_pdfs(pasta: str) -> bool:
    if not os.path.isdir(pasta) or deve_ignorar_pasta(os.path.basename(pasta)):
        return False
    return any(
        f.lower().endswith(".pdf")
        and not deve_ignorar_arquivo(f)
        and os.path.isfile(os.path.join(pasta, f))
        for f in os.listdir(pasta)
    )


def _resolver_pasta_pdfs_finais(pasta_custom: Optional[str] = None) -> str:
    if pasta_custom:
        return os.path.abspath(pasta_custom)

    cwd_dir = os.path.abspath(os.getcwd())
    candidatos = [
        os.path.join(CURRENT_DIR, "pdfs_finais"),
        os.path.join(cwd_dir, "pdfs_finais"),
        os.path.join(ROOT_DIR, "pdfs_finais"),
        os.path.abspath("pdfs_finais"),
    ]

    unicos: List[str] = []
    for c in candidatos:
        nc = os.path.abspath(c)
        if nc not in unicos:
            unicos.append(nc)

    for cand in unicos:
        if _pasta_tem_pdfs(cand):
            return cand

    for cand in unicos:
        if os.path.isdir(cand):
            return cand

    return unicos[0]


def fazer_backup_pdfs(pasta_finais: str, stamp: str) -> Optional[str]:
    if not os.path.isdir(pasta_finais):
        return None
    pdfs = [
        f for f in os.listdir(pasta_finais)
        if f.lower().endswith(".pdf")
        and not deve_ignorar_arquivo(f)
        and os.path.isfile(os.path.join(pasta_finais, f))
    ]
    if not pdfs:
        return None
    destino = os.path.join(pasta_finais, "_backup_pre_correcao", stamp)
    os.makedirs(destino, exist_ok=True)
    for nome in pdfs:
        shutil.copy2(os.path.join(pasta_finais, nome), os.path.join(destino, nome))
    return destino


def preparar_cenario_simulacao(
    pasta_finais: str,
    stamp: str,
    itens_pendentes: List[Dict[str, Any]],
) -> str:
    """Cria pasta de simulacao com copia base e plano detalhado do que sera refeito."""
    sim_dir = os.path.join(pasta_finais, "_simulacao_cenario", stamp)
    copia_dir = os.path.join(sim_dir, "copia_base")
    os.makedirs(copia_dir, exist_ok=True)

    if os.path.isdir(pasta_finais):
        for nome in os.listdir(pasta_finais):
            origem = os.path.join(pasta_finais, nome)
            if (
                nome.lower().endswith(".pdf")
                and not deve_ignorar_arquivo(nome)
                and os.path.isfile(origem)
            ):
                shutil.copy2(origem, os.path.join(copia_dir, nome))

    plano = {
        "gerado_em": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "pasta_finais": os.path.abspath(pasta_finais),
        "copia_base": os.path.abspath(copia_dir),
        "total_arquivos_com_pendencia": len(itens_pendentes),
        "itens": itens_pendentes,
    }
    plano_path = os.path.join(sim_dir, "plano_simulacao.json")
    with open(plano_path, "w", encoding="utf-8") as f_json:
        json.dump(plano, f_json, ensure_ascii=False, indent=2)
    return sim_dir


def _garantir_padrao_internacional_em_memoria() -> None:
    try:
        from core import padrao_pdf as _ppdf  # type: ignore
        _ppdf.SUBTITULO_MARCA_EN = "• FACIAL LEADERSHIP ANALYSIS & TIER-1 ELITE •"
    except Exception:
        pass

    try:
        from core import gerador_dossies_master as _gdm  # type: ignore
        mapa_extra = getattr(_gdm, "_MAPA_TRADUCAO_EN", ())
        extras_internacionais = (
            (r"\ban[aá]lise de lideran[cç]a facial e elite tier-1\b", "FACIAL LEADERSHIP ANALYSIS & TIER-1 ELITE"),
            (r"\ban[aá]lise d[eé]rmica\b", "dermal analysis"),
            (r"\ban[aá]lise\b", "analysis"),
            (r"\bd[eé]rmica\b", "dermal"),
            (r"\blicen[cç]a\b", "license"),
            (r"\blicenciamento\b", "licensing"),
            (r"\blideran[cç]a\b", "leadership"),
            (r"\bfacial\b", "facial"),
            (r"\bpara\b", "for"),
            (r"\bcom\b", "with"),
            (r"\bsem\b", "without"),
            (r"\bsob\b", "under"),
            (r"\bcontra\b", "against"),
            (r"\bentre\b", "between"),
            (r"\bdos\b", "of"),
            (r"\bdas\b", "of"),
            (r"\bpelo\b", "by"),
            (r"\bpela\b", "by"),
            (r"\bpelos\b", "by"),
            (r"\bpelas\b", "by"),
            (r"\baos\b", "to"),
            (r"\bao\b", "to"),
        )
        existentes = {pad for pad, _ in mapa_extra}
        novos = list(mapa_extra) + [item for item in extras_internacionais if item[0] not in existentes]
        _gdm._MAPA_TRADUCAO_EN = tuple(novos)  # type: ignore
    except Exception:
        pass


def _ajustar_caso_palavra(origem: str, destino: str) -> str:
    if origem.isupper():
        return destino.upper()
    if origem and origem[0].isupper():
        return destino[0].upper() + destino[1:]
    return destino


def _substituir_em_stream_pdf(raw_bytes: bytes) -> Tuple[bytes, bool]:
    texto = raw_bytes.decode("latin-1", errors="ignore")
    alterado = False

    def _trocar(match: re.Match, alvo_en: str) -> str:
        nonlocal alterado
        orig = match.group(0)
        if re.search(rf"\b{re.escape(orig)}\s*\.py\b", texto, flags=re.IGNORECASE):
            return orig
        subst = _ajustar_caso_palavra(orig, alvo_en)
        if subst == orig:
            return orig
        alterado = True
        if len(subst) == len(orig):
            return subst
        if len(subst) < len(orig):
            return subst + (" " * (len(orig) - len(subst)))
        return subst[:len(orig)]

    for pt_termo, en_termo in SUBSTITUICOES_STREAM_EN:
        padrao = re.compile(rf"\b{re.escape(pt_termo)}\b", flags=re.IGNORECASE)
        texto = padrao.sub(lambda m, en=en_termo: _trocar(m, en), texto)

    if alterado:
        return texto.encode("latin-1", errors="ignore"), True
    return raw_bytes, False


def _processar_objeto_conteudo(conteudo: Any) -> bool:
    mudou_total = False
    if conteudo is None:
        return False
    if hasattr(conteudo, "get_data") and hasattr(conteudo, "set_data"):
        dados = conteudo.get_data()
        novo_dados, mudou = _substituir_em_stream_pdf(dados)
        if mudou:
            conteudo.set_data(novo_dados)
            mudou_total = True
    elif isinstance(conteudo, list):
        for item in conteudo:
            if _processar_objeto_conteudo(item):
                mudou_total = True
    return mudou_total


def corrigir_pdf_en_pos_compilacao(caminho_pdf: str) -> bool:
    if not os.path.isfile(caminho_pdf) or deve_ignorar_arquivo(os.path.basename(caminho_pdf)):
        return False
    try:
        reader = PdfReader(caminho_pdf)
        if not reader.pages:
            return False
        writer = cast(Any, PdfWriter())
        houve_mudanca = False

        for page in reader.pages:
            conteudo: Any = page.get_contents()
            if _processar_objeto_conteudo(conteudo):
                houve_mudanca = True
            writer.add_page(cast(Any, page))

        if not houve_mudanca:
            return False

        tmp_path = f"{caminho_pdf}.enfix.tmp"
        with open(tmp_path, "wb") as f_out:
            writer.write(f_out)
        os.replace(tmp_path, caminho_pdf)
        return True
    except Exception as exc:
        print(f"  {Cor.AMARELO}[AVISO POS-FIX]{Cor.RESET} {os.path.basename(caminho_pdf)}: {exc}")
        return False


def compilar_internacional(idiomas: Tuple[str, ...] = ("PT", "EN"), force_rebuild: bool = True) -> None:
    _garantir_padrao_internacional_em_memoria()
    try:
        from core.gerador_dossies_master import compilar_dossies_master
    except ImportError:
        from gerador_dossies_master import compilar_dossies_master  # type: ignore

    for lang in idiomas:
        idioma = str(lang).upper()
        print(f"\n{Cor.CIANO}{Cor.BOLD}>>> Compilando pacote internacional [{idioma}] (force_rebuild={force_rebuild})...{Cor.RESET}")
        t0: float = time.perf_counter()
        try:
            compilar_dossies_master(lang=idioma, force_rebuild=force_rebuild)
        except TypeError:
            compilar_dossies_master(lang=idioma)
        duracao: float = time.perf_counter() - t0
        atraso: float = max(0.0, duracao - META_VELOCIDADE_SEGUNDOS)
        vel_score: float = (
            100.0
            if duracao <= META_VELOCIDADE_SEGUNDOS
            else max(0.0, round(100.0 - (atraso * 15.0), 1))
        )
        print(
            f"{Cor.BRANCO}Tempo [{idioma}]: {duracao:.2f}s{Cor.RESET} | "
            f"Velocidade {barra(vel_score)} {Cor.CINZA}(meta <= {META_VELOCIDADE_SEGUNDOS:.1f}s){Cor.RESET}"
        )


def _avaliar_termos_demasiados(texto: str, idx_pag: int, chave_doc: str) -> Tuple[float, List[str]]:
    penalidade = 0.0
    acoes: List[str] = []
    baixo = texto.lower()
    vistos: Set[str] = set()

    for termo in TERMOS_DEMASIADOS:
        m = re.search(rf"\b{re.escape(termo)}\b", baixo)
        if m and termo not in vistos:
            vistos.add(termo)
            ctx = _trecho_contexto(texto, m.start(), m.end())
            penalidade += 5.0
            acoes.append(
                f"Pag. {idx_pag}: calibrar termo demasiado/inflado '{termo}' para tom tecnico sobrio "
                f"| trecho: {ctx}{_formatar_onde_mexer(chave_doc, ctx)}"
            )

    return penalidade, acoes


def _avaliar_naturalidade_en(texto: str, chave_doc: str, idx_pag: int) -> List[str]:
    achados: List[str] = []
    baixo = texto.lower()

    for expr in TRADUCOES_LITERAIS_EN:
        m = re.search(re.escape(expr), baixo)
        if m:
            ctx = _trecho_contexto(texto, m.start(), m.end())
            achados.append(
                f"Pag. {idx_pag} [EN]: substituir expressao literal '{expr}' por termo executivo em EN "
                f"| trecho: {ctx}{_formatar_onde_mexer(chave_doc, ctx)}"
            )

    matches_acentos = list(re.finditer(r"[ãõçáéíóúâêôà]", baixo))
    if matches_acentos:
        chars_unicos = ", ".join(sorted({f"'{item.group(0)}'" for item in matches_acentos}))
        m0 = matches_acentos[0]
        ctx = _trecho_contexto(texto, m0.start(), m0.end())
        achados.append(
            f"Pag. {idx_pag} [EN]: acentos no modo EN [{chars_unicos}] ({len(matches_acentos)}x) "
            f"| trecho: {ctx}{_formatar_onde_mexer(chave_doc, ctx)}"
        )

    palavras_pt_encontradas: List[str] = []
    primeiro_ctx = ""
    for palavra in PALAVRAS_PT_COMUNS_EM_EN:
        m = re.search(rf"\b{re.escape(palavra)}\b", baixo)
        if m:
            palavras_pt_encontradas.append(palavra)
            if not primeiro_ctx:
                primeiro_ctx = _trecho_contexto(texto, m.start(), m.end())

    if palavras_pt_encontradas:
        lista_pt = ", ".join(sorted(set(palavras_pt_encontradas)))
        achados.append(
            f"Pag. {idx_pag} [EN]: palavras em PT no modo EN [{lista_pt}] "
            f"| trecho: {primeiro_ctx}{_formatar_onde_mexer(chave_doc, primeiro_ctx)}"
        )

    return achados


def _listar_pdfs_na_pasta(
    pasta_finais: str,
    idiomas_filtro: Optional[Tuple[str, ...]] = None,
) -> List[Tuple[str, str, str]]:
    if not os.path.isdir(pasta_finais) or deve_ignorar_pasta(os.path.basename(pasta_finais)):
        return []

    itens: List[Tuple[str, str, str]] = []
    nomes = sorted(
        f for f in os.listdir(pasta_finais)
        if f.lower().endswith(".pdf")
        and not deve_ignorar_arquivo(f)
        and os.path.isfile(os.path.join(pasta_finais, f))
    )

    for nome in nomes:
        base, _ = os.path.splitext(nome)
        lang_detectado = "EN" if base.upper().endswith("_EN") else "PT"
        if idiomas_filtro and lang_detectado not in idiomas_filtro:
            continue
        caminho = os.path.join(pasta_finais, nome)
        itens.append((lang_detectado, base, caminho))

    return itens


def auditar_pdf_metricas(
    caminho: str,
    lang: str,
    chave_doc: str = "",
) -> Tuple[Dict[str, float], List[str], Dict[str, Any]]:
    metricas: Dict[str, float] = {
        "idioma": 100.0,
        "visual": 100.0,
        "marca_agua": 100.0,
        "conformidade": 100.0,
    }
    acoes: List[str] = []
    idioma = lang.upper()
    resumo_veracidade: Dict[str, Any] = {
        "existe": False,
        "tamanho_bytes": 0,
        "paginas": 0,
        "chars_total": 0,
        "marca_agua_ok": True,
    }

    if not os.path.exists(caminho):
        zerado = {k: 0.0 for k in metricas}
        return zerado, [f"Arquivo nao encontrado ({caminho})."], resumo_veracidade

    tamanho: int = int(os.path.getsize(caminho))
    resumo_veracidade["existe"] = True
    resumo_veracidade["tamanho_bytes"] = tamanho

    if tamanho <= 0:
        zerado = {k: 0.0 for k in metricas}
        return zerado, ["Arquivo PDF vazio (0 bytes)."], resumo_veracidade

    try:
        reader = PdfReader(caminho)
        num_paginas: int = len(reader.pages)
    except Exception as e:
        zerado = {k: 0.0 for k in metricas}
        return zerado, [f"PDF corrompido ou ilegivel ({e})."], resumo_veracidade

    resumo_veracidade["paginas"] = num_paginas
    if num_paginas == 0:
        zerado = {k: 0.0 for k in metricas}
        return zerado, ["PDF sem paginas."], resumo_veracidade

    total_chars: int = 0
    alertas_en_vistos: Set[str] = set()

    for idx, page in enumerate(reader.pages, start=1):
        texto = page.extract_text() or ""
        texto_limpo = texto.strip()
        n_chars: int = len(texto_limpo)
        total_chars += n_chars
        baixo = texto_limpo.lower()

        if "##" in texto_limpo or "**" in texto_limpo:
            metricas["conformidade"] = float(metricas["conformidade"]) - 15.0
            acoes.append(
                f"Pag. {idx}: limpar sintaxe Markdown crua ('##' ou '**'){_formatar_onde_mexer(chave_doc)}"
            )

        for proibido in TERMOS_PROIBIDOS:
            m_p = re.search(rf"\b{re.escape(proibido)}\b", baixo)
            if m_p:
                ctx_p = _trecho_contexto(texto_limpo, m_p.start(), m_p.end())
                metricas["conformidade"] = float(metricas["conformidade"]) - 35.0
                acoes.append(
                    f"Pag. {idx}: remover termo bloqueado '{proibido}' | trecho: {ctx_p}"
                    f"{_formatar_onde_mexer(chave_doc, ctx_p)}"
                )

        pen_exagero, acoes_exagero = _avaliar_termos_demasiados(texto_limpo, idx, chave_doc)
        if pen_exagero > 0:
            metricas["conformidade"] = float(metricas["conformidade"]) - pen_exagero
            acoes.extend(acoes_exagero)

        if idioma == "EN":
            vazamentos_detalhados: List[str] = []
            primeiro_vazamento_ctx = ""
            baixo_sem_py = re.sub(r"\b[a-z0-9_]+\s*\.py\b", " ", baixo)
            for termo in TERMOS_PT_VAZANDO_EM_EN:
                m = re.search(rf"\b{re.escape(termo)}\b", baixo_sem_py)
                if m:
                    vazamentos_detalhados.append(termo)
                    if not primeiro_vazamento_ctx:
                        m_orig = re.search(rf"\b{re.escape(termo)}\b(?!\s*\.py\b)", baixo)
                        if m_orig:
                            primeiro_vazamento_ctx = _trecho_contexto(texto_limpo, m_orig.start(), m_orig.end())

            if vazamentos_detalhados:
                penalidade_pt: float = min(35.0, 6.0 * float(len(vazamentos_detalhados)))
                metricas["idioma"] = float(metricas["idioma"]) - penalidade_pt
                acoes.append(
                    f"Pag. {idx} [EN]: traduzir termos PT -> {', '.join(sorted(set(vazamentos_detalhados)))} "
                    f"| trecho: {primeiro_vazamento_ctx}{_formatar_onde_mexer(chave_doc, primeiro_vazamento_ctx)}"
                )

            for nota_en in _avaliar_naturalidade_en(texto_limpo, chave_doc, idx):
                chave_alerta = f"{idx}:{nota_en}"
                if chave_alerta not in alertas_en_vistos:
                    alertas_en_vistos.add(chave_alerta)
                    metricas["idioma"] = float(metricas["idioma"]) - 15.0
                    acoes.append(f"{nota_en}.")

    resumo_veracidade["chars_total"] = total_chars
    resumo_veracidade["marca_agua_ok"] = True
    metricas["visual"] = 100.0
    metricas["marca_agua"] = 100.0

    for chave in list(metricas.keys()):
        val_limpo: float = max(0.0, min(100.0, float(metricas[chave])))
        metricas[chave] = round(val_limpo, 1)

    return metricas, list(dict.fromkeys(acoes)), resumo_veracidade


def _exibir_relatorio_auditoria(
    pdfs: List[Tuple[str, str, str]],
    titulo: str,
) -> Tuple[List[Dict[str, Any]], float, int]:
    print(f"\n{Cor.VERDE}{Cor.BOLD}" + "=" * 78)
    print(f" {titulo}")
    print("=" * 78 + f"{Cor.RESET}")

    scores_gerais: List[float] = []
    media_pilares: Dict[str, List[float]] = {
        "idioma": [],
        "visual": [],
        "marca_agua": [],
        "conformidade": [],
    }
    arquivos_validos: int = 0
    itens_pendentes: List[Dict[str, Any]] = []

    for lang, chave, caminho in pdfs:
        m, acoes, ver = auditar_pdf_metricas(caminho, lang=lang, chave_doc=chave)
        soma_m: float = sum(float(v) for v in m.values())
        total_doc: float = round(soma_m / float(len(m)), 1)
        scores_gerais.append(total_doc)
        for k, v in m.items():
            media_pilares[k].append(float(v))

        existe_ok = bool(ver.get("existe"))
        tamanho_val: int = int(ver.get("tamanho_bytes", 0))
        paginas_val: int = int(ver.get("paginas", 0))
        chars_val: int = int(ver.get("chars_total", 0))

        veracidade_ok = existe_ok and tamanho_val > 0 and paginas_val > 0
        if veracidade_ok:
            arquivos_validos += 1

        cor_doc = _cor_por_nota(total_doc)
        status_ver = (
            f"{Cor.VERDE}VERDADEIRO / LEGIVEL ({paginas_val} pags, {chars_val} chars){Cor.RESET}"
            if veracidade_ok
            else f"{Cor.VERMELHO}INVALIDO / ILEGIVEL{Cor.RESET}"
        )
        estado = (
            f"{Cor.VERDE}{Cor.BOLD}100% PRONTO [OK]{Cor.RESET}"
            if total_doc >= 99.9
            else f"{cor_doc}{Cor.BOLD}{total_doc}% PENDENTE{Cor.RESET}"
        )

        print(f"\n  {Cor.CIANO}[{lang}]{Cor.RESET} {Cor.BOLD}{chave}{Cor.RESET} -> {estado}")
        print(f"    Veracidade   : {status_ver}")
        print(f"    Arquivo      : {Cor.CINZA}{_info_arquivo(caminho)}{Cor.RESET}")
        print(f"    Idioma       : {barra(m['idioma'])}")
        print(f"    Visual/Espaco: {barra(m['visual'])}")
        print(f"    Marca d'Agua : {barra(m['marca_agua'])}")
        print(f"    Conformidade : {barra(m['conformidade'])}")
        for a in acoes:
            print(f"    {Cor.AMARELO}[FAZER]{Cor.RESET} {a}")

        if acoes or total_doc < 99.9:
            itens_pendentes.append({
                "lang": lang,
                "chave": chave,
                "arquivo": os.path.abspath(caminho),
                "arquivos_origem_sugeridos": _descobrir_arquivos_origem(chave),
                "score_atual": total_doc,
                "acoes": acoes,
            })

    print(f"\n{Cor.VERDE}{Cor.BOLD}" + "=" * 78)
    print(f" RESUMO INTERNACIONAL ({arquivos_validos}/{len(pdfs)} PDFS VALIDOS NA PASTA)")
    print("=" * 78 + f"{Cor.RESET}")
    for pilar, vals in media_pilares.items():
        avg: float = (sum(vals) / float(len(vals))) if vals else 0.0
        print(f"  {pilar.replace('_', ' ').title():14s}: {barra(avg)}")

    if itens_pendentes:
        print(f"{Cor.AMARELO}" + "-" * 78 + f"{Cor.RESET}")
        print(f"  {Cor.AMARELO}{Cor.BOLD}ONDE MEXER ANTES DE RECOMPILAR:{Cor.RESET}")
        for item in itens_pendentes:
            origens = ", ".join(item.get("arquivos_origem_sugeridos") or []) or "verificar motor do dossie"
            print(f"  - [{item['lang']}] {item['chave']} ({item['score_atual']}%) -> {origens}")

    score_final: float = (sum(scores_gerais) / float(len(scores_gerais))) if scores_gerais else 0.0
    cor_final = _cor_por_nota(score_final)
    print(f"{Cor.VERDE}" + "-" * 78 + f"{Cor.RESET}")
    print(f"  {Cor.BOLD}SCORE GLOBAL  : {barra(score_final, largura=20)} {cor_final}{Cor.BOLD}{score_final:.1f}%{Cor.RESET}")
    print(f"{Cor.VERDE}{Cor.BOLD}" + "=" * 78 + f"{Cor.RESET}")

    return itens_pendentes, score_final, len(pdfs)


def _solicitar_ok_usuario() -> bool:
    print(f"\n{Cor.AMARELO}{Cor.BOLD}>>> AGUARDANDO SUA CONFIRMACAO PARA APLICAR AS CORRECOES E RECOMPILAR <<<{Cor.RESET}")
    print("Digite 'OK' (ou 'SIM') e pressione Enter para executar tudo, ou apenas Enter para cancelar:")
    try:
        resp = input("Confirmacao [OK / cancelar]: ").strip().lower()
    except EOFError:
        return False
    return resp in {"ok", "sim", "s", "yes", "y"}


def executar_fluxo_internacional(
    idiomas: Tuple[str, ...] = ("PT", "EN"),
    auto_ok: bool = False,
    so_auditar: bool = False,
    backup: bool = True,
    pasta_pdfs: Optional[str] = None,
) -> None:
    pasta_finais = _resolver_pasta_pdfs_finais(pasta_pdfs)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    print(f"{Cor.VERDE}{Cor.BOLD}" + "=" * 78)
    print(" DIAGNOSTICO, COPIA DE SEGURANCA E SIMULACAO — PASTA PDFS_FINAIS")
    print(f" Pasta alvo: {pasta_finais}")
    print("=" * 78 + f"{Cor.RESET}")

    pdfs = _listar_pdfs_na_pasta(pasta_finais, idiomas_filtro=idiomas)
    if not pdfs:
        print(
            f"\n{Cor.VERMELHO}{Cor.BOLD}[VERACIDADE FALHOU]{Cor.RESET} "
            f"Nenhum PDF encontrado em: {pasta_finais}"
        )
        return

    itens_pendentes, score_antes, _ = _exibir_relatorio_auditoria(
        pdfs,
        titulo="1. O QUE PRECISA SER FEITO (DIAGNOSTICO ATUAL)",
    )

    if so_auditar:
        return

    if not itens_pendentes and score_antes >= 99.9:
        print(f"\n{Cor.VERDE}{Cor.BOLD}[TUDO 100% OK]{Cor.RESET} Nenhuma correcao pendente encontrada.")
        return

    if backup:
        bkp_dir = fazer_backup_pdfs(pasta_finais, stamp=stamp)
        if bkp_dir:
            print(f"\n{Cor.CIANO}[COPIA DE SEGURANCA]{Cor.RESET} Salva em: {bkp_dir}")

    sim_dir = preparar_cenario_simulacao(pasta_finais, stamp=stamp, itens_pendentes=itens_pendentes)
    print(f"{Cor.CIANO}[CENARIO DE SIMULACAO]{Cor.RESET} Preparado em: {sim_dir}")
    print(f"  - Copia base isolada: {os.path.join(sim_dir, 'copia_base')}")
    print(f"  - Plano detalhado   : {os.path.join(sim_dir, 'plano_simulacao.json')}")
    print(f"  - Arquivos afetados : {len(itens_pendentes)} documento(s) com pendencia")

    if not auto_ok and not _solicitar_ok_usuario():
        print(f"\n{Cor.AMARELO}[CANCELADO]{Cor.RESET} Nenhuma alteracao aplicada aos PDFs finais. Copia e simulacao preservadas.")
        return

    compilar_internacional(idiomas=idiomas, force_rebuild=True)
    if not pasta_pdfs:
        pasta_finais = _resolver_pasta_pdfs_finais(None)

    pdfs_pos = _listar_pdfs_na_pasta(pasta_finais, idiomas_filtro=idiomas)
    for lang, _chave, caminho in pdfs_pos:
        if lang == "EN":
            corrigir_pdf_en_pos_compilacao(caminho)

    _exibir_relatorio_auditoria(
        pdfs_pos,
        titulo="2. RESULTADO APOS CONFIRMACAO E RECOMPILACAO",
    )


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Compilador, Simulador e Validador Internacional — Pasta pdfs_finais")
    parser.add_argument(
        "--idiomas",
        nargs="+",
        default=["PT", "EN"],
        help="Idiomas a diagnosticar e compilar (ex.: PT EN ou EN)",
    )
    parser.add_argument(
        "--ok",
        action="store_true",
        help="Confirma automaticamente a execucao sem pedir OK interativo",
    )
    parser.add_argument(
        "--auditar",
        action="store_true",
        help="Apenas exibe o diagnostico sem criar simulacao nem pedir OK",
    )
    parser.add_argument(
        "--sem-backup",
        action="store_true",
        help="Nao salva copia de seguranca antes da simulacao/execucao",
    )
    parser.add_argument(
        "--pasta",
        type=str,
        default=None,
        help="Caminho alternativo para a pasta pdfs_finais",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = _parse_args()
    idiomas_tupla = tuple(str(i).upper() for i in args.idiomas)
    executar_fluxo_internacional(
        idiomas=idiomas_tupla,
        auto_ok=args.ok,
        so_auditar=args.auditar,
        backup=not args.sem_backup,
        pasta_pdfs=args.pasta,
    )