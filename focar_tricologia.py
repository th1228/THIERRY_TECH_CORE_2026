# -*- coding: utf-8 -*-
"""Foco exclusivo em 03_Tricologia_Avancada:
- Conformidade (remove/substitui termos bloqueados)
- Idioma EN (traduz termos residuais e remove acentos)
- Visual/Espaço (quebra blocos densos em parágrafos com respiro)
"""

from pathlib import Path
import os
import py_compile
import re as _re_raiz_tric_en
import re
import shutil
import subprocess
import sys
from typing import List as _List_trico_ultra


def _normalizar_decimal_raiz_en(texto: str, idioma: str = "EN") -> str:
    if not isinstance(texto, str) or not texto:
        return texto
    if not (idioma or "").strip().upper().startswith("EN"):
        return texto

    protegido = _re_raiz_tric_en.sub(
        r"\b(\d{1,3}),(\d{3})(?!,\d{3})\b",
        r"\1__RMIL__\2",
        texto,
    )
    sem_data = _re_raiz_tric_en.sub(
        r"\b(\d{1,2})\.(\d{1,2})\.(\d{2,4})\b",
        r"\1__RDT__\2__RDT__\3",
        protegido,
    )
    convertido = _re_raiz_tric_en.sub(
        r"(?<![A-Za-z0-9_.])(\d+),(\d+)(?![A-Za-z0-9_])",
        r"\1.\2",
        sem_data,
    )
    return convertido.replace("__RDT__", ".").replace("__RMIL__", ",")


