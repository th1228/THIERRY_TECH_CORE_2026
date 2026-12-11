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
    return convertido.replace('__RDT__', '.').replace('__RMIL__', ',')Script auto-atualizável para o motor de Sovereign Intelligence (modo EN):
1. Aplica tradução e limpeza de termos/acentos em PT no motor.
2. Reexecuta o pipeline/validador com UTF-8 forçado no Windows.
3. Assim que o 01_Sovereign_Intelligence ficar OK, aponta o próximo arquivo e a ação.
"""

from pathlib import Path
import os
import re
import shutil
import subprocess
import sys


MAPA_TERMOS_EN = [
    (r"\bsuper financial return\b", "Executive ROI & Capital Valuation"),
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

PROXIMO_PLANO = [
    (
        "02_Super_Retorno_Financeiro",
        "core/super_retorno_financeiro.py",
        "Substituir 'super financial return' na pág. 1 e remover acentos/termos em PT na pág. 3 (modo EN).",
    ),
    (
        "03_Tricologia_Avancada",
        "core/tricologia_ultra_avancada.py",
        "Remover termos bloqueados, traduzir 'longevidade'/termos PT no modo EN e quebrar bloco denso da pág. 1.",
    ),
    (
        "04_Carta_UHNW",
        "core/",
        "Revisar tamanho do PDF e remover caracteres/termos em PT no modo EN.",
    ),
    (
        "05_Modelagem_Computacional",
        "core/monaco_modelagem_engine.py",
        "Revisar tamanho do PDF e limpar acentos/termos em PT na pág. 1 no modo EN.",
    ),
    (
        "06_Contrato_Licenciamento_Global",
        "core/",
        "Remover caracteres acentuados/palavras em PT na pág. 2 no modo EN para fechar em 100%.",
    ),
]


def localizar_motor(raiz: Path) -> Path:
    candidato = raiz / "core" / "c2_sovereign_intelligence.py"
    if candidato.exists():
        return candidato
    matches = sorted((raiz / "core").glob("*sovereign*.py"))
    if matches:
        return matches[0]
    raise FileNotFoundError("Arquivo *sovereign*.py não encontrado em core/.")


def _casar_caixa(texto: str, substituto: str) -> str:
    if texto.isupper():
        return substituto.upper()
    if texto and texto[0].isupper():
        return substituto[0].upper() + substituto[1:]
    return substituto


def aplicar_sovereign(caminho: Path) -> None:
    backup = caminho.with_suffix(caminho.suffix + ".bak")
    if not backup.exists():
        shutil.copy2(caminho, backup)
        print(f"[BACKUP] Criado em: {backup}")
    else:
        shutil.copy2(backup, caminho)
        print(f"[RESTORE] Partiu do backup limpo: {backup}")

    codigo = caminho.read_text(encoding="utf-8", errors="replace")

    for padrao, alvo in MAPA_TERMOS_EN:
        codigo = re.sub(
            padrao,
            lambda m, _a=alvo: _casar_caixa(m.group(0), _a),
            codigo,
            flags=re.IGNORECASE,
        )

    helper = (
        "\n\ndef _limpar_idioma_en_sovereign(valor, lang='PT'):\n"
        "    if str(lang).upper() != 'EN':\n"
        "        return valor\n"
        "    if isinstance(valor, str):\n"
        "        out = valor\n"
        "        for _p, _s in [\n"
        "            (r'\\bemissao\\b', 'issuance'),\n"
        "            (r'\\btitular\\b', 'holder'),\n"
        "            (r'\\bprojecao\\b', 'projection'),\n"
        "            (r'\\bhidratacao\\b', 'hydration'),\n"
        "            (r'\\brecomendacao\\b', 'recommendation'),\n"
        "            (r'\\bcapilar\\b', 'hair'),\n"
        "            (r'\\bdiagnostico\\b', 'assessment'),\n"
        "            (r'\\bfios\\b', 'strands'),\n"
        "            (r'\\blongevidade\\b', 'longevity'),\n"
        "        ]:\n"
        "            out = re.sub(_p, _s, out, flags=re.IGNORECASE)\n"
        "        return out\n"
        "    return valor\n"
    )

    if "def _limpar_idioma_en_sovereign" not in codigo:
        codigo = codigo + helper

    caminho.write_text(codigo, encoding="utf-8")
    print(f"[OK] Atualizado: {caminho}")


def _rodar_comando(args: list[str], raiz: Path) -> tuple[int, str]:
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


def atualizar_e_validar(raiz: Path) -> str:
    gerador = raiz / "core" / "gerador_dossies_master.py"
    if gerador.exists():
        print("[AUTO] Regenerando dossiês via core/gerador_dossies_master.py...")
        cod_g, out_g = _rodar_comando(["core/gerador_dossies_master.py"], raiz)
        print(out_g.strip())
        if cod_g != 0:
            print(f"[AVISO] Gerador retornou código {cod_g}.")

    validador = raiz / "validar_dossies_100.py"
    if validador.exists():
        print("[AUTO] Rodando validar_dossies_100.py para atualizar métricas...")
        cod_v, out_v = _rodar_comando(["validar_dossies_100.py"], raiz)
        print(out_v.strip())
        if cod_v != 0:
            print(f"[AVISO] Validador retornou código {cod_v}.")
        return out_v

    print("[AVISO] validar_dossies_100.py não encontrado na raiz.")
    return ""


def avaliar_proximo_passo(saida_validador: str) -> None:
    print("\n" + "=" * 72)
    print("PRÓXIMO PASSO AUTOMÁTICO")
    print("=" * 72)

    if not saida_validador.strip():
        print(
            "• Sem saída do validador para ler. Próximo arquivo sugerido: "
            "core/super_retorno_financeiro.py (02_Super_Retorno_Financeiro)."
        )
        return

    linhas = saida_validador.splitlines()
    linha_sov = next((l for l in linhas if "01_Sovereign_Intelligence" in l), "")

    sov_ok = (
        bool(linha_sov)
        and ("PENDENTE" not in linha_sov.upper())
        and ("100.0%" in linha_sov or "OK" in linha_sov.upper())
    )

    if not sov_ok:
        print("• Status atual do 01_Sovereign_Intelligence: AINDA COM PENDÊNCIAS.")
        print(
            "• O que fazer agora: confira os itens [FAZER] listados acima no "
            "01_Sovereign_Intelligence; se ainda houver rótulo fixo no motor, "
            "ajuste esse rótulo em core/c2_sovereign_intelligence.py e rode este script novamente."
        )
        return

    print("• 01_Sovereign_Intelligence: OK! Tudo pronto nesse motor.")
    for doc_nome, arq_alvo, acao in PROXIMO_PLANO:
        linha_doc = next((l for l in linhas if doc_nome in l), "")
        if not linha_doc or "PENDENTE" in linha_doc.upper():
            print(f"• Próximo dossiê: {doc_nome}")
            print(f"• Arquivo/pasta alvo: {arq_alvo}")
            print(f"• O que fazer em seguida: {acao}")
            return

    print("• Todos os dossiês listados estão OK/100%!")


def main() -> None:
    raiz = Path(__file__).resolve().parent
    alvo = localizar_motor(raiz)
    aplicar_sovereign(alvo)
    saida = atualizar_e_validar(raiz)
    avaliar_proximo_passo(saida)


if __name__ == "__main__":
    main()