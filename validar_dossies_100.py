# -*- coding: utf-8 -*-
"""
Validador de Dossies — Padrao Internacional (UHNW / Executivo)
Painel colorido no terminal com barras visuais por metrica, diagnostico final
e acoes objetivas para levar cada metrica a 100%.
"""

import os
import re
import time
from typing import Dict, List, Tuple

try:
    from pypdf import PdfReader
except ImportError:
    from PyPDF2 import PdfReader  # type: ignore

from core.gerador_dossies_master import compilar_dossies_master


def _ativar_cores_terminal() -> None:
    if os.name == "nt":
        try:
            os.system("")
        except Exception:
            pass


_ativar_cores_terminal()


class Cor:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    VERDE = "\033[92m"
    VERDE_ESCURO = "\033[32m"
    AMARELO = "\033[93m"
    VERMELHO = "\033[91m"
    CIANO = "\033[96m"
    BRANCO = "\033[97m"
    CINZA = "\033[90m"


def _cor_por_nota(valor: float) -> str:
    if valor >= 99.9:
        return Cor.VERDE
    if valor >= 70.0:
        return Cor.AMARELO
    return Cor.VERMELHO


TERMOS_PT_VAZANDO_EM_EN = (
    "diagnostico", "diagnóstico", "projecao", "projeção",
    "recomendacao", "recomendação", "capilar", "couro cabeludo",
    "hidratacao", "hidratação", "refracao", "refração",
    "ancoragem", "longevidade", "densidade", "orcamento", "orçamento",
    "patrimonio", "patrimônio", "relatorio", "relatório", "titular",
    "emissao", "emissão", "fios", "queda capilar", "selamento",
    "alopecia", "efluvio", "eflúvio",
)

TRADUCOES_LITERAIS_EN = (
    "golden ratio global",
    "hair fall",
    "scalp leather",
    "chronoaesthetics",
    "super financial return",
)

TERMOS_PROIBIDOS = ("herpes", "simplex viral", "simplex virale")


def barra(valor: float, largura: int = 16) -> str:
    pct = max(0.0, min(100.0, valor))
    cheios = int(round((pct / 100.0) * largura))
    cor = _cor_por_nota(pct)
    miolo = f"{cor}{'#' * cheios}{Cor.CINZA}{'-' * (largura - cheios)}{Cor.RESET}"
    return f"[{miolo}] {cor}{Cor.BOLD}{pct:5.1f}%{Cor.RESET}"


def _avaliar_naturalidade_en(texto: str) -> List[str]:
    achados: List[str] = []
    baixo = texto.lower()
    for expr in TRADUCOES_LITERAIS_EN:
        if expr in baixo:
            achados.append(f"Substituir expressao literal '{expr}' por termo executivo em EN")
    if re.search(r"[ãõçáéíóúâêôà]", baixo):
        achados.append("Remover caracteres acentuados/palavras em PT no modo EN")
    return achados


