# -*- coding: utf-8 -*-
'Script diagnóstico (somente leitura) para inspecionar o estado atual\n\nde\ncore/tricologia_ultra_avancada.py e módulos de tricologia/dossiês.\nNão modifica\n\nnenhum arquivo.'

import ast
import os
import re
from pathlib import Path
from typing import List, Tuple


TERMOS_PT_SUSPEITOS = [
    "hidratacao",
    "ancoragem",
    "longevidade",
    "refracao",
    "diagnostico",
    "analise",
    "projecao",
    "recomendacao",
    "tecnologia",
    "inovacao",
    "nutraceutica",
    "dinamica",
    "leitura geometrica",
    "equilibrio estrutural",
]


def inspecionar_sintaxe(caminho: Path) -> Tuple[bool, str]:
    try:
        codigo = caminho.read_text(encoding="utf-8", errors="replace")
        ast.parse(codigo, filename=str(caminho))
        return True, "OK (sintaxe válida)"
    except SyntaxError as exc:
        return False, f"SyntaxError na linha {exc.lineno}, col {exc.offset}: {exc.msg}"
    except Exception as exc:
        return False, f"Erro ao ler/analisar: {exc}"


def inspecionar_textos_e_espacos(caminho: Path) -> dict:
    codigo = caminho.read_text(encoding="utf-8", errors="replace")
    strings_longas: List[Tuple[int, int, str]] = []
    termos_pt_encontrados: List[Tuple[int, str]] = []

    try:
        arvore = ast.parse(codigo, filename=str(caminho))
        for no in ast.walk(arvore):
            if isinstance(no, ast.Constant) and isinstance(no.value, str):
                texto = no.value.strip()
                if len(texto) >= 180:
                    trecho = texto.replace("\n", " ")[:90]
                    strings_longas.append((getattr(no, "lineno", 0), len(texto), trecho))

                baixo = texto.lower()
                for termo in TERMOS_PT_SUSPEITOS:
                    if termo in baixo:
                        termos_pt_encontrados.append((getattr(no, "lineno", 0), termo))
    except SyntaxError:
        for idx, linha in enumerate(codigo.splitlines(), start=1):
            baixo = linha.lower()
            for termo in TERMOS_PT_SUSPEITOS:
                if termo in baixo:
                    termos_pt_encontrados.append((idx, termo))

    strings_longas.sort(key=lambda item: item[1], reverse=True)

    leadings = [
        float(m)
        for m in re.findall(r"\bleading\s*=\s*([0-9]+(?:\.[0-9]+)?)", codigo)
    ]
    spacers = [
        float(m)
        for m in re.findall(r"\bSpacer\(\s*1\s*,\s*([0-9]+(?:\.[0-9]+)?)\s*\)", codigo)
    ]

    return {
        "strings_longas": strings_longas[:8],
        "termos_pt": termos_pt_encontrados[:12],
        "leading_min_max": (min(leadings), max(leadings)) if leadings else None,
        "spacer_min_max": (min(spacers), max(spacers)) if spacers else None,
        "total_linhas": len(codigo.splitlines()),
    }


def descobrir_alvos(raiz: Path) -> List[Path]:
    alvos: List[Path] = []
    prioritarios = [
        raiz / "core" / "tricologia_ultra_avancada.py",
        raiz / "core" / "gerador_dossies_master.py",
        raiz / "validar_dossies_100.py",
    ]
    for p in prioritarios:
        if p.exists() and p not in alvos:
            alvos.append(p)

    for pasta_atual, _, arquivos in os.walk(raiz):
        if any(parte in pasta_atual for parte in (".git", "__pycache__", ".venv", "venv")):
            continue
        for nome in sorted(arquivos):
            baixo = nome.lower()
            if baixo.endswith(".py") and ("trico" in baixo or "tricologia" in baixo):
                caminho = Path(pasta_atual) / nome
                if caminho not in alvos:
                    alvos.append(caminho)

    return alvos


def main() -> None:
    raiz = Path(".").resolve()
    alvos = descobrir_alvos(raiz)

    print(f"=== DIAGNÓSTICO TRICOLOGIA ({raiz}) ===")
    if not alvos:
        print("Nenhum arquivo alvo encontrado.")
        return

    for arq in alvos:
        rel = arq.relative_to(raiz) if arq.is_relative_to(raiz) else arq
        ok, status_sintaxe = inspecionar_sintaxe(arq)
        info = inspecionar_textos_e_espacos(arq)

        print(f"\nArquivo: {rel} ({info['total_linhas']} linhas)")
        print(f"  Sintaxe: {status_sintaxe}")
        print(f"  Leading (min, max): {info['leading_min_max']} | Spacer(1, y) (min, max): {info['spacer_min_max']}")

        if info["strings_longas"]:
            print("  Maiores blocos de texto (linha, tamanho, prévia):")
            for lin, tam, previa in info["strings_longas"]:
                print(f"    - L{lin} [{tam} chars]: {previa}...")
        else:
            print("  Maiores blocos de texto: nenhum >= 180 chars detectado.")

        if info["termos_pt"]:
            resumo_pt = ", ".join(f"L{lin}:{termo}" for lin, termo in info["termos_pt"])
            print(f"  Termos PT/sem acento detectados: {resumo_pt}")
        else:
            print("  Termos PT/sem acento detectados: nenhum.")

        if not ok:
            linhas_arq = arq.read_text(encoding="utf-8", errors="replace").splitlines()
            print("  Trecho ao redor da falha:")
            # Tenta extrair linha do erro se houver
            m_lin = re.search(r"linha (\d+)", status_sintaxe)
            if m_lin:
                alvo_lin = int(m_lin.group(1))
                inicio = max(1, alvo_lin - 4)
                fim = min(len(linhas_arq), alvo_lin + 4)
                for n in range(inicio, fim + 1):
                    marcador = ">>" if n == alvo_lin else "  "
                    print(f"    {marcador} {n:4d}: {linhas_arq[n - 1]}")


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
