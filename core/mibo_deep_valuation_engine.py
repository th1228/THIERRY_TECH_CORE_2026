# -*- coding: utf-8 -*-
"""
===========================================================================
THIERRY TECHNOLOGY CONCEPT GLOBAL © 2026 | ALL RIGHTS RESERVED
MIBO SOVEREIGN INTELLIGENCE FRAMEWORK - meebo_deep_valuation_engine.py
ESCOPO: INOVAÇÃO, AUDITORIA TÉCNICA, PIB POR PRAÇA & PRECIFICAÇÃO
===========================================================================
"""

import fnmatch
import hashlib
import importlib.util
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

VERDE = "\033[92m"
AMARELO = "\033[93m"
CIANO = "\033[96m"
BRANCO = "\033[97m"
CINZA = "\033[90m"
NEGRITO = "\033[1m"
RESET = "\033[0m"

PASTAS_IGNORADAS = {
    ".venv",
    "venv",
    "env",
    "__pycache__",
    ".git",
    ".idea",
    ".vscode",
    "node_modules",
    "testes_temp",
    "sandbox_temp",
    "build",
    "dist",
    "auditoria_avalista",
}

PADROES_IGNORADOS = (
    "_snapshot*",
    "_cofre_recuperacao*",
    "_simulacao_cenario*",
    "_backup*",
    "tempCodeRunnerFile*",
    "th.prn",
    "*.tmp",
)

EXTENSOES_TEXTO = {
    ".py",
    ".html",
    ".htm",
    ".js",
    ".css",
    ".json",
    ".md",
    ".txt",
}

EXTENSOES_IGNORADAS = {
    ".png",
    ".jpg",
    ".jpeg",
    ".webp",
    ".gif",
    ".ico",
    ".pdf",
    ".mp4",
    ".mp3",
    ".exe",
    ".dll",
    ".bin",
    ".zip",
    ".log",
}

# Tabela explícita das 17 praças / enclaves (EUR para zona do euro / enclaves europeus, USD para demais)
# PIB per capita de referência (USD) usado como índice de ponderação contratual sobre base de US$ 50.000
PRACAS_PIB_REFERENCIA = [
    {"codigo": "MC", "praca": "Mônaco", "moeda": "EUR", "pib_per_capita_usd": 240000.0},
    {"codigo": "LU", "praca": "Luxemburgo", "moeda": "EUR", "pib_per_capita_usd": 135000.0},
    {"codigo": "CH", "praca": "Suíça (Zurique / Genebra)", "moeda": "USD", "pib_per_capita_usd": 100000.0},
    {"codigo": "NO", "praca": "Noruega", "moeda": "USD", "pib_per_capita_usd": 88000.0},
    {"codigo": "SG", "praca": "Singapura", "moeda": "USD", "pib_per_capita_usd": 88000.0},
    {"codigo": "US", "praca": "Estados Unidos (NY / NJ)", "moeda": "USD", "pib_per_capita_usd": 85000.0},
    {"codigo": "QA", "praca": "Catar (Doha)", "moeda": "USD", "pib_per_capita_usd": 80000.0},
    {"codigo": "HK", "praca": "Hong Kong", "moeda": "USD", "pib_per_capita_usd": 54000.0},
    {"codigo": "AE", "praca": "Emirados Árabes (Dubai)", "moeda": "USD", "pib_per_capita_usd": 53000.0},
    {"codigo": "DE", "praca": "Alemanha (Frankfurt)", "moeda": "EUR", "pib_per_capita_usd": 54000.0},
    {"codigo": "UK", "praca": "Reino Unido (Londres)", "moeda": "USD", "pib_per_capita_usd": 51000.0},
    {"codigo": "AU", "praca": "Austrália (Sydney)", "moeda": "USD", "pib_per_capita_usd": 65000.0},
    {"codigo": "EU", "praca": "União Europeia (Hub Euro)", "moeda": "EUR", "pib_per_capita_usd": 44000.0},
    {"codigo": "FR", "praca": "França (Paris)", "moeda": "EUR", "pib_per_capita_usd": 46000.0},
    {"codigo": "KR", "praca": "Coreia do Sul (Seul)", "moeda": "USD", "pib_per_capita_usd": 36000.0},
    {"codigo": "JP", "praca": "Japão (Tóquio)", "moeda": "USD", "pib_per_capita_usd": 34000.0},
    {"codigo": "BR", "praca": "Brasil (São Paulo)", "moeda": "USD", "pib_per_capita_usd": 11000.0},
]

