# -*- coding: utf-8 -*-
"""
I18N — Simulador de Motores, Compilador, Validador, Corretor de Tricologia e Rollback (TTC Global)
Fluxo:
1. Simula os motores em core/ (o que ajustar antes de gerar).
2. Mapeia exatamente onde mexer e como fazer em TRICOLOGIA, MONOCROMOS e MODELAGEM.
3. Faz varredura, prepara o terreno e aplica correcao cirurgica no motor de Tricologia (opcional/integrado).
4. Faz backup completo dos PDFs atuais e salva cenario de simulacao.
5. Aguarda OK (ou --ok), compila os PDFs novos e audita apenas os gerados nesta rodada.
6. Se falhar, nao gerar nada ou voce nao aprovar/manter, executa ROLLBACK automatico
   restaurando os PDFs do backup ao estado anterior.
"""

from __future__ import annotations

import argparse
from datetime import datetime
import inspect
import json
import os
from pathlib import Path
import re
import shutil
import sys
import time
from typing import Any, Dict, List, Optional, Set, Tuple

try:
    from pypdf import PdfReader  # type: ignore
except ImportError:
    from PyPDF2 import PdfReader  # type: ignore


BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = (
    BASE_DIR.parent
    if not (BASE_DIR / "core").exists() and (BASE_DIR.parent / "core").exists()
    else BASE_DIR
)
CORE_DIR = ROOT_DIR / "core"

for _p in (str(BASE_DIR), str(ROOT_DIR), str(CORE_DIR)):
    if _p and Path(_p).is_dir() and _p not in sys.path:
        sys.path.insert(0, _p)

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
    "legado",
    "_backup_pre_correcao",
    "_simulacao_cenario",
    "_snapshot",
    "_cofre_recuperacao",
}

JANELA_MINUTOS = 120
JANELA_SEGUNDOS = JANELA_MINUTOS * 60
TOLERANCIA_MTIME_SEGUNDOS = 2.0

MOTORES_POR_DOSSIE: List[Tuple[str, List[str]]] = [
    ("01_Dossie_Sovereign_Intelligence", ["core/gerador_dossies_master.py", "core/padrao_pdf.py"]),
    (
        "02_Super_Retorno_Financeiro",
        [
            "core/retorno_financeiro.py",
            "core/super_retorno_financeiro.py",
            "core/dicionario_retorno_financeiro.py",
            "core/gerador_dossies_master.py",
        ],
    ),
    (
        "03_Dossie_Tricologia_Avancada",
        [
            "core/tricologia_ultra_avancada.py",
            "core/tricologia_dicionario.py",
            "core/traducoes_ttc.py",
            "core/gerador_dossies_master.py",
        ],
    ),
    ("04_Carta_Internacional_UHNW", ["core/carta_internacional_engine.py", "core/gerador_dossies_master.py"]),
    ("05_Dossie_Modelagem_Computacional", ["core/gerador_dossies_master.py"]),
    ("06_Contrato_Licenciamento_Global", ["core/contrato_global_engine.py", "core/gerador_dossies_master.py"]),
    ("Dossie_Tecnico_Advogado", ["core/gerador_dossies_master.py"]),
]

FRENTES_CIRURGICAS: List[Tuple[str, str, List[str]]] = [
    (
        "TRICOLOGIA",
        "Dossie 03 / Tricologia",
        [r"tricolog", r"folicul", r"capilar", r"seborr", r"alopec", r"couro\s*cabeludo"],
    ),
    (
        "MONOCROMOS",
        "Bloco / Modulo Monocromos",
        [r"monocrom", r"monochrome", r"mono_?crom", r"grayscale", r"escala\s*de\s*cinza"],
    ),
    (
        "MODELAGEM",
        "Dossie 05 / Modelagem Computacional",
        [r"modelag", r"computacion", r"simul", r"malha", r"mesh", r"spline", r"rppg"],
    ),
]

CATEGORIAS: List[Tuple[str, str]] = [
    ("C1", f"Recencia e Frescor (ate {JANELA_MINUTOS} min)"),
    ("C2", "Integridade e Texto Extraivel"),
    ("C3", "Localizacao Decimal (PT virgula / EN ponto)"),
    ("C4", "Aviso Preventivo e Decisao-Suporte"),
    ("C5", "Moeda e Simbolos"),
    ("C6", "Estrutura e Identificacao do Dossie"),
    ("C7", "Prontidao Final"),
]

RE_VIRGULA_DEC = re.compile(r"\b\d+,\d+\b")
RE_REPLACE_PT = re.compile(r"replace\(\s*['\"]\.['\"]\s*,\s*['\"],['\"]\s*\)")
RE_FORMAT_NUM = re.compile(r":\.\d+f|\bround\s*\(")
RE_FRENTES_COMPILADAS: List[Tuple[str, str, List[re.Pattern[str]]]] = [
    (chave, titulo, [re.compile(pat, flags=re.IGNORECASE) for pat in padroes])
    for chave, titulo, padroes in FRENTES_CIRURGICAS
]

# Cache em memória da execução atual (não altera regras nem resultados)
_CACHE_ARQUIVOS_TXT: Dict[Path, Tuple[bool, str]] = {}
_CACHE_DIAGNOSTICO_MOTOR: Dict[Tuple[str, str], Tuple[List[str], List[str]]] = {}


def _ativar_cores() -> bool:
    if os.name == "nt":
        try:
            os.system("")
        except Exception:
            pass
    return sys.stdout.isatty() and os.getenv("NO_COLOR") is None


USE_COLOR = _ativar_cores()
GREEN = "\033[92m" if USE_COLOR else ""
RED = "\033[91m" if USE_COLOR else ""
YELLOW = "\033[93m" if USE_COLOR else ""
CYAN = "\033[96m" if USE_COLOR else ""
BOLD = "\033[1m" if USE_COLOR else ""
RESET = "\033[0m" if USE_COLOR else ""


def verde(txt: str) -> str:
    return f"{GREEN}{txt}{RESET}"


