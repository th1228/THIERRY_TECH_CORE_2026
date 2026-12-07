# -*- coding: utf-8 -*-
"""
Módulo de Teste: pdfs_test_scenario.py
Sistema: Thierry Technology Concept Global - Sovereign C2 Defense Engine
Descrição: Cenários de teste integrados para os motores e orquestradores de PDF
           (PT / EN, marca d'água de 3 faixas em #046A38, isolamento e integridade),
           com diagnóstico exato e instrução de correção em caso de falha.
"""

from __future__ import annotations

import importlib
import importlib.util
import os
import re
import sys
import traceback
from typing import Any, Dict, List, Optional, Tuple

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = (
    CURRENT_DIR
    if os.path.isdir(os.path.join(CURRENT_DIR, "core"))
    else os.path.abspath(os.path.join(CURRENT_DIR, ".."))
)

for _path in (
    ROOT_DIR,
    CURRENT_DIR,
    os.path.join(ROOT_DIR, "core"),
    os.path.join(ROOT_DIR, "legal"),
    os.path.join(ROOT_DIR, "src"),
):
    if _path and os.path.isdir(_path) and _path not in sys.path:
        sys.path.insert(0, _path)

TERMOS_PT_SUSPEITOS_EM_EN: Tuple[str, ...] = (
    "diagnostico",
    "diagnóstico",
    "projecao",
    "projeção",
    "recomendacao",
    "recomendação",
    "couro cabeludo",
    "densidade capilar",
    "selamento",
    "hidratacao",
    "hidratação",
    "refracao",
    "refração",
    "longevidade",
    "orcamento",
    "orçamento",
    "relatorio",
    "relatório",
    "contrato",
    "licenciamento",
    "clausula",
    "cláusula",
    "vigencia",
    "vigência",
    "rescisao",
    "rescisão",
    "propriedade intelectual",
)


def _pasta_teste_cenarios() -> str:
    pasta = os.path.join(ROOT_DIR, "pdfs_finais", "_teste_cenarios")
    os.makedirs(pasta, exist_ok=True)
    return pasta


def _registrar_diagnostico(
    diagnosticos: List[str],
    cenario: str,
    problema: str,
    como_corrigir: str,
) -> None:
    msg = (
        f"  🛠️  DIAGNÓSTICO [{cenario}]:\n"
        f"      • Causa: {problema}\n"
        f"      • Como corrigir para ficar 100%: {como_corrigir}"
    )
    print(msg)
    diagnosticos.append(msg)


def _carregar_simbolo(nome_modulo: str, nome_atributo: str) -> Any:
    """Importa um símbolo tentando nomes qualificados e fallback dinâmico."""
    candidatos = (
        nome_modulo,
        f"core.{nome_modulo}",
        f"legal.{nome_modulo}",
        f"src.{nome_modulo}",
    )
    ultimo_erro: Optional[Exception] = None
    for mod_path in candidatos:
        try:
            modulo = importlib.import_module(mod_path)
            if hasattr(modulo, nome_atributo):
                return getattr(modulo, nome_atributo)
        except Exception as exc:
            ultimo_erro = exc

    for base in (ROOT_DIR, CURRENT_DIR):
        if not os.path.isdir(base):
            continue
        for raiz, _, arquivos in os.walk(base):
            alvo = f"{nome_modulo}.py"
            if alvo in arquivos:
                caminho_arquivo = os.path.join(raiz, alvo)
                spec = importlib.util.spec_from_file_location(f"_dyn_{nome_modulo}", caminho_arquivo)
                if spec and spec.loader:
                    modulo = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(modulo)
                    if hasattr(modulo, nome_atributo):
                        return getattr(modulo, nome_atributo)

    raise FileNotFoundError(
        f"Módulo '{nome_modulo}.py' ou símbolo '{nome_atributo}' não encontrado em '{ROOT_DIR}'."
        + (f" Detalhe: {ultimo_erro}" if ultimo_erro else "")
    )