CRITERIOS_INOVACAO = {
    "licenciamento_escassez_geofence": {
        "titulo": "Licenciamento Soberano, Escassez (10 Vagas) & Geofence (100 km)",
        "peso": 1.25,
        "padroes": [
            r"\blimite_total_vagas_mundo\b",
            r"\braio_exclusividade_km\b",
            r"\bhaversine\b",
            r"\barea_selada\b",
            r"\bnos_por_licenca\b",
        ],
    },
    "seguranca_criptografia_integridade": {
        "titulo": "Segurança, Integridade Criptográfica & Zero-Trust",
        "peso": 1.20,
        "padroes": [
            r"\bsha256\b",
            r"\bfernet\b",
            r"\bcrypto\b",
            r"\bintegridade\b",
            r"\bkill_switch\b",
        ],
    },
    "biometria_visagismo_3d": {
        "titulo": "Biometria, Malha 3D & Visagismo Computacional",
        "peso": 1.25,
        "padroes": [
            r"\b100[.,]380\b",
            r"\bmediapipe\b",
            r"\bb-spline\b",
            r"\bvisagismo\b",
            r"\bbiometr\w*\b",
        ],
    },
    "telemetria_tricologia_clinica": {
        "titulo": "Telemetria Optical/rPPG & Tricologia Avançada",
        "peso": 1.15,
        "padroes": [
            r"\brppg\b",
            r"\btricolog\w*\b",
            r"\boximetr\w*\b",
            r"\bfadiga\b",
            r"\bhidratac\w*\b",
        ],
    },
    "dossies_automacao_cobranca": {
        "titulo": "Geração de Dossiês/Contratos & Gateway de Cobrança",
        "peso": 1.15,
        "padroes": [
            r"\bstripe\b",
            r"\breportlab\b",
            r"\bdossie\w*\b",
            r"\bcontrato\w*\b",
            r"\bvaluation\b",
        ],
    },
}


def deve_ignorar_caminho(caminho: Path, raiz: Path) -> bool:
    try:
        rel_parts = caminho.relative_to(raiz).parts
    except ValueError:
        rel_parts = caminho.parts

    for parte in rel_parts:
        if parte in PASTAS_IGNORADAS:
            return True
        if any(fnmatch.fnmatch(parte.lower(), pat.lower()) for pat in PADROES_IGNORADOS):
            return True

    if fnmatch.fnmatch(caminho.name.lower(), "th.prn"):
        return True

    return False


def _carregar_modulo_por_caminho(nome_modulo: str, caminho_arquivo: Path):
    if not caminho_arquivo.exists() or not caminho_arquivo.is_file():
        return None
    spec = importlib.util.spec_from_file_location(nome_modulo, caminho_arquivo)
    if not spec or not spec.loader:
        return None
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def _localizar_raiz_projeto(inicio: Path) -> Path:
    candidatos = [inicio, inicio.parent, Path.cwd()]
    for cand in candidatos:
        if (cand / "config_pagamentos.py").exists() or (cand / "legal" / "licenca.py").exists():
            return cand
    return inicio


