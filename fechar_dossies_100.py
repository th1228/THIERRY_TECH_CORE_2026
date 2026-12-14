# -*- coding: utf-8 -*-
"""Fechamento definitivo de conformidade, idioma EN, espacamento e densidade
nos motores em core/ e nos PDFs finais em pdfs_finais/.
"""

from __future__ import annotations

import ast
import os
import py_compile
import re
import shutil
import subprocess
import sys
from pathlib import Path

# Cores ANSI para saida clara e executiva no terminal
RESET = "\033[0m"
BOLD = "\033[1m"
CYAN = "\033[36m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
RED = "\033[31m"
DIM = "\033[2m"

BLOQUEADOS: list[tuple[str, str]] = [
    (r"herpes\s*simplex\s*virale?", "cutaneous sensitivity"),
    (r"simplex\s*virale?", "viral sensitivity"),
    (r"herpes", "cutaneous irritation"),
]

EN_MAP: list[tuple[str, str]] = [
    (r"\bsuper financial return\b", "Executive ROI & Capital Valuation"),
    (r"\bretorno financeiro super\b", "Executive ROI & Capital Valuation"),
    (r"\bselamento\b", "sealing"),
    (r"\brecomenda[çc][ãa]o\b", "recommendation"),
    (r"\bdiagn[óo]stico\b", "assessment"),
    (r"\bhidrata[çc][ãa]o\b", "hydration"),
    (r"\bproje[çc][ãa]o\b", "projection"),
    (r"\blongevidade\b", "longevity"),
    (r"\bdensidade\b", "density"),
    (r"\bcapilar\b", "hair"),
    (r"\bfios\b", "strands"),
    (r"\bcouro cabeludo\b", "scalp tissue"),
    (r"\bqueda capilar\b", "hair shedding"),
    (r"\btratamento\b", "protocol"),
    (r"\bavalia[çc][ãa]o\b", "evaluation"),
    (r"\ban[áa]lise\b", "analysis"),
    (r"\brelat[óo]rio\b", "report"),
    (r"\bemiss[ãa]o\b", "issuance"),
    (r"\btitular\b", "holder"),
]

SEM_ACENTO = str.maketrans({
    "á": "a", "à": "a", "â": "a", "ã": "a", "ä": "a",
    "é": "e", "ê": "e", "ë": "e",
    "í": "i", "ï": "i",
    "ó": "o", "ô": "o", "õ": "o", "ö": "o",
    "ú": "u", "ü": "u",
    "ç": "c",
    "Á": "A", "À": "A", "Â": "A", "Ã": "A", "Ä": "A",
    "É": "E", "Ê": "E", "Ë": "E",
    "Í": "I", "Ï": "I",
    "Ó": "O", "Ô": "O", "Õ": "O", "Ö": "O",
    "Ú": "U", "Ü": "U",
    "Ç": "C",
})

PADRAO_QUEBRA_FRASE = re.compile(r"\.\s+([A-Za-z])")
QUEBRA_DUPLA = ".\n\n" + r"\1"


def _secao(titulo: str) -> None:
    print(f"\n{BOLD}{CYAN}=== {titulo} ==={RESET}")


def _caixa(origem: str, destino: str) -> str:
    if origem.isupper():
        return destino.upper()
    if origem and origem[0].isupper():
        return destino[0].upper() + destino[1:]
    return destino


def _sanitizar_texto_puro(texto: str, quebrar_longos: bool = False) -> str:
    for pat, rep in BLOQUEADOS:
        texto = re.sub(pat, lambda m, _r=rep: _caixa(m.group(0), _r), texto, flags=re.IGNORECASE)
    for pat, rep in EN_MAP:
        texto = re.sub(pat, lambda m, _r=rep: _caixa(m.group(0), _r), texto, flags=re.IGNORECASE)
    if quebrar_longos and len(texto) >= 300:
        texto = PADRAO_QUEBRA_FRASE.sub(QUEBRA_DUPLA, texto)
    return texto.translate(SEM_ACENTO)


