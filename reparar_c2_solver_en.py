# -*- coding: utf-8 -*-
"""
Restaura c2_sovereign_intelligence.py do .bak e reaplica traducao EN
apenas em strings literais seguras (sem alterar f-strings com chaves).
"""

from pathlib import Path
import re
import unicodedata

ROOT_DIR = Path(__file__).resolve().parent
ALVO = ROOT_DIR / "core" / "c2_sovereign_intelligence.py"
BACKUP = ALVO.with_suffix(".py.bak")

TERMOS_PT_EN = [
    (r"\bdiagn[óo]sticos\b", "assessments"),
    (r"\bdiagn[óo]stico\b", "assessment"),
    (r"\bproje[çc][õo]es\b", "projections"),
    (r"\bproje[çc][ãa]o\b", "projection"),
    (r"\brecomenda[çc][õo]es\b", "recommendations"),
    (r"\brecomenda[çc][ãa]o\b", "recommendation"),
    (r"\bcouro cabeludo\b", "scalp tissue"),
    (r"\bqueda capilar\b", "hair shedding"),
    (r"\bdensidade capilar\b", "follicular density"),
    (r"\bselamento de fios\b", "cuticle sealing"),
    (r"\bhidrata[çc][ãa]o\b", "hydration"),
    (r"\brefra[çc][ãa]o\b", "refraction"),
    (r"\bancoragem\b", "anchoring"),
    (r"\blongevidades\b", "longevities"),
    (r"\blongevidade\b", "longevity"),
    (r"\bdensidade\b", "density"),
    (r"\bor[çc]amento\b", "budget"),
    (r"\bpatrim[ôo]nio\b", "equity"),
    (r"\brelat[óo]rio\b", "report"),
    (r"\bt[íi]tular\b", "holder"),
    (r"\bemiss[ãa]o\b", "issuance"),
    (r"\bcapilar\b", "hair"),
    (r"\bfios\b", "strands"),
    (r"\befl[úu]vio\b", "effluvium"),
    (r"\balopecia\b", "alopecia"),
    (r"\b\u00e0s\b", "at"),
]

REGEX_ACENTOS = re.compile(r"[ãõçáéíóúâêôàÃÕÇÁÉÍÓÚÂÊÔÀ]")


def _remover_acentos(texto: str) -> str:
    nfkd = unicodedata.normalize("NFKD", texto)
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch))


def _casar_caixa(substituto: str, original: str) -> str:
    if original.isupper():
        return substituto.upper()
    if original and original[0].isupper():
        return substituto[0].upper() + substituto[1:]
    return substituto


def corrigir_arquivo(caminho: Path) -> None:
    if BACKUP.exists():
        conteudo = BACKUP.read_text(encoding="utf-8", errors="replace")
    else:
        conteudo = caminho.read_text(encoding="utf-8", errors="replace")
        BACKUP.write_text(conteudo, encoding="utf-8")

    # Evita tocar em f-strings (f"...", f'...', f"""...""") para nao quebrar expressoes
    padrao_str = re.compile(
        r"""(?<![fFrRuUbB])(?P<aspas>'''|\"\"\"|\"|')(?P<corpo>(?:\\.|(?!\1).)*?)(?P=aspas)""",
        re.DOTALL,
    )

    def _limpar_literal(match: re.Match) -> str:
        aspas = match.group("aspas")
        corpo = match.group("corpo")
        original = corpo

        for padrao, subst in TERMOS_PT_EN:
            if re.search(padrao, corpo, flags=re.IGNORECASE):
                corpo = re.sub(
                    padrao,
                    lambda m, s=subst: _casar_caixa(s, m.group(0)),
                    corpo,
                    flags=re.IGNORECASE,
                )

        if REGEX_ACENTOS.search(corpo) and re.search(
            r"\b(?:the|and|for|with|of|in|to|from|audit|report|status|value|score)\b",
            corpo,
            flags=re.IGNORECASE,
        ):
            corpo = _remover_acentos(corpo)

        return f"{aspas}{corpo}{aspas}" if corpo != original else match.group(0)

    novo = padrao_str.sub(_limpar_literal, conteudo)
    caminho.write_text(novo, encoding="utf-8")
    print(f"[OK] {caminho.name} restaurado e limpo com seguranca.")


if __name__ == "__main__":
    if ALVO.exists():
        corrigir_arquivo(ALVO)
    else:
        print("[AVISO] core/c2_sovereign_intelligence.py nao encontrado.")