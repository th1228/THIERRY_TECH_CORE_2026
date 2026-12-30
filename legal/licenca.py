# -*- coding: utf-8 -*-
"""
Gerenciador de Licenciamento & Tokens Soberanos - TTC Global
Auditoria e precificação alinhadas ao MIBO Deep Valuation (10 Vagas | 1 Nó/Vaga | 100 km | 15 Dias).
"""

from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import fnmatch
import json
import math
import os
from pathlib import Path
import re
import sys
import threading
import time
from typing import Any, Optional, cast
import uuid

if os.name == "nt":
    os.system("")

VERDE = "\033[92m"
AMARELO = "\033[93m"
CIANO = "\033[96m"
BRANCO = "\033[97m"
CINZA = "\033[90m"
NEGRITO = "\033[1m"
RESET = "\033[0m"

GREEN = VERDE
BRIGHT_GREEN = f"{NEGRITO}{VERDE}"
CYAN = CIANO
WHITE = BRANCO

BASE_DIR: str = os.path.dirname(os.path.abspath(__file__))
ARQUIVO_HISTORICO: str = os.path.join(BASE_DIR, "historico_licenciamento_global.json")
ARQUIVO_REGISTRO_LICENCAS: str = os.path.join(BASE_DIR, "registro_tokens_ativos_global.json")
ARQUIVO_LOCK_LICENCAS: str = os.path.join(BASE_DIR, "registro_tokens_ativos_global.lock")
ARQUIVO_HISTORICO_LEGADO: str = os.path.join(BASE_DIR, "historico_licenciamento_monaco.json")
ARQUIVO_REGISTRO_LEGADO: str = os.path.join(BASE_DIR, "registro_tokens_ativos_monaco.json")

PRAZO_BLOQUEIO_ATRASO_DIAS: int = 15
RAIO_PERIMETRO_NO_KM_PADRAO: float = 15.0
_THREAD_LOCK = threading.RLock()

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

PRACAS_PIB_REFERENCIA: list[dict[str, Any]] = [
    {"codigo": "MC", "praca": "Mônaco", "moeda": "EUR", "pib_per_capita_usd": 288000.0},
    {"codigo": "LU", "praca": "Luxemburgo", "moeda": "EUR", "pib_per_capita_usd": 155733.0},
    {"codigo": "CH", "praca": "Suíça (Zurique / Genebra)", "moeda": "USD", "pib_per_capita_usd": 145000.0},
    {"codigo": "US", "praca": "Estados Unidos (NY / NJ)", "moeda": "USD", "pib_per_capita_usd": 129353.0},
    {"codigo": "NO", "praca": "Noruega", "moeda": "USD", "pib_per_capita_usd": 115188.0},
    {"codigo": "SG", "praca": "Singapura", "moeda": "USD", "pib_per_capita_usd": 109117.0},
    {"codigo": "DE", "praca": "Alemanha (Frankfurt)", "moeda": "EUR", "pib_per_capita_usd": 105000.0},
    {"codigo": "UK", "praca": "Reino Unido (Londres)", "moeda": "USD", "pib_per_capita_usd": 94488.0},
    {"codigo": "FR", "praca": "França (Paris)", "moeda": "EUR", "pib_per_capita_usd": 74627.0},
    {"codigo": "AU", "praca": "Austrália (Sydney)", "moeda": "USD", "pib_per_capita_usd": 71071.0},
    {"codigo": "QA", "praca": "Catar (Doha)", "moeda": "USD", "pib_per_capita_usd": 63634.0},
    {"codigo": "AE", "praca": "Emirados Árabes (Dubai)", "moeda": "USD", "pib_per_capita_usd": 62000.0},
    {"codigo": "HK", "praca": "Hong Kong", "moeda": "USD", "pib_per_capita_usd": 59640.0},
    {"codigo": "EU", "praca": "União Europeia (Hub Euro)", "moeda": "EUR", "pib_per_capita_usd": 50520.0},
    {"codigo": "JP", "praca": "Japão (Tóquio)", "moeda": "USD", "pib_per_capita_usd": 40655.0},
    {"codigo": "KR", "praca": "Coreia do Sul (Seul)", "moeda": "USD", "pib_per_capita_usd": 43512.0},
    {"codigo": "BR", "praca": "Brasil (São Paulo)", "moeda": "USD", "pib_per_capita_usd": 17500.0},
]

PRACAS_17_CONFIG: dict[str, dict[str, Any]] = {
    str(item["codigo"]): {
        "praca": item["praca"],
        "moeda": item["moeda"],
        "pib_per_capita_usd": item["pib_per_capita_usd"],
        "fator_pib": round(max(1.0, float(item["pib_per_capita_usd"]) / 50000.0), 2),
    }
    for item in PRACAS_PIB_REFERENCIA
}

