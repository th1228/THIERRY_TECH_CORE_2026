# -*- coding: utf-8 -*-
import os
import pathlib
import py_compile
import re
import shutil
import subprocess
import sys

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
    return convertido.replace('__RDT__', '.').replace('__RMIL__', ',')os.environ["PYTHONUTF8"] = "1"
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

HELPER_BLOCO = '# --- TTC RESPIRO DE BLOCOS LONGOS ---\nimport re as _ttc_layout_re\n\ndef\n\n_ttc_respirar_bloco(texto, limite=240):\n    if not isinstance(texto, str) or\n\nlen(texto) <= limite:\n        return texto\n    # Nao parte numeros decimais (ex.:\n\n3.5) nem quebras de linha existentes\n    partes =\n\n_ttc_layout_re.split(r"(?<!\\d)\\.(?!\\d)\\s+", texto.strip())\n    if len(partes) <= 1:\n\npartes = _ttc_layout_re.split(r";\\s+|\\s+-\\s+", texto.strip())\n    if len(partes) <=\n\n1:\n        return texto\n    blocos = []\n    atual = ""\n    for p in partes:\n\np = p.strip()\n        if not p:\n            continue\n        p_pont = p if p[-1] in\n\n".!?:;" else p + "."\n        if not atual:\n            atual = p_pont\n        elif\n\nlen(atual) + 1 + len(p_pont) <= limite:\n            atual = f"{atual} {p_pont}"\n\nelse:\n            blocos.append(atual)\n            atual = p_pont\n    if atual:\n\nblocos.append(atual)\n    return "\\n\\n".join(blocos) if len(blocos) > 1 else texto'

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

# === INICIO QUEBRA MAXIMA TRICOLOGIA ULTRA (REPARAR_TRICOLOGIA_ULTRA_AVANCADA) ===
import re as _re_trico_ultra
from typing import List as _List_trico_ultra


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