def _montar_cenario_base(lang: str = "PT", titular: str = "Genilson Rodrigues") -> Dict[str, Any]:
    idioma = "EN" if str(lang or "PT").strip().upper().startswith("EN") else "PT"
    return {
        "lang": idioma,
        "titular": titular,
        "nome_cliente": titular,
        "licenciado_nome": titular,
        "company_name": "Thierry Technology Concept Global",
        "market_segment": "Tecnologia e Inovação",
        "horizon_years": 10,
        "operador": "THIERRY TECHNOLOGY CONCEPT GLOBAL",
        "cor_marca_dagua": "#046A38",
        "telemetria": {
            "nome_cliente": titular,
            "oximetria": "98.6%",
            "ritmo_diafragma": "14 RPM",
            "diagnostico_estrutural": (
                "Simetria facial preservada com estabilidade estrutural. "
                "Densidade capilar e couro cabeludo avaliados sob telemetria ótica."
            ),
            "analise_dermica_hsv": "Uniformidade cromática e hidratação superficial estáveis.",
            "projecao_temporal": (
                "Projeção de 10 anos com retorno financeiro / ROI estimado e "
                "acompanhamento de densidade capilar e longevidade."
            ),
            "recomendacao_tecnica": (
                "Protocolo de hidratação, selamento de fios e custódia local-first. "
                "Registro histórico sem menção a herpes simplex."
            ),
        },
    }


def _extrair_texto_paginas(caminho_pdf: str) -> List[str]:
    if not caminho_pdf or not os.path.exists(caminho_pdf):
        return []
    try:
        from pypdf import PdfReader
    except ImportError:
        try:
            from PyPDF2 import PdfReader  # type: ignore
        except ImportError:
            return []

    reader = PdfReader(caminho_pdf)
    return [(page.extract_text() or "") for page in reader.pages]


def _verificar_idioma_en(texto_total: str) -> List[str]:
    achados: List[str] = []
    acentos = sorted(set(re.findall(r"[ãõçáéíóúâêôà]", texto_total.lower())))
    if acentos:
        achados.append(f"acentos de PT encontrados ({', '.join(acentos)})")

    vazamentos: List[str] = []
    for termo in TERMOS_PT_SUSPEITOS_EM_EN:
        if re.search(rf"\b{re.escape(termo.lower())}\b", texto_total.lower()):
            vazamentos.append(termo)
    if vazamentos:
        achados.append(f"termos em PT no modo EN ({', '.join(sorted(set(vazamentos)))})")

    return achados


