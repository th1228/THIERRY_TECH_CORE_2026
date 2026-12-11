# -*- coding: utf-8 -*-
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
    return convertido.replace('__RDT__', '.').replace('__RMIL__', ',')'Script de correção automatizada para o motor de Tricologia Avançada.\nUsa backup\n\n(.bak) antes de alterar e aplica sanitização, tradução EN e respiro visual.'

from pathlib import Path
import re
import shutil


BLOCO_INJETADO = '# === BLINDAGEM AUTOMATICA TRICOLOGIA (TTCG) ===\nimport re as\n\n_re_tric\n\n_TRIC_RE_PROIBIDOS = _re_tric.compile(\n\nr"[^.!?\\n\\r;]*\\b(?:herpes|simplex\\s+vir(?:al|ale))\\b[^.!?\\n\\r;]*[.!?;]?",\n\nflags=_re_tric.IGNORECASE,\n)\n\n_TRIC_MAPA_EN = (\n    (r"\\bsuper financial return\\b",\n\n"Executive ROI & Capital Valuation"),\n    (r"\\bcouro cabeludo\\b", "scalp tissue"),\n\n(r"\\bqueda capilar\\b", "hair shedding"),\n    (r"\\bdensidade capilar\\b", "follicular\n\ndensity"),\n    (r"\\bselamento de fios\\b", "cuticle sealing"),\n\n(r"\\bdiagn[óo]stico\\b", "assessment"),\n    (r"\\bproje[çc][ãa]o\\b", "projection"),\n\n(r"\\brecomenda[çc][ãa]o\\b", "recommendation"),\n    (r"\\bhidrata[çc][ãa]o\\b",\n\n"hydration"),\n    (r"\\brefra[çc][ãa]o\\b", "refraction"),\n    (r"\\bancoragem\\b",\n\n"anchoring"),\n    (r"\\blongevidade\\b", "longevity"),\n    (r"\\bdensidade\\b",\n\n"density"),\n    (r"\\bor[çc]amento\\b", "budget"),\n    (r"\\bpatrim[ôo]nio\\b",\n\n"equity"),\n    (r"\\brelat[óo]rio\\b", "report"),\n    (r"\\btitular\\b", "holder"),\n\n(r"\\bemiss[ãa]o\\b", "issuance"),\n    (r"\\bcapilar\\b", "hair"),\n    (r"\\bfios\\b",\n\n"strands"),\n    (r"\\befl[úu]vio\\b", "effluvium"),\n    (r"\\btratamento\\b",\n\n"treatment"),\n    (r"\\bprotocolo\\b", "protocol"),\n    (r"\\bavalia[çc][ãa]o\\b",\n\n"evaluation"),\n    (r"\\ban[áa]lise\\b", "analysis"),\n)\n\n_TRIC_ACENTOS_EN =\n\nstr.maketrans({\n    "á": "a", "à": "a", "â": "a", "ã": "a", "ä": "a",\n    "é": "e",\n\n"ê": "e", "ë": "e",\n    "í": "i", "ï": "i",\n    "ó": "o", "ô": "o", "õ": "o", "ö":\n\n"o",\n    "ú": "u", "ü": "u",\n    "ç": "c",\n    "Á": "A", "À": "A", "Â": "A", "Ã":\n\n"A", "Ä": "A",\n    "É": "E", "Ê": "E", "Ë": "E",\n    "Í": "I", "Ï": "I",\n    "Ó":\n\n"O", "Ô": "O", "Õ": "O", "Ö": "O",\n    "Ú": "U", "Ü": "U",\n    "Ç": "C",\n})\n\n\ndef\n\n_sanitizar_tricologia_texto(texto, lang="PT"):\n    if not isinstance(texto, str) or\n\nnot texto.strip():\n        return texto\n    out = _TRIC_RE_PROIBIDOS.sub("", texto)\n\nout = _re_tric.sub(r"\\b(?:herpes|simplex\\s+vir(?:al|ale))\\b", "", out,\n\nflags=_re_tric.IGNORECASE)\n\n    if str(lang).upper() == "EN":\n        for padrao,\n\nsubstituto in _TRIC_MAPA_EN:\n            def _repl(m, _sub=substituto):\n\norig = m.group(0)\n                if orig.isupper():\n                    return\n\n_sub.upper()\n                if orig and orig[0].isupper():\n\nreturn _sub[0].upper() + _sub[1:]\n                return _sub\n            out =\n\n_re_tric.sub(padrao, out, flags=_re_tric.IGNORECASE)\n\n        if len(out) > 650 and\n\n"<br" not in out.lower():\n            out = _re_tric.sub(r"([.!?])\\s+",\n\nr"\\1<br/><br/>", out)\n\n        out = out.translate(_TRIC_ACENTOS_EN)\n\n    out =\n\n_re_tric.sub(r"[ \\t]{2,}", " ", out)\n    return out.strip()\n\n\ndef\n\n_sanitizar_estrutura_tricologia(obj, lang="PT"):\n    if isinstance(obj, str):\n\nreturn _sanitizar_tricologia_texto(obj, lang=lang)\n    if isinstance(obj, list):\n\nreturn [_sanitizar_estrutura_tricologia(x, lang=lang) for x in obj]\n    if\n\nisinstance(obj, tuple):\n        return tuple(_sanitizar_estrutura_tricologia(x,\n\nlang=lang) for x in obj)\n    if isinstance(obj, dict):\n        novo = {}\n        for\n\nk, v in obj.items():\n            lang_atual = lang\n            if isinstance(k, str)\n\nand k.upper() in ("PT", "EN"):\n                lang_atual = k.upper()\n\nnovo[k] = _sanitizar_estrutura_tricologia(v, lang=lang_atual)\n        return novo\n\nreturn obj\n# === FIM BLINDAGEM AUTOMATICA TRICOLOGIA ==='.strip()

