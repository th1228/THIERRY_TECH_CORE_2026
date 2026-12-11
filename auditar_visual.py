# -*- coding: utf-8 -*-
import datetime
import re
import time
from pathlib import Path
from typing import Dict, List, Tuple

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
    return convertido.replace('__RDT__', '.').replace('__RMIL__', ',')BASE_DIR = Path(__file__).resolve().parent
PDFS_DIR = BASE_DIR / "pdfs_finais"

PASTAS_IGNORADAS = {"venv", ".venv", "__pycache__", ".git", "node_modules"}
PREFIXOS_IGNORADOS = ("arrumar_", "_copia_", "teste_", "tmp_")

MAPA_ARQUIVOS_REFERENCIA: List[Tuple[str, List[str], str]] = [
    (
        "sovereign",
        [
            "core/c2_sovereign_intelligence.py",
            "core/gerador_dossies_master.py",
            "core/sovereign_due_diligence_simulator.py",
            "audit/sovereign_auditor.py",
        ],
        "Ajustar espacamento, padding, altura de graficos e quebras de pagina no motor Sovereign.",
    ),
    (
        "retorno",
        [
            "core/super_retorno_financeiro.py",
            "super_retorno_financeiro.py",
        ],
        "Revisar layout, tabelas e margens do relatorio de retorno financeiro.",
    ),
    (
        "tricologia",
        [
            "core/tricologia_ultra_avancada.py",
            "tricologia_ultra_avancada.py",
            "gerar_graficos_tricologia.py",
        ],
        "Reduzir densidade por pagina (padding, Spacer, altura dos 3 PNGs e quebras) em tricologia_ultra_avancada.py e gerar_graficos_tricologia.py.",
    ),
    (
        "carta",
        [
            "core/carta_internacional_engine.py",
            "carta_internacional_engine.py",
        ],
        "Verificar distribuicao de conteudo nas paginas da carta UHNW caso haja sobra ou pagina curta.",
    ),
    (
        "modelagem",
        [
            "core/modelagem_computacional.py",
            "modelagem_computacional.py",
        ],
        "Ajustar espacamento e quebras da modelagem computacional se houver aperto visual.",
    ),
    (
        "contrato",
        [
            "core/contrato_licenciamento.py",
            "contrato_licenciamento.py",
        ],
        "Revisar paginacao e respiro das clausulas/tabelas do contrato de licenciamento.",
    ),
]


def _arquivo_valido(caminho: Path) -> bool:
    if any(parte in PASTAS_IGNORADAS for parte in caminho.parts):
        return False
    nome = caminho.name.lower()
    if nome.startswith(PREFIXOS_IGNORADOS):
        return False
    return True


def _inspecionar_pdf_nativo(caminho: Path) -> Tuple[int, List[Tuple[int, int]]]:
    """Inspeciona paginas e estimativa de densidade textual sem dependencias externas."""
    raw = caminho.read_bytes()
    num_paginas = len(re.findall(rb"/Type\s*/Page(?:\s|/|>>)", raw))
    if num_paginas == 0:
        num_paginas = 1

    trechos = re.findall(rb"\(([^()\\]{2,120})\)", raw)
    texto_aprox = " ".join(
        t.decode("latin-1", errors="ignore").strip() for t in trechos if t.strip()
    )
    media_chars_pag = len(texto_aprox) // max(1, num_paginas)
    return num_paginas, [(idx, media_chars_pag) for idx in range(1, num_paginas + 1)]


def _mapear_arquivos_projeto() -> Dict[str, List[Path]]:
    """Localiza scripts reais do projeto ignorando scripts antigos/temporarios."""
    encontrados: Dict[str, List[Path]] = {}
    for categoria, candidatos, _ in MAPA_ARQUIVOS_REFERENCIA:
        lista: List[Path] = []
        for rel in candidatos:
            exato = BASE_DIR / rel
            if exato.exists() and _arquivo_valido(exato):
                lista.append(exato)
        if not lista:
            chave = categoria.split("_")[0]
            for arq in BASE_DIR.rglob("*.py"):
                if not _arquivo_valido(arq):
                    continue
                if chave in arq.name.lower() and arq not in lista:
                    lista.append(arq)
        encontrados[categoria] = lista[:4]
    return encontrados