def vermelho(txt: str) -> str:
    return f"{RED}{txt}{RESET}"


def amarelo(txt: str) -> str:
    return f"{YELLOW}{txt}{RESET}"


def ciano(txt: str) -> str:
    return f"{CYAN}{txt}{RESET}"


def deve_ignorar_caminho(caminho: Path, pasta_base: Path) -> bool:
    try:
        rel = caminho.relative_to(pasta_base)
    except ValueError:
        rel = caminho
    for parte in rel.parts:
        baixo = parte.lower()
        if baixo in PASTAS_IGNORADAS or baixo.startswith(("_snapshot", "_cofre_recuperacao", "_simulacao_cenario", "_backup")):
            return True
    nome = caminho.name.lower()
    if nome.startswith(("~$", "tempcoderunnerfile")) or nome.endswith((".tmp", ".bak", ".log")):
        return True
    return False


def resolver_pasta_pdfs_finais(pasta_custom: Optional[str] = None) -> Path:
    if pasta_custom:
        return Path(pasta_custom).resolve()
    candidatos = [
        ROOT_DIR / "pdfs_finais",
        BASE_DIR / "pdfs_finais",
        Path.cwd() / "pdfs_finais",
    ]
    for cand in candidatos:
        if cand.is_dir():
            return cand.resolve()
    return (ROOT_DIR / "pdfs_finais").resolve()


def _listar_pdfs_ativos(pasta_pdfs: Path) -> List[Path]:
    if not pasta_pdfs.is_dir():
        return []
    ativos: List[Path] = []
    for raiz, dirs, files in os.walk(pasta_pdfs):
        dirs[:] = [
            d for d in dirs
            if d.lower() not in PASTAS_IGNORADAS
            and not d.lower().startswith(("_snapshot", "_cofre_recuperacao", "_simulacao_cenario", "_backup"))
        ]
        for nome in files:
            if not nome.lower().endswith(".pdf"):
                continue
            if nome.lower().startswith(("~$", "tempcoderunnerfile")):
                continue
            p = Path(raiz) / nome
            if not deve_ignorar_caminho(p, pasta_pdfs):
                ativos.append(p)
    return ativos


def _ler_path_com_cache(caminho: Path) -> Tuple[bool, str]:
    resolvido = caminho.resolve()
    if resolvido in _CACHE_ARQUIVOS_TXT:
        return _CACHE_ARQUIVOS_TXT[resolvido]
    if not resolvido.is_file():
        res = (False, "")
        _CACHE_ARQUIVOS_TXT[resolvido] = res
        return res
    try:
        conteudo = resolvido.read_text(encoding="utf-8", errors="ignore")
        res = (True, conteudo)
    except Exception:
        res = (False, "")
    _CACHE_ARQUIVOS_TXT[resolvido] = res
    return res


def _ler_arquivo_seguro(rel_path: str) -> Tuple[bool, str]:
    return _ler_path_com_cache(ROOT_DIR / rel_path)


def _listar_arquivos_py_projeto() -> List[Path]:
    vistos: Set[Path] = set()
    arquivos: List[Path] = []
    for base in (CORE_DIR, ROOT_DIR):
        if not base.is_dir():
            continue
        for raiz, dirs, files in os.walk(base):
            dirs[:] = [
                d for d in dirs
                if d.lower() not in PASTAS_IGNORADAS
                and not d.lower().startswith(("_snapshot", "_cofre_recuperacao", "_simulacao_cenario", "_backup"))
            ]
            for nome in files:
                if not nome.lower().endswith(".py"):
                    continue
                p = (Path(raiz) / nome).resolve()
                if p in vistos or deve_ignorar_caminho(p, base):
                    continue
                vistos.add(p)
                arquivos.append(p)
    return sorted(arquivos)


def _sugerir_como_fazer(linha_txt: str, tem_virgula_num: bool, tem_replace_virgula: bool) -> str:
    baixo = linha_txt.lower()
    if tem_replace_virgula or '.replace(".", ",")' in linha_txt or ".replace('.', ',')" in linha_txt:
        return (
            "Condicione o .replace('.', ',') apenas quando o idioma for PT "
            "(ex.: se idioma == 'PT', aplique o replace; se 'EN', mantenha o ponto decimal)."
        )
    if tem_virgula_num:
        return (
            "Onde houver numero decimal em texto/dicionario EN (ex.: 12,5 ou 0,85), "
            "troque a virgula por ponto no ramo EN (ex.: 12.5 ou 0.85) sem alterar milhares (1,000)."
        )
    if "round(" in baixo or ":.1f" in baixo or ":.2f" in baixo or ":.3f" in baixo:
        return (
            "Formate o numero em float no motor e deixe a troca de ponto por virgula "
            "exclusiva para a saida em PT, mantendo ponto decimal no ramo EN."
        )
    if "lang" in baixo or "idioma" in baixo or "_en" in baixo:
        return (
            "Confira se este bloco/chave possui variante em EN com decimal usando ponto "
            "e sem reutilizar string literal em PT."
        )
    return (
        "Inspecione este trecho na geracao em EN e garanta que valores decimais "
        "sejam emitidos com ponto ('.') em vez de virgula (',')."
    )


