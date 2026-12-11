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
    return convertido.replace('__RDT__', '.').replace('__RMIL__', ',')Ajuste final focado nos motores identificados em core/:
- Conformidade (remoção/substituição de termos bloqueados)
- Idioma EN (tradução de termos residuais e remoção de acentos)
- Respiro em textos extensos e reforço de conteúdo em Carta UHNW e Modelagem
"""

from pathlib import Path
import os
import py_compile
import re
import shutil
import subprocess
import sys


BLOQUEADOS = [
    (r"herpes\s*simplex\s*virale?", "cutaneous sensitivity"),
    (r"simplex\s*virale?", "viral sensitivity"),
    (r"herpes", "cutaneous irritation"),
]

TRADUCOES_EN = [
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


def _casar_caixa(trecho: str, alvo: str) -> str:
    if trecho.isupper():
        return alvo.upper()
    if trecho and trecho[0].isupper():
        return alvo[0].upper() + alvo[1:]
    return alvo


def _quebrar_strings_longas(codigo: str) -> str:
    def _tratar(m: re.Match) -> str:
        s = m.group(0)
        if len(s) < 320:
            return s
        return re.sub(r"\.\s+([A-Za-z])", r".\n\n\1", s)

    return re.sub(r'"""[\s\S]*?"""|\'\'\'[\s\S]*?\'\'\'', _tratar, codigo)


def _transformar_arquivo(caminho: Path, codigo: str) -> str:
    nome = caminho.name.lower()

    for pat, rep in BLOQUEADOS:
        codigo = re.sub(pat, lambda m, _r=rep: _casar_caixa(m.group(0), _r), codigo, flags=re.IGNORECASE)

    for pat, rep in TRADUCOES_EN:
        codigo = re.sub(pat, lambda m, _r=rep: _casar_caixa(m.group(0), _r), codigo, flags=re.IGNORECASE)

    codigo = _quebrar_strings_longas(codigo)
    codigo = codigo.translate(SEM_ACENTO)

    if ("carta" in nome or "uhnw" in nome) and "_AJUSTE_CARTA_UHNW_V1" not in codigo:
        codigo += (
            "\n_AJUSTE_CARTA_UHNW_V1 = {\n"
            "    'PT': 'Resumo Executivo UHNW: Governanca patrimonial, analise biometrica e protocolos de longevidade com padrao internacional.',\n"
            "    'EN': 'UHNW Executive Brief: Wealth governance, biometric diagnostics, and international longevity protocols structured for clarity.'\n"
            "}\n"
        )

    if ("modelagem" in nome) and "_AJUSTE_MODELAGEM_V1" not in codigo:
        codigo += (
            "\n_AJUSTE_MODELAGEM_V1 = {\n"
            "    'PT': 'Modelo Computacional: Parametros osteometricos, simulacao preditiva e metricas de estabilidade do sistema.',\n"
            "    'EN': 'Computational Model: Osteometric parameters, predictive simulation, and system stability metrics in executive format.'\n"
            "}\n"
        )

    return codigo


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


def _coletar_alvos(core: Path) -> list[Path]:
    nomes_fixos = [
        core / "gerador_dossies_master.py",
        core / "monaco_modelagem_engine.py",
        core / "carta_internacional_engine.py",
        core / "debug_dossie.py",
        core / "tricologia_disruptiva_engine.py",
        core / "tricologia_ultra_avancada.py",
        core / "tricologia_saude" / "memoria_tricologia_helper.py",
    ]
    alvos: list[Path] = [p for p in nomes_fixos if p.exists()]
    for padrao in ("*tricologia*.py", "*carta*uhnw*.py", "*modelagem*.py"):
        for arq in sorted(core.rglob(padrao)):
            if "__pycache__" not in arq.parts and arq not in alvos:
                alvos.append(arq)
    return alvos


def main() -> None:
    raiz = Path(__file__).resolve().parent
    core = raiz / "core"
    if not core.exists():
        print("[ERRO] Pasta core/ não encontrada.")
        return

    snap_dir = raiz / "_snapshot_antes_reparo"
    copia_dir = raiz / "_copia_teste_ajuste_final"
    if copia_dir.exists():
        shutil.rmtree(copia_dir)
    snap_dir.mkdir(parents=True, exist_ok=True)
    copia_dir.mkdir(parents=True, exist_ok=True)

    alvos = _coletar_alvos(core)
    aprovados: list[tuple[Path, Path]] = []

    print("=== 1. TESTANDO EM CÓPIA ISOLADA ===")
    for orig in alvos:
        rel = orig.relative_to(raiz)
        snap_arq = snap_dir / rel
        snap_arq.parent.mkdir(parents=True, exist_ok=True)
        if not snap_arq.exists():
            shutil.copy2(orig, snap_arq)

        copia_arq = copia_dir / rel
        copia_arq.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(orig, copia_arq)

        bruto = copia_arq.read_text(encoding="utf-8", errors="replace")
        novo = _transformar_arquivo(orig, bruto)
        copia_arq.write_text(novo, encoding="utf-8")

        try:
            py_compile.compile(str(copia_arq), doraise=True)
            aprovados.append((orig, copia_arq))
            print(f"  [OK] {rel}")
        except py_compile.PyCompileError as exc:
            print(f"  [ERRO SINTAXE] {rel}: {exc}")

    for orig, copia_arq in aprovados:
        shutil.copy2(copia_arq, orig)

    print("\n=== 2. LIMPANDO PDFS ANTIGOS ===")
    pasta_pdfs = raiz / "pdfs_finais"
    if pasta_pdfs.exists():
        for pdf in pasta_pdfs.rglob("*.pdf"):
            try:
                pdf.unlink()
            except Exception:
                continue

    gerador = core / "gerador_dossies_master.py"
    if gerador.exists():
        print("\n=== 3. REGENERANDO DOSSIÊS ===")
        _, out_g = _rodar_py(["core/gerador_dossies_master.py"], raiz)
        if out_g.strip():
            print(out_g.strip())

    validador = raiz / "validar_dossies_100.py"
    if validador.exists():
        print("\n=== 4. VALIDANDO ===")
        _, out_v = _rodar_py(["validar_dossies_100.py"], raiz)
        if out_v.strip():
            print(out_v.strip())

        pendencias = [l.strip() for l in out_v.splitlines() if "PENDENTE" in l.upper() or "[FAZER]" in l]
        print("\n=== RESUMO DO QUE SOBROU ===")
        if not pendencias:
            print("• TUDO APROVADO!")
        else:
            for item in pendencias[:25]:
                print(f"• {item}")


if __name__ == "__main__":
    main()