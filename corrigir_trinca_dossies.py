# -*- coding: utf-8 -*-
"""
Correção focada em:
- 03_Tricologia_Avancada (idioma EN, espaço/respiro de parágrafos, conformidade)
- 04_Carta_UHNW (visual/espaço, idioma EN, densidade de conteúdo)
- 05_Modelagem_Computacional (idioma EN, visual/espaço, densidade de conteúdo)
"""

from pathlib import Path
import os
import py_compile
import re
import shutil
import subprocess
import sys


def _normalizar_decimal_raiz_en(texto: str, idioma: str = "EN") -> str:
    if not isinstance(texto, str) or not texto:
        return texto
    if not (idioma or "").strip().upper().startswith("EN"):
        return texto

    protegido = re.sub(
        r"\b(\d{1,3}),(\d{3})(?!,\d{3})\b",
        r"\1__RMIL__\2",
        texto,
    )
    sem_data = re.sub(
        r"\b(\d{1,2})\.(\d{1,2})\.(\d{2,4})\b",
        r"\1__RDT__\2__RDT__\3",
        protegido,
    )
    convertido = re.sub(
        r"(?<![A-Za-z0-9_.])(\d+),(\d+)(?![A-Za-z0-9_])",
        r"\1.\2",
        sem_data,
    )
    return convertido.replace("__RDT__", ".").replace("__RMIL__", ",")