def carregar_parametros_comerciais(raiz: Path | None = None) -> dict:
    """
    Busca valores e regras de licenciamento em config_pagamentos.py e legal/licenca.py,
    mantendo uma base estável e unificada caso algum módulo ou chave não exista.
    """
    base = _localizar_raiz_projeto(raiz or Path(__file__).resolve().parent)
    if str(base) not in sys.path:
        sys.path.insert(0, str(base))

    params = {
        "vagas_globais": 10,
        "nos_por_vaga": 1,
        "raio_exclusividade_km": 100,
        "vigencia_meses": 12,
        "valor_unitario_usd": 1_000_000.00,
        "valor_unitario_eur": 999_999.00,
        "valor_unitario_brl": 999_999.00,
        "pib_base_referencia_usd": 50_000.00,
        "taxa_hora_usd": 250.00,
        "horas_minimas": 1200,
        "linhas_por_hora": 35,
        "taxa_brl_usd": 5.62,
        "taxa_eur_usd": 0.92,
        "multiplicador_base_inovacao": 1.50,
        "origem_config": "padrao_estavel",
        "_calcular_preco_praca": None,
        "_pracas_config": None,
    }

    mod_pagamentos = _carregar_modulo_por_caminho(
        "config_pagamentos_remoto",
        base / "config_pagamentos.py",
    )
    if mod_pagamentos is not None:
        params["origem_config"] = "config_pagamentos.py"
        if isinstance(getattr(mod_pagamentos, "PIB_BASE_REFERENCIA_USD", None), (int, float)):
            params["pib_base_referencia_usd"] = float(mod_pagamentos.PIB_BASE_REFERENCIA_USD)
        if callable(getattr(mod_pagamentos, "calcular_preco_praca", None)):
            params["_calcular_preco_praca"] = mod_pagamentos.calcular_preco_praca
        if isinstance(getattr(mod_pagamentos, "PRACAS_17_CONFIG", None), dict):
            params["_pracas_config"] = mod_pagamentos.PRACAS_17_CONFIG

        produtos = getattr(mod_pagamentos, "STRIPE_PRODUCTS", {})
        if isinstance(produtos, dict):
            usd_prod = produtos.get("LICENCA_GLOBAL_USD") or produtos.get("LICENCA_MONACO_USD")
            eur_prod = produtos.get("LICENCA_GLOBAL_EUR") or produtos.get("LICENCA_MONACO_EUR")
            if isinstance(usd_prod, dict) and isinstance(usd_prod.get("price"), (int, float)):
                params["valor_unitario_usd"] = float(usd_prod["price"])
            if isinstance(eur_prod, dict) and isinstance(eur_prod.get("price"), (int, float)):
                params["valor_unitario_eur"] = float(eur_prod["price"])

    caminhos_licenca = [
        base / "legal" / "licenca.py",
        base / "licenca.py",
        base / "licencas.py",
    ]
    mod_licenca = None
    for cand in caminhos_licenca:
        mod_licenca = _carregar_modulo_por_caminho("legal_licenca_remoto", cand)
        if mod_licenca is not None:
            break

    if mod_licenca is not None:
        params["origem_config"] = (
            "config_pagamentos.py + legal/licenca.py"
            if mod_pagamentos is not None
            else "legal/licenca.py"
        )
        conf = getattr(mod_licenca, "CONFIGURACAO", {})
        tiers = conf.get("GLOBAL_SOVEREIGN_TIERS", {}) if isinstance(conf, dict) else {}
        br_conf = conf.get("BR_COMERCIAL", {}) if isinstance(conf, dict) else {}

        if isinstance(tiers.get("limite_total_vagas_mundo"), int):
            params["vagas_globais"] = tiers["limite_total_vagas_mundo"]
        if isinstance(tiers.get("nos_por_licenca"), int):
            params["nos_por_vaga"] = tiers["nos_por_licenca"]
        if isinstance(tiers.get("raio_exclusividade_km"), (int, float)):
            params["raio_exclusividade_km"] = tiers["raio_exclusividade_km"]
        if isinstance(tiers.get("valor_base_unitario_usd"), (int, float)):
            params["valor_unitario_usd"] = float(tiers["valor_base_unitario_usd"])
        if isinstance(tiers.get("valor_base_unitario_eur"), (int, float)):
            params["valor_unitario_eur"] = float(tiers["valor_base_unitario_eur"])

        planos_br = br_conf.get("planos", {}) if isinstance(br_conf, dict) else {}
        for plano in planos_br.values():
            if isinstance(plano, dict) and isinstance(plano.get("valor"), (int, float)):
                params["valor_unitario_brl"] = float(plano["valor"])
                break

    return params


