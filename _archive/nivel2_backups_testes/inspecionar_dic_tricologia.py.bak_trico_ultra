# -*- coding: utf-8 -*-
"""
Script completo e iterativo para 03_Tricologia_Avancada rumo a 100%:
1. Faz backup em _snapshot_antes_reparo e testa transformações em cópia isolada com py_compile.
2. Aplica apenas nos ficheiros válidos sem quebrar identificadores nem blocos try/except.
3. Limpa PDFs antigos de tricologia, regenera com gerador_dossies_master.py e valida com validar_dossies_100.py.
4. Diagnostica o que ainda impede 100% e imprime as ações exatas para o próximo ciclo.
"""

from pathlib import Path
import os
import py_compile
import re
import shutil
import subprocess
import sys


# Substituições seguras apenas dentro de strings literais (não altera nomes de variáveis/funções)
SUBSTITUICOES_SEGURAS = [
    (r"herpes[\s\-_]*simplex[\s\-_]*virale?", "cutaneous sensitivity"),
    (r"simplex[\s\-_]*virale?", "viral sensitivity"),
    (r"\bherpes\s*simplex\b", "cutaneous sensitivity"),
    (r"\bsimplex\s*viral\b", "viral sensitivity"),
    (r"\bherpes\b", "cutaneous irritation"),
    (r"\bsimplex\b", "sensitivity"),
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


def _casar_caixa(trecho: str, alvo: str) -> str:
    if trecho.isupper():
        return alvo.upper()
    if trecho and trecho[0].isupper():
        return alvo[0].upper() + alvo[1:]
    return alvo


def _quebrar_docstrings_longas(codigo: str) -> str:
    def _tratar(m: re.Match) -> str:
        bloco = m.group(0)
        if len(bloco) < 320:
            return bloco
        aspas = bloco[:3]
        miolo = bloco[3:-3]
        if len(miolo) > 360 and "\n\n" not in miolo:
            miolo = re.sub(r"([.!?])\s+(?=[A-Za-zÀ-ÿ0-9])", r"\1\n\n", miolo)
        return f"{aspas}{miolo}{aspas}"

    return re.sub(r'"""[\s\S]*?"""|\'\'\'[\s\S]*?\'\'\'', _tratar, codigo)


def _transformar_codigo(codigo: str) -> str:
    def _substituir_dentro_de_aspas(m: re.Match) -> str:
        literal = m.group(0)
        for padrao, alvo in SUBSTITUICOES_SEGURAS:
            literal = re.sub(
                padrao,
                lambda match, _a=alvo: _casar_caixa(match.group(0), _a),
                literal,
                flags=re.IGNORECASE,
            )
        return literal

    padrao_literal = r'"""[\s\S]*?"""|\'\'\'[\s\S]*?\'\'\'|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\''
    codigo = re.sub(padrao_literal, _substituir_dentro_de_aspas, codigo)
    codigo = _quebrar_docstrings_longas(codigo)
    return codigo


def _rodar(args: list[str], raiz: Path) -> str:
    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    try:
        proc = subprocess.run(
            [sys.executable, *args],
            cwd=str(raiz),
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        return (proc.stdout or "") + ("\n" + proc.stderr if proc.stderr else "")
    except Exception as exc:
        return f"[ERRO EXECUÇÃO] {exc}"


def _diagnosticar_pdf_tricologia(raiz: Path) -> dict:
    info = {
        "pdf_encontrado": None,
        "termos_proibidos": [],
        "paginas_longas": [],
    }
    pasta = raiz / "pdfs_finais"
    if not pasta.exists():
        return info

    pdfs = sorted(pasta.rglob("*tricologia*.pdf"))
    if not pdfs:
        return info

    pdf = pdfs[-1]
    info["pdf_encontrado"] = str(pdf.relative_to(raiz))

    try:
        import pypdf  # type: ignore

        leitor = pypdf.PdfReader(str(pdf))
        for idx, pag in enumerate(leitor.pages, start=1):
            txt = pag.extract_text() or ""
            if len(txt) > 3500:
                info["paginas_longas"].append((idx, len(txt)))
            low = txt.lower()
            for termo in ("herpes", "simplex viral", "simplex virale", "simplex"):
                if termo in low and termo not in info["termos_proibidos"]:
                    info["termos_proibidos"].append(termo)
    except Exception:
        pass

    return info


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

    alvos = [
        arq for arq in sorted(core.rglob("*.py"))
        if "__pycache__" not in arq.parts
        and ("tricologia" in arq.name.lower() or "tricologia" in str(arq.parent).lower())
    ]

    aprovados: list[tuple[Path, Path]] = []
    erros_compilacao: list[tuple[str, str]] = []

    print("=== 1. TESTE EM CÓPIA E COMPILAÇÃO (py_compile) ===")
    for orig in alvos:
        rel = orig.relative_to(raiz)
        snap_arq = snap_dir / rel
        snap_arq.parent.mkdir(parents=True, exist_ok=True)
        if not snap_arq.exists():
            shutil.copy2(orig, snap_arq)

        copia_arq = teste_dir / rel
        copia_arq.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(orig, copia_arq)

        original_txt = copia_arq.read_text(encoding="utf-8", errors="replace")
        transformado_txt = _transformar_codigo(original_txt)
        copia_arq.write_text(transformado_txt, encoding="utf-8")

        try:
            py_compile.compile(str(copia_arq), doraise=True)
            aprovados.append((orig, copia_arq))
            print(f"  [OK] {rel}")
        except py_compile.PyCompileError as exc:
            erros_compilacao.append((str(rel), str(exc)))
            print(f"  [FALHA COMPILAÇÃO] {rel} -> mantido original")

    for orig, copia_arq in aprovados:
        shutil.copy2(copia_arq, orig)

    print("\n=== 2. LIMPEZA DE PDFs ANTIGOS DE TRICOLOGIA ===")
    pdfs_dir = raiz / "pdfs_finais"
    if pdfs_dir.exists():
        for pdf in pdfs_dir.rglob("*tricologia*.pdf"):
            try:
                pdf.unlink()
                print(f"  [REMOVIDO] {pdf.name}")
            except Exception as exc:
                print(f"  [AVISO] Não foi possível remover {pdf.name}: {exc}")

    master = core / "gerador_dossies_master.py"
    if master.exists():
        print("\n=== 3. REGENERANDO DOSSIÊS ===")
        out_g = _rodar(["core/gerador_dossies_master.py"], raiz)
        for linha in out_g.splitlines():
            if any(k in linha.upper() for k in ("TRICOLOGIA", "CONCLUÍDO", "ERRO", "SUCESSO")):
                print(" ", linha.strip())

    validador = raiz / "validar_dossies_100.py"
    pendencias_trico: list[str] = []
    if validador.exists():
        print("\n=== 4. VALIDAÇÃO DO 03_Tricologia_Avancada ===")
        out_v = _rodar(["validar_dossies_100.py"], raiz)
        capturar = False
        for linha in out_v.splitlines():
            s = linha.strip()
            if "03_Tricologia_Avancada" in s:
                capturar = True
                print(s)
                pendencias_trico.append(s)
                continue
            if capturar:
                if (s.startswith("[PT]") or s.startswith("[EN]") or s.startswith("===")) and "03_Tricologia_Avancada" not in s:
                    capturar = False
                    continue
                if s:
                    print(" ", s)
                    pendencias_trico.append(s)

    diag = _diagnosticar_pdf_tricologia(raiz)

    print("\n=== 5. O QUE FALTA PARA 100% (AÇÃO NO PRÓXIMO CICLO) ===")
    acoes: list[str] = []

    if erros_compilacao:
        for arq_err, detalhe in erros_compilacao:
            acoes.append(f"Corrigir erro de sintaxe em '{arq_err}' antes de reaplicar ({detalhe[:90]}).")

    if diag["termos_proibidos"]:
        termos_str = ", ".join(diag["termos_proibidos"])
        acoes.append(
            f"Ainda há ocorrência de [{termos_str}] no PDF '{diag['pdf_encontrado']}': "
            "adicionar variações exatas em SUBSTITUICOES_SEGURAS ou verificar dicionários/memória carregados em tempo de execução."
        )

    if diag["paginas_longas"]:
        det_pags = ", ".join(f"pág {p} ({c} chars)" for p, c in diag["paginas_longas"])
        acoes.append(
            f"Texto denso detectado em {det_pags}: reduzir o limite de caracteres em _quebrar_docstrings_longas "
            "(ex.: de 360 para 240) e quebrar blocos de texto no gerador do PDF."
        )

    for item in pendencias_trico:
        low = item.lower()
        if "idioma" in low and "100.0%" not in low:
            acoes.append("Ampliar SUBSTITUICOES_SEGURAS com mais termos PT->EN usados no dossiê de tricologia.")
        if "conformidade" in low and "0.0%" in low:
            acoes.append("Garantir remoção/substituição de termos bloqueados antes da escrita do PDF.")

    if not acoes:
        print("  • Nenhuma pendência detectada na checagem automática — conferir aprovação total no validador.")
    else:
        for idx, acao in enumerate(acoes, start=1):
            print(f"  {idx}. {acao}")


if __name__ == "__main__":
    main()