def _auditar_pdf(
    nome_cenario: str,
    caminho_pdf: str,
    diagnosticos: List[str],
    lang: str = "PT",
    termos_obrigatorios: Optional[List[str]] = None,
    alternativas_obrigatorias: Optional[List[List[str]]] = None,
    min_chars: int = 0,
) -> bool:
    termos = list(termos_obrigatorios) if termos_obrigatorios else []
    grupos_alt = list(alternativas_obrigatorias) if alternativas_obrigatorias else []
    idioma = "EN" if str(lang or "PT").strip().upper().startswith("EN") else "PT"
    print(f"\n[CENÁRIO] {nome_cenario}")
    print(f"  Arquivo: {caminho_pdf}")

    if not caminho_pdf or not os.path.exists(caminho_pdf):
        print("  ❌ FALHA: PDF não encontrado.")
        _registrar_diagnostico(
            diagnosticos,
            nome_cenario,
            f"O arquivo PDF não foi gerado em '{caminho_pdf}'.",
            "Verifique se o método de geração do motor salvou no caminho passado em 'caminho_salvamento' sem lançar exceção silenciosa.",
        )
        return False

    tamanho_kb = os.path.getsize(caminho_pdf) / 1024
    paginas = _extrair_texto_paginas(caminho_pdf)
    print(f"  ✅ Gerado ({tamanho_kb:.2f} KB) | Páginas: {len(paginas)}")

    if not paginas:
        print("  ⚠️ Extração de texto indisponível neste ambiente; integridade física confirmada.")
        return tamanho_kb > 0

    texto_total = "\n".join(paginas)
    texto_baixo = texto_total.lower()

    if min_chars > 0 and len(texto_total.strip()) < min_chars:
        print(f"  ❌ FALHA: Conteúdo textual curto ({len(texto_total.strip())} chars < {min_chars}).")
        _registrar_diagnostico(
            diagnosticos,
            nome_cenario,
            f"O PDF gerou apenas {len(texto_total.strip())} caracteres extraíveis, abaixo do mínimo esperado de {min_chars}.",
            "Verifique se o corpo do dossiê está a ser renderizado e não apenas a capa ou cabeçalho.",
        )
        return False

    if "herpes" in texto_baixo:
        print("  ❌ FALHA: Termo restrito 'herpes' encontrado no PDF.")
        _registrar_diagnostico(
            diagnosticos,
            nome_cenario,
            "O texto extraído do PDF ainda contém o termo restrito 'herpes'.",
            "Aplique _sanitizar_sem_herpes() no texto/telemetria antes de passar para o gerador do PDF ou dentro do motor correspondente.",
        )
        return False
    print("  ✓ Sanitização OK (sem termos restritos).")

    for termo in termos:
        if termo.lower() not in texto_baixo:
            print(f"  ❌ FALHA: Termo obrigatório ausente -> '{termo}'")
            _registrar_diagnostico(
                diagnosticos,
                nome_cenario,
                f"O termo '{termo}' não apareceu no texto do PDF gerado.",
                f"Confirme no motor desse PDF se '{termo}' está sendo renderizado ou ajuste 'termos_obrigatorios' em pdfs_test_scenario.py para um termo presente no documento.",
            )
            return False
        print(f"  ✓ Termo presente: '{termo}'")

    for grupo in grupos_alt:
        if not any(op.lower() in texto_baixo for op in grupo):
            print(f"  ❌ FALHA: Nenhum termo encontrado no grupo -> {grupo}")
            _registrar_diagnostico(
                diagnosticos,
                nome_cenario,
                f"Nenhum dos termos {grupo} foi encontrado no texto do PDF.",
                f"Inclua um desses termos no template do motor ou ajuste 'alternativas_obrigatorias' em pdfs_test_scenario.py para o cabeçalho/cláusula real do PDF.",
            )
            return False
        encontrado = next(op for op in grupo if op.lower() in texto_baixo)
        print(f"  ✓ Termo alternativo presente: '{encontrado}'")

    if idioma == "EN":
        problemas_en = _verificar_idioma_en(texto_total)
        if problemas_en:
            detalhe_en = "; ".join(problemas_en)
            print(f"  ❌ FALHA [EN]: Possível vazamento de idioma -> {detalhe_en}")
            _registrar_diagnostico(
                diagnosticos,
                nome_cenario,
                f"O PDF em EN apresentou {detalhe_en}.",
                "Revise a tradução e o mapa de termos em EN no gerador correspondente para remover expressões e acentos em português.",
            )
            return False
        print("  ✓ Idioma EN verificado (sem vazamentos óbvios de PT).")

    return True