def calcular_tabela_17_pracas(params: dict) -> list[dict]:
    """
    Gera a tabela explícita das 17 praças com fator de PIB e valor na moeda da praça (EUR ou USD),
    utilizando calcular_preco_praca quando disponível para manter consistência com o pagamento.
    """
    base_pib = max(1.0, float(params["pib_base_referencia_usd"]))
    taxa_eur_usd = max(0.0001, float(params["taxa_eur_usd"]))
    calc_externo = params.get("_calcular_preco_praca")
    pracas_ext = params.get("_pracas_config") or {}
    tabela = []

    for item in PRACAS_PIB_REFERENCIA:
        codigo = item["codigo"]
        info_ext = pracas_ext.get(codigo) if isinstance(pracas_ext, dict) else None
        praca_nome = (info_ext or {}).get("praca", item["praca"])
        moeda = str((info_ext or {}).get("moeda", item["moeda"])).upper()
        pib_usd = float((info_ext or {}).get("pib_per_capita_usd", item["pib_per_capita_usd"]))
        fator_pib = round(max(1.0, pib_usd / base_pib), 2)

        cotacao_externa = None
        if callable(calc_externo):
            try:
                res = calc_externo(codigo, 1)
                if isinstance(res, dict) and res.get("status") == "sucesso":
                    cotacao_externa = res
            except Exception:
                cotacao_externa = None

        if cotacao_externa is not None:
            fator_pib = float(cotacao_externa.get("fator_pib", fator_pib))
            valor_ajustado_moeda = round(float(cotacao_externa["valor_unitario"]), 2)
        else:
            valor_base_moeda = (
                float(params["valor_unitario_eur"])
                if moeda == "EUR"
                else float(params["valor_unitario_usd"])
            )
            valor_ajustado_moeda = round(valor_base_moeda * fator_pib, 2)

        equivalente_usd = (
            round(valor_ajustado_moeda / taxa_eur_usd, 2)
            if moeda == "EUR"
            else valor_ajustado_moeda
        )

        tabela.append({
            "codigo": codigo,
            "praca": praca_nome,
            "moeda": moeda,
            "pib_per_capita_usd": pib_usd,
            "fator_pib": fator_pib,
            "valor_ajustado_moeda": valor_ajustado_moeda,
            "equivalente_usd": equivalente_usd,
            "cotacao_estimada": moeda == "EUR",
        })

    return tabela