def auditar_pdf_metricas(
    caminho: str,
    lang: str,
    chave_doc: str = "",
) -> Tuple[Dict[str, float], List[str]]:
    metricas = {
        "idioma": 100.0,
        "visual": 100.0,
        "marca_agua": 100.0,
        "conformidade": 100.0,
    }
    acoes: List[str] = []
    idioma = lang.upper()

    if not os.path.exists(caminho):
        return {k: 0.0 for k in metricas}, ["Arquivo nao encontrado: rodar gerador do motor correspondente."]

    try:
        reader = PdfReader(caminho)
        num_paginas = len(reader.pages)
    except Exception as e:
        return {k: 0.0 for k in metricas}, [f"Falha ao ler PDF ({e}): revisar geracao do arquivo."]

    if num_paginas == 0:
        return {k: 0.0 for k in metricas}, ["PDF sem paginas: revisar montagem do documento."]

    paginas_com_marca = 0
    alertas_en_vistos = set()

    for idx, page in enumerate(reader.pages, start=1):
        texto = page.extract_text() or ""
        texto_limpo = texto.strip()
        n_chars = len(texto_limpo)
        baixo = texto_limpo.lower()

        if n_chars < 150:
            metricas["visual"] -= 15.0
            acoes.append(f"Pag. {idx}: reduzir espaco vazio/buraco ({n_chars} chars).")
        elif n_chars > 4200:
            metricas["visual"] -= 15.0
            acoes.append(f"Pag. {idx}: quebrar texto denso ({n_chars} chars) com mais respiro/espacamento.")

        if "global thierry" in baixo or "thierry technology" in baixo:
            paginas_com_marca += 1

        if "##" in texto_limpo or "**" in texto_limpo:
            metricas["conformidade"] -= 15.0
            acoes.append(f"Pag. {idx}: limpar sintaxe Markdown crua ('##' ou '**').")

        for proibido in TERMOS_PROIBIDOS:
            if proibido in baixo:
                metricas["conformidade"] -= 35.0
                acoes.append(f"Pag. {idx}: remover termo bloqueado '{proibido}' da fonte/sanitizacao.")

        if idioma == "EN":
            vazamentos = [t for t in TERMOS_PT_VAZANDO_EM_EN if re.search(rf"\b{re.escape(t)}\b", baixo)]
            if vazamentos:
                metricas["idioma"] -= min(35.0, 6.0 * len(vazamentos))
                acoes.append(f"Pag. {idx} [EN]: traduzir termos PT -> {', '.join(sorted(set(vazamentos)))}.")

            for nota_en in _avaliar_naturalidade_en(texto_limpo):
                if nota_en not in alertas_en_vistos:
                    alertas_en_vistos.add(nota_en)
                    metricas["idioma"] -= 15.0
                    acoes.append(f"Pag. {idx} [EN]: {nota_en}.")

    if paginas_com_marca < num_paginas:
        metricas["marca_agua"] = round((paginas_com_marca / num_paginas) * 100.0, 1)
        acoes.append(f"Aplicar marca d'agua em todas as paginas ({paginas_com_marca}/{num_paginas} cobertas).")

    for chave in metricas:
        metricas[chave] = max(0.0, min(100.0, round(metricas[chave], 1)))

    acoes_unicas = list(dict.fromkeys(acoes))
    return metricas, acoes_unicas


def _imprimir_diagnostico_final(
    media_pilares: Dict[str, List[float]],
    pendencias_visual: List[Tuple[str, str, str]],
    pendencias_gerais: List[Tuple[str, str, str]],
    score_final: float,
) -> None:
    avg_visual = sum(media_pilares["visual"]) / len(media_pilares["visual"]) if media_pilares["visual"] else 100.0

    print(f"\n{Cor.CIANO}{Cor.BOLD}" + "=" * 78)
    print(" DIAGNOSTICO FINAL E PLANO PARA 100%")
    print("=" * 78 + f"{Cor.RESET}")

    if score_final >= 99.9:
        print(
            f"  {Cor.VERDE}{Cor.BOLD}Todos os pilares atingiram 100.0%.{Cor.RESET} "
            "Os PDFs estao consistentes em idioma, densidade visual, marca d'agua e conformidade."
        )
        return

    if avg_visual < 99.9:
        print(
            f"  {Cor.AMARELO}{Cor.BOLD}Por que Visual esta em {avg_visual:.1f}%:{Cor.RESET} "
            "a metrica Visual mede a densidade textual por pagina na faixa ideal de 150 a 4200 caracteres. "
            "Quando uma pagina fica abaixo de 150 chars (espaco vazio/quebra prematura) ou acima de 4200 chars "
            "(bloco denso/pouco respiro), o auditor aplica desconto nessa pagina, derrubando a media geral."
        )
        print(f"  {Cor.BRANCO}{Cor.BOLD}Onde mexer para o Visual chegar a 100.0%:{Cor.RESET}")
        if pendencias_visual:
            for lang, chave, detalhe in pendencias_visual:
                print(f"    - [{lang}] {chave}: {detalhe}")
        else:
            print("    - Revisar os motores PDF com paginas fora da faixa de 150 a 4200 chars (ajustar quebras/PageBreak e espacamento).")
    else:
        print(f"  {Cor.VERDE}Visual ja esta em 100.0%.{Cor.RESET}")

    outros_pilares_abaixo = [
        f"{pilar.replace('_', ' ').title()} ({(sum(vals)/len(vals)):.1f}%)"
        for pilar, vals in media_pilares.items()
        if pilar != "visual" and vals and (sum(vals) / len(vals)) < 99.9
    ]
    if outros_pilares_abaixo:
        print(f"\n  {Cor.AMARELO}{Cor.BOLD}Outros pilares abaixo de 100.0%:{Cor.RESET} {', '.join(outros_pilares_abaixo)}")
        for lang, chave, acao in pendencias_gerais:
            print(f"    - [{lang}] {chave}: {acao}")


