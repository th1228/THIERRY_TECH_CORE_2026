# -*- coding: utf-8 -*-
"""
===========================================================================
THIERRY TECHNOLOGY CONCEPT GLOBAL © 2026 | ALL RIGHTS RESERVED
MIBO SOVEREIGN INTELLIGENCE FRAMEWORK - PROPRIETARY TECH DIRECTIVE
===========================================================================
NOTICE: This software source code and its mathematical algorithms are the
intellectual property of Thierry Technology Concept Global. Unauthorized
distribution, reverse engineering, or usage without a signed NDA/License
agreement is strictly prohibited under international copyright frameworks.
===========================================================================
"""

"""
Thierry_Global_RaioX_2.py — THIERRY TECHNOLOGY CONCEPT GLOBAL (THIERRY GLOBAL)
Mapa estrutural do repositório, módulos centrais, configuração por países/enclaves
(config/paises/*.json e UHNW GEO FILTER), painéis HTML e auditoria de sintaxe
Python, gerando MAPA_ESTRUTURA_THIERRY_GLOBAL.md e .pdf.
"""

import ast
import datetime
import json
import os
import re
import sys
from pathlib import Path
from typing import List, Set, Tuple

if os.name == "nt":
    os.system("")

WHITE = "\033[97m"
BLUE = "\033[94m"
BRIGHT_BLUE = "\033[1;94m"
GREEN = "\033[92m"
BRIGHT_GREEN = "\033[1;92m"
RESET = "\033[0m"

ARQUIVO_SAIDA_MD = "MAPA_ESTRUTURA_THIERRY_GLOBAL.md"
ARQUIVO_SAIDA_PDF = "MAPA_ESTRUTURA_THIERRY_GLOBAL.pdf"

PASTAS_IGNORADAS: Set[str] = {
    ".git",
    "__pycache__",
    "venv",
    ".venv",
    ".vscode",
    "build",
    "dist",
    "node_modules",
    "ajustes_auditoria",
    "auditorias_anteriores",
}


def _resolver_raiz(script_path: Path) -> Path:
    pai = script_path.resolve().parent
    if pai.name.lower() in ("tools", "core", "legal", "security", "tests", "test", "web"):
        return pai.parent
    return pai


def _deve_ignorar(caminho: Path, raiz: Path) -> bool:
    try:
        partes = caminho.relative_to(raiz).parts
    except ValueError:
        partes = caminho.parts
    for parte in partes:
        p_low = parte.lower()
        if (
            parte in PASTAS_IGNORADAS
            or p_low.startswith("_")
            or "snapshot" in p_low
            or "copia" in p_low
            or "backup" in p_low
        ):
            return True
    return False


def _coletar_arquivos(raiz: Path, script_atual: Path) -> List[Path]:
    arquivos: List[Path] = []
    for arq in sorted(raiz.rglob("*")):
        if not arq.is_file() or _deve_ignorar(arq, raiz):
            continue
        if arq.resolve() == script_atual or arq.name in (ARQUIVO_SAIDA_MD, ARQUIVO_SAIDA_PDF):
            continue
        if arq.suffix.lower() in {".py", ".html", ".htm", ".js", ".json"}:
            try:
                if arq.stat().st_size <= 2_000_000:
                    arquivos.append(arq.resolve())
            except OSError:
                continue
    return arquivos


def _auditar_sintaxe_py(raiz: Path, arquivos: List[Path]) -> Tuple[int, List[str]]:
    total_py = 0
    erros: List[str] = []
    for arq in arquivos:
        if arq.suffix.lower() != ".py":
            continue
        total_py += 1
        rel = str(arq.relative_to(raiz)).replace("\\", "/")
        try:
            texto = arq.read_text(encoding="utf-8", errors="ignore")
            ast.parse(texto, filename=str(arq))
        except SyntaxError as exc:
            erros.append(f"[{rel}:{exc.lineno}] SyntaxError: {exc.msg}")
        except Exception as exc:
            erros.append(f"[{rel}] Erro de leitura: {exc}")
    return total_py, erros


