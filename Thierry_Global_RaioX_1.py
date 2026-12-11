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
    return convertido.replace('__RDT__', '.').replace('__RMIL__', ',')===========================================================================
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
Thierry_Global_RaioX_1.py — THIERRY TECHNOLOGY CONCEPT GLOBAL (THIERRY GLOBAL)
Leitura sequencial (Biometria -> Biogêmeos -> Tricologia), inovação,
neuroplasticidade no motor, configuração por países/enclaves (config/paises/*.json
e UHNW GEO FILTER), operação sem internet e com internet, varredura final do
painel HTML na abertura (gráficos, integridade, limpeza, valor, classe,
padrões/conformidade/telemedicina auditados e por que integra o eixo de inovação)
e oratória completa, gerando saídas em Markdown e PDF nativo.
"""

import ast
import datetime
import json
import os
import re
import sys
from pathlib import Path
from typing import Dict, List, Set, Tuple

if os.name == "nt":
    os.system("")

WHITE = "\033[97m"
BLUE = "\033[94m"
BRIGHT_BLUE = "\033[1;94m"
GREEN = "\033[92m"
BRIGHT_GREEN = "\033[1;92m"
RESET = "\033[0m"

ARQUIVO_SAIDA_MD = "ORATORIA_THIERRY_TECHNOLOGY_CONCEPT_GLOBAL.md"
ARQUIVO_SAIDA_PDF = "ORATORIA_THIERRY_TECHNOLOGY_CONCEPT_GLOBAL.pdf"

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

ESTAGIOS_SEQUENCIA: Dict[str, List[str]] = {
    "biometria": [
        "core/motor_biometrico.py",
        "core/biometria.py",
        "core/camera_engine.py",
        "core/camera_hub.py",
        "core/analise_rosto.py",
        "core/osteometria_script.py",
        "neural_core/neural_visage_engine.py",
        "security/biometric_validator.py",
        "security/homomorphic_biometrics.py",
    ],
    "biogemeos": [
        "core/biogemio_orquestrador.py",
        "core/motor_biogemeos_neuro.py",
        "core/c2_solver_preditivo.py",
        "core/c2_math_formal_engine.py",
        "core/motor_prognostico.py",
        "core/motor_regeneracao.py",
        "core/motor_ambiental.py",
    ],
    "tricologia": [
        "core/tricologia_ultra_avancada.py",
        "core/tricologia_disruptiva_engine.py",
        "core/analise_cabelo.py",
        "core/core_reconstrucao.py",
        "core/tricologia_saude/analise_eletricidade_volume_densidade.py",
        "core/tricologia_saude/analise_fibra_capilar.py",
        "core/tricologia_saude/analise_minerais_impurezas_quelacao.py",
        "core/tricologia_saude/correlacao_clima_rosto_couro_projecao.py",
        "core/tricologia_saude/detector_queda_capilar.py",
        "core/tricologia_saude/protocolo_plasma_fadiga.py",
        "core/tricologia_saude/protocolo_reconstrucao.py",
        "core/tricologia_saude/memoria_tricologia_helper.py",
    ],
}


def _to_int(val: object, default: int = 0) -> int:
    if isinstance(val, bool):
        return int(val)
    if isinstance(val, int):
        return val
    if isinstance(val, float):
        return int(val)
    if isinstance(val, str):
        try:
            return int(val.strip())
        except ValueError:
            return default
    return default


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


def _auditar_paises_e_geofilter(raiz: Path, todos: List[Path]) -> Tuple[List[str], Dict[str, int]]:
    pasta_paises = raiz / "config" / "paises"
    jsons_paises = sorted(pasta_paises.glob("*.json")) if pasta_paises.is_dir() else []

    detalhes_paises: List[str] = []
    for arq_json in jsons_paises:
        rel = str(arq_json.relative_to(raiz)).replace("\\", "/")
        try:
            dados = json.loads(arq_json.read_text(encoding="utf-8", errors="ignore"))
            if isinstance(dados, dict):
                iso = str(dados.get("codigo_iso") or arq_json.stem)
                nome = str(dados.get("nome_pais") or dados.get("nome") or arq_json.stem)
                moeda = str(dados.get("moeda") or "")
                lei = str(dados.get("lei_privacidade") or "")
                resumo_campos = ", ".join(p for p in [nome, moeda, lei] if p)
                detalhes_paises.append(f"[{rel}] {iso} -> {resumo_campos}" if resumo_campos else f"[{rel}] {iso}")
            else:
                detalhes_paises.append(f"[{rel}] JSON válido")
        except Exception:
            detalhes_paises.append(f"[{rel}] JSON presente (falha ao ler estrutura)")

    ocorrencias_geo: List[str] = []
    re_geo = re.compile(
        r"(geo[_\s-]?filter|jurisdi[cç][õo]es|enclaves|licen[cç]a\s+executiva|codigo_iso|lei_privacidade)",
        re.I,
    )
    for arq in todos:
        if arq.parent == pasta_paises:
            continue
        rel = str(arq.relative_to(raiz)).replace("\\", "/")
        try:
            texto = arq.read_text(encoding="utf-8", errors="ignore")
            if arq.suffix.lower() == ".py":
                ast.parse(texto, filename=str(arq))
        except Exception:
            continue

        for num, linha in enumerate(texto.splitlines(), start=1):
            limpa = " ".join(linha.strip().split())
            if not limpa or limpa.startswith("#") or limpa.startswith("//"):
                continue
            if re_geo.search(limpa):
                trecho = limpa[:122] + "..." if len(limpa) > 125 else limpa
                ocorrencias_geo.append(f"[{rel}:{num}] {trecho}")
                if len(ocorrencias_geo) >= 8:
                    break
        if len(ocorrencias_geo) >= 8:
            break

    evidencias = (detalhes_paises[:10] + ocorrencias_geo)[:12]
    resumo: Dict[str, int] = {
        "total_jsons_paises": len(jsons_paises),
        "ocorrencias_geofilter": len(ocorrencias_geo),
    }
    return evidencias, resumo


def _arquivos_do_estagio(raiz: Path, todos: List[Path], estagio: str) -> List[Path]:
    prioritarios = set(ESTAGIOS_SEQUENCIA.get(estagio, []))
    selecionados: List[Path] = []
    restantes: List[Path] = []

    regex_estagio = {
        "biometria": re.compile(r"(biometr|rosto|face|osteometr|camera|visage|rppg|mediapipe)", re.I),
        "biogemeos": re.compile(r"(biog[eê]m|biogem|bio[-_]?twin|progn[oó]st|regener|solver|mat|neuro)", re.I),
        "tricologia": re.compile(r"(tricolog|cabel|fio|densidad|couro|clima|quelac|fibra|queda|5.*10.*15|lideran|intang)", re.I),
    }[estagio]

    for arq in todos:
        if arq.suffix.lower() not in {".py", ".html", ".htm", ".js"}:
            continue
        rel = str(arq.relative_to(raiz)).replace("\\", "/")
        if rel in prioritarios:
            selecionados.append(arq)
        elif regex_estagio.search(rel):
            restantes.append(arq)

    return selecionados + restantes[:10]


def _arquivos_eixo_tematico(raiz: Path, todos: List[Path], regex: re.Pattern, limite: int = 35) -> List[Path]:
    selecionados: List[Path] = []
    for arq in todos:
        if arq.suffix.lower() not in {".py", ".html", ".htm", ".js"}:
            continue
        rel = str(arq.relative_to(raiz)).replace("\\", "/")
        if regex.search(rel):
            selecionados.append(arq)
    return selecionados[:limite]


def _arquivos_painel_html(raiz: Path, todos: List[Path]) -> List[Path]:
    htmls = [a for a in todos if a.suffix.lower() in {".html", ".htm"}]
    prioritarios = [
        a for a in htmls if re.search(r"(painel|abertura|index|dashboard|inicio|home|thierry|mibo|main)", str(a), re.I)
    ]
    complementares = [a for a in htmls if a not in prioritarios]
    return (prioritarios + complementares)[:12]


def _varrer_arquivos(raiz: Path, arquivos: List[Path], regex: re.Pattern, limite: int = 8) -> List[str]:
    achados: List[str] = []
    for arq in arquivos:
        rel = str(arq.relative_to(raiz)).replace("\\", "/")
        try:
            raw = arq.read_bytes()
            if b"\x00" in raw:
                continue
            texto = raw.decode("utf-8", errors="ignore")
            if arq.suffix.lower() == ".py":
                ast.parse(texto, filename=str(arq))
        except Exception:
            continue

        for num, linha in enumerate(texto.splitlines(), start=1):
            limpa = linha.strip()
            if not limpa or limpa.startswith("#") or limpa.startswith("//"):
                continue
            if regex.search(limpa):
                trecho = " ".join(limpa.split())
                if len(trecho) > 125:
                    trecho = trecho[:122] + "..."
                achados.append(f"[{rel}:{num}] {trecho}")
                if len(achados) >= limite:
                    return achados
    return achados


def _auditar_painel_html_abertura(raiz: Path, html_arquivos: List[Path]) -> Tuple[List[str], Dict[str, int]]:
    metricas: Dict[str, int] = {
        "arquivos_html": len(html_arquivos),
        "blocos_grafico_canvas_svg_plotly": 0,
        "scripts_inline": 0,
        "estilos_inline": 0,
        "alertas_console_ou_debug": 0,
        "referencias_codigos_padroes_telemedicina": 0,
        "ocorrencias_termo_telemedicina_direto": 0,
    }
    evidencias: List[str] = []

    re_grafico = re.compile(r"(<canvas|<svg|plotly|chart|grafico|gr[aá]fico|radar|trajet)", re.I)
    re_debug = re.compile(r"(console\.log|debugger|TODO|FIXME|lorem ipsum)", re.I)
    re_cod_padrao = re.compile(
        r"(telemed|icd|cid|iso|hipaa|lgpd|gdpr|hl7|fhir|dicom|audit|padr[aã]o|padr[oõ]es|compliance|certif|internacional)",
        re.I,
    )
    re_telemed_direto = re.compile(r"(telemedicin\w*|telehealth|tele-?sa[uú]de)", re.I)
    re_valor_classe = re.compile(
        r"(valor|valuation|preco|pre[cç]o|roi|b2b|uhnw|wealth|clinica|cl[ií]nica|lideran|intang|classe|tier)",
        re.I,
    )

    for arq in html_arquivos:
        rel = str(arq.relative_to(raiz)).replace("\\", "/")
        try:
            texto = arq.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue

        metricas["blocos_grafico_canvas_svg_plotly"] += len(re_grafico.findall(texto))
        metricas["scripts_inline"] += len(re.findall(r"<script\b[^>]*>", texto, re.I))
        metricas["estilos_inline"] += len(re.findall(r"<style\b[^>]*>", texto, re.I))
        metricas["alertas_console_ou_debug"] += len(re_debug.findall(texto))
        metricas["referencias_codigos_padroes_telemedicina"] += len(re_cod_padrao.findall(texto))
        metricas["ocorrencias_termo_telemedicina_direto"] += len(re_telemed_direto.findall(texto))

        tem_doctype = bool(re.search(r"<!doctype\s+html", texto, re.I))
        tem_fechamento = bool(re.search(r"</html\s*>", texto, re.I))
        integridade_str = (
            "HTML íntegro (DOCTYPE e fechamento presentes)"
            if (tem_doctype and tem_fechamento)
            else "HTML parcial/fragmento (sem DOCTYPE ou </html> completo)"
        )
        evidencias.append(f"[{rel}] {integridade_str}")

        for num, linha in enumerate(texto.splitlines(), start=1):
            limpa = " ".join(linha.strip().split())
            if not limpa:
                continue
            if re_grafico.search(limpa) or re_cod_padrao.search(limpa) or re_valor_classe.search(limpa):
                trecho = limpa[:122] + "..." if len(limpa) > 125 else limpa
                evidencias.append(f"[{rel}:{num}] {trecho}")
                if len(evidencias) >= 10:
                    return evidencias, metricas

    return evidencias, metricas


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


def _montar(
    raiz: Path, todos: List[Path]
) -> Tuple[
    str,
    List[str],
    List[str],
    List[str],
    List[str],
    List[str],
    List[str],
    List[str],
    Dict[str, int],
    Dict[str, int],
]:
    agora = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    arq_bio = _arquivos_do_estagio(raiz, todos, "biometria")
    arq_gemeos = _arquivos_do_estagio(raiz, todos, "biogemeos")
    arq_trico = _arquivos_do_estagio(raiz, todos, "tricologia")
    arq_neuro = _arquivos_eixo_tematico(raiz, todos, re.compile(r"(neuro|plastic|sinap|cognit|neural|biogem)", re.I))
    arq_inov = _arquivos_eixo_tematico(
        raiz, todos, re.compile(r"(disrupt|inov|sovereign|joia|c2_|monaco|intang|lideran|precific|retorno)", re.I)
    )
    arq_reg = _arquivos_eixo_tematico(
        raiz,
        todos,
        re.compile(
            r"(licen|regi[aã]o|pais|pa[ií]s|geofenc|geo[_\s-]?filter|territ|exclusiv|global|offline|online|main\.py|telemed|audit|iso|hipaa|lgpd)",
            re.I,
        ),
    )
    arq_html = _arquivos_painel_html(raiz, todos)

    ev_bio = _varrer_arquivos(
        raiz,
        arq_bio,
        re.compile(r"(biometr|rosto|face|landmark|malha|spline|osteometr|rppg|camera|captur)", re.I),
        limite=7,
    )
    ev_gemeos = _varrer_arquivos(
        raiz,
        arq_gemeos,
        re.compile(r"(biog[eê]m|biogem|bio[-_]?twin|proje[cç]|5.*10.*15|anos|calcul|mat|solver|progn[oó]st)", re.I),
        limite=7,
    )
    ev_trico = _varrer_arquivos(
        raiz,
        arq_trico,
        re.compile(r"(tricolog|densidad|fio|couro|clima|umid|radia[cç]|desgast|lideran|intang|imagem|5.*10.*15)", re.I),
        limite=8,
    )
    ev_neuro = _varrer_arquivos(
        raiz,
        arq_neuro,
        re.compile(r"(neuroplastic|neuro[-_]?plastic|plasticidade|neuro|sinap|adapt|remodel)", re.I),
        limite=7,
    )
    ev_inov = _varrer_arquivos(
        raiz,
        arq_inov,
        re.compile(r"(inov|disrupt|intang|lideran|valor|valuation|exclusiv|sovereign|5.*10.*15)", re.I),
        limite=7,
    )

    ev_geo_estruturado, res_geo = _auditar_paises_e_geofilter(raiz, todos)
    ev_reg_linhas = _varrer_arquivos(
        raiz,
        arq_reg,
        re.compile(
            r"(offline|online|sem internet|regi[aã]o|pais|pa[ií]s|pa[ií]ses|exclusiv|territ|licen|geo[_\s-]?filter|jurisdi[cç]|enclave|clima|api|http|localhost|127\.0\.0\.1|telemed|audit|iso|hipaa|lgpd)",
            re.I,
        ),
        limite=6,
    )
    ev_reg_acesso = (ev_geo_estruturado + ev_reg_linhas)[:12]
    ev_html, metricas_html = _auditar_painel_html_abertura(raiz, arq_html)

    def _fmt(lista: List[str]) -> str:
        if not lista:
            return "- Nenhuma ocorrência direta encontrada neste estágio."
        return "\n".join(f"- `{item}`" for item in lista)

    alertas_debug = _to_int(metricas_html.get("alertas_console_ou_debug", 0))
    qtd_html = _to_int(metricas_html.get("arquivos_html", 0))
    qtd_graficos = _to_int(metricas_html.get("blocos_grafico_canvas_svg_plotly", 0))
    qtd_scripts = _to_int(metricas_html.get("scripts_inline", 0))
    qtd_estilos = _to_int(metricas_html.get("estilos_inline", 0))

    status_limpeza = (
        "Limpo / sem vestígios óbvios de debug ou placeholder no HTML"
        if alertas_debug == 0
        else f"Atenção: {alertas_debug} ocorrência(s) de console.log/debug/placeholder encontrada(s) no HTML"
    )

    total_paises_json = _to_int(res_geo.get("total_jsons_paises", 0))
    total_ocorrencias_geo = _to_int(res_geo.get("ocorrencias_geofilter", 0))

    if total_paises_json > 0 or total_ocorrencias_geo > 0:
        texto_paises_geo = (
            f"Foram detectados `{total_paises_json}` arquivo(s) em `config/paises/*.json` e `{total_ocorrencias_geo}` "
            f"ocorrência(s) de filtro geográfico/jurisdições/licença no projeto; o escopo exato de exclusividade por país/enclave "
            f"deve ser conferido diretamente nas regras de configuração e licenciamento vigentes."
        )
        fala_paises_geo = (
            "respeita os parâmetros configurados por país/enclave e os filtros geográficos e de licenciamento presentes no sistema"
        )
    else:
        texto_paises_geo = (
            "Não foram detectados arquivos em `config/paises/*.json` nem ocorrências diretas de filtro geográfico nesta varredura; "
            "regras regionais ou de exclusividade dependem do que estiver configurado no código ou em contrato."
        )
        fala_paises_geo = (
            "opera conforme as regras regionais e de licenciamento configuradas no projeto"
        )

    ocorrencias_telemed = _to_int(metricas_html.get("ocorrencias_termo_telemedicina_direto", 0))
    ocorrencias_cod_padrao = _to_int(metricas_html.get("referencias_codigos_padroes_telemedicina", 0))

    if ocorrencias_telemed > 0:
        diagnostico_telemed = (
            f"O painel HTML apresenta `{ocorrencias_telemed}` ocorrência(s) direta(s) do termo de telemedicina e "
            f"`{ocorrencias_cod_padrao}` referência(s) a padrões/conformidade/auditoria/escopo internacional; ainda assim, a varredura "
            f"é documental/estrutural — não substitui a validação funcional completa de um fluxo clínico de telemedicina internacional."
        )
    elif ocorrencias_cod_padrao > 0:
        diagnostico_telemed = (
            f"A varredura no HTML encontrou `{ocorrencias_cod_padrao}` ocorrência(s) de padrões, conformidade, auditoria ou escopo "
            f"internacional (`{ocorrencias_telemed}` menção(ões) direta(s) ao termo telemedicina). Portanto, o painel HTML não deve ser "
            f"rotulado automaticamente como um script de telemedicina internacional apenas por esta leitura; ele funciona como interface "
            f"analítica/executiva de abertura com indicadores de conformidade, auditoria e parâmetros internacionais/regionais."
        )
    else:
        diagnostico_telemed = (
            "Não foram encontradas menções diretas a telemedicina nem ocorrências de padrões internacionais no HTML inspecionado; "
            "o painel atua como interface de abertura analítica/executiva do projeto, sem caracterização automática como telemedicina internacional."
        )

    por_que_junto_inovacao = (
        "Integrou-se a leitura do painel HTML e de seus códigos/padrões junto ao eixo de inovação porque o diferencial do projeto não "
        "está apenas na tela de abertura isolada, mas na convergência entre leitura biométrica/tricológica/climática, projeções de "
        "5, 10 e 15 anos, parâmetros por jurisdição/enclave, rastreabilidade/conformidade e visualização estruturada para decisão executiva."
    )

    if alertas_debug == 0 and qtd_html > 0:
        fala_html = "abre em um painel HTML íntegro, sem vestígios de debug detectados na varredura, com visualização estruturada e dossiês analíticos"
    elif qtd_html > 0:
        fala_html = "abre em um painel HTML com visualização estruturada e dossiês analíticos, sujeito à revisão dos alertas apontados na auditoria"
    else:
        fala_html = "conta com estrutura de saída e dossiês analíticos auditados conforme a base atual do projeto"

    md = f"""# ORATÓRIA — THIERRY TECHNOLOGY CONCEPT GLOBAL (THIERRY GLOBAL)
**Gerado em:** `{agora}` | **Raiz:** `{raiz}`

## 1. Fluxo do sistema (Biometria -> Biogêmeos -> Tricologia)
1. **Motor Biométrico:** lê e estrutura os dados faciais e biométricos de entrada e alimenta a sequência analítica.
2. **Motores de Biogêmeos (Bio-Twin / Projeção):** recebem os sinais biométricos e aplicam cálculo matemático e projeções evolutivas nos horizontes de 5, 10 e 15 anos.
3. **Tricologia e Referência Real:** correlaciona densidade do fio, tricologia, clima e desgaste ao valor intangível da imagem ligado ao fator liderança.

## 2. Inovação, neuroplasticidade no motor, configuração por países/geo-filter e acesso local/remoto
- **Por que é inovação:** reúne leitura biométrica, simulação de biogêmeos (bio-twin), tricologia, densidade do fio e correlação climática para projetar desgaste e evolução ao longo de 5, 10 e 15 anos ligados ao valor intangível da imagem e ao fator liderança.
- **Neuroplasticidade no motor:** o componente neuro/adaptativo modelado no motor trata da capacidade de adaptação, reorganização e resposta evolutiva do sistema diante de estímulos e horizontes temporais.
- **Países, enclaves e filtro geográfico:** {texto_paises_geo}
- **Sem internet e com internet:** os motores locais operam no ambiente local quando não há conexão externa contínua, e os módulos remotos/APIs entram quando há consulta externa, clima ou sincronização.

## 3. Última etapa — Painel HTML na abertura (gráficos, integridade, limpeza, valor, classe e leitura de telemedicina/padrões na inovação)
- **Painéis HTML inspecionados:** `{qtd_html}` | **Gráficos/visuais (canvas/svg/plotly/gráficos):** `{qtd_graficos}` | **Scripts/Estilos inline:** `{qtd_scripts}` / `{qtd_estilos}`.
- **Integridade e limpeza do painel HTML:** {status_limpeza}.
- **Valor do programa, classe e por que o painel é diferenciado:** atua na classe B2B analítica/executiva de alto valor intangível (imagem, liderança, projeções de 5, 10 e 15 anos, dossiês e métricas), diferenciando-se por unir leitura biométrica/tricológica/climática e visualização estruturada em vez de telas estáticas comuns.
- **Varredura de telemedicina internacional e códigos/padrões no HTML:** {diagnostico_telemed}
- **Por que isso entra junto no setor de inovação:** {por_que_junto_inovacao}

### A. Motor Biométrico
{_fmt(ev_bio)}

### B. Motores de Biogêmeos (e matemática/projeção)
{_fmt(ev_gemeos)}

### C. Tricologia (densidade do fio, clima, desgaste, liderança e intangível)
{_fmt(ev_trico)}

### D. Neuroplasticidade no Motor
{_fmt(ev_neuro)}

### E. Inovação, Valor Intangível e Liderança
{_fmt(ev_inov)}

### F. Países / Enclaves / Geo Filter e Modo Sem Internet / Com Internet
{_fmt(ev_reg_acesso)}

### G. Última Etapa — Painel HTML na Abertura, Gráficos, Integridade, Valor e Códigos/Padrões
{_fmt(ev_html)}

## 4. Fala de oratória completa — Thierry Technology Concept Global (Thierry Global)
> "O Thierry Technology Concept Global é uma inovação porque começa na leitura biométrica, passa pelos motores de biogêmeos com modelagem neuroadaptativa e chega à tricologia — cruzando densidade do fio, clima e desgaste ao valor intangível da imagem e ao fator liderança em projeções de 5, 10 e 15 anos. Ele roda localmente mesmo sem internet, integra serviços externos quando conectado, {fala_paises_geo} e {fala_html}, auditado conforme a estrutura real do projeto."
"""
    return md, ev_bio, ev_gemeos, ev_trico, ev_neuro, ev_inov, ev_reg_acesso, ev_html, metricas_html, res_geo


def executar() -> int:
    script_atual = Path(__file__).resolve()
    raiz = _resolver_raiz(script_atual)
    todos = _coletar_arquivos(raiz, script_atual)

    md, r1, r2, r3, r4, r5, r6, r7, m_html, r_geo = _montar(raiz, todos)
    caminho_md = raiz / ARQUIVO_SAIDA_MD
    caminho_pdf = raiz / ARQUIVO_SAIDA_PDF
    caminho_md.write_text(md, encoding="utf-8")
    _gerar_pdf_nativo(md, caminho_pdf)

    total_jsons = _to_int(r_geo.get("total_jsons_paises", 0))
    total_geo = _to_int(r_geo.get("ocorrencias_geofilter", 0))
    total_html = _to_int(m_html.get("arquivos_html", 0))
    total_graf = _to_int(m_html.get("blocos_grafico_canvas_svg_plotly", 0))

    barra = chr(9552) * 70
    print(f"\n{WHITE}{barra}{RESET}")
    print(f"{BRIGHT_BLUE}   Thierry_Global_RaioX_1.py — THIERRY TECHNOLOGY CONCEPT GLOBAL{RESET}")
    print(f"{WHITE}   Raiz: {BRIGHT_BLUE}{raiz}{RESET}")
    print(f"{WHITE}{barra}{RESET}")

    _bloco("1. MOTOR BIOMÉTRICO", "OK — VARRIDO", r1[0] if r1 else "Sem match direto")
    _bloco("2. MOTOR BIOGÊMEOS", "OK — VARRIDO", r2[0] if r2 else "Sem match direto")
    _bloco("3. TRICOLOGIA (REFERÊNCIA)", "OK — VARRIDO", r3[0] if r3 else "Sem match direto")
    _bloco("4. NEUROPLASTICIDADE", "OK — VARRIDO", r4[0] if r4 else "Sem match direto")
    _bloco(
        "5. INOVAÇÃO & PAÍSES/GEO",
        "OK — VARRIDO",
        f"JSONs:{total_jsons} | Geo/Lic:{total_geo}",
    )
    _bloco(
        "6. PAINEL HTML ABERTURA",
        "OK — AUDITADO",
        f"HTMLs:{total_html} | Gráficos:{total_graf}",
    )
    _bloco("RELATÓRIO MARKDOWN", "OK — SALVO", str(caminho_md))
    _bloco("RELATÓRIO PDF", "OK — GERADO", str(caminho_pdf))

    print(f"\n{BRIGHT_GREEN}{barra}{RESET}")
    print(f"{BRIGHT_GREEN}   CONTEÚDO GERADO (COPIE E COLE AQUI){RESET}")
    print(f"{BRIGHT_GREEN}{barra}{RESET}\n")
    print(f"{WHITE}{md}{RESET}")
    print(f"{BRIGHT_GREEN}{barra}{RESET}\n")
    return 0


if __name__ == "__main__":
    sys.exit(executar())