def mapear_onde_e_como_mexer(max_itens_por_frente: int = 8) -> Dict[str, List[Dict[str, Any]]]:
    """Localiza exatamente arquivo:linha e como ajustar para TRICOLOGIA, MONOCROMOS e MODELAGEM."""
    print(f"\n{BOLD}{CYAN}" + "=" * 78)
    print(" I18N — MAPEAMENTO EXATO: ONDE MEXER E COMO FAZER")
    print(" Frentes: TRICOLOGIA (03) | MONOCROMOS | MODELAGEM (05)")
    print("=" * 78 + f"{RESET}")

    t0 = time.perf_counter()
    arquivos_py = _listar_arquivos_py_projeto()
    mapa: Dict[str, List[Dict[str, Any]]] = {chave: [] for chave, _, _ in FRENTES_CIRURGICAS}

    for arq in arquivos_py:
        ok, codigo = _ler_path_com_cache(arq)
        if not ok:
            continue
        linhas = codigo.splitlines()

        rel_str = str(arq.relative_to(ROOT_DIR)) if arq.is_relative_to(ROOT_DIR) else str(arq)
        rel_lower = rel_str.lower()
        eh_arq_tricologia = "tricolog" in rel_lower
        eh_arq_modelagem = any(k in rel_lower for k in ("modelag", "spline", "mesh"))

        for idx, linha in enumerate(linhas, 1):
            tem_virgula_num = bool(RE_VIRGULA_DEC.search(linha))
            tem_replace_virgula = bool(RE_REPLACE_PT.search(linha))
            tem_format_num = bool(RE_FORMAT_NUM.search(linha))
            if not (tem_virgula_num or tem_replace_virgula or tem_format_num):
                continue

            contexto_local: Optional[str] = None
            for chave, titulo, patterns in RE_FRENTES_COMPILADAS:
                bate_frente = False
                if chave == "TRICOLOGIA" and eh_arq_tricologia:
                    bate_frente = True
                elif chave == "MODELAGEM" and eh_arq_modelagem:
                    bate_frente = True
                else:
                    if contexto_local is None:
                        janela_ini = max(0, idx - 4)
                        janela_fim = min(len(linhas), idx + 3)
                        contexto_local = " ".join(linhas[janela_ini:janela_fim])
                    bate_frente = any(pat.search(contexto_local) for pat in patterns)

                if bate_frente:
                    como_fazer = _sugerir_como_fazer(linha, tem_virgula_num, tem_replace_virgula)
                    mapa[chave].append({
                        "arquivo": rel_str,
                        "linha": idx,
                        "trecho": linha.strip()[:140],
                        "como_fazer": como_fazer,
                    })

    for chave, titulo, _ in FRENTES_CIRURGICAS:
        achados = mapa[chave]
        print(f"\n{BOLD}>>> {chave} ({titulo}) — {len(achados)} ponto(s) mapeado(s){RESET}")
        if not achados:
            print(amarelo(f"  [SEM OCORRENCIA DIRETA] Nenhum padrao numerico/formatacao encontrado para {chave}."))
            print(f"  * Como verificar: confira a funcao que monta os dados de {chave.lower()} e garanta ponto decimal no modo EN.")
            continue

        for item in achados[:max_itens_por_frente]:
            print(f"  - Onde mexer: {ciano(item['arquivo'])}:{BOLD}{item['linha']}{RESET}")
            print(f"    Trecho    : {item['trecho']}")
            print(amarelo(f"    Como fazer: {item['como_fazer']}"))

        if len(achados) > max_itens_por_frente:
            print(f"  ... (+{len(achados) - max_itens_por_frente} ocorrencia(s) adicional(is) em {chave})")

    print(f"\n  [Tempo de varredura]: {time.perf_counter() - t0:.2f}s ({len(arquivos_py)} arquivos .py)")
    return mapa


def _localizar_arquivo_tricologia(caminho_custom: Optional[str] = None) -> Optional[Path]:
    if caminho_custom:
        p = Path(caminho_custom)
        if not p.is_absolute():
            p = (ROOT_DIR / p).resolve()
        return p if p.is_file() else None

    candidatos = [
        CORE_DIR / "tricologia_ultra_avancada.py",
        CORE_DIR / "tricologia_ultra_avançada.py",
        ROOT_DIR / "tricologia_ultra_avancada.py",
    ]
    for c in candidatos:
        if c.is_file():
            return c.resolve()

    if CORE_DIR.is_dir():
        for p in sorted(CORE_DIR.rglob("*.py")):
            if "tricolog" in p.name.lower() and not deve_ignorar_caminho(p, CORE_DIR):
                return p.resolve()
    return None


def _normalizar_decimal_seguro_en(texto: str) -> str:
    """
    Troca decimais com virgula (ex.: 0,0 -> 0.0, 12,5 -> 12.5) por ponto em strings/textos EN,
    preservando datas (dd.mm.yyyy), versoes (v1.2.3) e separadores de milhar (1,000).
    """
    protegido = re.sub(r"\b(\d{1,3}),(\d{3})(?!,\d{3})\b", r"\1__MILHAR_EN__\2", texto)
    convertido = re.sub(r"(?<![A-Za-z0-9_.])(\d+),(\d+)(?![A-Za-z0-9_])", r"\1.\2", protegido)
    return convertido.replace("__MILHAR_EN__", ",")


