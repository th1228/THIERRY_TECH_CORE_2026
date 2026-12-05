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

# config_pagamentos.py

import hashlib
import json
import os
from datetime import datetime, timedelta

ARQUIVO_ESTADO_PAGAMENTOS = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "estado_pagamentos_soberanos.json",
)

# Links Stripe principais do ecossistema
PAYMENT_LINKS = {
    "global_usd": "https://buy.stripe.com/dRm7sLc9A8XCbbCckzeZ20b",
    "global_eur": "https://buy.stripe.com/dRmaEX4H80r64Ne1FVeZ20c",
    "global_estrategica": "https://buy.stripe.com/3cI6oHehIfm05Ri98neZ207",
    "global_supremacy": "https://buy.stripe.com/eVq4gz7Tkgq44Ne2JZeZ205",
    "us_premium": "https://buy.stripe.com/4gM7sL8Xofm01B2fwLeZ206",
}

STRIPE_PRODUCTS = {
    # Licenciamento Global / USD (Américas, Oriente Médio, Ásia e escopo global padrão)
    "LICENCA_GLOBAL_USD": {
        "name": "LICENÇA TCC GLOBAL — SOVEREIGN GLOBAL (USD)",
        "price": 999999.00,
        "currency": "usd",
        "interval": "year",
        "payment_link": PAYMENT_LINKS["global_usd"],
        "active": True,
    },
    # Licenciamento Europa / Zona Euro (EUR)
    "LICENCA_GLOBAL_EUR": {
        "name": "LICENÇA TCC GLOBAL — SOVEREIGN EUROPE (EUR)",
        "price": 999999.00,
        "currency": "eur",
        "interval": "year",
        "payment_link": PAYMENT_LINKS["global_eur"],
        "active": True,
    },
}

# Aliases temporários para retrocompatibilidade com chamadas antigas
STRIPE_PRODUCTS["LICENCA_MONACO_USD"] = STRIPE_PRODUCTS["LICENCA_GLOBAL_USD"]
STRIPE_PRODUCTS["LICENCA_MONACO_EUR"] = STRIPE_PRODUCTS["LICENCA_GLOBAL_EUR"]

# 17 Praças / Enclaves com moeda (EUR ou USD) e PIB per capita de referência (USD)
PRACAS_17_CONFIG = {
    "MC": {"praca": "Mônaco", "moeda": "EUR", "pib_per_capita_usd": 240000.0},
    "LU": {"praca": "Luxemburgo", "moeda": "EUR", "pib_per_capita_usd": 135000.0},
    "CH": {"praca": "Suíça (Zurique / Genebra)", "moeda": "USD", "pib_per_capita_usd": 100000.0},
    "NO": {"praca": "Noruega", "moeda": "USD", "pib_per_capita_usd": 88000.0},
    "SG": {"praca": "Singapura", "moeda": "USD", "pib_per_capita_usd": 88000.0},
    "US": {"praca": "Estados Unidos (NY / NJ)", "moeda": "USD", "pib_per_capita_usd": 85000.0},
    "QA": {"praca": "Catar (Doha)", "moeda": "USD", "pib_per_capita_usd": 80000.0},
    "AU": {"praca": "Austrália (Sydney)", "moeda": "USD", "pib_per_capita_usd": 65000.0},
    "HK": {"praca": "Hong Kong", "moeda": "USD", "pib_per_capita_usd": 54000.0},
    "DE": {"praca": "Alemanha (Frankfurt)", "moeda": "EUR", "pib_per_capita_usd": 54000.0},
    "AE": {"praca": "Emirados Árabes (Dubai)", "moeda": "USD", "pib_per_capita_usd": 53000.0},
    "UK": {"praca": "Reino Unido (Londres)", "moeda": "USD", "pib_per_capita_usd": 51000.0},
    "FR": {"praca": "França (Paris)", "moeda": "EUR", "pib_per_capita_usd": 46000.0},
    "EU": {"praca": "União Europeia (Hub Euro)", "moeda": "EUR", "pib_per_capita_usd": 44000.0},
    "KR": {"praca": "Coreia do Sul (Seul)", "moeda": "USD", "pib_per_capita_usd": 36000.0},
    "JP": {"praca": "Japão (Tóquio)", "moeda": "USD", "pib_per_capita_usd": 34000.0},
    "BR": {"praca": "Brasil (São Paulo)", "moeda": "USD", "pib_per_capita_usd": 11000.0},
}

PIB_BASE_REFERENCIA_USD = 50000.0


def obter_link_pagamento(regiao="global"):
    """
    Retorna o produto e link de pagamento Stripe conforme a região/moeda
    ('europe'/'europa'/'eur' -> EUR; demais -> USD global).
    """
    chave = (regiao or "global").strip().lower()
    if chave in {"europe", "europa", "eur", "mc", "lu", "de", "fr", "eu"}:
        return STRIPE_PRODUCTS["LICENCA_GLOBAL_EUR"]
    return STRIPE_PRODUCTS["LICENCA_GLOBAL_USD"]


def calcular_preco_praca(codigo_praca, quantidade=1):
    """Calcula o preço unitário e total da licença na moeda da praça (EUR ou USD) ajustado pelo PIB."""
    qtd = max(1, int(quantidade))
    cod = (codigo_praca or "US").strip().upper()
    info = PRACAS_17_CONFIG.get(cod)
    if not info:
        return {"status": "erro", "mensagem": f"Praça '{cod}' não encontrada nas 17 praças configuradas."}

    fator_pib = round(max(1.0, float(info["pib_per_capita_usd"]) / PIB_BASE_REFERENCIA_USD), 2)
    produto = obter_link_pagamento(info["moeda"])
    valor_base = float(produto["price"])
    valor_unitario = round(valor_base * fator_pib, 2)
    valor_total = round(valor_unitario * qtd, 2)

    return {
        "status": "sucesso",
        "codigo_praca": cod,
        "praca": info["praca"],
        "moeda": info["moeda"].upper(),
        "pib_per_capita_usd": float(info["pib_per_capita_usd"]),
        "fator_pib": fator_pib,
        "quantidade": qtd,
        "valor_unitario": valor_unitario,
        "valor_total": valor_total,
        "payment_link": produto["payment_link"],
        "produto_nome": produto["name"],
    }