def auditar_projeto_e_inovacao(raiz: Path, params: dict) -> dict:
    total_arquivos = 0
    total_py = 0
    total_html = 0
    total_linhas_codigo = 0
    ocorrencias_por_criterio = {chave: 0 for chave in CRITERIOS_INOVACAO}

    for caminho in sorted(raiz.rglob("*")):
        if deve_ignorar_caminho(caminho, raiz):
            continue
        if not caminho.is_file():
            continue

        ext = caminho.suffix.lower()
        if ext in EXTENSOES_IGNORADAS:
            continue

        total_arquivos += 1
        if ext == ".py":
            total_py += 1
        elif ext in {".html", ".htm"}:
            total_html += 1

        if ext not in EXTENSOES_TEXTO:
            continue

        try:
            conteudo = caminho.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue

        linhas = conteudo.splitlines()
        linhas_uteis = [
            ln for ln in linhas
            if ln.strip() and not ln.strip().startswith("#")
        ]
        total_linhas_codigo += len(linhas_uteis)

        for chave, spec in CRITERIOS_INOVACAO.items():
            hits_arquivo = 0
            for padrao in spec["padroes"]:
                matches = re.findall(padrao, conteudo, flags=re.IGNORECASE)
                if matches:
                    hits_arquivo += len(matches)
            if hits_arquivo > 0:
                ocorrencias_por_criterio[chave] += hits_arquivo

    criterios_validados = []
    peso_total_possivel = sum(s["peso"] for s in CRITERIOS_INOVACAO.values())
    peso_atingido = 0.0

    for chave, spec in CRITERIOS_INOVACAO.items():
        qtd_hits = ocorrencias_por_criterio[chave]
        evidenciado = qtd_hits >= 2
        if evidenciado:
            peso_atingido += spec["peso"]
        criterios_validados.append({
            "chave": chave,
            "titulo": spec["titulo"],
            "peso": spec["peso"],
            "evidencias": qtd_hits,
            "validado": evidenciado,
        })

    indice_inovacao_pct = round((peso_atingido / peso_total_possivel) * 100, 1) if peso_total_possivel else 0.0
    multiplicador_inovacao = round(
        params["multiplicador_base_inovacao"] + (peso_atingido * 0.45),
        2,
    )

    horas_engenharia = max(
        params["horas_minimas"],
        int(total_linhas_codigo / max(1, params["linhas_por_hora"])),
    )

    vagas = max(1, int(params["vagas_globais"]))
    total_base_10_vagas_usd = round(vagas * float(params["valor_unitario_usd"]), 2)
    total_base_10_vagas_eur = round(vagas * float(params["valor_unitario_eur"]), 2)
    total_base_10_vagas_brl = round(vagas * float(params["valor_unitario_brl"]), 2)

    custo_base_engenharia_usd = round(horas_engenharia * float(params["taxa_hora_usd"]), 2)
    valuation_inovacao_usd = round(custo_base_engenharia_usd * multiplicador_inovacao, 2)
    valuation_inovacao_brl = round(valuation_inovacao_usd * float(params["taxa_brl_usd"]), 2)
    valuation_inovacao_eur = round(valuation_inovacao_usd * float(params["taxa_eur_usd"]), 2)

    consolidado_ponderado_usd = round((valuation_inovacao_usd * 0.60) + (total_base_10_vagas_usd * 0.40), 2)
    consolidado_ponderado_brl = round(consolidado_ponderado_usd * float(params["taxa_brl_usd"]), 2)
    consolidado_ponderado_eur = round(consolidado_ponderado_usd * float(params["taxa_eur_usd"]), 2)

    tabela_pracas = calcular_tabela_17_pracas(params)

    regra_licenciamento = {
        "vagas_globais": vagas,
        "nos_por_vaga": params["nos_por_vaga"],
        "raio_exclusividade_km": params["raio_exclusividade_km"],
        "vigencia_meses": params["vigencia_meses"],
        "origem_config": params["origem_config"],
        "no_desconta_vaga_extra": False,
        "mantem_valor_unitario_ajustado_praca_pib": True,
        "consolidado_e_caixa_fechado": False,
        "conversao_cambial_indicativa": True,
        "resumo_explicito": (
            f"1 licença = 1 vaga (das {vagas} no mundo) = {params['nos_por_vaga']} nó. "
            f"Ativar o nó não desconta vaga extra das {vagas}. "
            f"Cada nova licença mantém o valor unitário ajustado pela praça/PIB (EUR ou USD)."
        ),
    }

    leituras_separadas = {
        "valor_1_licenca_vaga_na_praca": {
            "descricao": "Preço de 1 licença/vaga ajustado por praça/PIB (EUR ou USD; base referência exibida abaixo)",
            "base_referencia_usd": params["valor_unitario_usd"],
            "base_referencia_eur": params["valor_unitario_eur"],
            "base_referencia_brl": params["valor_unitario_brl"],
        },
        "total_base_10_vagas": {
            "descricao": "Soma de referência das 10 vagas globais na base unitária (não é preço de 1 licença única)",
            "usd": total_base_10_vagas_usd,
            "eur": total_base_10_vagas_eur,
            "brl": total_base_10_vagas_brl,
        },
        "valuation_por_inovacao": {
            "descricao": "Parcela de valuation atribuída à engenharia e inovação auditada no código",
            "usd": valuation_inovacao_usd,
            "eur": valuation_inovacao_eur,
            "brl": valuation_inovacao_brl,
        },
        "consolidado_ponderado": {
            "descricao": "Leitura analítica ponderada (60% inovação + 40% base das 10 vagas) — conversão cambial indicativa, não é caixa fechado",
            "usd": consolidado_ponderado_usd,
            "eur": consolidado_ponderado_eur,
            "brl": consolidado_ponderado_brl,
        },
    }

    return {
        "timestamp": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
        "raiz": str(raiz),
        "origem_config": params["origem_config"],
        "total_arquivos": total_arquivos,
        "total_py": total_py,
        "total_html": total_html,
        "total_linhas_codigo": total_linhas_codigo,
        "horas_engenharia": horas_engenharia,
        "indice_inovacao_pct": indice_inovacao_pct,
        "multiplicador_inovacao": multiplicador_inovacao,
        "criterios_validados": criterios_validados,
        "tabela_pracas": tabela_pracas,
        "regra_licenciamento": regra_licenciamento,
        "leituras_separadas": leituras_separadas,
        "custo_base_engenharia_usd": custo_base_engenharia_usd,
        "total_base_10_vagas_usd": total_base_10_vagas_usd,
        "total_base_10_vagas_eur": total_base_10_vagas_eur,
        "total_base_10_vagas_brl": total_base_10_vagas_brl,
        "valuation_inovacao_usd": valuation_inovacao_usd,
        "valuation_inovacao_brl": valuation_inovacao_brl,
        "valuation_inovacao_eur": valuation_inovacao_eur,
        "consolidado_ponderado_usd": consolidado_ponderado_usd,
        "consolidado_ponderado_brl": consolidado_ponderado_brl,
        "consolidado_ponderado_eur": consolidado_ponderado_eur,
    }