def corrigir_tricologia_cirurgica(
    caminho_alvo: Optional[str] = None,
    fazer_backup_py: bool = True,
) -> Dict[str, Any]:
    """
    1. Varre o arquivo de Tricologia.
    2. Prepara o terreno (backup do .py + helper seguro de decimal EN/PT).
    3. Aplica correcoes para C3 (decimal EN com ponto sem quebrar milhares/datas) e C4 (aviso preventivo).
    """
    print(f"\n{BOLD}{CYAN}" + "=" * 78)
    print(" I18N — VARREDURA, PREPARACAO DO TERRENO E CORRECAO: TRICOLOGIA")
    print("=" * 78 + f"{RESET}")

    alvo = _localizar_arquivo_tricologia(caminho_alvo)
    if not alvo or not alvo.is_file():
        msg = "Arquivo de Tricologia nao encontrado em core/."
        print(vermelho(f"  [AVISO] {msg}"))
        return {"ok": False, "arquivo": None, "alteracoes": [], "motivo": msg}

    codigo_orig = alvo.read_text(encoding="utf-8", errors="replace")
    linhas_orig = codigo_orig.splitlines()
    print(f"  - Alvo localizado : {ciano(str(alvo))} ({len(linhas_orig)} linhas)")

    ocorrencias_virgula_dec = []
    ocorrencias_replace_pt = []
    for idx, ln in enumerate(linhas_orig, 1):
        if RE_VIRGULA_DEC.search(ln):
            ocorrencias_virgula_dec.append((idx, ln.strip()[:120]))
        if RE_REPLACE_PT.search(ln):
            ocorrencias_replace_pt.append((idx, ln.strip()[:120]))

    tem_aviso_c4 = bool(
        re.search(r"aviso|preventiv|disclaimer|decision.?support|risco", codigo_orig, flags=re.IGNORECASE)
    )

    print(f"  - Varredura C3 (virgula decimal) : {len(ocorrencias_virgula_dec)} linha(s) com padrao \\d+,\\d+")
    print(f"  - Varredura C3 (.replace('.',',')): {len(ocorrencias_replace_pt)} linha(s)")
    print(f"  - Varredura C4 (aviso/risco)     : {'PRESENTE' if tem_aviso_c4 else 'AUSENTE'}")

    if fazer_backup_py:
        bkp_dir = ROOT_DIR / "_backup_pre_correcao" / "tricologia_py"
        bkp_dir.mkdir(parents=True, exist_ok=True)
        stamp_py = datetime.now().strftime("%Y%m%d_%H%M%S")
        bkp_py = bkp_dir / f"{alvo.stem}_{stamp_py}{alvo.suffix}"
        shutil.copy2(alvo, bkp_py)
        print(f"  - Backup do codigo fonte salvo em: {bkp_py}")

    alteracoes: List[str] = []
    codigo_novo = codigo_orig

    marker = "# === TTC_I18N_DECIMAL_HELPER ==="
    if marker not in codigo_novo:
        helper_code = (
            f"\n{marker}\n"
            "import re as _ttc_re_i18n\n\n"
            "def _ttc_normalizar_decimal_idioma(texto: str, idioma: str = 'PT') -> str:\n"
            "    if not isinstance(texto, str) or not texto:\n"
            "        return texto\n"
            "    lang = (idioma or 'PT').strip().upper()\n"
            "    if lang.startswith('EN'):\n"
            "        protegido = _ttc_re_i18n.sub(r'\\b(\\d{1,3}),(\\d{3})(?!,\\d{3})\\b', r'\\1__TTC_MIL__\\2', texto)\n"
            "        sem_data = _ttc_re_i18n.sub(r'\\b(\\d{1,2})\\.(\\d{1,2})\\.(\\d{2,4})\\b', r'\\1__TTC_DOT__\\2__TTC_DOT__\\3', protegido)\n"
            "        convertido = _ttc_re_i18n.sub(r'(?<![A-Za-z0-9_.])(\\d+),(\\d+)(?![A-Za-z0-9_])', r'\\1.\\2', sem_data)\n"
            "        return convertido.replace('__TTC_DOT__', '.').replace('__TTC_MIL__', ',')\n"
            "    return texto\n"
            "# === FIM_TTC_I18N_DECIMAL_HELPER ===\n"
        )
        linhas_tmp = codigo_novo.splitlines(keepends=True)
        pos_insert = 0
        for i, l in enumerate(linhas_tmp[:80]):
            s = l.strip()
            if s.startswith(("import ", "from ", "#", '"""', "'''")) or s == "":
                pos_insert = i + 1
            else:
                break
        linhas_tmp.insert(pos_insert, helper_code)
        codigo_novo = "".join(linhas_tmp)
        alteracoes.append("Terreno preparado com helper _ttc_normalizar_decimal_idioma (preserva milhares, datas e versoes)")

    linhas_mod = codigo_novo.splitlines(keepends=True)
    qtd_linhas_ajustadas = 0
    for i, ln in enumerate(linhas_mod):
        contexto_amplo = "".join(linhas_mod[max(0, i - 6):min(len(linhas_mod), i + 4)]).lower()
        eh_contexto_en = any(k in contexto_amplo for k in ("_en", "idioma == 'en'", 'idioma == "en"', 'lang == "en"', "lang == 'en'", "english"))
        if eh_contexto_en and RE_VIRGULA_DEC.search(ln):
            nova_ln = _normalizar_decimal_seguro_en(ln)
            if nova_ln != ln:
                linhas_mod[i] = nova_ln
                qtd_linhas_ajustadas += 1

    if qtd_linhas_ajustadas > 0:
        codigo_novo = "".join(linhas_mod)
        alteracoes.append(f"Convertidos decimais com virgula para ponto em {qtd_linhas_ajustadas} linha(s) de contexto EN")

    if not tem_aviso_c4:
        bloco_c4 = (
            '\n_TTC_AVISO_PREVENTIVO_C4 = (\n'
            '    "Aviso Preventivo e Decisao-Suporte / Preventive Notice & Decision-Support: "\n'
            '    "Este relatorio possui finalidade informativa e de apoio a decisao clinica/tecnica, "\n'
            '    "nao substituindo avaliacao presencial especializada. / "\n'
            '    "This report serves as an informational and decision-support aid and does not replace "\n'
            '    "in-person specialist evaluation."\n'
            ')\n'
        )
        codigo_novo = codigo_novo + bloco_c4
        alteracoes.append("Adicionado bloco constante de Aviso Preventivo e Decisao-Suporte (C4)")

    if codigo_novo != codigo_orig:
        alvo.write_text(codigo_novo, encoding="utf-8")
        _CACHE_ARQUIVOS_TXT.pop(alvo.resolve(), None)
        print(verde(f"  [APLICADO] Arquivo atualizado: {alvo.name}"))
        for alt in alteracoes:
            print(verde(f"    - {alt}"))
    else:
        print(amarelo("  [SEM ALTERACAO NECESSARIA] Nenhum ajuste automatico adicional foi necessario."))

    return {
        "ok": True,
        "arquivo": str(alvo),
        "alteracoes": alteracoes,
        "virgulas_detectadas": len(ocorrencias_virgula_dec),
        "aviso_c4_presente": True,
    }