CRITERIOS_INOVACAO: dict[str, dict[str, Any]] = {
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

PAYMENT_LINKS: dict[str, str] = {
    "global_usd": "https://buy.stripe.com/dRm7sLc9A8XCbbCckzeZ20b",
    "global_eur": "https://buy.stripe.com/dRmaEX4H80r64Ne1FVeZ20c",
    "global_estrategica": "https://buy.stripe.com/3cI6oHehIfm05Ri98neZ207",
    "global_supremacy": "https://buy.stripe.com/eVq4gz7Tkgq44Ne2JZeZ205",
    "us_premium": "https://buy.stripe.com/4gM7sL8Xofm01B2fwLeZ206",
}

EVENTOS_FALHA_PAGAMENTO = {
    "payment_intent.payment_failed",
    "checkout.session.expired",
    "charge.refunded",
    "charge.dispute.created",
    "invoice.payment_failed",
}

EVENTOS_CONFIRMACAO_PAGAMENTO = {
    "checkout.session.completed",
    "payment_intent.succeeded",
    "invoice.paid",
}

calcular_preco_praca: Any = None
registrar_reserva_pagamento: Any = None
confirmar_evento_webhook_verificado: Any = None
resolver_origem_por_ip: Any = None

CONFIGURACAO: dict[str, dict[str, Any]] = {
    "BR_COMERCIAL": {
        "descricao": "Operação Nacional & Internacional UHNW - 1 Nó por Vaga (12 Meses)",
        "moeda": "R$",
        "planos": {
            "global_estrategica": {"valor": 999999.00, "meses": 12, "nos_permitidos": 1, "link_stripe": PAYMENT_LINKS["global_estrategica"]},
            "global_supremacy": {"valor": 999999.00, "meses": 12, "nos_permitidos": 1, "link_stripe": PAYMENT_LINKS["global_supremacy"]},
            "us_premium": {"valor": 999999.00, "meses": 12, "nos_permitidos": 1, "link_stripe": PAYMENT_LINKS["us_premium"]},
        },
    },
    "GLOBAL_SOVEREIGN_TIERS": {
        "descricao": "Hubs Globais & Enclaves Selecionados (10 Vagas no Mundo | 1 Nó/Vaga | Raio 100 km)",
        "paises_suportados": list(PRACAS_17_CONFIG.keys()),
        "limite_total_vagas_mundo": 10,
        "valor_base_unitario_usd": 1000000.00,
        "valor_base_unitario_eur": 999999.00,
        "raio_exclusividade_km": 100,
        "raio_perimetro_no_km": RAIO_PERIMETRO_NO_KM_PADRAO,
        "nos_por_licenca": 1,
        "prazo_tolerancia_atraso_dias": PRAZO_BLOQUEIO_ATRASO_DIAS,
        "bloqueio_definitivo_apos_ativacao": True,
        "observacao_flexibilidade_regional": (
            f"Limite de 10 vagas/nós no mundo (1 licença = 1 vaga = 1 nó), raio de 100 km, "
            f"vigência de 12 meses e tolerância de {PRAZO_BLOQUEIO_ATRASO_DIAS} dias após o vencimento, sem multa automática."
        ),
    },
}

PROTOCOLOS_SEGURANCA: dict[str, Any] = {
    "MULTA_AUTOMATICA_TENTATIVA": False,
    "MULTA_AUTOMATICA_ATRASO": False,
    "PRAZO_TOLERANCIA_ATRASO_DIAS": PRAZO_BLOQUEIO_ATRASO_DIAS,
    "ACAO_VIOLACAO": "BLOCKED_BY_GEO_PERIMETER_100KM",
    "KILL_SWITCH": "Bloqueio imediato da sessão/operação e registro em LogSeguro",
}


def _agora_utc_naive() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _calcular_vencimento_iso(agora: datetime, vigencia_meses: int = 12) -> str:
    meses = max(1, int(vigencia_meses))
    return (agora + timedelta(days=meses * 30)).isoformat()


def _parse_iso_dt(valor: Optional[str]) -> Optional[datetime]:
    if not valor:
        return None
    try:
        return datetime.fromisoformat(str(valor).replace("Z", "+00:00")).replace(tzinfo=None)
    except ValueError:
        return None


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


def _localizar_raiz_projeto(inicio: Path) -> Path:
    candidatos = [inicio, inicio.parent, Path.cwd()]
    for cand in candidatos:
        if (cand / "config_pagamentos.py").exists() or (cand / "legal" / "licenca.py").exists():
            return cand
    return inicio


def _parametros_base_mibo() -> dict[str, Any]:
    tiers = CONFIGURACAO["GLOBAL_SOVEREIGN_TIERS"]
    planos_br = cast(dict[str, Any], CONFIGURACAO["BR_COMERCIAL"]["planos"])
    valor_brl = 999999.00
    for plano in planos_br.values():
        if isinstance(plano, dict) and isinstance(plano.get("valor"), (int, float)):
            valor_brl = float(plano["valor"])
            break

    return {
        "vagas_globais": int(tiers["limite_total_vagas_mundo"]),
        "nos_por_vaga": int(tiers["nos_por_licenca"]),
        "raio_exclusividade_km": float(tiers["raio_exclusividade_km"]),
        "raio_perimetro_no_km": float(tiers.get("raio_perimetro_no_km", RAIO_PERIMETRO_NO_KM_PADRAO)),
        "vigencia_meses": 12,
        "valor_unitario_usd": float(tiers["valor_base_unitario_usd"]),
        "valor_unitario_eur": float(tiers["valor_base_unitario_eur"]),
        "valor_unitario_brl": valor_brl,
        "pib_base_referencia_usd": 50000.0,
        "taxa_hora_usd": 250.00,
        "horas_minimas": 1200,
        "linhas_por_hora": 35,
        "taxa_brl_usd": 5.62,
        "taxa_eur_usd": 0.92,
        "multiplicador_base_inovacao": 1.50,
        "origem_config": "legal/licenca.py (MIBO embarcado)",
    }


def calcular_tabela_17_pracas(params: dict[str, Any]) -> list[dict[str, Any]]:
    base_pib = max(1.0, float(params["pib_base_referencia_usd"]))
    taxa_eur_usd = max(0.0001, float(params["taxa_eur_usd"]))
    tabela: list[dict[str, Any]] = []

    for item in PRACAS_PIB_REFERENCIA:
        codigo = str(item["codigo"])
        praca_nome = str(item["praca"])
        moeda = str(item["moeda"]).upper()
        pib_usd = float(item["pib_per_capita_usd"])
        fator_pib = round(max(1.0, pib_usd / base_pib), 2)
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


def auditar_projeto_e_inovacao(raiz: Path, params: dict[str, Any]) -> dict[str, Any]:
    total_arquivos = 0
    total_py = 0
    total_html = 0
    total_linhas_codigo = 0
    ocorrencias_por_criterio: dict[str, int] = {chave: 0 for chave in CRITERIOS_INOVACAO}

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
            for padrao in cast(list[str], spec["padroes"]):
                matches = re.findall(padrao, conteudo, flags=re.IGNORECASE)
                if matches:
                    hits_arquivo += len(matches)
            if hits_arquivo > 0:
                ocorrencias_por_criterio[chave] += hits_arquivo

    criterios_validados: list[dict[str, Any]] = []
    peso_total_possivel = sum(float(s["peso"]) for s in CRITERIOS_INOVACAO.values())
    peso_atingido = 0.0

    for chave, spec in CRITERIOS_INOVACAO.items():
        qtd_hits = ocorrencias_por_criterio[chave]
        evidenciado = qtd_hits >= 2
        peso_item = float(spec["peso"])
        if evidenciado:
            peso_atingido += peso_item
        criterios_validados.append({
            "chave": chave,
            "titulo": spec["titulo"],
            "peso": peso_item,
            "evidencias": qtd_hits,
            "validado": evidenciado,
        })

    indice_inovacao_pct = round((peso_atingido / peso_total_possivel) * 100, 1) if peso_total_possivel else 0.0
    multiplicador_inovacao = round(
        float(params["multiplicador_base_inovacao"]) + (peso_atingido * 0.45),
        2,
    )

    horas_engenharia = max(
        int(params["horas_minimas"]),
        int(total_linhas_codigo / max(1, int(params["linhas_por_hora"]))),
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

    return {
        "timestamp": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
        "raiz": str(raiz),
        "origem_config": params["origem_config"],
        "fonte_valuation": "MIBO Deep Valuation (embarcado)",
        "total_arquivos": total_arquivos,
        "total_py": total_py,
        "total_html": total_html,
        "total_linhas_codigo": total_linhas_codigo,
        "horas_engenharia": horas_engenharia,
        "indice_inovacao_pct": indice_inovacao_pct,
        "multiplicador_inovacao": multiplicador_inovacao,
        "criterios_validados": criterios_validados,
        "tabela_pracas": tabela_pracas,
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
        "taxa_hora_usd": float(params["taxa_hora_usd"]),
        "taxa_brl_usd": float(params["taxa_brl_usd"]),
        "taxa_eur_usd": float(params["taxa_eur_usd"]),
    }


def imprimir_tabela_pracas(tabela_pracas: list[dict[str, Any]]) -> None:
    print(f"\n{AMARELO}{NEGRITO}[ TABELA // 17 PRAÇAS POR PIB (EUR / USD) — BASE 10 VAGAS | 1 NÓ | 100 KM ]{RESET}")
    print(
        f"{CINZA}{'CÓD':<4} | {'PRAÇA / ENCLAVE':<27} | {'MOEDA':<5} | {'PIB PC (USD)':<12} | "
        f"{'FATOR':<6} | {'VALOR 1 LIC./PRAÇA':<18} | {'EQ. USD (REF.)':<15}{RESET}"
    )
    print(CINZA + "-" * 100 + RESET)

    for row in tabela_pracas:
        simbolo = "€" if row["moeda"] == "EUR" else "US$"
        valor_fmt = f"{simbolo} {float(row['valor_ajustado_moeda']):,.2f}"
        eq_usd_fmt = f"US$ {float(row['equivalente_usd']):,.2f}"
        pib_fmt = f"US$ {float(row['pib_per_capita_usd']):,.0f}"
        fator_fmt = f"{float(row['fator_pib']):.2f}x"
        print(
            f"{BRANCO}{str(row['codigo']):<4} | {str(row['praca']):<27} | {CIANO}{str(row['moeda']):<5}{RESET} | "
            f"{pib_fmt:<12} | {AMARELO}{fator_fmt:<6}{RESET} | {VERDE}{valor_fmt:<18}{RESET} | "
            f"{eq_usd_fmt:<15}"
        )


@contextmanager
def trava_exclusiva_banco(timeout_segundos: float = 10.0):
    with _THREAD_LOCK:
        inicio = time.monotonic()
        fd: Optional[int] = None
        while True:
            try:
                fd = os.open(ARQUIVO_LOCK_LICENCAS, os.O_CREAT | os.O_EXCL | os.O_RDWR)
                os.write(fd, f"{os.getpid()}|{_agora_utc_naive().isoformat()}".encode("utf-8"))
                break
            except FileExistsError:
                try:
                    if (time.time() - os.path.getmtime(ARQUIVO_LOCK_LICENCAS)) > 30.0:
                        os.remove(ARQUIVO_LOCK_LICENCAS)
                        continue
                except OSError:
                    pass
                if (time.monotonic() - inicio) >= timeout_segundos:
                    raise TimeoutError("Tempo esgotado aguardando trava do banco de licenças.")
                time.sleep(0.05)
        try:
            yield
        finally:
            if fd is not None:
                try:
                    os.close(fd)
                except OSError:
                    pass
            if os.path.exists(ARQUIVO_LOCK_LICENCAS):
                try:
                    os.remove(ARQUIVO_LOCK_LICENCAS)
                except OSError:
                    pass


def obter_hwid() -> str:
    return str(uuid.getnode())


def verificar_integridade(node_id_atual: str, node_id_registrado: str) -> bool:
    return node_id_atual == node_id_registrado


def registrar_bloqueio_sem_multa(categoria_mercado: str, territorio: Optional[str] = None) -> str:
    _ = categoria_mercado
    destino = f" ({territorio})" if territorio else ""
    return f"BLOQUEIO TERRITORIAL{destino}: Perímetro de 100 km bloqueado sem multa automática."


def verificar_bloqueio_por_atraso(
    data_vencimento_iso: Optional[str],
    dias_tolerancia: int = PRAZO_BLOQUEIO_ATRASO_DIAS,
    agora: Optional[datetime] = None,
) -> dict[str, Any]:
    limite_dias = max(0, int(dias_tolerancia))
    if not data_vencimento_iso:
        return {"bloqueado": False, "status": "sem_vencimento", "dias_atraso": 0, "limite_dias": limite_dias}
    venc_dt = _parse_iso_dt(str(data_vencimento_iso))
    if venc_dt is None:
        return {"bloqueado": False, "status": "vencimento_invalido", "dias_atraso": 0, "limite_dias": limite_dias}

    ref = agora or _agora_utc_naive()
    dias_atraso = max(0, (ref.date() - venc_dt.date()).days)
    if ref > (venc_dt + timedelta(days=limite_dias)):
        return {
            "bloqueado": True,
            "status": "bloqueado_por_atraso",
            "status_licenca": "expirada",
            "dias_atraso": dias_atraso,
            "limite_dias": limite_dias,
            "mensagem": f"Acesso bloqueado por atraso ({dias_atraso} dia(s); tolerância: {limite_dias} dia(s)).",
        }
    if dias_atraso > 0:
        return {
            "bloqueado": False,
            "status": "dentro_tolerancia_atraso",
            "status_licenca": "em_carencia",
            "dias_atraso": dias_atraso,
            "limite_dias": limite_dias,
        }
    return {
        "bloqueado": False,
        "status": "vigente",
        "status_licenca": "ativa",
        "dias_atraso": 0,
        "limite_dias": limite_dias,
    }


def _resolver_contexto_ip(
    ip_cliente: Optional[str] = None,
    categoria_fallback: Optional[str] = None,
    latitude_fallback: Optional[float] = None,
    longitude_fallback: Optional[float] = None,
    exigir_ip_valido: bool = False,
) -> dict[str, Any]:
    cat = (categoria_fallback or "").strip().upper() or None
    if ip_cliente:
        if resolver_origem_por_ip is None:
            if exigir_ip_valido or not cat:
                return {"status": "erro", "codigo_erro": "bloqueado_ip", "mensagem": "Endereço de IP não validado no backend."}
            return {
                "status": "ok",
                "ip": ip_cliente,
                "codigo_pais": cat,
                "latitude": latitude_fallback,
                "longitude": longitude_fallback,
                "fonte_geo": "fallback_sem_ip_publico",
            }
        res = cast(dict[str, Any], resolver_origem_por_ip(ip_cliente))
        if res.get("status") != "ok":
            if exigir_ip_valido or not cat:
                return {"status": "erro", "codigo_erro": "bloqueado_ip", "mensagem": str(res.get("mensagem", "IP inválido."))}
            return {
                "status": "ok",
                "ip": ip_cliente,
                "codigo_pais": cat,
                "latitude": latitude_fallback,
                "longitude": longitude_fallback,
                "fonte_geo": "fallback_sem_ip_publico",
            }
        return {
            "status": "ok",
            "ip": res.get("ip", ip_cliente),
            "codigo_pais": str(res.get("codigo_pais") or "").upper() or cat,
            "latitude": res.get("latitude") if res.get("latitude") is not None else latitude_fallback,
            "longitude": res.get("longitude") if res.get("longitude") is not None else longitude_fallback,
            "fonte_geo": res.get("fonte", "ip_backend"),
        }
    if exigir_ip_valido:
        return {"status": "erro", "codigo_erro": "bloqueado_ip", "mensagem": "IP do cliente obrigatório."}
    return {
        "status": "ok",
        "ip": None,
        "codigo_pais": cat,
        "latitude": latitude_fallback,
        "longitude": longitude_fallback,
        "fonte_geo": "parametros_diretos",
    }


class GerenciadorLicenciamentoForensico:
    """Executa auditoria e licenciamento alinhados ao MIBO Deep Valuation sem dependência externa."""

    def __init__(self, motor_valuation: Any = None):
        self.diretorio_base: str = str(_localizar_raiz_projeto(Path(__file__).resolve().parent))
        self.motor_valuation: Any = motor_valuation

    def _obter_metricas_do_motor_principal(self) -> dict[str, Any]:
        params = _parametros_base_mibo()
        raiz = Path(self.diretorio_base)
        return auditar_projeto_e_inovacao(raiz, params)

    def varrer_core_projeto(self) -> tuple[int, int, int]:
        d = self._obter_metricas_do_motor_principal()
        criterios = cast(list[dict[str, Any]], d.get("criterios_validados") or [])
        validados = sum(1 for c in criterios if isinstance(c, dict) and c.get("validado"))
        return int(d.get("total_arquivos", 0)), int(d.get("total_linhas_codigo", 0)), validados

    def processar_memoria_estavel(self, linhas_atuais: int, arquivos_atuais: int, horas_motor: Any = None) -> tuple[int, int]:
        horas = int(horas_motor) if horas_motor is not None else max(1200, int(linhas_atuais / 35))
        payload = {
            "estado_atual": {
                "linhas_codigo": linhas_atuais,
                "total_arquivos": arquivos_atuais,
                "horas_acumuladas": horas,
                "fonte_valuation": "MIBO Deep Valuation (embarcado)",
                "ultima_atualizacao": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
        }
        try:
            with open(ARQUIVO_HISTORICO, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=4, ensure_ascii=False)
        except Exception:
            pass
        return 1, horas

    def executar_auditoria_completa(self) -> dict[str, Any]:
        d = self._obter_metricas_do_motor_principal()
        total_arq = int(d.get("total_arquivos", 0))
        total_py = int(d.get("total_py", 0))
        total_html = int(d.get("total_html", 0))
        total_linhas = int(d.get("total_linhas_codigo", 0))
        _, horas = self.processar_memoria_estavel(total_linhas, total_arq, d.get("horas_engenharia"))
        taxa_h = float(d.get("taxa_hora_usd", 250.00))
        taxa_brl = float(d.get("taxa_brl_usd", 5.62))
        taxa_eur = float(d.get("taxa_eur_usd", 0.92))
        custo = float(d.get("custo_base_engenharia_usd", horas * taxa_h))
        mult = float(d.get("multiplicador_inovacao", 1.50))
        idx = float(d.get("indice_inovacao_pct", 0.0))
        val_inov = float(d.get("valuation_inovacao_usd", custo * mult))
        val_inov_brl = float(d.get("valuation_inovacao_brl", val_inov * taxa_brl))
        val_inov_eur = float(d.get("valuation_inovacao_eur", val_inov * taxa_eur))
        tiers = CONFIGURACAO["GLOBAL_SOVEREIGN_TIERS"]
        vagas = int(tiers["limite_total_vagas_mundo"])
        vgv = float(d.get("total_base_10_vagas_usd", vagas * float(tiers["valor_base_unitario_usd"])))
        vgv_eur = float(d.get("total_base_10_vagas_eur", vagas * float(tiers["valor_base_unitario_eur"])))
        vgv_brl = float(d.get("total_base_10_vagas_brl", vgv))
        cons = float(d.get("consolidado_ponderado_usd", (val_inov * 0.60) + (vgv * 0.40)))
        cons_brl = float(d.get("consolidado_ponderado_brl", cons * taxa_brl))
        cons_eur = float(d.get("consolidado_ponderado_eur", cons * taxa_eur))
        criterios = cast(list[dict[str, Any]], d.get("criterios_validados") or [])
        pilares_ok = sum(1 for c in criterios if isinstance(c, dict) and c.get("validado"))
        fonte = str(d.get("fonte_valuation", "MIBO Deep Valuation (embarcado)"))
        timestamp = str(d.get("timestamp", datetime.now().strftime("%d/%m/%Y %H:%M:%S")))
        tabela_pracas = cast(list[dict[str, Any]], d.get("tabela_pracas") or [])
        borda_dupla = "=" * 100
        borda_simples = "-" * 100

        print(VERDE + borda_dupla + RESET)
        print(AMARELO + NEGRITO + "   MEEBO DEEP VALUATION ENGINE • INOVAÇÃO, PIB (17 PRAÇAS) & PRECIFICAÇÃO" + RESET)
        print(CIANO + NEGRITO + "   THIERRY TECHNOLOGY CONCEPT GLOBAL • MIBO SOVEREIGN FRAMEWORK" + RESET)
        print(CINZA + f"   AUDITORIA EM {timestamp} | FONTE: {fonte} | BASE LIMPA" + RESET)
        print(VERDE + borda_dupla + RESET)

        print(f"\n{AMARELO}{NEGRITO}[ 01 // EVIDÊNCIAS REAIS DO PROJETO ]{RESET}")
        print(f"  • Arquivos Auditados:     {CIANO}{total_arq}{RESET} ({total_py} .py | {total_html} .html)")
        print(f"  • Linhas Úteis (Code):    {CIANO}{total_linhas:,}{RESET} linhas (sem comentários/vazias)")
        print(f"  • Horas de Engenharia:    {CIANO}{horas:,} h{RESET}  |  Taxa Ref.: US$ {taxa_h:,.2f}/h")
        print(f"  • Custo Base Estimado:    {VERDE}US$ {custo:,.2f}{RESET}")

        print(f"\n{AMARELO}{NEGRITO}[ 02 // PILARES DE INOVAÇÃO VERIFICADOS NO CÓDIGO ]{RESET}")
        for item in criterios:
            status = f"{VERDE}[OK]{RESET}" if item.get("validado") else f"{CINZA}[--]{RESET}"
            print(
                f"  {status} {BRANCO}{item.get('titulo')}{RESET} "
                f"{CINZA}(peso {float(item.get('peso', 0.0)):.2f} | {int(item.get('evidencias', 0))} evidências){RESET}"
            )
        print(
            f"  {CIANO}• Índice de Inovação Evidenciada:{RESET} {AMARELO}{NEGRITO}{idx:.1f}%{RESET} "
            f"| {CIANO}Multiplicador de Inovação:{RESET} {VERDE}{NEGRITO}{mult:.2f}x{RESET}"
        )

        imprimir_tabela_pracas(tabela_pracas)

        print(f"\n{VERDE}{borda_simples}{RESET}")
        print(f"{AMARELO}{NEGRITO}[ 03 // RESUMO DE LICENÇAS, LEITURA DE VALORES & VALUATION DE INOVAÇÃO ]{RESET}")
        print(
            f"  • Regra Global:           {AMARELO}{vagas} vagas globais{RESET} | "
            f"1 nó/vaga | Raio 100 km | Vigência 12 meses | Tolerância atraso: {PRAZO_BLOQUEIO_ATRASO_DIAS} dias (sem multa automática)"
        )
        print(
            f"  • Equivalência (1=1=1):  {BRANCO}1 licença = 1 vaga (das {vagas} no mundo) = "
            f"1 nó{RESET} {CINZA}(ativar o nó NÃO desconta vaga extra){RESET}"
        )
        print(
            f"  • Regra p/ Nova Licença:  {BRANCO}Cada nova licença mantém o valor unitário ajustado pela praça/PIB "
            f"(EUR ou USD){RESET}"
        )
        print(
            f"  • Nota Cambial:           {CINZA}Valores convertidos em EUR/BRL são indicativos de referência "
            f"(taxa ref. EUR/USD={taxa_eur} | BRL/USD={taxa_brl}){RESET}"
        )
        print(f"\n  {CIANO}{NEGRITO}Leituras separadas (não confundir preço de 1 licença, soma das 10 vagas e métrica ponderada):{RESET}")
        print(
            f"    1) 1 Licença/Vaga (Praça):  Ajustada por praça/PIB na tabela acima (EUR/USD)  "
            f"{CINZA}[Base Ref.: US$ {float(tiers['valor_base_unitario_usd']):,.2f} | € {float(tiers['valor_base_unitario_eur']):,.2f} | "
            f"R$ {vgv_brl / max(1, vagas):,.2f}]{RESET}"
        )
        print(
            f"    2) Total Base (10 Vagas):   {AMARELO}{NEGRITO}US$ {vgv:,.2f}{RESET}  "
            f"|  € {vgv_eur:,.2f}  |  R$ {vgv_brl:,.2f}  "
            f"{CINZA}(soma de referência das 10 vagas){RESET}"
        )
        print(
            f"    3) Valuation por Inovação:  {CIANO}{NEGRITO}US$ {val_inov:,.2f}{RESET}  "
            f"|  € {val_inov_eur:,.2f}  |  R$ {val_inov_brl:,.2f}"
        )
        print(
            f"    4) Consolidado Ponderado:   {VERDE}{NEGRITO}US$ {cons:,.2f}{RESET}  "
            f"|  € {cons_eur:,.2f}  |  R$ {cons_brl:,.2f}  "
            f"{CINZA}(leitura analítica ponderada — não é caixa fechado nem preço de licença única){RESET}"
        )
        print(VERDE + borda_dupla + RESET + "\n")
        sys.stdout.flush()

        return {
            "status": "sucesso",
            "fonte_valuation": fonte,
            "pilares_validados": pilares_ok,
            "valuation_inovacao_usd": val_inov,
            "valuation_usd": cons,
            "valuation_eur": cons_eur,
            "valuation_brl": cons_brl,
        }


def obter_detalhes_licenca_com_pib(
    categoria_mercado: str,
    plano_nome: str,
    quantidade_licencas: int = 1,
    pib_regiao_per_capita_usd: Optional[float] = None,
) -> dict[str, Any]:
    cod = (categoria_mercado or "").strip().upper()
    planos_br = cast(dict[str, Any], CONFIGURACAO["BR_COMERCIAL"]["planos"])
    if cod == "BR" and plano_nome in planos_br:
        cfg = cast(dict[str, Any], planos_br[plano_nome])
        return {
            "mercado": "BR_COMERCIAL",
            "moeda": "BRL",
            "quantidade_licencas": quantidade_licencas,
            "valor_unitario": cfg["valor"],
            "valor_total": float(cfg["valor"]) * quantidade_licencas,
            "nos_totais": quantidade_licencas * int(cfg.get("nos_permitidos", 1)),
            "vigencia_meses": 12,
            "prazo_tolerancia_atraso_dias": PRAZO_BLOQUEIO_ATRASO_DIAS,
            "status": "sucesso",
        }
    tiers = CONFIGURACAO["GLOBAL_SOVEREIGN_TIERS"]
    if cod in tiers["paises_suportados"]:
        praca = PRACAS_17_CONFIG.get(cod, {"praca": cod, "moeda": "USD", "pib_per_capita_usd": 50000.0})
        moeda = str(praca["moeda"]).upper()
        pib = float(pib_regiao_per_capita_usd or praca["pib_per_capita_usd"])
        fator = round(max(1.0, pib / 50000.0), 2)
        v_base = float(tiers["valor_base_unitario_eur"]) if moeda == "EUR" else float(tiers["valor_base_unitario_usd"])
        v_unit = round(v_base * fator, 2)
        v_tot = round(v_unit * quantidade_licencas, 2)
        link = PAYMENT_LINKS["global_eur" if moeda == "EUR" else "global_usd"]
        return {
            "mercado": f"GLOBAL_{cod}",
            "praca": praca["praca"],
            "moeda": moeda,
            "pib_per_capita_usd": pib,
            "fator_pib": fator,
            "quantidade_licencas": quantidade_licencas,
            "valor_unitario": v_unit,
            "valor_total": v_tot,
            "valor_unitario_usd": v_unit if moeda == "USD" else None,
            "valor_total_usd": v_tot if moeda == "USD" else None,
            "nos_totais": quantidade_licencas * int(tiers["nos_por_licenca"]),
            "raio_exclusividade_km": tiers["raio_exclusividade_km"],
            "raio_perimetro_no_km": float(tiers.get("raio_perimetro_no_km", RAIO_PERIMETRO_NO_KM_PADRAO)),
            "bloqueio_definitivo_apos_ativacao": True,
            "cotas_indicacao": quantidade_licencas,
            "vigencia_meses": 12,
            "prazo_tolerancia_atraso_dias": PRAZO_BLOQUEIO_ATRASO_DIAS,
            "payment_link": link,
            "observacao_pib": tiers["observacao_flexibilidade_regional"],
            "status": "sucesso",
        }
    return {"status": "erro", "mensagem": "Parâmetros de licenciamento inválidos."}


def carregar_banco_tokens() -> dict[str, Any]:
    for caminho in (ARQUIVO_REGISTRO_LICENCAS, ARQUIVO_REGISTRO_LEGADO):
        if os.path.exists(caminho):
            try:
                with open(caminho, "r", encoding="utf-8") as f:
                    b = cast(dict[str, Any], json.load(f))
                    b.setdefault("tokens_ativos", {})
                    b.setdefault("reservas_pendentes", {})
                    b.setdefault("eventos_processados", {})
                    b.setdefault("total_vagas_ocupadas", 0)
                    b.setdefault("areas_seladas_100km", [])
                    return b
            except Exception:
                pass
    return {
        "tokens_ativos": {},
        "reservas_pendentes": {},
        "eventos_processados": {},
        "total_vagas_ocupadas": 0,
        "areas_seladas_100km": [],
    }


def salvar_banco_tokens(banco: dict[str, Any]) -> None:
    tmp = ARQUIVO_REGISTRO_LICENCAS + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(banco, f, indent=4, ensure_ascii=False)
        os.replace(tmp, ARQUIVO_REGISTRO_LICENCAS)
    except Exception as e:
        if os.path.exists(tmp):
            try:
                os.remove(tmp)
            except Exception:
                pass
        raise IOError(f"Falha ao salvar banco de tokens: {e}")


def _localizar_reserva(banco: dict[str, Any], reserva_id: Optional[str]) -> tuple[Optional[str], Optional[dict[str, Any]]]:
    reservas = cast(dict[str, Any], banco.get("reservas_pendentes") or {})
    if reserva_id and reserva_id in reservas and isinstance(reservas[reserva_id], dict):
        return reserva_id, reservas[reserva_id]
    alvo = (reserva_id or "").strip()
    if not alvo:
        return None, None
    for chave, res in reservas.items():
        if isinstance(res, dict) and str(res.get("reserva_id") or "") == alvo:
            return chave, res
    return None, None


def calcular_distancia_haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    dlat, dlon = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dlat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
    return 6371.0 * (2 * math.atan2(math.sqrt(a), math.sqrt(1 - a)))


def _expirar_reservas_vencidas(banco: dict[str, Any]) -> None:
    agora = _agora_utc_naive()
    for res in cast(dict[str, Any], banco["reservas_pendentes"]).values():
        if isinstance(res, dict) and res.get("status") == "RESERVADO" and res.get("expira_em"):
            exp_dt = _parse_iso_dt(str(res["expira_em"]))
            if exp_dt is not None and agora >= exp_dt:
                res["status"] = "EXPIRADA"
                res["liberada_em"] = agora.isoformat()


def _contar_vagas_reservadas_ativas(banco: dict[str, Any]) -> int:
    return sum(
        int(r.get("quantidade", 0))
        for r in cast(dict[str, Any], banco["reservas_pendentes"]).values()
        if isinstance(r, dict) and r.get("status") == "RESERVADO"
    )


def _verificar_conflito_territorial_100km(
    banco: dict[str, Any],
    lat: Optional[float],
    lon: Optional[float],
    ignorar_reserva_id: Optional[str] = None,
    ignorar_token: Optional[str] = None,
) -> Optional[str]:
    if lat is None or lon is None:
        return None
    lat1, lon1 = float(lat), float(lon)
    raio = float(CONFIGURACAO["GLOBAL_SOVEREIGN_TIERS"]["raio_exclusividade_km"])
    for area in cast(list[Any], banco["areas_seladas_100km"]):
        if isinstance(area, dict) and not (ignorar_token and area.get("token_titular") == ignorar_token):
            if area.get("lat") is not None and area.get("lon") is not None:
                if calcular_distancia_haversine_km(lat1, lon1, float(area["lat"]), float(area["lon"])) <= raio:
                    return f"Conflito territorial: área selada de {raio:.0f} km."
    for tk, tv in cast(dict[str, Any], banco["tokens_ativos"]).items():
        if isinstance(tv, dict) and tk != ignorar_token and tv.get("status") == "ATIVO":
            for no in cast(list[Any], tv.get("nos_registrados", [])):
                if isinstance(no, dict) and no.get("lat") is not None and no.get("lon") is not None:
                    if calcular_distancia_haversine_km(lat1, lon1, float(no["lat"]), float(no["lon"])) <= raio:
                        return f"Conflito territorial: nó ativo dentro de {raio:.0f} km."
    for rk, rv in cast(dict[str, Any], banco["reservas_pendentes"]).items():
        if isinstance(rv, dict) and rk != ignorar_reserva_id and rv.get("status") == "RESERVADO":
            if rv.get("latitude") is not None and rv.get("longitude") is not None:
                if calcular_distancia_haversine_km(lat1, lon1, float(rv["latitude"]), float(rv["longitude"])) <= raio:
                    return f"Conflito territorial: reserva ativa dentro de {raio:.0f} km."
    return None


def reservar_vaga_exclusiva(
    comprador_nome: str,
    categoria_mercado: str,
    plano_nome: str = "global_usd",
    quantidade_licencas: int = 1,
    latitude: Optional[float] = None,
    longitude: Optional[float] = None,
    ttl_minutos: int = 30,
    pib_regiao_usd: Optional[float] = None,
    ip_cliente: Optional[str] = None,
    exigir_ip_valido: bool = False,
) -> dict[str, Any]:
    if not (1 <= quantidade_licencas <= 10):
        return {"status": "erro", "mensagem": "Quantidade deve estar entre 1 e 10."}
    ctx = _resolver_contexto_ip(ip_cliente, categoria_mercado, latitude, longitude, exigir_ip_valido)
    if ctx["status"] != "ok":
        return {"status": ctx["codigo_erro"], "mensagem": ctx["mensagem"]}
    mercado = str(ctx["codigo_pais"] or (categoria_mercado or "").strip().upper())
    detalhes = obter_detalhes_licenca_com_pib(mercado, plano_nome, quantidade_licencas, pib_regiao_usd)
    if detalhes["status"] == "erro":
        return detalhes

    with trava_exclusiva_banco():
        banco = carregar_banco_tokens()
        _expirar_reservas_vencidas(banco)
        limite = int(CONFIGURACAO["GLOBAL_SOVEREIGN_TIERS"]["limite_total_vagas_mundo"])
        ocupadas = int(banco["total_vagas_ocupadas"])
        reservadas = _contar_vagas_reservadas_ativas(banco)
        disp = limite - (ocupadas + reservadas)
        if quantidade_licencas > disp:
            salvar_banco_tokens(banco)
            return {"status": "esgotado_ou_reservado", "mensagem": f"Apenas {max(0, disp)} vaga(s) disponível(is)."}
        conflito = _verificar_conflito_territorial_100km(banco, ctx["latitude"], ctx["longitude"])
        if conflito:
            salvar_banco_tokens(banco)
            return {
                "status": "bloqueado_territorio_100km",
                "mensagem": conflito,
                "detalhe_bloqueio": registrar_bloqueio_sem_multa(mercado, mercado),
                "penalidade_automatica": False,
            }

        reserva_id = f"RES-{mercado}-{uuid.uuid4().hex[:10].upper()}"
        agora = _agora_utc_naive()
        expira = (agora + timedelta(minutes=max(1, int(ttl_minutos)))).isoformat()
        cast(dict[str, Any], banco["reservas_pendentes"])[reserva_id] = {
            "reserva_id": reserva_id,
            "comprador_nome": comprador_nome,
            "mercado": mercado,
            "plano": plano_nome,
            "quantidade": quantidade_licencas,
            "latitude": ctx["latitude"],
            "longitude": ctx["longitude"],
            "ip_origem": ctx["ip"],
            "fonte_geo": ctx["fonte_geo"],
            "moeda": detalhes.get("moeda"),
            "valor_total": detalhes.get("valor_total"),
            "status": "RESERVADO",
            "criada_em": agora.isoformat(),
            "expira_em": expira,
            "tokens_emitidos": [],
        }
        salvar_banco_tokens(banco)

    return {
        "status": "reservado",
        "reserva_id": reserva_id,
        "expira_em": expira,
        "origem_resolvida": {
            "mercado": mercado,
            "latitude": ctx["latitude"],
            "longitude": ctx["longitude"],
            "fonte_geo": ctx["fonte_geo"],
        },
        "detalhes_financeiros": detalhes,
        "vagas_restantes_apos_reserva": disp - quantidade_licencas,
    }


def liberar_ou_estornar_reserva(reserva_id: str, motivo: str = "FALHA_OU_ESTORNO") -> dict[str, Any]:
    with trava_exclusiva_banco():
        banco = carregar_banco_tokens()
        chave, res = _localizar_reserva(banco, reserva_id)
        if not chave or not isinstance(res, dict):
            return {"status": "nao_encontrado", "mensagem": f"Reserva '{reserva_id}' não localizada."}
        if res.get("status") in {"LIBERADA", "ESTORNADA", "EXPIRADA"}:
            return {"status": "ja_processado", "reserva_id": chave, "status_atual": res.get("status")}
        tokens = cast(list[str], res.get("tokens_emitidos", []))
        devolvidas = 0
        agora_iso = _agora_utc_naive().isoformat()
        if res.get("status") == "CONVERTIDA" and tokens:
            ativos = cast(dict[str, Any], banco["tokens_ativos"])
            for tk in tokens:
                info = ativos.get(tk)
                if isinstance(info, dict) and info.get("status") == "ATIVO":
                    info["status"] = "REVOGADO_POR_ESTORNO"
                    info["status_licenca"] = "revogada"
                    info["motivo_revogacao"] = motivo
                    info["revogado_em"] = agora_iso
                    devolvidas += 1
            banco["areas_seladas_100km"] = [
                a for a in cast(list[Any], banco["areas_seladas_100km"]) if isinstance(a, dict) and a.get("token_titular") not in tokens
            ]
            banco["total_vagas_ocupadas"] = max(0, int(banco["total_vagas_ocupadas"]) - devolvidas)
            res["status"] = "ESTORNADA"
        else:
            res["status"] = "LIBERADA"
        res["motivo_liberacao"] = motivo
        res["liberada_em"] = agora_iso
        salvar_banco_tokens(banco)
        limite = int(CONFIGURACAO["GLOBAL_SOVEREIGN_TIERS"]["limite_total_vagas_mundo"])
        return {
            "status": "vaga_liberada",
            "status_licenca": "revogada" if devolvidas else "liberada",
            "reserva_id": chave,
            "novo_status": res["status"],
            "vagas_devolvidas": devolvidas,
            "vagas_disponiveis_mundo": limite - int(banco["total_vagas_ocupadas"]),
        }


def processar_webhook_pagamento_licenca(
    event_id: str,
    tipo_evento: str,
    reserva_id: str,
    payload_verificado: Any = None,
    assinatura_valida: bool = False,
) -> dict[str, Any]:
    _ = payload_verificado
    if not assinatura_valida:
        return {"status": "negado", "status_licenca": "revogada", "motivo": "assinatura_webhook_invalida"}

    if tipo_evento in EVENTOS_FALHA_PAGAMENTO:
        return liberar_ou_estornar_reserva(reserva_id, motivo=tipo_evento)

    if tipo_evento in EVENTOS_CONFIRMACAO_PAGAMENTO:
        with trava_exclusiva_banco():
            banco = carregar_banco_tokens()
            eventos = cast(dict[str, Any], banco.setdefault("eventos_processados", {}))
            if event_id and event_id in eventos:
                prev = eventos[event_id]
                if isinstance(prev, dict):
                    return {**prev, "idempotente": True}

            chave, res = _localizar_reserva(banco, reserva_id)
            if not chave or not isinstance(res, dict):
                return {"status": "erro", "mensagem": f"Reserva '{reserva_id}' não encontrada."}
            if res.get("status") == "CONVERTIDA":
                tokens_existentes = res.get("tokens_emitidos", [])
                resp = {
                    "status": "ja_emitida",
                    "status_licenca": "ativa",
                    "reserva_id": chave,
                    "tokens_criados": tokens_existentes,
                }
                if event_id:
                    eventos[event_id] = resp
                    salvar_banco_tokens(banco)
                return resp
            if res.get("status") != "RESERVADO":
                return {"status": "erro", "mensagem": f"Reserva '{chave}' inativa."}
            qtd = int(res["quantidade"])
            limite = int(CONFIGURACAO["GLOBAL_SOVEREIGN_TIERS"]["limite_total_vagas_mundo"])
            if int(banco["total_vagas_ocupadas"]) + qtd > limite:
                return {"status": "erro", "mensagem": "Limite de 10 vagas excedido."}
            ativos = cast(dict[str, Any], banco["tokens_ativos"])
            criados: list[str] = []
            agora_utc = _agora_utc_naive()
            venc_iso = _calcular_vencimento_iso(agora_utc, 12)
            for _ in range(qtd):
                tok = f"TCC-SOV-{res['mercado']}-{uuid.uuid4().hex[:8].upper()}"
                ativos[tok] = {
                    "titular": res["comprador_nome"],
                    "mercado": res["mercado"],
                    "plano": res["plano"],
                    "reserva_origem": chave,
                    "event_id_origem": event_id,
                    "vigencia_meses": 12,
                    "data_inicio_vigencia": agora_utc.isoformat(),
                    "data_vencimento": venc_iso,
                    "prazo_tolerancia_atraso_dias": PRAZO_BLOQUEIO_ATRASO_DIAS,
                    "nos_permitidos": 1,
                    "nos_registrados": [],
                    "raio_km": 100,
                    "raio_perimetro_no_km": RAIO_PERIMETRO_NO_KM_PADRAO,
                    "fechado_definitivamente": False,
                    "data_criacao": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "status": "ATIVO",
                    "status_licenca": "ativa",
                }
                criados.append(tok)
            banco["total_vagas_ocupadas"] = int(banco["total_vagas_ocupadas"]) + qtd
            res["status"] = "CONVERTIDA"
            res["tokens_emitidos"] = criados
            res["data_vencimento"] = venc_iso
            res["convertida_em"] = agora_utc.isoformat()
            resp = {
                "status": "sucesso",
                "status_licenca": "ativa",
                "reserva_id": chave,
                "titular": res["comprador_nome"],
                "tokens_criados": criados,
                "data_vencimento": venc_iso,
                "vagas_restantes_mundo": limite - int(banco["total_vagas_ocupadas"]),
            }
            if event_id:
                eventos[event_id] = resp
            salvar_banco_tokens(banco)
            return resp

    return {"status": "ignorado", "tipo_evento": tipo_evento}


def autorizar_terceiro_na_area(
    banco: dict[str, Any],
    area_selada: dict[str, Any],
    token_solicitante: str,
    hardware_id_atual: str,
    autorizacao_proprietario_code: Optional[str] = None,
) -> tuple[bool, str]:
    _ = banco
    if not autorizacao_proprietario_code or not str(autorizacao_proprietario_code).strip():
        return False, "Acesso negado: área de 100 km selada sem autorização expressa."
    cast(list[Any], area_selada.setdefault("autorizacoes_expressas", [])).append({
        "token": token_solicitante,
        "hwid": hardware_id_atual,
        "codigo_autorizacao": str(autorizacao_proprietario_code).strip(),
        "data_autorizacao": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    })
    return True, "Autorização expressa validada."


def gerar_tokens_soberanos(
    comprador_nome: str,
    categoria_mercado: str,
    plano_nome: str,
    quantidade_licencas: int = 1,
    pib_regiao_usd: Optional[float] = None,
) -> dict[str, Any]:
    if not (1 <= quantidade_licencas <= 10):
        return {"status": "erro", "mensagem": "Quantidade deve estar entre 1 e 10."}
    with trava_exclusiva_banco():
        banco = carregar_banco_tokens()
        _expirar_reservas_vencidas(banco)
        limite = int(CONFIGURACAO["GLOBAL_SOVEREIGN_TIERS"]["limite_total_vagas_mundo"])
        disp = limite - (int(banco["total_vagas_ocupadas"]) + _contar_vagas_reservadas_ativas(banco))
        if quantidade_licencas > disp:
            return {"status": "erro", "mensagem": f"Apenas {max(0, disp)} vaga(s) disponível(is)."}
        detalhes = obter_detalhes_licenca_com_pib(categoria_mercado, plano_nome, quantidade_licencas, pib_regiao_usd)
        if detalhes["status"] == "erro":
            return detalhes
        ativos = cast(dict[str, Any], banco["tokens_ativos"])
        criados: list[str] = []
        agora_utc = _agora_utc_naive()
        venc_iso = _calcular_vencimento_iso(agora_utc, 12)
        for _ in range(quantidade_licencas):
            tok = f"TCC-SOV-{categoria_mercado.upper()}-{uuid.uuid4().hex[:8].upper()}"
            ativos[tok] = {
                "titular": comprador_nome,
                "mercado": categoria_mercado.upper(),
                "plano": plano_nome,
                "vigencia_meses": 12,
                "data_inicio_vigencia": agora_utc.isoformat(),
                "data_vencimento": venc_iso,
                "prazo_tolerancia_atraso_dias": PRAZO_BLOQUEIO_ATRASO_DIAS,
                "nos_permitidos": 1,
                "nos_registrados": [],
                "raio_km": 100,
                "raio_perimetro_no_km": RAIO_PERIMETRO_NO_KM_PADRAO,
                "fechado_definitivamente": False,
                "data_criacao": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "status": "ATIVO",
                "status_licenca": "ativa",
            }
            criados.append(tok)
        banco["total_vagas_ocupadas"] = int(banco["total_vagas_ocupadas"]) + quantidade_licencas
        salvar_banco_tokens(banco)
        return {
            "status": "sucesso",
            "status_licenca": "ativa",
            "titular": comprador_nome,
            "quantidade_adquirida": quantidade_licencas,
            "vigencia_meses": 12,
            "data_vencimento": venc_iso,
            "prazo_tolerancia_atraso_dias": PRAZO_BLOQUEIO_ATRASO_DIAS,
            "tokens_criados": criados,
            "detalhes_financeiros_pib": detalhes,
            "vagas_restantes_mundo": limite - int(banco["total_vagas_ocupadas"]),
        }


def validar_e_vincular_no(
    token_soberano: str,
    hardware_id_atual: str,
    categoria_mercado: str,
    latitude_atual: Optional[float] = None,
    longitude_atual: Optional[float] = None,
    autorizacao_proprietario_code: Optional[str] = None,
    ip_cliente: Optional[str] = None,
    exigir_ip_valido: bool = False,
) -> dict[str, Any]:
    ctx = _resolver_contexto_ip(ip_cliente, categoria_mercado, latitude_atual, longitude_atual, exigir_ip_valido)
    if ctx["status"] != "ok":
        return {"status": ctx["codigo_erro"], "status_licenca": "bloqueada", "mensagem": ctx["mensagem"]}
    lat_ef, lon_ef = ctx["latitude"], ctx["longitude"]
    fonte_geo = str(ctx.get("fonte_geo") or "")
    tiers = CONFIGURACAO["GLOBAL_SOVEREIGN_TIERS"]
    raio = float(tiers["raio_exclusividade_km"])

    with trava_exclusiva_banco():
        banco = carregar_banco_tokens()
        ativos = cast(dict[str, Any], banco["tokens_ativos"])
        if token_soberano not in ativos:
            return {"status": "negado", "status_licenca": "invalida", "mensagem": "Token inválido ou inexistente."}
        dados = cast(dict[str, Any], ativos[token_soberano])
        if dados.get("status") != "ATIVO":
            return {
                "status": "negado",
                "status_licenca": "revogada",
                "motivo_revogacao": dados.get("motivo_revogacao"),
                "mensagem": "Token suspenso ou revogado.",
            }
        atraso = verificar_bloqueio_por_atraso(
            dados.get("data_vencimento"), int(dados.get("prazo_tolerancia_atraso_dias", PRAZO_BLOQUEIO_ATRASO_DIAS))
        )
        if atraso["bloqueado"]:
            return {
                "status": atraso["status"],
                "status_licenca": "expirada",
                "data_vencimento": dados.get("data_vencimento"),
                "mensagem": atraso["mensagem"],
                "dias_atraso": atraso["dias_atraso"],
                "limite_dias": atraso["limite_dias"],
                "penalidade_automatica": False,
            }

        status_can = str(atraso.get("status_licenca") or "ativa")
        nos = cast(list[dict[str, Any]], dados["nos_registrados"])
        limite_nos = int(dados.get("nos_permitidos", 1))
        raio_no = float(dados.get("raio_perimetro_no_km", tiers.get("raio_perimetro_no_km", RAIO_PERIMETRO_NO_KM_PADRAO)))

        for no in nos:
            if no.get("hwid") == hardware_id_atual:
                if (
                    raio_no > 0
                    and fonte_geo != "fallback_sem_ip_publico"
                    and no.get("lat") is not None
                    and no.get("lon") is not None
                    and lat_ef is not None
                    and lon_ef is not None
                ):
                    dist = calcular_distancia_haversine_km(float(no["lat"]), float(no["lon"]), float(lat_ef), float(lon_ef))
                    if dist > raio_no:
                        return {
                            "status": "bloqueado_por_perimetro",
                            "status_licenca": "bloqueada",
                            "mensagem": f"Fora do perímetro do nó de {raio_no:.0f} km ({dist:.2f} km).",
                            "penalidade_automatica": False,
                        }
                return {
                    "status": "liberado",
                    "status_licenca": status_can,
                    "data_vencimento": dados.get("data_vencimento"),
                    "dias_atraso": atraso["dias_atraso"],
                    "nos_ativos": len(nos),
                    "nos_limite": limite_nos,
                    "mensagem": "Nó autenticado via Token Soberano (12 Meses).",
                }

        if lat_ef is not None and lon_ef is not None:
            lat1, lon1 = float(lat_ef), float(lon_ef)
            for area in cast(list[dict[str, Any]], banco["areas_seladas_100km"]):
                if area.get("lat") is not None and area.get("lon") is not None:
                    dist_a = calcular_distancia_haversine_km(lat1, lon1, float(area["lat"]), float(area["lon"]))
                    if dist_a <= raio:
                        if area.get("token_titular") == token_soberano:
                            ok, msg = autorizar_terceiro_na_area(
                                banco, area, token_soberano, hardware_id_atual, autorizacao_proprietario_code
                            )
                            if not ok:
                                return {"status": "bloqueado_area_selada", "status_licenca": "bloqueada", "mensagem": msg, "penalidade_automatica": False}
                        else:
                            return {
                                "status": "bloqueado_definitivo_100km",
                                "status_licenca": "bloqueada",
                                "mensagem": f"Área selada ({dist_a:.2f} km de {raio:.0f} km).",
                                "penalidade_automatica": False,
                            }
            for tk, tv in ativos.items():
                if tk != token_soberano and isinstance(tv, dict) and tv.get("status") == "ATIVO":
                    for no_o in cast(list[dict[str, Any]], tv.get("nos_registrados", [])):
                        if no_o.get("lat") is not None and no_o.get("lon") is not None:
                            dist_o = calcular_distancia_haversine_km(lat1, lon1, float(no_o["lat"]), float(no_o["lon"]))
                            if dist_o < raio:
                                return {
                                    "status": "bloqueado_por_geodefesa",
                                    "status_licenca": "bloqueada",
                                    "mensagem": f"A {dist_o:.2f} km de Hub protegido ({raio:.0f} km).",
                                    "detalhe_bloqueio": registrar_bloqueio_sem_multa(categoria_mercado, categoria_mercado),
                                    "penalidade_automatica": False,
                                    "kill_switch_sinal": PROTOCOLOS_SEGURANCA["KILL_SWITCH"],
                                }

        if len(nos) < limite_nos:
            nos.append({
                "hwid": hardware_id_atual,
                "lat": lat_ef,
                "lon": lon_ef,
                "ip_origem": ctx["ip"],
                "fonte_geo": ctx["fonte_geo"],
                "data_registro": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            })
            dados["nos_registrados"] = nos
            dados["fechado_definitivamente"] = True
            if lat_ef is not None and lon_ef is not None:
                cast(list[dict[str, Any]], banco["areas_seladas_100km"]).append({
                    "token_titular": token_soberano,
                    "titular": dados.get("titular"),
                    "lat": float(lat_ef),
                    "lon": float(lon_ef),
                    "raio_km": raio,
                    "fechado_definitivamente": True,
                    "autorizacoes_expressas": [],
                    "data_selagem": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                })
            salvar_banco_tokens(banco)
            return {
                "status": "liberado",
                "status_licenca": status_can,
                "data_vencimento": dados.get("data_vencimento"),
                "mensagem": f"Nó registrado e área de {raio:.0f} km selada ({len(nos)}/{limite_nos}).",
                "nos_ativos": len(nos),
                "nos_limite": limite_nos,
                "area_selada_km": raio,
            }

        return {"status": "bloqueado", "status_licenca": "bloqueada", "mensagem": f"Limite de {limite_nos} nó por vaga atingido."}



# --- COFRE DE TOKENS & CONTROLE ADMIN TTC GLOBAL ---
ARQUIVO_COFRE_EMISSOES: str = os.path.join(BASE_DIR, "cofre_emissoes_licencas.json")
ARQUIVO_ESTADO_ADMIN: str = os.path.join(BASE_DIR, "estado_sistema_admin.json")
def registrar_no_cofre_emissao(
    tokens: list[str],
    titular: str,
    mercado: str,
    plano: str,
    origem: str = "emissao",
    reserva_id: Optional[str] = None,
    email_cliente: Optional[str] = None,
    data_vencimento: Optional[str] = None,
) -> dict[str, Any]:
    with trava_exclusiva_banco():
        registros: list[dict[str, Any]] = []
        if os.path.exists(ARQUIVO_COFRE_EMISSOES):
            try:
                with open(ARQUIVO_COFRE_EMISSOES, "r", encoding="utf-8") as f:
                    bruto = json.load(f)
                    if isinstance(bruto, list):
                        registros = bruto
            except Exception:
                registros = []
        entrada = {
            "id_emissao": f"COFRE-{uuid.uuid4().hex[:10].upper()}",
            "data_criacao": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "origem": origem,
            "reserva_id": reserva_id,
            "titular": titular,
            "email_cliente": email_cliente or "",
            "mercado": (mercado or "").upper(),
            "plano": plano,
            "tokens": list(tokens),
            "data_vencimento": data_vencimento,
            "reenvios": 0,
            "ultimo_reenvio": None,
        }
        registros.insert(0, entrada)
        tmp = ARQUIVO_COFRE_EMISSOES + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(registros, f, indent=2, ensure_ascii=False)
        os.replace(tmp, ARQUIVO_COFRE_EMISSOES)
        return entrada
def consultar_cofre_emissoes(busca: str = "") -> list[dict[str, Any]]:
    if not os.path.exists(ARQUIVO_COFRE_EMISSOES):
        return []
    try:
        with open(ARQUIVO_COFRE_EMISSOES, "r", encoding="utf-8") as f:
            registros = json.load(f)
        if not isinstance(registros, list):
            return []
    except Exception:
        return []
    termo = (busca or "").strip().lower()
    if not termo:
        return registros
    return [r for r in registros if termo in json.dumps(r, ensure_ascii=False).lower()]
def ler_estado_sistema_admin() -> dict[str, Any]:
    if os.path.exists(ARQUIVO_ESTADO_ADMIN):
        try:
            with open(ARQUIVO_ESTADO_ADMIN, "r", encoding="utf-8") as f:
                dados = json.load(f)
                if isinstance(dados, dict):
                    dados.setdefault("bloqueado_global", False)
                    dados.setdefault("tokens_bloqueados", [])
                    dados.setdefault("bypass_date", None)
                    dados.setdefault("motivo", "")
                    return dados
        except Exception:
            pass
    return {
        "bloqueado_global": False,
        "tokens_bloqueados": [],
        "bypass_date": None,
        "motivo": "",
    }
def alterar_controle_acesso_admin(
    acao: str,
    token: Optional[str] = None,
    motivo: Optional[str] = None,
    bypass_date: Optional[str] = None,
) -> dict[str, Any]:
    acao_norm = (acao or "").strip().lower()
    with trava_exclusiva_banco():
        estado = ler_estado_sistema_admin()
        banco = carregar_banco_tokens()
        ativos = cast(dict[str, Any], banco.get("tokens_ativos") or {})
        if token:
            tok = token.strip()
            bloqueados = set(estado.get("tokens_bloqueados") or [])
            if acao_norm == "bloquear":
                bloqueados.add(tok)
                if tok in ativos and isinstance(ativos[tok], dict):
                    ativos[tok]["status"] = "SUSPENSO_ADMIN"
                    ativos[tok]["status_licenca"] = "bloqueada"
                    ativos[tok]["motivo_revogacao"] = motivo or "Bloqueado pelo admin TTC"
            elif acao_norm == "desbloquear":
                bloqueados.discard(tok)
                if tok in ativos and isinstance(ativos[tok], dict):
                    ativos[tok]["status"] = "ATIVO"
                    ativos[tok]["status_licenca"] = "ativa"
                    ativos[tok].pop("motivo_revogacao", None)
            estado["tokens_bloqueados"] = sorted(bloqueados)
            salvar_banco_tokens(banco)
        elif acao_norm in {"bloquear", "desbloquear"}:
            estado["bloqueado_global"] = (acao_norm == "bloquear")
        if bypass_date is not None:
            estado["bypass_date"] = bypass_date
        estado["motivo"] = motivo or ""
        estado["atualizado_em"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        tmp = ARQUIVO_ESTADO_ADMIN + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(estado, f, indent=2, ensure_ascii=False)
        os.replace(tmp, ARQUIVO_ESTADO_ADMIN)
        return estado


if __name__ == "__main__":
    GerenciadorLicenciamentoForensico().executar_auditoria_completa()