def _resumo_paises_e_geofilter(raiz: Path, arquivos: List[Path]) -> Tuple[List[str], int, int]:
    pasta_paises = raiz / "config" / "paises"
    jsons = sorted(pasta_paises.glob("*.json")) if pasta_paises.is_dir() else []
    itens: List[str] = []

    for arq_json in jsons:
        rel = str(arq_json.relative_to(raiz)).replace("\\", "/")
        try:
            dados = json.loads(arq_json.read_text(encoding="utf-8", errors="ignore"))
            if isinstance(dados, dict):
                iso = str(dados.get("codigo_iso") or arq_json.stem)
                nome = str(dados.get("nome_pais") or dados.get("nome") or arq_json.stem)
                moeda = str(dados.get("moeda") or "")
                lei = str(dados.get("lei_privacidade") or "")
                extra = ", ".join(x for x in [nome, moeda, lei] if x)
                itens.append(f"[{rel}] {iso} -> {extra}" if extra else f"[{rel}] {iso}")
            else:
                itens.append(f"[{rel}] JSON válido")
        except Exception:
            itens.append(f"[{rel}] JSON com erro de leitura")

    re_geo = re.compile(r"(geo[_\s-]?filter|jurisdi[cç][õo]es|enclaves|licen[cç]a\s+executiva)", re.I)
    ref_geo = 0
    for arq in arquivos:
        if arq.parent == pasta_paises:
            continue
        rel = str(arq.relative_to(raiz)).replace("\\", "/")
        try:
            texto = arq.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        for num, linha in enumerate(texto.splitlines(), start=1):
            limpa = " ".join(linha.strip().split())
            if limpa and re_geo.search(limpa):
                ref_geo += 1
                if len(itens) < 16:
                    itens.append(f"[{rel}:{num}] {limpa[:118]}")
    return itens, len(jsons), ref_geo


def _escapar_pdf_texto(texto: str) -> str:
    limpo = texto.encode("latin-1", errors="replace").decode("latin-1")
    return limpo.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _quebrar_linhas_pdf(texto: str, largura_max: int = 92) -> List[str]:
    linhas_finais: List[str] = []
    for linha_bruta in texto.splitlines():
        s = linha_bruta.strip()
        if not s:
            linhas_finais.append("")
            continue
        while len(s) > largura_max:
            corte = s.rfind(" ", 0, largura_max)
            if corte <= 0:
                corte = largura_max
            linhas_finais.append(s[:corte])
            s = s[corte:].lstrip()
        linhas_finais.append(s)
    return linhas_finais