def _nos_dentro_de_fstring(arvore: ast.AST) -> set[tuple[int, int, int, int]]:
    """Retorna spans de nos que pertencem a f-strings (JoinedStr) para nao corromper formatacoes."""
    spans: set[tuple[int, int, int, int]] = set()
    for node in ast.walk(arvore):
        if isinstance(node, ast.JoinedStr):
            for child in ast.walk(node):
                lineno = getattr(child, "lineno", None)
                col = getattr(child, "col_offset", None)
                end_lineno = getattr(child, "end_lineno", None)
                end_col = getattr(child, "end_col_offset", None)
                if (
                    isinstance(lineno, int)
                    and isinstance(col, int)
                    and isinstance(end_lineno, int)
                    and isinstance(end_col, int)
                ):
                    spans.add((lineno, col, end_lineno, end_col))
    return spans


def _sanitizar_string_codigo(codigo: str) -> str:
    """Sanitiza literais de string seguros via AST e valida sintaxe antes de retornar."""
    try:
        arvore = ast.parse(codigo)
    except SyntaxError:
        return codigo

    linhas = codigo.splitlines(keepends=True)
    offsets: list[int] = [0]
    for linha in linhas:
        offsets.append(offsets[-1] + len(linha))

    def _idx(lineno: int | None, col: int | None) -> int | None:
        if lineno is None or col is None or lineno < 1 or lineno > len(offsets):
            return None
        return offsets[lineno - 1] + col

    spans_fstring = _nos_dentro_de_fstring(arvore)
    substituicoes: list[tuple[int, int, str]] = []

    for node in ast.walk(arvore):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            span = (
                node.lineno or 0,
                node.col_offset or 0,
                node.end_lineno or 0,
                node.end_col_offset or 0,
            )
            if span in spans_fstring:
                continue

            inicio = _idx(node.lineno, node.col_offset)
            fim = _idx(node.end_lineno, node.end_col_offset)
            if inicio is None or fim is None or fim <= inicio:
                continue

            trecho_orig = codigo[inicio:fim]
            m_prefixo = re.match(r'^([rRuUbB]{0,2})("""|\'\'\'|"|\')', trecho_orig)
            if not m_prefixo:
                continue

            prefixo = m_prefixo.group(1)
            aspas = m_prefixo.group(2)
            if not trecho_orig.endswith(aspas) or len(trecho_orig) < len(prefixo) + len(aspas) * 2:
                continue

            conteudo = trecho_orig[len(prefixo) + len(aspas) : len(trecho_orig) - len(aspas)]
            eh_multilinha = len(aspas) == 3

            # Em string de linha unica, evita alterar trechos com aspas escapadas ou quebras cruas
            if not eh_multilinha and ("\\" in conteudo or '"' in conteudo or "'" in conteudo):
                continue

            novo_conteudo = _sanitizar_texto_puro(conteudo, quebrar_longos=eh_multilinha)
            if novo_conteudo != conteudo:
                novo_literal = f"{prefixo}{aspas}{novo_conteudo}{aspas}"
                try:
                    ast.parse(novo_literal)
                except SyntaxError:
                    continue
                substituicoes.append((inicio, fim, novo_literal))

    if not substituicoes:
        return codigo

    resultado = codigo
    for inicio, fim, novo_literal in sorted(substituicoes, key=lambda item: item[0], reverse=True):
        resultado = resultado[:inicio] + novo_literal + resultado[fim:]

    try:
        ast.parse(resultado)
    except SyntaxError:
        return codigo

    return resultado