def imprimir_tabela_pracas(tabela_pracas: list[dict]) -> None:
    print(f"\n{AMARELO}{NEGRITO}[ TABELA // 17 PRAÇAS POR PIB (EUR / USD) — BASE 10 VAGAS | 1 NÓ | 100 KM ]{RESET}")
    print(
        f"{CINZA}{'CÓD':<4} | {'PRAÇA / ENCLAVE':<27} | {'MOEDA':<5} | {'PIB PC (USD)':<12} | "
        f"{'FATOR':<6} | {'VALOR 1 LIC./PRAÇA':<18} | {'EQ. USD (REF.)':<15}{RESET}"
    )
    print(CINZA + "-" * 100 + RESET)

    for row in tabela_pracas:
        simbolo = "€" if row["moeda"] == "EUR" else "US$"
        valor_fmt = f"{simbolo} {row['valor_ajustado_moeda']:,.2f}"
        eq_usd_fmt = f"US$ {row['equivalente_usd']:,.2f}"
        pib_fmt = f"US$ {row['pib_per_capita_usd']:,.0f}"
        fator_fmt = f"{row['fator_pib']:.2f}x"
        print(
            f"{BRANCO}{row['codigo']:<4} | {row['praca']:<27} | {CIANO}{row['moeda']:<5}{RESET} | "
            f"{pib_fmt:<12} | {AMARELO}{fator_fmt:<6}{RESET} | {VERDE}{valor_fmt:<18}{RESET} | "
            f"{eq_usd_fmt:<15}"
        )