def _categoria_do_pdf(nome_pdf: str) -> str:
    n = nome_pdf.lower()
    if "sovereign" in n or n.startswith("01_"):
        return "sovereign"
    if "retorno" in n or n.startswith("02_"):
        return "retorno"
    if "tricologia" in n or n.startswith("03_"):
        return "tricologia"
    if "carta" in n or n.startswith("04_"):
        return "carta"
    if "modelagem" in n or n.startswith("05_"):
        return "modelagem"
    if "contrato" in n or n.startswith("06_"):
        return "contrato"
    return "sovereign"


def auditar_visual(limite_arquivos: int = 12) -> None:
    t0 = time.perf_counter()
    print(f"Projeto base : {BASE_DIR}")
    print(f"Pasta PDFs   : {PDFS_DIR} ({'EXISTE' if PDFS_DIR.exists() else 'NAO EXISTE'})")

    if not PDFS_DIR.exists():
        print("Acao: Gere os PDFs primeiro ou confirme o caminho de pdfs_finais.")
        return

    pdfs = sorted(
        PDFS_DIR.rglob("*.pdf"),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )[:limite_arquivos]

    if not pdfs:
        print("Nenhum arquivo .pdf encontrado em pdfs_finais.")
        print("Acao: Execute o gerador/pipeline para criar os arquivos PDF antes de auditar o visual.")
        return

    mapa_scripts = _mapear_arquivos_projeto()
    guia_acao = {cat: dica for cat, _, dica in MAPA_ARQUIVOS_REFERENCIA}
    alvos_prioritarios: List[str] = []

    for pdf in pdfs:
        st = pdf.stat()
        tamanho_kb = st.st_size / 1024
        dt_mod = datetime.datetime.fromtimestamp(st.st_mtime).strftime("%d/%m/%Y %H:%M:%S")
        num_pags, paginas = _inspecionar_pdf_nativo(pdf)
        cat = _categoria_do_pdf(pdf.name)
        scripts_cat = mapa_scripts.get(cat, [])

        problemas_pdf: List[str] = []
        if tamanho_kb < 8.0:
            problemas_pdf.append("ARQUIVO_MUITO_CURTO")
        for _, chars_est in paginas:
            if chars_est < 120:
                problemas_pdf.append("PAGINA_COM_POUCO_TEXTO")
                break
            if chars_est > 3200:
                problemas_pdf.append("DENSIDADE_ALTA_APERTADO")
                break

        status_txt = "OK" if not problemas_pdf else f"AJUSTAR ({', '.join(problemas_pdf)})"
        rel_pdf = pdf.relative_to(BASE_DIR)

        print(f"\n=== {pdf.name} -> {status_txt} ===")
        print(f"  Arquivo PDF : {rel_pdf} | {tamanho_kb:.1f} KB | {num_pags} pag(s) | Atualizado: {dt_mod}")

        for num, chars_est in paginas:
            alerta = ""
            if chars_est < 120:
                alerta = "  <-- POUCO_TEXTO/SOBRA"
            elif chars_est > 3200:
                alerta = "  <-- DENSIDADE_ALTA/APERTADO"
            print(f"    Pag {num:02d}: ~{chars_est:04d} chars est.{alerta}")

        if scripts_cat:
            nomes_scripts = ", ".join(str(p.relative_to(BASE_DIR)) for p in scripts_cat)
        else:
            nomes_scripts = "nenhum script especifico localizado automaticamente"
        print(f"  Onde mexer  : {nomes_scripts}")
        print(f"  O que fazer : {guia_acao.get(cat, 'Revisar layout e espacamento.')}")

        if problemas_pdf:
            alvos_prioritarios.append(f"{pdf.name} -> {nomes_scripts}")

    print("\n--- RESUMO DE ONDE MEXER ---")
    if not alvos_prioritarios:
        print("Nenhum alerta de tamanho/densidade encontrado nos PDFs auditados.")
    else:
        for item in alvos_prioritarios:
            print(f"  * {item}")
        print("  * Dica: Se o codigo ja foi alterado mas o timestamp do PDF e antigo, regenere o PDF antes de reavaliar.")

    print(f"\n[AUDITORIA VISUAL] Concluido em {time.perf_counter() - t0:.2f}s")


if __name__ == "__main__":
    auditar_visual()