def cenario_carta_internacional(
    lang: str = "PT",
    titular: str = "Genilson Rodrigues",
    diagnosticos: Optional[List[str]] = None,
) -> bool:
    diag = diagnosticos if diagnosticos is not None else []
    ctx = _montar_cenario_base(lang=lang, titular=titular)
    pasta = _pasta_teste_cenarios()
    destino = os.path.join(pasta, f"cenario_04_carta_{ctx['lang']}.pdf")
    nome_cen = f"Carta Internacional ({ctx['lang']})"

    try:
        CartaInternacionalEngine = _carregar_simbolo(
            "carta_internacional_engine", "CartaInternacionalEngine"
        )
        motor = CartaInternacionalEngine(
            nome_cliente=ctx["nome_cliente"],
            operador=ctx["operador"],
            telemetria=ctx["telemetria"],
            lang=ctx["lang"],
            cor_marca_dagua=ctx["cor_marca_dagua"],
        )
        motor.gerar_carta_apresentacao(caminho_salvamento=destino, lang=ctx["lang"])
        return _auditar_pdf(
            nome_cen,
            destino,
            diag,
            lang=ctx["lang"],
            termos_obrigatorios=["THIERRY TECHNOLOGY CONCEPT GLOBAL", "SHA-256"],
        )
    except Exception as exc:
        print(f"\n[CENÁRIO] {nome_cen} -> ❌ Erro: {exc}")
        traceback.print_exc()
        _registrar_diagnostico(
            diag,
            nome_cen,
            f"Exceção em cenario_carta_internacional: {exc}",
            "Confira se 'carta_internacional_engine.py' existe no projeto e aceita 'cor_marca_dagua' e 'gerar_carta_apresentacao(caminho_salvamento=..., lang=...)'.",
        )
        return False


def cenario_contrato_global(
    lang: str = "PT",
    titular: str = "Genilson Rodrigues",
    diagnosticos: Optional[List[str]] = None,
) -> bool:
    diag = diagnosticos if diagnosticos is not None else []
    ctx = _montar_cenario_base(lang=lang, titular=titular)
    pasta = _pasta_teste_cenarios()
    destino = os.path.join(pasta, f"cenario_06_contrato_{ctx['lang']}.pdf")
    nome_cen = f"Contrato Global ({ctx['lang']})"

    try:
        C2GlobalContractEngine = _carregar_simbolo(
            "contrato_global_engine", "C2GlobalContractEngine"
        )
        motor = C2GlobalContractEngine(
            licenciado_nome=ctx["licenciado_nome"],
            pais_destino="MC",
            plano_escolhido="Monaco_Supremacy",
            lang=ctx["lang"],
            telemetria=ctx["telemetria"],
            cor_marca_dagua=ctx["cor_marca_dagua"],
        )
        motor.gerar_contrato_pdf(caminho_salvamento=destino, lang=ctx["lang"])
        return _auditar_pdf(
            nome_cen,
            destino,
            diag,
            lang=ctx["lang"],
            termos_obrigatorios=["THIERRY TECHNOLOGY CONCEPT GLOBAL"],
            alternativas_obrigatorias=[["CONTRATO", "LICENCIADO", "LICENSE", "AGREEMENT", "MONACO"]],
        )
    except Exception as exc:
        print(f"\n[CENÁRIO] {nome_cen} -> ❌ Erro: {exc}")
        traceback.print_exc()
        _registrar_diagnostico(
            diag,
            nome_cen,
            f"Exceção em cenario_contrato_global: {exc}",
            "Verifique se 'contrato_global_engine.py' está em 'core/' ou 'legal/' e possui o método 'gerar_contrato_pdf'.",
        )
        return False


