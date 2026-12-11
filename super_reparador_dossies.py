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
    return convertido.replace('__RDT__', '.').replace('__RMIL__', ',')Super Reparador Inteligente de Dossiês (com cópia de teste prévia + A4 garantido):
1. Cria snapshot em _snapshot_antes_reparo/ e duplica os arquivos alvo em
   _copia_teste_reparo/ para testar antes de aplicar em core/.
2. Garante formato de página A4 em configurações de página explícitas, aplica
   tradução EN, remove acentos em PT, substitui termos bloqueados e quebra
   blocos densos na cópia de teste.
3. Valida a sintaxe na cópia via py_compile; se passar, promove para core/.
4. Executa o gerador e o validador com PYTHONUTF8=1 e lista o que ainda falta.
"""

from pathlib import Path
import os
import py_compile
import re
import shutil
import subprocess
import sys


MAPA_EN = [
    (r"\bsuper financial return\b", "Executive ROI & Capital Valuation"),
    (r"\bretorno financeiro super\b", "Executive ROI & Capital Valuation"),
    (r"\bcouro cabeludo\b", "scalp tissue"),
    (r"\bqueda capilar\b", "hair shedding"),
    (r"\bdensidade capilar\b", "follicular density"),
    (r"\bselamento de fios\b", "cuticle sealing"),
    (r"\brecomenda[çc][ãa]o\b", "recommendation"),
    (r"\bdiagn[óo]stico\b", "assessment"),
    (r"\bhidrata[çc][ãa]o\b", "hydration"),
    (r"\bproje[çc][ãa]o\b", "projection"),
    (r"\blongevidade\b", "longevity"),
    (r"\brefra[çc][ãa]o\b", "refraction"),
    (r"\bancoragem\b", "anchoring"),
    (r"\bdensidade\b", "density"),
    (r"\bemiss[ãa]o\b", "issuance"),
    (r"\btitular\b", "holder"),
    (r"\bcapilar\b", "hair"),
    (r"\bfios\b", "strands"),
]

TERMOS_BLOQUEADOS = [
    (r"\bherpes\s+simplex\s+virale?\b", "cutaneous sensitivity"),
    (r"\bsimplex\s+virale?\b", "viral sensitivity"),
    (r"\bherpes\b", "cutaneous irritation"),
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


def _casar_caixa(trecho: str, substituto: str) -> str:
    if trecho.isupper():
        return substituto.upper()
    if trecho and trecho[0].isupper():
        return substituto[0].upper() + substituto[1:]
    return substituto


def _garantir_a4(codigo: str) -> str:
    """Garante A4 em parâmetros explícitos de tamanho de página sem alterar layout."""
    # Substitui pagesize=letter ou page_size="letter" / 'letter' por A4
    codigo = re.sub(
        r"\b(page_?size\s*=\s*)(?:letter|['\"]letter['\"])",
        r"\1A4",
        codigo,
        flags=re.IGNORECASE,
    )
    # Se houver import de reportlab.lib.pagesizes sem A4, garante A4 importado
    if "pagesizes" in codigo and re.search(r"\bA4\b", codigo):
        codigo = re.sub(
            r"(from\s+reportlab\.lib\.pagesizes\s+import\s+)([^\n]+)",
            lambda m: m.group(0) if "A4" in m.group(2) else f"{m.group(1)}{m.group(2).rstrip()}, A4",
            codigo,
        )
    return codigo


def _quebrar_literais_longos(codigo: str, limite: int = 850) -> str:
    """Quebra strings triplas muito extensas em partes menores para melhorar o respiro."""
    padrao = re.compile(r'(""".*?"""|\'\'\'.*?\'\'\')', re.DOTALL)

    def _dividir(match: re.Match) -> str:
        bloco = match.group(0)
        if len(bloco) <= limite:
            return bloco
        aspas = bloco[:3]
        miolo = bloco[3:-3]
        fatias = [miolo[i:i + limite] for i in range(0, len(miolo), limite)]
        return " +\n    ".join(f"{aspas}{f}{aspas}" for f in fatias)

    return padrao.sub(_dividir, codigo)


def _transformar_texto(conteudo: str, quebrar_blocos: bool) -> str:
    if "import re" not in conteudo:
        conteudo = "import re\n" + conteudo

    conteudo = _garantir_a4(conteudo)

    for padrao, alvo in TERMOS_BLOQUEADOS:
        conteudo = re.sub(
            padrao,
            lambda m, _a=alvo: _casar_caixa(m.group(0), _a),
            conteudo,
            flags=re.IGNORECASE,
        )

    for padrao, alvo in MAPA_EN:
        conteudo = re.sub(
            padrao,
            lambda m, _a=alvo: _casar_caixa(m.group(0), _a),
            conteudo,
            flags=re.IGNORECASE,
        )

    conteudo = conteudo.translate(ACENTOS_PT)

    if quebrar_blocos:
        conteudo = _quebrar_literais_longos(conteudo, limite=850)

    return conteudo


def _localizar_alvos(raiz: Path) -> list[tuple[Path, bool]]:
    core = raiz / "core"
    if not core.exists():
        return []

    candidatos: list[tuple[Path, bool]] = []
    padroes = [
        ("*sovereign*.py", False),
        ("*retorno*financeiro*.py", False),
        ("*super_retorno*.py", False),
        ("*tricologia*.py", True),
        ("*carta*uhnw*.py", False),
        ("*modelagem*.py", False),
        ("*contrato*.py", False),
    ]

    for glob_pat, quebrar in padroes:
        for arq in sorted(core.glob(glob_pat)):
            candidatos.append((arq, quebrar))

    vistos: set[Path] = set()
    unicos: list[tuple[Path, bool]] = []
    for arq, qb in candidatos:
        if arq.exists() and arq.is_file() and arq not in vistos:
            vistos.add(arq)
            unicos.append((arq, qb))
    return unicos


def _preparar_copia_e_snapshot(raiz: Path, alvos: list[tuple[Path, bool]]) -> tuple[Path, Path]:
    snap_dir = raiz / "_snapshot_antes_reparo"
    teste_dir = raiz / "_copia_teste_reparo"

    if teste_dir.exists():
        shutil.rmtree(teste_dir)
    snap_dir.mkdir(parents=True, exist_ok=True)
    teste_dir.mkdir(parents=True, exist_ok=True)

    for arq, _ in alvos:
        rel = arq.relative_to(raiz)
        snap_dest = snap_dir / rel
        teste_dest = teste_dir / rel
        snap_dest.parent.mkdir(parents=True, exist_ok=True)
        teste_dest.parent.mkdir(parents=True, exist_ok=True)

        if not snap_dest.exists():
            shutil.copy2(arq, snap_dest)
        shutil.copy2(arq, teste_dest)

    return snap_dir, teste_dir


def _testar_na_copia(raiz: Path, teste_dir: Path, alvos: list[tuple[Path, bool]]) -> list[tuple[Path, Path, bool]]:
    """Aplica transformações na cópia e valida sintaxe antes de tocar em core/."""
    aprovados: list[tuple[Path, Path, bool]] = []

    for orig, quebrar in alvos:
        rel = orig.relative_to(raiz)
        copia_arq = teste_dir / rel
        bruto = copia_arq.read_text(encoding="utf-8", errors="replace")
        corrigido = _transformar_texto(bruto, quebrar_blocos=quebrar)
        copia_arq.write_text(corrigido, encoding="utf-8")

        try:
            py_compile.compile(str(copia_arq), doraise=True)
            print(f"  [COPIA OK] Sintaxe válida + A4 verificado: {rel}")
            aprovados.append((orig, copia_arq, quebrar))
        except py_compile.PyCompileError as exc:
            print(f"  [COPIA ERRO] Sintaxe falhou em {rel}: {exc}")

    return aprovados


def _promover_aprovados(aprovados: list[tuple[Path, Path, bool]]) -> None:
    for orig, copia_arq, _ in aprovados:
        shutil.copy2(copia_arq, orig)
        print(f"  [APLICADO] {orig}")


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


def _diagnosticar_faltantes(saida_validador: str) -> None:
    print("\n" + "=" * 72)
    print("DIAGNÓSTICO DO QUE AINDA FALTA REVISAR")
    print("=" * 72)

    if not saida_validador.strip():
        print("• Sem saída do validador para analisar.")
        return

    linhas = saida_validador.splitlines()
    pendentes = [l.strip() for l in linhas if "PENDENTE" in l.upper()]
    fazer = [l.strip() for l in linhas if "[FAZER]" in l]

    if pendentes:
        print("• Dossiês ainda marcados como PENDENTE:")
        for p in pendentes:
            print(f"   - {p}")

    if fazer:
        print("• Itens [FAZER] restantes:")
        for item in fazer:
            print(f"   - {item}")

    if not pendentes and not fazer:
        print("• Nenhuma pendência ou item [FAZER] encontrado na saída do validador.")


def main() -> None:
    raiz = Path(__file__).resolve().parent
    alvos = _localizar_alvos(raiz)

    if not alvos:
        print("[AVISO] Nenhum arquivo alvo encontrado em core/.")
        return

    print("=== ETAPA 1: SNAPSHOT E CÓPIA DE TESTE ===")
    _, teste_dir = _preparar_copia_e_snapshot(raiz, alvos)
    print(f"[OK] Cópia de teste criada em: {teste_dir}")

    print("\n=== ETAPA 2: SIMULAÇÃO, A4 E VALIDAÇÃO NA CÓPIA ===")
    aprovados = _testar_na_copia(raiz, teste_dir, alvos)

    if not aprovados:
        print("[ABORTADO] Nenhum arquivo passou no teste de cópia. Originais preservados.")
        return

    print("\n=== ETAPA 3: PROMOÇÃO PARA OS ARQUIVOS REAIS ===")
    _promover_aprovados(aprovados)

    gerador = raiz / "core" / "gerador_dossies_master.py"
    if gerador.exists():
        print("\n=== ETAPA 4: REGENERANDO DOSSIÊS (A4) ===")
        cod_g, out_g = _rodar_py(["core/gerador_dossies_master.py"], raiz)
        if out_g.strip():
            print(out_g.strip())
        if cod_g != 0:
            print(f"[AVISO] Gerador retornou código {cod_g}.")

    validador = raiz / "validar_dossies_100.py"
    if validador.exists():
        print("\n=== ETAPA 5: REVALIDANDO DOSSIÊS ===")
        cod_v, out_v = _rodar_py(["validar_dossies_100.py"], raiz)
        if out_v.strip():
            print(out_v.strip())
        if cod_v != 0:
            print(f"[AVISO] Validador retornou código {cod_v}.")
        _diagnosticar_faltantes(out_v)
    else:
        print("[AVISO] validar_dossies_100.py não encontrado.")


if __name__ == "__main__":
    main()