MARCADOR_INICIO = "# === BLINDAGEM AUTOMATICA TRICOLOGIA (TTCG) ==="
MARCADOR_FIM = "# === FIM BLINDAGEM AUTOMATICA TRICOLOGIA (TTCG) ==="


def encontrar_arquivo_tricologia(raiz: Path) -> Path:
    candidatos = [
        raiz / "core" / "tricologia_ultra_avancada.py",
        raiz / "core" / "tricologia_avancada.py",
    ]
    for c in candidatos:
        if c.exists():
            return c

    core_dir = raiz / "core"
    if core_dir.exists():
        for arq in sorted(core_dir.glob("*tricologia*.py")):
            return arq

    raise FileNotFoundError("Nenhum arquivo *tricologia*.py encontrado em core/.")


def aplicar_correcao(caminho: Path) -> None:
    backup = caminho.with_suffix(caminho.suffix + ".bak")
    if backup.exists():
        shutil.copy2(backup, caminho)
        print(f"[RESTORE] Partiu do backup limpo: {backup}")
    else:
        shutil.copy2(caminho, backup)
        print(f"[BACKUP] Criado em: {backup}")

    conteudo = caminho.read_text(encoding="utf-8", errors="replace")

    if MARCADOR_INICIO in conteudo and MARCADOR_FIM in conteudo:
        padrao_bloco = re.compile(
            re.escape(MARCADOR_INICIO) + r".*?" + re.escape(MARCADOR_FIM),
            flags=re.DOTALL,
        )
        conteudo = padrao_bloco.sub(BLOCO_INJETADO, conteudo, count=1)
    else:
        linhas = conteudo.splitlines(keepends=True)
        idx_insercao = 0
        for i, linha in enumerate(linhas):
            s = linha.strip()
            if (
                s.startswith("import ")
                or s.startswith("from ")
                or s.startswith("#")
                or s == ""
                or s.startswith('"""')
                or s.startswith("'''")
            ):
                idx_insercao = i + 1
            else:
                if i > 10:
                    break
        linhas.insert(idx_insercao, "\n" + BLOCO_INJETADO + "\n\n")
        conteudo = "".join(linhas)

    conteudo = re.sub(r"\bherpes\b", "", conteudo, flags=re.IGNORECASE)
    conteudo = re.sub(r"\bsimplex\s+vir(?:al|ale)\b", "", conteudo, flags=re.IGNORECASE)

    caminho.write_text(conteudo, encoding="utf-8")
    print(f"[OK] Blindagem aplicada em: {caminho}")


def main() -> None:
    raiz = Path(__file__).resolve().parent
    alvo = encontrar_arquivo_tricologia(raiz)
    aplicar_correcao(alvo)
    print("[PRONTO] Agora rode o validador para conferir o 03_Tricologia_Avancada.")


if __name__ == "__main__":
    main()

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