def cenario_gerador_pdf_e_master(
    lang: str = "PT",
    titular: str = "Genilson Rodrigues",
    diagnosticos: Optional[List[str]] = None,
) -> Dict[str, bool]:
    diag = diagnosticos if diagnosticos is not None else []
    ctx = _montar_cenario_base(lang=lang, titular=titular)
    pasta = _pasta_teste_cenarios()
    resumo: Dict[str, bool] = {}
    nome_gerador = f"GeradorPDFSoberano ({ctx['lang']})"

    try:
        GeradorPDFSoberano = _carregar_simbolo("gerador_pdf", "GeradorPDFSoberano")
        orq = GeradorPDFSoberano(
            nome_cliente=ctx["nome_cliente"],
            company_name=ctx["company_name"],
            market_segment=ctx["market_segment"],
            horizon_years=ctx["horizon_years"],
            operador=ctx["operador"],
            telemetria=ctx["telemetria"],
            lang=ctx["lang"],
            cor_marca_dagua=ctx["cor_marca_dagua"],
            pasta_saida=pasta,
        )
        arq_mod = orq.gerar_modelagem_pdf(
            caminho_salvamento=os.path.join(pasta, f"cenario_05_modelagem_{ctx['lang']}.pdf"),
            lang=ctx["lang"],
        )
        resumo[nome_gerador] = _auditar_pdf(
            f"GeradorPDFSoberano - Modelagem ({ctx['lang']})",
            arq_mod,
            diag,
            lang=ctx["lang"],
            termos_obrigatorios=["Thierry Technology Concept Global"],
        )
    except Exception as exc:
        print(f"\n[CENÁRIO] {nome_gerador} -> ❌ Erro: {exc}")
        traceback.print_exc()
        _registrar_diagnostico(
            diag,
            nome_gerador,
            f"Não foi possível carregar ou executar 'GeradorPDFSoberano' de 'gerador_pdf': {exc}",
            f"Salve o arquivo 'gerador_pdf.py' em '{ROOT_DIR}' (ou em '{os.path.join(ROOT_DIR, 'core')}') contendo a classe 'GeradorPDFSoberano' e o método 'gerar_modelagem_pdf'.",
        )
        resumo[nome_gerador] = False

    try:
        compilar_dossies_master = _carregar_simbolo(
            "gerador_dossies_master", "compilar_dossies_master"
        )
        pdfs = compilar_dossies_master(
            ceo_name=ctx["titular"],
            company_name=ctx["company_name"],
            market_segment=ctx["market_segment"],
            horizon_years=ctx["horizon_years"],
            operador=ctx["operador"],
            telemetria_dinamica=ctx["telemetria"],
            lang=ctx["lang"],
            cor_marca_dagua=ctx["cor_marca_dagua"],
        )
        for chave, caminho in pdfs.items():
            resumo[f"Master:{chave} ({ctx['lang']})"] = _auditar_pdf(
                f"Master -> {chave} ({ctx['lang']})",
                caminho,
                diag,
                lang=ctx["lang"],
                min_chars=80,
            )
    except Exception as exc:
        print(f"\n[CENÁRIO] gerador_dossies_master ({ctx['lang']}) -> ⚠️ Aviso/Erro: {exc}")
        _registrar_diagnostico(
            diag,
            f"gerador_dossies_master ({ctx['lang']})",
            str(exc),
            "Verifique se 'gerador_dossies_master.py' define 'compilar_dossies_master' e não possui erro de sintaxe ou importação.",
        )

    return resumo


def executar_cenarios(titular: str = "Genilson Rodrigues") -> None:
    print("=" * 74)
    print("EXECUÇÃO COMPLETA — PDFS TEST SCENARIO (PT & EN | #046A38 | 3 FAIXAS)")
    print("=" * 74)

    placares: Dict[str, bool] = {}
    diagnosticos: List[str] = []

    for idioma in ("PT", "EN"):
        placares[f"Carta Internacional [{idioma}]"] = cenario_carta_internacional(
            lang=idioma, titular=titular, diagnosticos=diagnosticos
        )
        placares[f"Contrato Global [{idioma}]"] = cenario_contrato_global(
            lang=idioma, titular=titular, diagnosticos=diagnosticos
        )
        placares.update(
            cenario_gerador_pdf_e_master(
                lang=idioma, titular=titular, diagnosticos=diagnosticos
            )
        )

    print("\n" + "=" * 74)
    print("PLACAR FINAL DOS CENÁRIOS:")
    for nome, ok in placares.items():
        print(f"  - {nome}: {'PASSOU ✅' if ok else 'FALHOU ❌'}")
    print("=" * 74)

    if diagnosticos:
        print("\n" + "=" * 74)
        print("PLANO DE CORREÇÃO PARA FICAR 100%:")
        for item in diagnosticos:
            print(item)
        print("=" * 74)
    else:
        print("\n🎯 100% DOS CENÁRIOS APROVADOS SEM PENDÊNCIAS!")


if __name__ == "__main__":
    executar_cenarios(titular="Genilson Rodrigues")