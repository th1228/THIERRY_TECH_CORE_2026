# -*- coding: utf-8 -*-
import os
import pathlib
import py_compile
import re
import shutil
import subprocess
import sys

os.environ["PYTHONUTF8"] = "1"
os.environ["PYTHONIOENCODING"] = "utf-8"

raiz = pathlib.Path(__file__).resolve().parent
alvo = raiz / "core" / "tricologia_ultra_avancada.py"
snap = raiz / "_snapshot_antes_reparo" / "core" / "tricologia_ultra_avancada.py"

if not alvo.exists():
    print("Ficheiro alvo não encontrado:", alvo)
    sys.exit(1)

snap.parent.mkdir(parents=True, exist_ok=True)
if not snap.exists():
    shutil.copy2(alvo, snap)
    print("Snapshot guardado em:", snap)

codigo = snap.read_text(encoding="utf-8", errors="replace")

HELPER_BLOCO = """
# --- TTC RESPIRO DE BLOCOS LONGOS ---
import re as _ttc_layout_re

def _ttc_respirar_bloco(texto, limite=240):
    if not isinstance(texto, str) or len(texto) <= limite:
        return texto
    # Nao parte numeros decimais (ex.: 3.5) nem quebras de linha existentes
    partes = _ttc_layout_re.split(r"(?<!\\d)\\.(?!\\d)\\s+", texto.strip())
    if len(partes) <= 1:
        partes = _ttc_layout_re.split(r";\\s+|\\s+-\\s+", texto.strip())
    if len(partes) <= 1:
        return texto
    blocos = []
    atual = ""
    for p in partes:
        p = p.strip()
        if not p:
            continue
        p_pont = p if p[-1] in ".!?:;" else p + "."
        if not atual:
            atual = p_pont
        elif len(atual) + 1 + len(p_pont) <= limite:
            atual = f"{atual} {p_pont}"
        else:
            blocos.append(atual)
            atual = p_pont
    if atual:
        blocos.append(atual)
    return "\\n\\n".join(blocos) if len(blocos) > 1 else texto
"""

def _aplicar_respiro_em_literais(src: str) -> str:
    def _tratar_literal(m: re.Match) -> str:
        lit = m.group(0)
        # Ignora strings curtas ou codigo/SQL/HTML/formatacao de tabela
        if len(lit) < 280:
            return lit
        if any(tok in lit for tok in ("SELECT ", "CREATE ", "<html", "<div", "def ", "import ", "\\n    ")):
            return lit
        # Detecta prefixo (ex: f, r, fr, rf) e aspas
        m_pre = re.match(r'^([fFrRuUbB]{0,2})("""|\'\'\'|"|\')', lit)
        if not m_pre:
            return lit
        prefixo, aspas = m_pre.group(1), m_pre.group(2)
        miolo = lit[len(prefixo) + len(aspas):-len(aspas)]
        # Só divide se tiver pontos finais de frase e ainda não tiver vários \n\n
        if miolo.count("\n\n") >= 3:
            return lit
        frases = re.split(r'(?<!\d)\.(?!\d)\s+', miolo.strip())
        if len(frases) < 2:
            return lit
        grupos = []
        buf = ""
        for fr in frases:
            fr = fr.strip()
            if not fr:
                continue
            cand = fr if fr.endswith((".", "!", "?")) else fr + "."
            if not buf:
                buf = cand
            elif len(buf) + 2 + len(cand) <= 240:
                buf = f"{buf} {cand}"
            else:
                grupos.append(buf)
                buf = cand
        if buf:
            grupos.append(buf)
        if len(grupos) <= 1:
            return lit
        novo_miolo = "\\n\\n".join(grupos)
        return f"{prefixo}{aspas}{novo_miolo}{aspas}"

    padrao = r'(?:[fFrRuUbB]{0,2})(?:"""[\s\S]*?"""|\'\'\'[\s\S]*?\'\'\'|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\')'
    return re.sub(padrao, _tratar_literal, src)

if "_ttc_respirar_bloco" not in codigo:
    # Insere helper após os primeiros imports
    linhas = codigo.splitlines(keepends=True)
    idx_insercao = 0
    for i, ln in enumerate(linhas[:80]):
        if ln.startswith(("import ", "from ")):
            idx_insercao = i + 1
    linhas.insert(idx_insercao, HELPER_BLOCO + "\n")
    codigo = "".join(linhas)

codigo_novo = _aplicar_respiro_em_literais(codigo)

temp_teste = raiz / "_teste_layout_trico.py"
temp_teste.write_text(codigo_novo, encoding="utf-8")

try:
    py_compile.compile(str(temp_teste), doraise=True)
    alvo.write_text(codigo_novo, encoding="utf-8")
    print("[OK] Layout actualizado e compilado sem erros em:", alvo)
except py_compile.PyCompileError as e:
    print("[ERRO COMPILAÇÃO] Mantido o original. Detalhe:", e)
finally:
    if temp_teste.exists():
        temp_teste.unlink()

diag = raiz / "diag_trico.py"
if diag.exists():
    print("\n=== A correr diag_trico.py para verificar contagem de caracteres ===")
    proc = subprocess.run(
        [sys.executable, str(diag)],
        cwd=str(raiz),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    print(proc.stdout)
    if proc.stderr:
        print("[STDERR]", proc.stderr)