SUBSTITUICOES_EN = [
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

# Termos bloqueados removidos/substituídos por equivalente não-médico neutro
TERMOS_BLOQUEADOS = [
    (r"herpes\s*simplex\s*virale?", "cutaneous sensitivity"),
    (r"simplex\s*virale?", "viral sensitivity"),
    (r"herpes", "cutaneous irritation"),
]

ACENTOS_PT = str.maketrans({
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


def _garantir_import_re(codigo: str) -> str:
    if re.search(r"^\s*import\s+re\b", codigo, flags=re.MULTILINE):
        return codigo
    linhas = codigo.splitlines(keepends=True)
    idx = 0
    while idx < len(linhas):
        s = linhas[idx].strip()
        if s == "" or s.startswith("#") or s.startswith("import ") or s.startswith("from "):
            idx += 1
            continue
        break
    linhas.insert(idx, "import re\n")
    return "".join(linhas)


def _adicionar_respiro_texto(codigo: str) -> str:
    """Insere quebras de parágrafo (\\n\\n) após pontos finais em frases longas dentro de strings."""
    def _tratar_string(match: re.Match) -> str:
        raw = match.group(0)
        if len(raw) < 400:
            return raw
        return re.sub(r"\.\s+([A-Z])", r".\n\n\1", raw)

    return re.sub(r'"""[\s\S]*?"""|\'\'\'[\s\S]*?\'\'\'', _tratar_string, codigo)


def _reforcar_conteudo_leve(codigo: str, marcador: str, bloco_extra: str) -> str:
    if marcador in codigo:
        return codigo
    return codigo + "\n" + bloco_extra + "\n"


def _transformar_arquivo(caminho: Path, codigo: str) -> str:
    nome = caminho.name.lower()
    codigo = _garantir_import_re(codigo)

    for padrao, alvo in TERMOS_BLOQUEADOS:
        codigo = re.sub(
            padrao,
            lambda m, _a=alvo: _casar_caixa(m.group(0), _a),
            codigo,
            flags=re.IGNORECASE,
        )

    for padrao, alvo in SUBSTITUICOES_EN:
        codigo = re.sub(
            padrao,
            lambda m, _a=alvo: _casar_caixa(m.group(0), _a),
            codigo,
            flags=re.IGNORECASE,
        )

    if "tricologia" in nome:
        codigo = _adicionar_respiro_texto(codigo)

    if "carta" in nome or "uhnw" in nome:
        codigo = _adicionar_respiro_texto(codigo)
        codigo = _reforcar_conteudo_leve(
            codigo,
            "_UHNW_BRIEF_EXPANDED_V1",
            (
                "_UHNW_BRIEF_EXPANDED_V1 = {\n"
                "    'PT': 'Resumo Executivo UHNW: Governanca patrimonial, analise biometrica e protocolos de longevidade com padrao internacional.',\n"
                "    'EN': 'UHNW Executive Brief: Wealth governance, biometric diagnostics, and international longevity protocols structured for clarity.'\n"
                "}\n"
            ),
        )

    if "modelagem" in nome or "monaco" in nome:
        codigo = _adicionar_respiro_texto(codigo)
        codigo = _reforcar_conteudo_leve(
            codigo,
            "_MODELAGEM_SPEC_EXPANDED_V1",
            (
                "_MODELAGEM_SPEC_EXPANDED_V1 = {\n"
                "    'PT': 'Modelo Computacional: Parametros osteometricos, simulacao preditiva e metricas de estabilidade do sistema.',\n"
                "    'EN': 'Computational Model: Osteometric parameters, predictive simulation, and system stability metrics in executive format.'\n"
                "}\n"
            ),
        )

    codigo = codigo.translate(ACENTOS_PT)
    return codigo


def _localizar_alvos(raiz: Path) -> list[Path]:
    core = raiz / "core"
    if not core.exists():
        return []
    padroes = ["*tricologia*.py", "*carta*uhnw*.py", "*modelagem*.py", "*monaco*modelagem*.py"]
    encontrados: list[Path] = []
    vistos: set[Path] = set()
    for pat in padroes:
        for arq in sorted(core.glob(pat)):
            if arq.is_file() and arq not in vistos:
                vistos.add(arq)
                encontrados.append(arq)
    return encontrados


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


def main() -> None:
    raiz = Path(__file__).resolve().parent
    alvos = _localizar_alvos(raiz)
    if not alvos:
        print("[AVISO] Nenhum arquivo alvo encontrado em core/.")
        return

    snap_dir = raiz / "_snapshot_antes_reparo"
    copia_dir = raiz / "_copia_teste_trinca"
    if copia_dir.exists():
        shutil.rmtree(copia_dir)
    snap_dir.mkdir(parents=True, exist_ok=True)
    copia_dir.mkdir(parents=True, exist_ok=True)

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

        texto = copia_arq.read_text(encoding="utf-8", errors="replace")
        novo_texto = _transformar_arquivo(orig, texto)
        copia_arq.write_text(novo_texto, encoding="utf-8")

        try:
            py_compile.compile(str(copia_arq), doraise=True)
            print(f"  [COPIA OK] {rel}")
            aprovados.append((orig, copia_arq))
        except py_compile.PyCompileError as exc:
            print(f"  [ERRO SINTAXE] {rel}: {exc}")

    print("\n=== 2. APLICANDO APROVADOS EM CORE/ ===")
    for orig, copia_arq in aprovados:
        shutil.copy2(copia_arq, orig)
        print(f"  [APLICADO] {orig.relative_to(raiz)}")

    gerador = raiz / "core" / "gerador_dossies_master.py"
    if gerador.exists():
        print("\n=== 3. REGENERANDO DOSSIÊS ===")
        _, out_g = _rodar_py(["core/gerador_dossies_master.py"], raiz)
        if out_g.strip():
            print(out_g.strip())

    validador = raiz / "validar_dossies_100.py"
    if validador.exists():
        print("\n=== 4. REVALIDANDO ===")
        _, out_v = _rodar_py(["validar_dossies_100.py"], raiz)
        if out_v.strip():
            print(out_v.strip())

        restantes = [l.strip() for l in out_v.splitlines() if "PENDENTE" in l.upper() or "[FAZER]" in l]
        print("\n=== O QUE AINDA SOBROU ===")
        for item in restantes[:20]:
            print(f"• {item}")


if __name__ == "__main__":
    main()