# -*- coding: utf-8 -*-
"""
Restaura os arquivos de core/ a partir de _snapshot_antes_reparo/ e aplica
uma limpeza limpa (termos bloqueados, tradução EN pontual e remoção de
acentos no modo EN) testada em cópia antes de promover.
"""

from pathlib import Path
import os
import py_compile
import re
import shutil
import subprocess
import sys


SUBSTITUICOES_SEGURAS = [
    # Termos bloqueados por compliance
    (r"\bherpes\s+simplex\s+virale?\b", "cutaneous sensitivity"),
    (r"\bsimplex\s+virale?\b", "viral sensitivity"),
    (r"\bherpes\b", "cutaneous irritation"),
    # Expressão literal do 02_Super_Retorno_Financeiro
    (r"\bsuper financial return\b", "Executive ROI & Capital Valuation"),
    (r"\bretorno financeiro super\b", "Executive ROI & Capital Valuation"),
    # Termos em PT que costumam vazar no modo EN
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
    (r"\bemiss[ãa]o\b", "issuance"),
    (r"\btitular\b", "holder"),
    (r"\bcapilar\b", "hair"),
    (r"\bfios\b", "strands"),
]

MAPA_ACENTOS = str.maketrans({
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
    """Insere 'import re' após o bloco inicial de imports/comentários, sem quebrar docstrings."""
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


def _limpar_codigo(codigo: str) -> str:
    saida = _garantir_import_re(codigo)
    for padrao, alvo in SUBSTITUICOES_SEGURAS:
        saida = re.sub(
            padrao,
            lambda m, _a=alvo: _casar_caixa(m.group(0), _a),
            saida,
            flags=re.IGNORECASE,
        )
    saida = saida.translate(MAPA_ACENTOS)
    return saida


def restaurar_snapshot(raiz: Path) -> list[Path]:
    snap_dir = raiz / "_snapshot_antes_reparo"
    if not snap_dir.exists():
        raise FileNotFoundError("Pasta _snapshot_antes_reparo não encontrada.")

    restaurados: list[Path] = []
    for arq_snap in sorted(snap_dir.rglob("*.py")):
        rel = arq_snap.relative_to(snap_dir)
        destino = raiz / rel
        destino.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(arq_snap, destino)
        restaurados.append(destino)
        print(f"  [RESTAURADO] {rel}")
    return restaurados


def testar_e_aplicar(raiz: Path, arquivos: list[Path]) -> list[Path]:
    teste_dir = raiz / "_copia_teste_limpo"
    if teste_dir.exists():
        shutil.rmtree(teste_dir)
    teste_dir.mkdir(parents=True, exist_ok=True)

    aprovados: list[Path] = []
    for orig in arquivos:
        rel = orig.relative_to(raiz)
        copia = teste_dir / rel
        copia.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(orig, copia)

        bruto = copia.read_text(encoding="utf-8", errors="replace")
        limpo = _limpar_codigo(bruto)
        copia.write_text(limpo, encoding="utf-8")

        try:
            py_compile.compile(str(copia), doraise=True)
            shutil.copy2(copia, orig)
            aprovados.append(orig)
            print(f"  [OK] Cópia validada e aplicada: {rel}")
        except py_compile.PyCompileError as exc:
            print(f"  [ERRO SINTAXE] Mantido original de {rel}: {exc}")

    return aprovados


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

    print("=== 1. RESTAURANDO SNAPSHOT ORIGINAL ===")
    arquivos = restaurar_snapshot(raiz)

    print("\n=== 2. TESTANDO EM CÓPIA E APLICANDO ===")
    testar_e_aplicar(raiz, arquivos)

    gerador = raiz / "core" / "gerador_dossies_master.py"
    if gerador.exists():
        print("\n=== 3. REGENERANDO DOSSIÊS ===")
        cod_g, out_g = _rodar_py(["core/gerador_dossies_master.py"], raiz)
        if out_g.strip():
            print(out_g.strip())
        if cod_g != 0:
            print(f"[AVISO] Gerador retornou código {cod_g}.")

    validador = raiz / "validar_dossies_100.py"
    if validador.exists():
        print("\n=== 4. VALIDANDO DOSSIÊS ===")
        cod_v, out_v = _rodar_py(["validar_dossies_100.py"], raiz)
        if out_v.strip():
            print(out_v.strip())
        if cod_v != 0:
            print(f"[AVISO] Validador retornou código {cod_v}.")

        pendencias = [l.strip() for l in out_v.splitlines() if "PENDENTE" in l.upper() or "[FAZER]" in l]
        print("\n=== RESUMO DO QUE AINDA SOBROU ===")
        if not pendencias:
            print("• Tudo limpo, sem pendências!")
        else:
            for item in pendencias[:20]:
                print(f"• {item}")


if __name__ == "__main__":
    main()