def _carregar_estado_pagamentos():
    if os.path.exists(ARQUIVO_ESTADO_PAGAMENTOS):
        try:
            with open(ARQUIVO_ESTADO_PAGAMENTOS, "r", encoding="utf-8") as f:
                dados = json.load(f)
                dados.setdefault("eventos_processados", {})
                dados.setdefault("reservas", {})
                dados.setdefault("pagamentos_confirmados", {})
                dados.setdefault("estornos_e_falhas", [])
                return dados
        except Exception:
            pass
    return {
        "eventos_processados": {},
        "reservas": {},
        "pagamentos_confirmados": {},
        "estornos_e_falhas": [],
    }


def _salvar_estado_pagamentos(dados):
    temp = ARQUIVO_ESTADO_PAGAMENTOS + ".tmp"
    with open(temp, "w", encoding="utf-8") as f:
        json.dump(dados, f, indent=4, ensure_ascii=False)
    os.replace(temp, ARQUIVO_ESTADO_PAGAMENTOS)


def calcular_hash_evento(payload_bruto):
    if isinstance(payload_bruto, (bytes, bytearray)):
        raw = bytes(payload_bruto)
    elif isinstance(payload_bruto, str):
        raw = payload_bruto.encode("utf-8")
    else:
        raw = json.dumps(payload_bruto, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def registrar_reserva_pagamento(reserva_id, comprador_nome, codigo_praca, quantidade=1, ttl_minutos=30):
    """Registra intenção/reserva temporária com expiração para não travar vaga indefinidamente."""
    estado = _carregar_estado_pagamentos()
    agora = datetime.utcnow()
    expira_em = (agora + timedelta(minutes=max(1, int(ttl_minutos)))).isoformat()
    cotacao = calcular_preco_praca(codigo_praca, quantidade)
    if cotacao["status"] != "sucesso":
        return cotacao

    estado["reservas"][reserva_id] = {
        "reserva_id": reserva_id,
        "comprador_nome": comprador_nome,
        "codigo_praca": cotacao["codigo_praca"],
        "moeda": cotacao["moeda"],
        "quantidade": cotacao["quantidade"],
        "valor_total": cotacao["valor_total"],
        "status": "PENDENTE",
        "criada_em": agora.isoformat(),
        "expira_em": expira_em,
        "atualizada_em": agora.isoformat(),
    }
    _salvar_estado_pagamentos(estado)
    return {"status": "sucesso", "reserva": estado["reservas"][reserva_id], "cotacao": cotacao}


def confirmar_evento_webhook_verificado(event_id, tipo_evento, reserva_id, payload_verificado=None, assinatura_valida=False):
    """
    Confirma pagamento SOMENTE via evento de gateway previamente verificado,
    bloqueando eventos duplicados pelo event_id.
    """
    if not assinatura_valida:
        return {"status": "negado", "motivo": "assinatura_webhook_invalida"}

    if not event_id or not str(event_id).strip():
        return {"status": "negado", "motivo": "event_id_ausente"}

    estado = _carregar_estado_pagamentos()
    eid = str(event_id).strip()
    if eid in estado["eventos_processados"]:
        return {
            "status": "duplicado_ignorado",
            "event_id": eid,
            "registro_anterior": estado["eventos_processados"][eid],
        }

    agora_iso = datetime.utcnow().isoformat()
    digest = calcular_hash_evento(payload_verificado or {"event_id": eid, "tipo": tipo_evento, "reserva_id": reserva_id})

    estado["eventos_processados"][eid] = {
        "event_id": eid,
        "tipo_evento": tipo_evento,
        "reserva_id": reserva_id,
        "payload_sha256": digest,
        "processado_em": agora_iso,
    }

    reserva = estado["reservas"].get(reserva_id)
    if tipo_evento in {"checkout.session.completed", "payment_intent.succeeded", "invoice.paid"}:
        if reserva:
            reserva["status"] = "PAGO"
            reserva["atualizada_em"] = agora_iso
        estado["pagamentos_confirmados"][reserva_id or eid] = {
            "event_id": eid,
            "reserva_id": reserva_id,
            "confirmado_em": agora_iso,
            "payload_sha256": digest,
        }
        _salvar_estado_pagamentos(estado)
        return {"status": "confirmado", "event_id": eid, "reserva_id": reserva_id}

    if tipo_evento in {"payment_intent.payment_failed", "checkout.session.expired", "charge.refunded", "charge.dispute.created"}:
        if reserva:
            reserva["status"] = "CANCELADO_OU_ESTORNADO"
            reserva["atualizada_em"] = agora_iso
        estado["estornos_e_falhas"].append({
            "event_id": eid,
            "tipo_evento": tipo_evento,
            "reserva_id": reserva_id,
            "registrado_em": agora_iso,
        })
        _salvar_estado_pagamentos(estado)
        return {"status": "reversao_registrada", "event_id": eid, "reserva_id": reserva_id, "tipo_evento": tipo_evento}

    _salvar_estado_pagamentos(estado)
    return {"status": "ignorado_nao_relevante", "event_id": eid, "tipo_evento": tipo_evento}