def executar_validacao_metricas(idiomas: Tuple[str, ...] = ("PT", "EN")) -> None:
    print(f"{Cor.VERDE}{Cor.BOLD}" + "=" * 78)
    print(" PAINEL DE METRICAS — PADRÃO INTERNACIONAL (META: 100% EM CADA BARRA)")
    print("=" * 78 + f"{Cor.RESET}")

    scores_gerais: List[float] = []
    media_pilares = {"idioma": [], "visual": [], "marca_agua": [], "conformidade": []}
    pendencias_visual: List[Tuple[str, str, str]] = []
    pendencias_gerais: List[Tuple[str, str, str]] = []

    for lang in idiomas:
        print(f"\n{Cor.CIANO}{Cor.BOLD}>>> Executando [{lang}]...{Cor.RESET}")
        t0 = time.perf_counter()
        arquivos: Dict[str, str] = compilar_dossies_master(lang=lang)
        duracao = time.perf_counter() - t0
        vel_score = 100.0 if duracao <= 4.0 else max(0.0, round(100.0 - ((duracao - 4.0) * 15.0), 1))

        print(f"{Cor.BRANCO}Tempo [{lang}]: {duracao:.2f}s{Cor.RESET} | Velocidade {barra(vel_score)} {Cor.CINZA}(meta <= 4.0s){Cor.RESET}")
        if duracao > 4.0:
            print(f"  {Cor.AMARELO}-> Acao velocidade: reduzir tempo de geracao em {duracao - 4.0:.2f}s para bater <= 4.0s.{Cor.RESET}")

        for chave, caminho in sorted(arquivos.items()):
            m, acoes = auditar_pdf_metricas(caminho, lang=lang, chave_doc=chave)
            total_doc = round(sum(m.values()) / len(m), 1)
            scores_gerais.append(total_doc)
            for k, v in m.items():
                media_pilares[k].append(v)

            if m["visual"] < 99.9:
                acoes_vis = [a for a in acoes if "espaco vazio" in a or "texto denso" in a]
                detalhe_vis = " | ".join(acoes_vis) if acoes_vis else f"Nota visual {m['visual']}% no arquivo {caminho}"
                pendencias_visual.append((lang, chave, detalhe_vis))

            for a in acoes:
                if "espaco vazio" not in a and "texto denso" not in a:
                    pendencias_gerais.append((lang, chave, a))

            cor_doc = _cor_por_nota(total_doc)
            estado = (
                f"{Cor.VERDE}{Cor.BOLD}100% PRONTO [OK]{Cor.RESET}"
                if total_doc >= 99.9
                else f"{cor_doc}{Cor.BOLD}{total_doc}% PENDENTE{Cor.RESET}"
            )
            print(f"\n  {Cor.CIANO}[{lang}]{Cor.RESET} {Cor.BOLD}{chave}{Cor.RESET} -> {estado}")
            print(f"    Idioma       : {barra(m['idioma'])}")
            print(f"    Visual/Espaco: {barra(m['visual'])}")
            print(f"    Marca d'Agua : {barra(m['marca_agua'])}")
            print(f"    Conformidade : {barra(m['conformidade'])}")
            for a in acoes:
                print(f"    {Cor.AMARELO}[FAZER]{Cor.RESET} {a}")

    print(f"\n{Cor.VERDE}{Cor.BOLD}" + "=" * 78)
    print(" RESUMO GERAL POR METRICA")
    print("=" * 78 + f"{Cor.RESET}")
    for pilar, vals in media_pilares.items():
        avg = sum(vals) / len(vals) if vals else 0.0
        print(f"  {pilar.replace('_', ' ').title():14s}: {barra(avg)}")

    score_final = sum(scores_gerais) / len(scores_gerais) if scores_gerais else 0.0
    cor_final = _cor_por_nota(score_final)
    print(f"{Cor.VERDE}" + "-" * 78 + f"{Cor.RESET}")
    print(f"  {Cor.BOLD}SCORE GLOBAL  : {barra(score_final, largura=20)} {cor_final}{Cor.BOLD}{score_final:.1f}%{Cor.RESET}")
    print(f"{Cor.VERDE}{Cor.BOLD}" + "=" * 78 + f"{Cor.RESET}")

    _imprimir_diagnostico_final(
        media_pilares=media_pilares,
        pendencias_visual=pendencias_visual,
        pendencias_gerais=pendencias_gerais,
        score_final=score_final,
    )


if __name__ == "__main__":
    executar_validacao_metricas()