def executar_meebo_deep_valuation(salvar_laudo: bool = True) -> dict:
    os.system("cls" if os.name == "nt" else "clear")
    raiz = _localizar_raiz_projeto(Path(__file__).resolve().parent)
    params = carregar_parametros_comerciais(raiz)
    dados = auditar_projeto_e_inovacao(raiz, params)

    largura = 100
    borda_dupla = "=" * largura
    borda_simples = "-" * largura

    print(VERDE + borda_dupla + RESET)
    print(AMARELO + NEGRITO + "   MEEBO DEEP VALUATION ENGINE • INOVAÇÃO, PIB (17 PRAÇAS) & PRECIFICAÇÃO" + RESET)
    print(CIANO + NEGRITO + "   THIERRY TECHNOLOGY CONCEPT GLOBAL • MIBO SOVEREIGN FRAMEWORK" + RESET)
    print(CINZA + f"   AUDITORIA EM {dados['timestamp']} | FONTE: {dados['origem_config']} | BASE LIMPA" + RESET)
    print(VERDE + borda_dupla + RESET)

    print(f"\n{AMARELO}{NEGRITO}[ 01 // EVIDÊNCIAS REAIS DO PROJETO ]{RESET}")
    print(f"  • Arquivos Auditados:     {CIANO}{dados['total_arquivos']}{RESET} ({dados['total_py']} .py | {dados['total_html']} .html)")
    print(f"  • Linhas Úteis (Code):    {CIANO}{dados['total_linhas_codigo']:,}{RESET} linhas (sem comentários/vazias)")
    print(f"  • Horas de Engenharia:    {CIANO}{dados['horas_engenharia']:,} h{RESET}  |  Taxa Ref.: US$ {params['taxa_hora_usd']:,.2f}/h")
    print(f"  • Custo Base Estimado:    {VERDE}US$ {dados['custo_base_engenharia_usd']:,.2f}{RESET}")

    print(f"\n{AMARELO}{NEGRITO}[ 02 // PILARES DE INOVAÇÃO VERIFICADOS NO CÓDIGO ]{RESET}")
    for item in dados["criterios_validados"]:
        status = f"{VERDE}[OK]{RESET}" if item["validado"] else f"{CINZA}[--]{RESET}"
        print(
            f"  {status} {BRANCO}{item['titulo']}{RESET} "
            f"{CINZA}(peso {item['peso']:.2f} | {item['evidencias']} evidências){RESET}"
        )
    print(
        f"  {CIANO}• Índice de Inovação Evidenciada:{RESET} {AMARELO}{NEGRITO}{dados['indice_inovacao_pct']}%{RESET} "
        f"| {CIANO}Multiplicador de Inovação:{RESET} {VERDE}{NEGRITO}{dados['multiplicador_inovacao']:.2f}x{RESET}"
    )

    imprimir_tabela_pracas(dados["tabela_pracas"])

    print(f"\n{VERDE}{borda_simples}{RESET}")
    print(f"{AMARELO}{NEGRITO}[ 03 // RESUMO DE LICENÇAS, LEITURA DE VALORES & VALUATION DE INOVAÇÃO ]{RESET}")
    print(
        f"  • Regra Global:           {AMARELO}{params['vagas_globais']} vagas globais{RESET} | "
        f"{params['nos_por_vaga']} nó/vaga | Raio {params['raio_exclusividade_km']} km | "
        f"Vigência {params['vigencia_meses']} meses"
    )
    print(
        f"  • Equivalência (1=1=1):  {BRANCO}1 licença = 1 vaga (das {params['vagas_globais']} no mundo) = "
        f"{params['nos_por_vaga']} nó{RESET} {CINZA}(ativar o nó NÃO desconta vaga extra){RESET}"
    )
    print(
        f"  • Regra p/ Nova Licença:  {BRANCO}Cada nova licença mantém o valor unitário ajustado pela praça/PIB "
        f"(EUR ou USD){RESET}"
    )
    print(
        f"  • Nota Cambial:           {CINZA}Valores convertidos em EUR/BRL são indicativos de referência "
        f"(taxa ref. EUR/USD={params['taxa_eur_usd']} | BRL/USD={params['taxa_brl_usd']}){RESET}"
    )
    print(f"\n  {CIANO}{NEGRITO}Leituras separadas (não confundir preço de 1 licença, soma das 10 vagas e métrica ponderada):{RESET}")
    print(
        f"    1) 1 Licença/Vaga (Praça):  Ajustada por praça/PIB na tabela acima (EUR/USD)  "
        f"{CINZA}[Base Ref.: US$ {params['valor_unitario_usd']:,.2f} | € {params['valor_unitario_eur']:,.2f} | "
        f"R$ {params['valor_unitario_brl']:,.2f}]{RESET}"
    )
    print(
        f"    2) Total Base (10 Vagas):   {AMARELO}{NEGRITO}US$ {dados['total_base_10_vagas_usd']:,.2f}{RESET}  "
        f"|  € {dados['total_base_10_vagas_eur']:,.2f}  |  R$ {dados['total_base_10_vagas_brl']:,.2f}  "
        f"{CINZA}(soma de referência das 10 vagas){RESET}"
    )
    print(
        f"    3) Valuation por Inovação:  {CIANO}{NEGRITO}US$ {dados['valuation_inovacao_usd']:,.2f}{RESET}  "
        f"|  € {dados['valuation_inovacao_eur']:,.2f}  |  R$ {dados['valuation_inovacao_brl']:,.2f}"
    )
    print(
        f"    4) Consolidado Ponderado:   {VERDE}{NEGRITO}US$ {dados['consolidado_ponderado_usd']:,.2f}{RESET}  "
        f"|  € {dados['consolidado_ponderado_eur']:,.2f}  |  R$ {dados['consolidado_ponderado_brl']:,.2f}  "
        f"{CINZA}(leitura analítica ponderada — não é caixa fechado nem preço de licença única){RESET}"
    )
    print(VERDE + borda_dupla + RESET + "\n")

    if salvar_laudo:
        pasta_storage = raiz / "core" / "storage"
        pasta_storage.mkdir(parents=True, exist_ok=True)
        carimbo = datetime.now().strftime("%Y%m%d_%H%M%S")

        payload = {
            "motor": "meebo_deep_valuation_engine.py",
            "gerado_em": dados["timestamp"],
            "raiz": dados["raiz"],
            "origem_config": dados["origem_config"],
            "arquivos_auditados": dados["total_arquivos"],
            "linhas_uteis": dados["total_linhas_codigo"],
            "horas_engenharia": dados["horas_engenharia"],
            "indice_inovacao_pct": dados["indice_inovacao_pct"],
            "multiplicador_inovacao": dados["multiplicador_inovacao"],
            "regra_licenciamento": dados["regra_licenciamento"],
            "leituras_separadas": dados["leituras_separadas"],
            "custo_base_engenharia_usd": dados["custo_base_engenharia_usd"],
            "total_base_10_vagas_usd": dados["total_base_10_vagas_usd"],
            "total_base_10_vagas_eur": dados["total_base_10_vagas_eur"],
            "total_base_10_vagas_brl": dados["total_base_10_vagas_brl"],
            "valuation_inovacao_usd": dados["valuation_inovacao_usd"],
            "valuation_inovacao_eur": dados["valuation_inovacao_eur"],
            "valuation_inovacao_brl": dados["valuation_inovacao_brl"],
            "consolidado_ponderado_usd": dados["consolidado_ponderado_usd"],
            "consolidado_ponderado_eur": dados["consolidado_ponderado_eur"],
            "consolidado_ponderado_brl": dados["consolidado_ponderado_brl"],
            "criterios": dados["criterios_validados"],
            "tabela_17_pracas": dados["tabela_pracas"],
        }
        conteudo_canonico = json.dumps(payload, indent=2, ensure_ascii=False)
        hash_sha256 = hashlib.sha256(conteudo_canonico.encode("utf-8")).hexdigest()

        caminho_json = pasta_storage / f"meebo_valuation_{carimbo}.json"
        caminho_txt = pasta_storage / f"meebo_valuation_{carimbo}.log"

        caminho_json.write_text(conteudo_canonico, encoding="utf-8")
        caminho_txt.write_text(
            f"{conteudo_canonico}\n\nSHA256_INTEGRIDADE: {hash_sha256}\n",
            encoding="utf-8",
        )
        print(f"{CINZA}Laudo salvo em: {caminho_txt} (SHA-256: {hash_sha256[:16]}...){RESET}\n")

    return dados


executar_inovacao_e_precificacao = executar_meebo_deep_valuation


if __name__ == "__main__":
    executar_meebo_deep_valuation(salvar_laudo=True)