def _analisar_motor_com_cache(rel: str, codigo: str, eh_doc_internacional: bool) -> Tuple[List[str], List[str]]:
    chave = (rel, "INTL" if eh_doc_internacional else "STD")
    if chave in _CACHE_DIAGNOSTICO_MOTOR:
        return _CACHE_DIAGNOSTICO_MOTOR[chave]

    baixo = codigo.lower()
    motivos: List[str] = []
    ajustes: List[str] = []

    if re.search(r":\.\d+f|\bround\s*\(|\{.*:\.", codigo):
        motivos.append("Formata numeros/floats no codigo (risco de ponto vs. virgula no C3).")
        ajustes.append(
            f"Em {rel}: padronizar formatacao numerica por idioma (virgula em PT, ponto em EN, preservando datas e versoes)."
        )

    if "$" in codigo and ("R$" not in codigo or "US$" not in codigo):
        motivos.append("Usa '$' sem prefixo explicito R$/US$ em todos os pontos (risco no C5).")
        ajustes.append(
            f"Em {rel}: garantir prefixo monetario explicito ('R$' em PT e 'US$' ou '$' padronizado em EN)."
        )

    if not re.search(r"aviso|preventiv|disclaimer|decision.?support|risco", baixo):
        motivos.append("Nao foi identificado aviso preventivo / decision-support claro no codigo (risco no C4).")
        ajustes.append(
            f"Em {rel}: inserir bloco/rodape de aviso preventivo e decisao-suporte no texto gerado."
        )

    if eh_doc_internacional:
        if re.search(r"\b(diagnostico|projecao|recomendacao|retorno|financeiro|licenca|clausula)\b", baixo):
            motivos.append("Ha termos em PT no codigo de dossie internacional/EN.")
            ajustes.append(
                f"Em {rel}: aplicar traducao/dicionario EN antes da montagem final do texto."
            )

    if not motivos:
        motivos.append("Estrutura do motor presente sem bloqueio estatico evidente.")
        ajustes.append(f"Em {rel}: conferir saida real apos a compilacao.")

    _CACHE_DIAGNOSTICO_MOTOR[chave] = (motivos, ajustes)
    return motivos, ajustes


def simular_motores_antes_de_gerar() -> List[Dict[str, Any]]:
    """Simula o estado dos motores em core/ e aponta o que precisa ajustar antes de compilar."""
    print(f"\n{BOLD}{CYAN}" + "=" * 78)
    print(" I18N — ETAPA 1: SIMULACAO DOS MOTORES (O QUE AJUSTAR ANTES DE GERAR PDFS)")
    print(f" Raiz do projeto: {ROOT_DIR}")
    print("=" * 78 + f"{RESET}")

    t0 = time.perf_counter()
    plano_motores: List[Dict[str, Any]] = []

    for nome_dossie, candidatos in MOTORES_POR_DOSSIE:
        arquivos_ok: List[Tuple[str, str]] = []
        for rel in candidatos:
            ok, codigo = _ler_arquivo_seguro(rel)
            if ok:
                arquivos_ok.append((rel, codigo))

        print(f"\n{BOLD}>>> Dossie: {nome_dossie}{RESET}")
        if not arquivos_ok:
            msg_falta = "Nenhum arquivo de motor encontrado nos caminhos esperados em core/."
            print(amarelo(f"  [SIMULACAO] {msg_falta}"))
            plano_motores.append({
                "dossie": nome_dossie,
                "arquivos": [],
                "ajustes_recomendados": [msg_falta],
            })
            continue

        eh_doc_internacional = "internacional" in nome_dossie.lower() or "contrato" in nome_dossie.lower()
        ajustes_dossie: List[str] = []
        for rel, codigo in arquivos_ok:
            motivos, ajustes = _analisar_motor_com_cache(rel, codigo, eh_doc_internacional)
            print(f"  - Motor: {rel}")
            for m in motivos:
                print(f"    * Diagnostico : {m}")
            for a in ajustes:
                print(amarelo(f"    * O que ajustar: {a}"))
                ajustes_dossie.append(a)

        plano_motores.append({
            "dossie": nome_dossie,
            "arquivos": [rel for rel, _ in arquivos_ok],
            "ajustes_recomendados": list(dict.fromkeys(ajustes_dossie)),
        })

    print(f"\n  [Tempo de simulacao]: {time.perf_counter() - t0:.2f}s")
    return plano_motores


def fazer_backup(pasta_pdfs: Path, stamp: str) -> Optional[Path]:
    pdfs = _listar_pdfs_ativos(pasta_pdfs)
    if not pdfs:
        return None
    destino = pasta_pdfs / "_backup_pre_correcao" / stamp
    for p in pdfs:
        rel = p.relative_to(pasta_pdfs)
        alvo = destino / rel
        alvo.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, alvo)
    return destino


def _encontrar_ultimo_backup(pasta_pdfs: Path) -> Optional[Path]:
    raiz_bkp = pasta_pdfs / "_backup_pre_correcao"
    if not raiz_bkp.is_dir():
        return None
    pastas = [d for d in raiz_bkp.iterdir() if d.is_dir() and any(d.rglob("*.pdf"))]
    if not pastas:
        return None
    return sorted(pastas, key=lambda d: d.name, reverse=True)[0]


def voltar_atras_rollback(pasta_pdfs: Path, backup_dir: Optional[Path] = None) -> bool:
    """Restaura os PDFs do backup e remove PDFs novos fora do backup para deixar como estava."""
    bkp = backup_dir or _encontrar_ultimo_backup(pasta_pdfs)
    if not bkp or not bkp.is_dir():
        print(vermelho("[I18N — ROLLBACK] Nenhum backup encontrado para voltar atras."))
        return False

    print(f"\n{YELLOW}{BOLD}>>> I18N — VOLTAR ATRAS (ROLLBACK): Restaurando de {bkp}...{RESET}")
    arquivos_backup_rel: Set[Path] = set()

    for orig in bkp.rglob("*.pdf"):
        if not orig.is_file():
            continue
        rel = orig.relative_to(bkp)
        arquivos_backup_rel.add(rel)
        destino = pasta_pdfs / rel
        destino.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(orig, destino)

    for atual in _listar_pdfs_ativos(pasta_pdfs):
        rel_atual = atual.relative_to(pasta_pdfs)
        if rel_atual not in arquivos_backup_rel:
            try:
                atual.unlink()
            except OSError:
                pass

    print(verde(f"[I18N — ROLLBACK CONCLUIDO] {len(arquivos_backup_rel)} PDF(s) restaurados ao estado anterior."))
    return True