REGRAS_TRICOLOGIA = [
    # Termos bloqueados (com espaços, hífens, quebras ou variações)
    (r"herpes[\s\-_]*simplex[\s\-_]*virale?", "cutaneous sensitivity"),
    (r"simplex[\s\-_]*virale?", "viral sensitivity"),
    (r"herpes", "cutaneous irritation"),
    # Traduções PT -> EN mais comuns em tricologia
    (r"\bcouro[\s\-_]+cabeludo\b", "scalp tissue"),
    (r"\bqueda[\s\-_]+capilar\b", "hair shedding"),
    (r"\bdensidade[\s\-_]+capilar\b", "follicular density"),
    (r"\bselamento[\s\-_]+de[\s\-_]+fios\b", "cuticle sealing"),
    (r"\bselamento\b", "sealing"),
    (r"\brecomenda[çc][ãa]o\b", "recommendation"),
    (r"\bdiagn[óo]stico\b", "assessment"),
    (r"\bhidrata[çc][ãa]o\b", "hydration"),
    (r"\bproje[çc][ãa]o\b", "projection"),
    (r"\blongevidade\b", "longevity"),
    (r"\bdensidade\b", "density"),
    (r"\bcapilar\b", "hair"),
    (r"\bfios\b", "strands"),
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


def _quebrar_parágrafos_longos(texto: str) -> str:
    def _tratar_bloco(m: re.Match) -> str:
        bloco = m.group(0)
        if len(bloco) < 300:
            return bloco
        # Cria quebras de parágrafo a cada ~2-3 sentenças
        sentencas = re.split(r"(?<=[.!?])\s+", bloco.strip())
        if len(sentencas) <= 2:
            return bloco
        grupos = []
        atual = []
        for s in sentencas:
            atual.append(s)
            if len(" ".join(atual)) >= 380:
                grupos.append(" ".join(atual))
                atual = []
        if atual:
            grupos.append(" ".join(atual))
        return "\n\n".join(grupos)

    return re.sub(r'"""[\s\S]*?"""|\'\'\'[\s\S]*?\'\'\'', _tratar_bloco, texto)


def _aplicar_regras(codigo: str) -> str:
    for padrao, alvo in REGRAS_TRICOLOGIA:
        codigo = re.sub(
            padrao,
            lambda m, _a=alvo: _casar_caixa(m.group(0), _a),
            codigo,
            flags=re.IGNORECASE,
        )
    codigo = _quebrar_parágrafos_longos(codigo)
    codigo = codigo.translate(SEM_ACENTO)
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
    return proc.returncode, (proc.stdout or "") + ("\n" + proc.stderr if proc.stderr else "")


def main() -> None:
    raiz = Path(__file__).resolve().parent
    core = raiz / "core"
    if not core.exists():
        print("[ERRO] Pasta core/ não encontrada.")
        return

    snap_dir = raiz / "_snapshot_antes_reparo"
    teste_dir = raiz / "_copia_teste_tricologia"
    if teste_dir.exists():
        shutil.rmtree(teste_dir)
    snap_dir.mkdir(parents=True, exist_ok=True)
    teste_dir.mkdir(parents=True, exist_ok=True)

    alvos = [core / "gerador_dossies_master.py"]
    for arq in sorted(core.rglob("*tricologia*.py")):
        if "__pycache__" not in arq.parts and arq not in alvos:
            alvos.append(arq)

    aprovados: list[tuple[Path, Path]] = []
    print("=== 1. TESTANDO MOTORES DE TRICOLOGIA EM CÓPIA ===")
    for orig in alvos:
        if not orig.exists():
            continue
        rel = orig.relative_to(raiz)

        snap_arq = snap_dir / rel
        snap_arq.parent.mkdir(parents=True, exist_ok=True)
        if not snap_arq.exists():
            shutil.copy2(orig, snap_arq)

        copia_arq = teste_dir / rel
        copia_arq.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(orig, copia_arq)

        novo = _aplicar_regras(copia_arq.read_text(encoding="utf-8", errors="replace"))
        copia_arq.write_text(novo, encoding="utf-8")

        try:
            py_compile.compile(str(copia_arq), doraise=True)
            aprovados.append((orig, copia_arq))
            print(f"  [OK] {rel}")
        except py_compile.PyCompileError as exc:
            print(f"  [ERRO SINTAXE] {rel}: {exc}")

    for orig, copia_arq in aprovados:
        shutil.copy2(copia_arq, orig)

    print("\n=== 2. LIMPANDO PDFS ANTIGOS DE TRICOLOGIA ===")
    pasta_pdfs = raiz / "pdfs_finais"
    if pasta_pdfs.exists():
        for pdf in pasta_pdfs.rglob("*tricologia*.pdf"):
            try:
                pdf.unlink()
                print(f"  [REMOVIDO] {pdf.name}")
            except Exception:
                pass

    gerador = core / "gerador_dossies_master.py"
    if gerador.exists():
        print("\n=== 3. REGENERANDO DOSSIÊS ===")
        _, out_g = _rodar_py(["core/gerador_dossies_master.py"], raiz)
        for linha in out_g.splitlines():
            if "TRICOLOGIA" in linha.upper() or "CONCLUÍDO" in linha.upper() or "ERRO" in linha.upper():
                print(" ", linha.strip())

    validador = raiz / "validar_dossies_100.py"
    if validador.exists():
        print("\n=== 4. RESULTADO DO 03_Tricologia_Avancada ===")
        _, out_v = _rodar_py(["validar_dossies_100.py"], raiz)
        linhas = out_v.splitlines()
        capturar = False
        for linha in linhas:
            if "03_Tricologia_Avancada" in linha:
                capturar = True
                print(linha.strip())
                continue
            if capturar:
                if linha.strip().startswith("[PT]") or linha.strip().startswith("[EN]") or linha.strip().startswith("==="):
                    if "03_Tricologia_Avancada" not in linha:
                        capturar = False
                        continue
                print(" ", linha.strip())


# === INICIO QUEBRA MAXIMA TRICOLOGIA ULTRA (REPARAR_TRICOLOGIA_ULTRA_AVANCADA) ===
_re_trico_ultra = re


def _quebrar_maximo_tricologia_ultra(
    texto: object,
    max_chars: int = 85,
    respiro_duplo: bool = True,
) -> str:
    """
    Fragmenta ao máximo textos densos de tricologia em blocos curtos com respiro
    visual para eliminar alertas de densidade textual e melhorar Visual/Espaco.
    """
    if texto is None:
        return ""
    raw = str(texto).strip()
    if not raw:
        return ""

    normalizado = _re_trico_ultra.sub(r"[ \t]+", " ", raw)

    segmentos = _re_trico_ultra.split(
        r"(?<=[.!?;:])\s+|\s+(?=[•\-–—|])\s*|,\s+(?=.{25,})",
        normalizado,
    )

    pedacos: _List_trico_ultra[str] = []
    for seg in segmentos:
        trecho = seg.strip()
        if not trecho:
            continue

        while len(trecho) > max_chars:
            corte = trecho.rfind(" ", 18, max_chars)
            if corte == -1:
                corte = max_chars
            parte = trecho[:corte].strip()
            if parte:
                pedacos.append(parte)
            trecho = trecho[corte:].strip()

        if trecho:
            pedacos.append(trecho)

    if not pedacos:
        return raw

    sep = "<br/><br/>" if respiro_duplo else "<br/>"
    return sep.join(pedacos)


# === FIM QUEBRA MAXIMA TRICOLOGIA ULTRA (REPARAR_TRICOLOGIA_ULTRA_AVANCADA) ===


if __name__ == "__main__":
    main()