def _gerar_pdf_nativo(texto_md: str, caminho_pdf: Path) -> None:
    linhas = _quebrar_linhas_pdf(texto_md, largura_max=92)
    linhas_por_pagina = 48
    paginas = [linhas[i : i + linhas_por_pagina] for i in range(0, max(1, len(linhas)), linhas_por_pagina)]

    objetos: List[bytes] = []

    def add_obj(conteudo: bytes) -> int:
        objetos.append(conteudo)
        return len(objetos)

    catalog_id = add_obj(b"")
    pages_id = add_obj(b"")
    font_id = add_obj(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>")

    page_ids: List[int] = []
    for pagina_linhas in paginas:
        comandos = ["BT", "/F1 10 Tf", "45 755 Td", "14 TL"]
        primeira = True
        for ln in pagina_linhas:
            esc = _escapar_pdf_texto(ln)
            if primeira:
                comandos.append(f"({esc}) Tj")
                primeira = False
            else:
                comandos.append(f"T* ({esc}) Tj")
        comandos.append("ET")
        stream_bytes = ("\n".join(comandos)).encode("latin-1", errors="replace")
        content_id = add_obj(
            f"<< /Length {len(stream_bytes)} >>\nstream\n".encode("ascii") + stream_bytes + b"\nendstream"
        )
        page_obj_id = add_obj(
            f"<< /Type /Page /Parent {pages_id} 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 {font_id} 0 R >> >> /Contents {content_id} 0 R >>".encode(
                "ascii"
            )
        )
        page_ids.append(page_obj_id)

    kids_str = " ".join(f"{pid} 0 R" for pid in page_ids)
    objetos[pages_id - 1] = f"<< /Type /Pages /Kids [{kids_str}] /Count {len(page_ids)} >>".encode("ascii")
    objetos[catalog_id - 1] = f"<< /Type /Catalog /Pages {pages_id} 0 R >>".encode("ascii")

    pdf_out = bytearray(b"%PDF-1.4\n")
    offsets: List[int] = [0]
    for idx, obj_data in enumerate(objetos, start=1):
        offsets.append(len(pdf_out))
        pdf_out.extend(f"{idx} 0 obj\n".encode("ascii"))
        pdf_out.extend(obj_data)
        pdf_out.extend(b"\nendobj\n")

    xref_pos = len(pdf_out)
    pdf_out.extend(f"xref\n0 {len(objetos) + 1}\n".encode("ascii"))
    pdf_out.extend(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        pdf_out.extend(f"{off:010d} 00000 n \n".encode("ascii"))

    pdf_out.extend(
        f"trailer\n<< /Size {len(objetos) + 1} /Root {catalog_id} 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("ascii")
    )
    caminho_pdf.write_bytes(bytes(pdf_out))


def _bloco(titulo: str, status: str, detalhe: str) -> None:
    borda = chr(9472) * 68
    print(f"{WHITE}┌{borda}┐{RESET}")
    print(f"{WHITE}│ {BRIGHT_BLUE}{titulo:<66}{WHITE} │{RESET}")
    print(f"{WHITE}│ {WHITE}{'Status':<10}{WHITE}: {GREEN}{status:<53}{WHITE} │{RESET}")
    print(f"{WHITE}│ {BLUE}{'Referência':<10}{WHITE}: {WHITE}{detalhe[:53]:<53}{WHITE} │{RESET}")
    print(f"{WHITE}└{borda}┘{RESET}")


def executar() -> int:
    script_atual = Path(__file__).resolve()
    raiz = _resolver_raiz(script_atual)
    todos = _coletar_arquivos(raiz, script_atual)
    agora = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    total_py, erros_py = _auditar_sintaxe_py(raiz, todos)
    itens_geo, qtd_jsons, qtd_refs_geo = _resumo_paises_e_geofilter(raiz, todos)
    htmls = [str(a.relative_to(raiz)).replace("\\", "/") for a in todos if a.suffix.lower() in {".html", ".htm"}]
    pys = [str(a.relative_to(raiz)).replace("\\", "/") for a in todos if a.suffix.lower() == ".py"]

    lista_geo_md = "\n".join(f"- `{item}`" for item in itens_geo) if itens_geo else "- Nenhum arquivo/ocorrência encontrado."
    lista_html_md = "\n".join(f"- `{h}`" for h in htmls[:20]) if htmls else "- Nenhum HTML encontrado."
    lista_py_md = "\n".join(f"- `{p}`" for p in pys[:30]) if pys else "- Nenhum arquivo .py encontrado."
    erros_md = "\n".join(f"- `{e}`" for e in erros_py) if erros_py else "- Nenhum erro de sintaxe Python detectado."

    md = f"""# MAPA DE ESTRUTURA — THIERRY TECHNOLOGY CONCEPT GLOBAL (THIERRY GLOBAL)
**Gerado em:** `{agora}` | **Raiz:** `{raiz}`

## 1. Resumo de arquivos e integridade Python
- **Total de arquivos inspecionados:** `{len(todos)}`
- **Arquivos Python (.py):** `{total_py}` | **Erros de sintaxe detectados:** `{len(erros_py)}`
- **Arquivos HTML (.html/.htm):** `{len(htmls)}`
- **Arquivos de países/enclaves (`config/paises/*.json`):** `{qtd_jsons}` | **Referências Geo Filter/Jurisdições/Enclaves/Licença:** `{qtd_refs_geo}`

## 2. Países / Enclaves e Geo Filter
{lista_geo_md}

## 3. Painéis HTML encontrados
{lista_html_md}

## 4. Módulos Python mapeados (amostra de até 30)
{lista_py_md}

## 5. Diagnóstico de sintaxe Python
{erros_md}
"""

    caminho_md = raiz / ARQUIVO_SAIDA_MD
    caminho_pdf = raiz / ARQUIVO_SAIDA_PDF
    caminho_md.write_text(md, encoding="utf-8")
    _gerar_pdf_nativo(md, caminho_pdf)

    barra = chr(9552) * 70
    print(f"\n{WHITE}{barra}{RESET}")
    print(f"{BRIGHT_BLUE}   Thierry_Global_RaioX_2.py — THIERRY TECHNOLOGY CONCEPT GLOBAL{RESET}")
    print(f"{WHITE}   Raiz: {BRIGHT_BLUE}{raiz}{RESET}")
    print(f"{WHITE}{barra}{RESET}")
    _bloco("ARQUIVOS PYTHON", f"OK ({total_py} .py)", f"Erros sintaxe: {len(erros_py)}")
    _bloco("PAÍSES & GEO FILTER", "OK — VARRIDO", f"JSONs:{qtd_jsons} | Refs Geo/Lic:{qtd_refs_geo}")
    _bloco("PAINÉIS HTML", f"OK ({len(htmls)} HTML)", htmls[0] if htmls else "Sem HTML")
    _bloco("RELATÓRIO MARKDOWN", "OK — SALVO", str(caminho_md))
    _bloco("RELATÓRIO PDF", "OK - GERADO", str(caminho_pdf))
    print(f"\n{BRIGHT_GREEN}{barra}{RESET}")
    print(f"{BRIGHT_GREEN}   CONTEÚDO GERADO (COPIE E COLE AQUI){RESET}")
    print(f"{BRIGHT_GREEN}{barra}{RESET}\n")
    print(f"{WHITE}{md}{RESET}")
    print(f"{BRIGHT_GREEN}{barra}{RESET}\n")
    return 0


if __name__ == "__main__":
    sys.exit(executar())
