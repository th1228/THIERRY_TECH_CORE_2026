# -*- coding: utf-8 -*-
"""
Script de correção automatizada para o motor de Tricologia Avançada.
Usa backup (.bak) antes de alterar e aplica sanitização, tradução EN e respiro visual.
"""

from pathlib import Path
import re
import shutil


BLOCO_INJETADO = """
# === BLINDAGEM AUTOMATICA TRICOLOGIA (TTCG) ===
import re as _re_tric

_TRIC_RE_PROIBIDOS = _re_tric.compile(
    r"[^.!?\\n\\r;]*\\b(?:herpes|simplex\\s+vir(?:al|ale))\\b[^.!?\\n\\r;]*[.!?;]?",
    flags=_re_tric.IGNORECASE,
)

_TRIC_MAPA_EN = (
    (r"\\bsuper financial return\\b", "Executive ROI & Capital Valuation"),
    (r"\\bcouro cabeludo\\b", "scalp tissue"),
    (r"\\bqueda capilar\\b", "hair shedding"),
    (r"\\bdensidade capilar\\b", "follicular density"),
    (r"\\bselamento de fios\\b", "cuticle sealing"),
    (r"\\bdiagn[óo]stico\\b", "assessment"),
    (r"\\bproje[çc][ãa]o\\b", "projection"),
    (r"\\brecomenda[çc][ãa]o\\b", "recommendation"),
    (r"\\bhidrata[çc][ãa]o\\b", "hydration"),
    (r"\\brefra[çc][ãa]o\\b", "refraction"),
    (r"\\bancoragem\\b", "anchoring"),
    (r"\\blongevidade\\b", "longevity"),
    (r"\\bdensidade\\b", "density"),
    (r"\\bor[çc]amento\\b", "budget"),
    (r"\\bpatrim[ôo]nio\\b", "equity"),
    (r"\\brelat[óo]rio\\b", "report"),
    (r"\\btitular\\b", "holder"),
    (r"\\bemiss[ãa]o\\b", "issuance"),
    (r"\\bcapilar\\b", "hair"),
    (r"\\bfios\\b", "strands"),
    (r"\\befl[úu]vio\\b", "effluvium"),
    (r"\\btratamento\\b", "treatment"),
    (r"\\bprotocolo\\b", "protocol"),
    (r"\\bavalia[çc][ãa]o\\b", "evaluation"),
    (r"\\ban[áa]lise\\b", "analysis"),
)

_TRIC_ACENTOS_EN = str.maketrans({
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


def _sanitizar_tricologia_texto(texto, lang="PT"):
    if not isinstance(texto, str) or not texto.strip():
        return texto
    out = _TRIC_RE_PROIBIDOS.sub("", texto)
    out = _re_tric.sub(r"\\b(?:herpes|simplex\\s+vir(?:al|ale))\\b", "", out, flags=_re_tric.IGNORECASE)

    if str(lang).upper() == "EN":
        for padrao, substituto in _TRIC_MAPA_EN:
            def _repl(m, _sub=substituto):
                orig = m.group(0)
                if orig.isupper():
                    return _sub.upper()
                if orig and orig[0].isupper():
                    return _sub[0].upper() + _sub[1:]
                return _sub
            out = _re_tric.sub(padrao, out, flags=_re_tric.IGNORECASE)

        if len(out) > 650 and "<br" not in out.lower():
            out = _re_tric.sub(r"([.!?])\\s+", r"\\1<br/><br/>", out)

        out = out.translate(_TRIC_ACENTOS_EN)

    out = _re_tric.sub(r"[ \\t]{2,}", " ", out)
    return out.strip()


def _sanitizar_estrutura_tricologia(obj, lang="PT"):
    if isinstance(obj, str):
        return _sanitizar_tricologia_texto(obj, lang=lang)
    if isinstance(obj, list):
        return [_sanitizar_estrutura_tricologia(x, lang=lang) for x in obj]
    if isinstance(obj, tuple):
        return tuple(_sanitizar_estrutura_tricologia(x, lang=lang) for x in obj)
    if isinstance(obj, dict):
        novo = {}
        for k, v in obj.items():
            lang_atual = lang
            if isinstance(k, str) and k.upper() in ("PT", "EN"):
                lang_atual = k.upper()
            novo[k] = _sanitizar_estrutura_tricologia(v, lang=lang_atual)
        return novo
    return obj
# === FIM BLINDAGEM AUTOMATICA TRICOLOGIA ===
""".strip()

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