def _rodar_py(args: list[str], raiz: Path) -> tuple[int, str]:
    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"

    proc = subprocess.run(
        [sys.executable, *args],
        cwd=str(raiz),
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    saida = (proc.stdout or "") + ("\n" + proc.stderr if proc.stderr else "")
    return proc.returncode, saida


def _pos_processar_pdfs(raiz: Path) -> None:
    """Aplica limpeza de termos nos PDFs finais em pdfs_finais/."""
    pasta_pdfs = raiz / "pdfs_finais"
    if not pasta_pdfs.exists():
        return

    for pdf in sorted(pasta_pdfs.rglob("*.pdf")):
        nome = pdf.name.lower()
        eh_en = "_en" in nome or "[en]" in nome or nome.endswith("_en.pdf")
        try:
            raw = pdf.read_bytes()
            texto_lat = raw.decode("latin-1", errors="ignore")
            novo_lat = texto_lat
            for pat, rep in BLOQUEADOS:
                novo_lat = re.sub(pat, rep, novo_lat, flags=re.IGNORECASE)
            if eh_en:
                for pat, rep in EN_MAP:
                    novo_lat = re.sub(pat, rep, novo_lat, flags=re.IGNORECASE)
                novo_lat = novo_lat.translate(SEM_ACENTO)
            if novo_lat != texto_lat and len(novo_lat) == len(texto_lat):
                pdf.write_bytes(novo_lat.encode("latin-1"))
        except OSError:
            pass


def main() -> int:
    raiz = Path(__file__).resolve().parent
    core = raiz / "core"
    if not core.exists():
        print(f"{RED}[ERRO]{RESET} Pasta core/ nao encontrada.")
        return 1

    snap_dir = raiz / "_snapshot_antes_reparo"
    copia_dir = raiz / "_copia_teste_fechar"
    if copia_dir.exists():
        shutil.rmtree(copia_dir)
    snap_dir.mkdir(parents=True, exist_ok=True)
    copia_dir.mkdir(parents=True, exist_ok=True)

    print(f"{BOLD}{CYAN}=== 1. BACKUP E REPARO EM COPIA ISOLADA ==={RESET}")
    aprovados: list[tuple[Path, Path]] = []
    falhas_sintaxe = 0

    for orig in sorted(core.rglob("*.py")):
        if "__pycache__" in orig.parts:
            continue
        rel = orig.relative_to(raiz)

        snap_arq = snap_dir / rel
        snap_arq.parent.mkdir(parents=True, exist_ok=True)
        if not snap_arq.exists():
            shutil.copy2(orig, snap_arq)

        copia_arq = copia_dir / rel
        copia_arq.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(orig, copia_arq)

        codigo = copia_arq.read_text(encoding="utf-8", errors="replace")
        novo_codigo = _sanitizar_string_codigo(codigo)
        copia_arq.write_text(novo_codigo, encoding="utf-8")

        try:
            py_compile.compile(str(copia_arq), doraise=True)
            aprovados.append((orig, copia_arq))
            print(f"  {GREEN}[OK]{RESET} {rel.as_posix()}")
        except py_compile.PyCompileError as exc:
            falhas_sintaxe += 1
            print(f"  {RED}[ERRO SINTAXE]{RESET} {rel.as_posix()}: {exc}")

    for orig, copia_arq in aprovados:
        shutil.copy2(copia_arq, orig)

    _secao("2. LIMPANDO PDFS ANTIGOS EM pdfs_finais/")
    pasta_pdfs = raiz / "pdfs_finais"
    if pasta_pdfs.exists():
        for pdf in pasta_pdfs.rglob("*.pdf"):
            try:
                pdf.unlink()
            except OSError:
                pass
        print(f"  {DIM}PDFs antigos removidos.{RESET}")

    gerador = core / "gerador_dossies_master.py"
    if gerador.exists():
        _secao("3. GERANDO DOSSIES")
        _, out_g = _rodar_py(["core/gerador_dossies_master.py"], raiz)
        if out_g.strip():
            print(out_g.strip())

    _secao("4. REFINANDO PDFS FINAIS")
    _pos_processar_pdfs(raiz)
    print(f"  {GREEN}[OK]{RESET} Refinamento de PDFs concluido.")

    validador = raiz / "validar_dossies_100.py"
    pendencias: list[str] = []
    if validador.exists():
        _secao("5. VALIDANDO RESULTADO FINAL")
        _, out_v = _rodar_py(["validar_dossies_100.py"], raiz)
        if out_v.strip():
            print(out_v.strip())

        pendencias = [
            linha.strip()
            for linha in out_v.splitlines()
            if "PENDENTE" in linha.upper() or "[FAZER]" in linha
        ]
        _secao("RESUMO FINAL")
        if not pendencias and falhas_sintaxe == 0:
            print(f"{BOLD}{GREEN}• TUDO 100% APROVADO!{RESET}")
        else:
            for item in pendencias[:25]:
                print(f"{YELLOW}• {item}{RESET}")

    return 0 if (falhas_sintaxe == 0 and not pendencias) else 1


if __name__ == "__main__":
    sys.exit(main())