def salvar_simulacao(
    pasta_pdfs: Path,
    stamp: str,
    plano_motores: List[Dict[str, Any]],
    mapa_frentes: Dict[str, List[Dict[str, Any]]],
    resultado_tricologia: Optional[Dict[str, Any]] = None,
) -> Path:
    sim_dir = pasta_pdfs / "_simulacao_cenario" / stamp
    sim_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "gerado_em": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "raiz_projeto": str(ROOT_DIR),
        "pasta_pdfs_finais": str(pasta_pdfs),
        "motores": plano_motores,
        "frentes_cirurgicas": mapa_frentes,
        "correcao_tricologia": resultado_tricologia or {},
    }
    (sim_dir / "simulacao_motores.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return sim_dir


def _solicitar_ok() -> bool:
    print(f"\n{YELLOW}{BOLD}>>> I18N: CONFIRMACAO PARA GERAR TODOS OS PDFS E AUDITAR <<<{RESET}")
    print("Digite 'OK' (ou 'SIM') e pressione Enter para continuar, ou Enter para cancelar:")
    try:
        resp = input("Confirmacao [OK / cancelar]: ").strip().lower()
    except EOFError:
        return False
    return resp in {"ok", "sim", "s", "yes", "y"}


def _perguntar_manter_ou_voltar_atras() -> bool:
    print(f"\n{YELLOW}{BOLD}>>> I18N: DESEJA MANTER OS PDFS GERADOS OU VOLTAR ATRAS? <<<{RESET}")
    print("Digite 'MANTER' (ou 'OK') para manter os novos PDFs, ou 'VOLTAR' (ou Enter) para voltar atras:")
    try:
        resp = input("Acao [MANTER / VOLTAR]: ").strip().lower()
    except EOFError:
        return False
    return resp in {"manter", "ok", "sim", "s", "yes", "y"}


def _chamar_compilador(func: Any, idioma: str) -> None:
    sig = inspect.signature(func)
    kwargs: Dict[str, Any] = {}
    for nome_param in sig.parameters:
        if nome_param in ("lang", "idioma"):
            kwargs[nome_param] = idioma
        elif nome_param in ("force_rebuild", "forcar", "rebuild"):
            kwargs[nome_param] = True
    func(**kwargs)


def compilar_pdfs_novos(idiomas: Tuple[str, ...] = ("PT", "EN")) -> Tuple[float, bool]:
    """Dispara a compilacao nos motores e devolve (timestamp_inicio, compilou_sem_erro)."""
    print(f"\n{BOLD}{CYAN}" + "=" * 78)
    print(" I18N — ETAPA 2: COMPILACAO DOS PDFS NOS MOTORES")
    print("=" * 78 + f"{RESET}")
    inicio_geracao = time.time()
    compilou_ok = True

    try:
        from core.gerador_dossies_master import compilar_dossies_master  # type: ignore

        for lang in idiomas:
            idioma_up = str(lang).upper()
            t0 = time.perf_counter()
            print(f"  -> Compilando [{idioma_up}]...")
            _chamar_compilador(compilar_dossies_master, idioma_up)
            dt = time.perf_counter() - t0
            print(verde(f"  -> [{idioma_up}] concluido em {dt:.2f}s."))
    except Exception as exc:
        compilou_ok = False
        print(vermelho(f"  [ERRO NA COMPILACAO] {exc}"))

    return inicio_geracao, compilou_ok


def _coletar_pdfs_da_rodada(pasta_pdfs: Path, inicio_geracao: float) -> List[Path]:
    """Retorna exclusivamente os PDFs gerados/atualizados nesta execucao."""
    corte = inicio_geracao - TOLERANCIA_MTIME_SEGUNDOS
    novos: List[Tuple[float, Path]] = []
    for p in _listar_pdfs_ativos(pasta_pdfs):
        try:
            mt = p.stat().st_mtime
            if mt >= corte:
                novos.append((mt, p))
        except OSError:
            continue
    novos.sort(key=lambda item: (item[0], item[1].name.lower()), reverse=True)
    return [p for _, p in novos]


def extrair_texto_limpo(caminho: Path) -> Tuple[str, str, int]:
    num_paginas = 0
    try:
        reader = PdfReader(str(caminho))
        num_paginas = len(reader.pages)
        txt = "\n".join((p.extract_text() or "") for p in reader.pages)
        limpo = re.sub(r"\s+", " ", txt).strip()
        if len(limpo) >= 20 or num_paginas > 0:
            return limpo, "PdfReader", num_paginas
    except Exception:
        pass

    try:
        raw = caminho.read_bytes()
    except Exception:
        return "", "erro-leitura", 0

    pedacos = re.findall(rb"\(([^()]{3,240})\)", raw)
    filtrados: List[str] = []
    for pedaco in pedacos:
        s = pedaco.decode("latin-1", errors="ignore")
        s = s.replace("\\(", "(").replace("\\)", ")").replace("\\\\", "\\")
        if not re.fullmatch(r"[\x20-\x7E\u00C0-\u00FF\s]+", s):
            continue
        palavras = re.findall(r"[A-Za-zÀ-ÿ]{3,}", s)
        if len(palavras) < 2:
            continue
        simbolos = len(re.findall(r"[^A-Za-zÀ-ÿ0-9\s.,%-]", s))
        if simbolos > max(2, len(s) // 8):
            continue
        filtrados.append(s.strip())

    return re.sub(r"\s+", " ", " ".join(filtrados)).strip(), "filtro-estrito", num_paginas


def detectar_idioma(texto: str, nome_arquivo: str = "") -> str:
    if nome_arquivo.upper().endswith("_EN.PDF"):
        return "EN"
    baixo = texto.lower()
    en_hits = sum(1 for w in (" the ", " and ", " risk", " audit", " notice", " compliance") if w in baixo)
    pt_hits = sum(1 for w in (" de ", " para ", " aviso", " auditoria", " risco", " conformidade") if w in baixo)
    return "EN" if en_hits > pt_hits else "PT"


def _limpar_datas_e_versoes(texto: str) -> str:
    sem_datas = re.sub(r"\b\d{1,2}\.\d{1,2}\.\d{2,4}\b", " ", texto)
    sem_versoes = re.sub(r"\bv?\d+\.\d+(?:\.\d+)+\b", " ", sem_datas, flags=re.IGNORECASE)
    return sem_versoes


def _exemplos_decimal_incompativel(texto: str, idioma: str) -> List[str]:
    base = _limpar_datas_e_versoes(texto)
    if idioma == "PT":
        sem_milhar_pt = re.sub(r"\b\d{1,3}(?:\.\d{3})+(?:,\d+)?\b", " ", base)
        return re.findall(r"\b\d+\.\d+\b", sem_milhar_pt)[:8]
    sem_milhar_en = re.sub(r"\b\d{1,3}(?:,\d{3})+(?:\.\d+)?\b", " ", base)
    return re.findall(r"\b\d+,\d+\b", sem_milhar_en)[:8]


def _tem_decimal_incompativel(texto: str, idioma: str) -> bool:
    return len(_exemplos_decimal_incompativel(texto, idioma)) > 0


def auditar_pdf_gerado(caminho: Path, agora: float) -> Dict[str, Any]:
    try:
        stat = caminho.stat()
        tamanho = stat.st_size
        mtime = stat.st_mtime
    except OSError:
        tamanho = 0
        mtime = 0.0

    texto, metodo, num_paginas = extrair_texto_limpo(caminho)
    idioma = detectar_idioma(texto, caminho.name)
    notas: Dict[str, int] = {code: 100 for code, _ in CATEGORIAS}
    concluso: List[str] = []
    faltando: List[str] = []

    idade = max(0.0, agora - mtime)
    if mtime > 0 and idade <= JANELA_SEGUNDOS:
        concluso.append(f"Gerado ha {int(idade)}s (janela de {JANELA_MINUTOS} min)")
    else:
        notas["C1"] = 1
        faltando.append(f"Fora da janela de {JANELA_MINUTOS} min ({int(idade)}s)")

    if tamanho >= 1024 and (num_paginas >= 1 or len(texto) >= 40):
        concluso.append(f"Arquivo integro ({tamanho} bytes, {num_paginas} pag.) via {metodo}")
    else:
        notas["C2"] = 1
        faltando.append("Arquivo pequeno demais, sem paginas ou sem texto legivel")

    exemplos_c3 = _exemplos_decimal_incompativel(texto, idioma)
    if exemplos_c3:
        notas["C3"] = 1
        esperado = "virgula" if idioma == "PT" else "ponto"
        faltando.append(
            f"Decimal fora do padrao esperado ({esperado}) no idioma {idioma} -> exemplos: {', '.join(exemplos_c3)}"
        )
    else:
        concluso.append(f"Decimal coerente com idioma {idioma}")

    if re.search(r"aviso|preventiv|disclaimer|decision|support|legal|risco", texto.lower()):
        concluso.append("Aviso preventivo/decisao-suporte presente")
    else:
        notas["C4"] = 1
        faltando.append("Aviso preventivo/decisao-suporte ausente")

    if idioma == "PT" and re.search(r"(?<!R\$)(?<!US\$)\$\s*\d", texto):
        notas["C5"] = 1
        faltando.append("Valor com '$' sem R$ ou US$ definido")
    else:
        concluso.append("Simbolos monetarios consistentes")

    if re.search(r"dossi[eê]|sovereign|auditoria|audit|relat[oó]rio|report", texto.lower()):
        concluso.append("Identificacao de dossie/auditoria encontrada")
    else:
        notas["C6"] = 1
        faltando.append("Cabecalho ou identificacao do dossie ausente")

    if not faltando:
        notas["C7"] = 100
        concluso.append("Aprovado sem pendencias para entrega")
    else:
        notas["C7"] = 1

    prontidao = max(1, min(100, round(sum(notas.values()) / len(CATEGORIAS))))
    return {
        "caminho": caminho,
        "idioma": idioma,
        "prontidao": prontidao,
        "notas": notas,
        "concluso": concluso,
        "faltando": faltando,
    }


def executar_i18n(
    idiomas: Tuple[str, ...] = ("PT", "EN"),
    auto_ok: bool = False,
    so_simular: bool = False,
    fazer_bkp: bool = True,
    pasta_custom: Optional[str] = None,
    forcar_rollback: bool = False,
    rollback_automatico: bool = True,
    corrigir_tricologia: bool = False,
    arquivo_tricologia: Optional[str] = None,
) -> None:
    _CACHE_ARQUIVOS_TXT.clear()
    _CACHE_DIAGNOSTICO_MOTOR.clear()

    t_inicio_total = time.perf_counter()
    inicio_wall = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    pasta_pdfs = resolver_pasta_pdfs_finais(pasta_custom)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    print(f"{CYAN}[I18N — INICIO]{RESET} {inicio_wall} | Stamp: {stamp}")

    if forcar_rollback:
        voltar_atras_rollback(pasta_pdfs)
        return

    plano_motores = simular_motores_antes_de_gerar()
    mapa_frentes = mapear_onde_e_como_mexer()

    resultado_tricologia: Optional[Dict[str, Any]] = None
    if corrigir_tricologia:
        resultado_tricologia = corrigir_tricologia_cirurgica(
            caminho_alvo=arquivo_tricologia,
            fazer_backup_py=fazer_bkp,
        )

    sim_dir = salvar_simulacao(pasta_pdfs, stamp, plano_motores, mapa_frentes, resultado_tricologia)
    print(f"\n{CYAN}[I18N — SIMULACAO SALVA]{RESET} {sim_dir / 'simulacao_motores.json'}")

    if so_simular:
        fim_wall = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"{CYAN}[I18N — FIM]{RESET} {fim_wall} | Tempo total: {time.perf_counter() - t_inicio_total:.2f}s")
        return

    backup_dir: Optional[Path] = None
    if fazer_bkp and pasta_pdfs.exists():
        t_bkp = time.perf_counter()
        backup_dir = fazer_backup(pasta_pdfs, stamp)
        if backup_dir:
            print(f"{CYAN}[I18N — BACKUP]{RESET} PDFs anteriores salvos em: {backup_dir} ({time.perf_counter() - t_bkp:.2f}s)")

    if not auto_ok and not _solicitar_ok():
        print(amarelo("\n[I18N — CANCELADO] Nenhum PDF novo foi gerado. PDFs atuais intactos."))
        return

    inicio_geracao, compilou_ok = compilar_pdfs_novos(idiomas=idiomas)
    pasta_pdfs = resolver_pasta_pdfs_finais(pasta_custom)
    agora = time.time()

    pdfs_gerados = _coletar_pdfs_da_rodada(pasta_pdfs, inicio_geracao)

    if (not compilou_ok or not pdfs_gerados) and rollback_automatico and backup_dir:
        print(vermelho("\n[I18N — FALHA NA GERACAO] Nao saiu lote valido; voltando atras automaticamente..."))
        voltar_atras_rollback(pasta_pdfs, backup_dir)
        return

    print(f"\n{BOLD}{CYAN}" + "=" * 78)
    print(" I18N — ETAPA 3: AUDITORIA DOS PDFS GERADOS NESTA RODADA")
    print("=" * 78 + f"{RESET}")

    if not pdfs_gerados:
        print(vermelho("[VERMELHO] Nenhum PDF novo foi detectado nesta geracao (PDFs antigos nao foram lidos)."))
        return

    t_aud = time.perf_counter()
    resultados: List[Dict[str, Any]] = []
    for idx, pdf in enumerate(pdfs_gerados, 1):
        res = auditar_pdf_gerado(pdf, agora)
        resultados.append(res)
        aprovado = len(res["faltando"]) == 0
        tag = verde("[VERDE]") if aprovado else vermelho("[VERMELHO]")

        print(f"\n{BOLD}--- PDF GERADO {idx}: {res['caminho'].name} ---{RESET}")
        print(f"IDIOMA: {res['idioma']} | PRONTO: {res['prontidao']}/100 | STATUS: {tag}")
        for code, label in CATEGORIAS:
            val = res["notas"][code]
            linha = f"  - {code} | {label}: {val}/100"
            print(verde(linha) if val == 100 else vermelho(linha))

        for item in res["concluso"]:
            print(verde(f"  [OK] {item}"))
        for item in res["faltando"]:
            print(vermelho(f"  [FALTA] {item}"))

    print(f"\n{BOLD}{CYAN}" + "=" * 78)
    print(" I18N — RESULTADO TOTAL FINAL (SOMENTE PDFS GERADOS NESTA RODADA)")
    print("=" * 78 + f"{RESET}")
    for i, res in enumerate(resultados, 1):
        nome = res["caminho"].name
        idioma = res["idioma"]
        prontidao = res["prontidao"]
        faltando = res["faltando"]
        if not faltando:
            print(verde(f"{i}. {nome} [{idioma}] ({prontidao}/100): gerado limpo; nao falta fazer nada neste PDF."))
        else:
            print(vermelho(f"{i}. {nome} [{idioma}] ({prontidao}/100): gerado agora, porem falta fazer -> {'; '.join(faltando)}."))

    media_total = round(sum(r["prontidao"] for r in resultados) / len(resultados), 1)
    aprovados_qtd = sum(1 for r in resultados if not r["faltando"])
    fim_wall = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"\n{BOLD}TOTAL DA RODADA: {aprovados_qtd}/{len(resultados)} PDF(s) 100% aprovados | Media de prontidao: {media_total}/100{RESET}")
    print(f"{CYAN}[I18N — FIM]{RESET} {fim_wall} | Tempo total: {time.perf_counter() - t_inicio_total:.2f}s (auditoria: {time.perf_counter() - t_aud:.2f}s)")

    if not auto_ok and backup_dir:
        if not _perguntar_manter_ou_voltar_atras():
            voltar_atras_rollback(pasta_pdfs, backup_dir)


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="I18N — Simulador de Motores, Compilador, Validador e Rollback")
    parser.add_argument("--idiomas", nargs="+", default=["PT", "EN"], help="Idiomas a compilar (ex.: PT EN)")
    parser.add_argument("--ok", action="store_true", help="Executa sem pedir OK interativo e mantem o resultado")
    parser.add_argument("--simular", action="store_true", help="Roda apenas a simulacao dos motores e encerra")
    parser.add_argument("--corrigir-tricologia", action="store_true", help="Varre, prepara terreno e aplica correcoes no motor de Tricologia")
    parser.add_argument("--arquivo-tricologia", type=str, default=None, help="Caminho customizado do arquivo de Tricologia")
    parser.add_argument("--rollback", action="store_true", help="Volta atras imediatamente para o ultimo backup salvo")
    parser.add_argument("--sem-rollback-auto", action="store_true", help="Nao volta atras sozinho se a geracao falhar")
    parser.add_argument("--sem-backup", action="store_true", help="Nao faz backup antes de compilar")
    parser.add_argument("--pasta", type=str, default=None, help="Pasta personalizada para pdfs_finais")
    return parser.parse_args()


if __name__ == "__main__":
    args = _parse_args()
    executar_i18n(
        idiomas=tuple(str(i).upper() for i in args.idiomas),
        auto_ok=args.ok,
        so_simular=args.simular,
        fazer_bkp=not args.sem_backup,
        pasta_custom=args.pasta,
        forcar_rollback=args.rollback,
        rollback_automatico=not args.sem_rollback_auto,
        corrigir_tricologia=args.corrigir_tricologia,
        arquivo_tricologia=args.arquivo_tricologia,
    )