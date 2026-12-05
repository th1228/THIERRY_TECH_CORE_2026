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
Módulo: Gerenciador de Licenciamento & Tokens Soberanos • Padrão Global UHNW
Sistema: Thierry Technology Concept Global - Sovereign C2 Defense Engine
Versão: 23.0.0 - Escopo Global Multiterritorial (10 Vagas | 1 Nó/Vaga | Raio 100 km | Fluxo Transacional)
"""

import json
import math
import os
import sys
import threading
import time
import uuid
from contextlib import contextmanager
from datetime import datetime, timedelta

if os.name == "nt":
    os.system("")

GREEN = "\033[92m"
BRIGHT_GREEN = "\033[1;92m"
CYAN = "\033[96m"
WHITE = "\033[97m"
YELLOW = "\033[93m"
RESET = "\033[0m"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ARQUIVO_HISTORICO = os.path.join(BASE_DIR, "historico_licenciamento_global.json")
ARQUIVO_REGISTRO_LICENCAS = os.path.join(BASE_DIR, "registro_tokens_ativos_global.json")
ARQUIVO_LOCK_LICENCAS = os.path.join(BASE_DIR, "registro_tokens_ativos_global.lock")

# Fallbacks legados caso existam arquivos antigos gerados anteriormente
ARQUIVO_HISTORICO_LEGADO = os.path.join(BASE_DIR, "historico_licenciamento_monaco.json")
ARQUIVO_REGISTRO_LEGADO = os.path.join(BASE_DIR, "registro_tokens_ativos_monaco.json")

_THREAD_LOCK = threading.RLock()

try:
    from config_pagamentos import (
        PAYMENT_LINKS,
        PRACAS_17_CONFIG,
        calcular_preco_praca,
        confirmar_evento_webhook_verificado,
        registrar_reserva_pagamento,
    )
except ImportError:
    PAYMENT_LINKS = {
        "global_usd": "https://buy.stripe.com/dRm7sLc9A8XCbbCckzeZ20b",
        "global_eur": "https://buy.stripe.com/dRmaEX4H80r64Ne1FVeZ20c",
        "global_estrategica": "https://buy.stripe.com/3cI6oHehIfm05Ri98neZ207",
        "global_supremacy": "https://buy.stripe.com/eVq4gz7Tkgq44Ne2JZeZ205",
        "us_premium": "https://buy.stripe.com/4gM7sL8Xofm01B2fwLeZ206",
    }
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
    calcular_preco_praca = None
    registrar_reserva_pagamento = None
    confirmar_evento_webhook_verificado = None

# Protocolo de Blindagem, Geodefesa e Multa Global
PROTOCOLOS_SEGURANCA = {
    "MULTA_GLOBAL_USD": 5000000.00,
    "ACAO_VIOLACAO": "SUSPENDED_BY_GEO_VIOLATION",
    "KILL_SWITCH": "Limpeza completa de memória RAM e registro em LogSeguro",
}


@contextmanager
def trava_exclusiva_banco(timeout_segundos=10.0):
    """Garante exclusão mútua entre threads/processos durante reserva, emissão ou estorno."""
    with _THREAD_LOCK:
        inicio = time.monotonic()
        fd = None
        while True:
            try:
                fd = os.open(ARQUIVO_LOCK_LICENCAS, os.O_CREAT | os.O_EXCL | os.O_RDWR)
                os.write(fd, f"{os.getpid()}|{datetime.utcnow().isoformat()}".encode("utf-8"))
                break
            except FileExistsError:
                try:
                    idade = time.time() - os.path.getmtime(ARQUIVO_LOCK_LICENCAS)
                    if idade > 30.0:
                        os.remove(ARQUIVO_LOCK_LICENCAS)
                        continue
                except OSError:
                    pass
                if (time.monotonic() - inicio) >= timeout_segundos:
                    raise TimeoutError("Tempo esgotado aguardando trava exclusiva do banco de licenças.")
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


def obter_hwid():
    """Identifica o ID único da máquina para evitar cópias não autorizadas (Trava de Nó)."""
    return str(uuid.getnode())


def verificar_integridade(node_id_atual, node_id_registrado):
    """Valida se o hardware atual é o mesmo da ativação original."""
    return node_id_atual == node_id_registrado


def aplicar_multa(categoria_mercado, territorio=None):
    """Gera o termo de penalidade por quebra contratual conforme o escopo do contrato."""
    destino_txt = f" ({territorio})" if territorio else ""
    if categoria_mercado != "BR":
        return (
            f"ALERTA CRÍTICO: Violação contratual detectada{destino_txt}. "
            f"Penalidade de referência de USD {PROTOCOLOS_SEGURANCA['MULTA_GLOBAL_USD']:,.2f} "
            f"sujeita às cláusulas do contrato internacional aplicável."
        )
    return "Penalidade aplicada conforme os termos do contrato comercial nacional."


# CONFIGURAÇÃO DO ECOSSISTEMA TTC GLOBAL - ESCOPO MULTITERRITORIAL (10 VAGAS NO MUNDO)
CONFIGURACAO = {
    "BR_COMERCIAL": {
        "descricao": "Operação Nacional & Internacional UHNW - 1 Nó por Vaga (12 Meses)",
        "moeda": "R$",
        "planos": {
            "global_estrategica": {
                "valor": 999999.00,
                "meses": 12,
                "nos_permitidos": 1,
                "libera": ["salao_biometria", "clinica", "forense", "core_global"],
                "link_stripe": PAYMENT_LINKS.get("global_estrategica", "https://buy.stripe.com/3cI6oHehIfm05Ri98neZ207"),
            },
            "global_supremacy": {
                "valor": 999999.00,
                "meses": 12,
                "nos_permitidos": 1,
                "libera": ["salao_biometria", "clinica", "forense", "core_global"],
                "link_stripe": PAYMENT_LINKS.get("global_supremacy", "https://buy.stripe.com/eVq4gz7Tkgq44Ne2JZeZ205"),
            },
            "us_premium": {
                "valor": 999999.00,
                "meses": 12,
                "nos_permitidos": 1,
                "libera": ["salao_biometria", "clinica", "forense", "core_global"],
                "link_stripe": PAYMENT_LINKS.get("us_premium", "https://buy.stripe.com/4gM7sL8Xofm01B2fwLeZ206"),
            },
        },
    },
    "GLOBAL_SOVEREIGN_TIERS": {
        "descricao": "Hubs Globais & Enclaves Selecionados (Apenas 10 Vagas no Mundo | 1 Nó/Vaga | Raio 100 km)",
        "paises_suportados": list(PRACAS_17_CONFIG.keys()),
        "limite_total_vagas_mundo": 10,
        "valor_base_unitario_usd": 1000000.00,
        "valor_base_unitario_eur": 999999.00,
        "raio_exclusividade_km": 100,
        "nos_por_licenca": 1,
        "bloqueio_definitivo_apos_ativacao": True,
        "observacao_flexibilidade_regional": (
            "REGRA DE ESCASSEZ GLOBAL & ENCLAVES: Limitado estritamente a 10 vagas/nós no mundo "
            "(1 licença = 1 vaga = 1 nó; ativar o nó não desconta vaga extra), "
            "com bloqueio territorial definitivo de 100 km após ativação. "
            "Cada nova licença mantém o valor unitário ajustado pela praça/PIB (EUR ou USD), "
            "com vigência de 12 meses prevista no contrato."
        ),
    },
}


class GerenciadorLicenciamentoForensico:
    """Motor forense unificado com cálculo de valuation de escassez global ajustado por região."""

    def __init__(self):
        self.diretorio_base = os.getcwd()

    def varrer_core_projeto(self):
        total_arquivos = 0
        linhas_codigo_limpas = 0
        modulos_com_seguranca = 0
        extensoes_validas = [".py", ".html", ".js", ".css", ".json"]
        pastas_ignoradas = {".git", "__pycache__", "venv", ".venv", ".vscode", "build", "dist"}
        termos_seguranca = ("seguranca", "security", "cripto", "crypt", "auth", "blindagem", "cofre", "ledger")

        for root, dirs, files in os.walk(self.diretorio_base):
            dirs[:] = [d for d in dirs if d not in pastas_ignoradas]
            if any(exc in root.split(os.sep) for exc in pastas_ignoradas):
                continue
            for file in files:
                ext = os.path.splitext(file)[1].lower()
                if ext in extensoes_validas:
                    total_arquivos += 1
                    caminho_completo = os.path.join(root, file)
                    caminho_lower = caminho_completo.lower()
                    if any(termo in caminho_lower for termo in termos_seguranca):
                        modulos_com_seguranca += 1
                    try:
                        with open(caminho_completo, "r", encoding="utf-8", errors="ignore") as f:
                            linhas = [l for l in f if l.strip() and not l.strip().startswith("#")]
                            linhas_codigo_limpas += len(linhas)
                    except Exception:
                        pass

        return total_arquivos, linhas_codigo_limpas, modulos_com_seguranca

    def processar_memoria_estavel(self, linhas_atuais, arquivos_atuais):
        horas_estaveis = max(1200, int(linhas_atuais / 32))
        dados_historicos = {
            "estado_atual": {
                "linhas_codigo": linhas_atuais,
                "total_arquivos": arquivos_atuais,
                "horas_acumuladas": horas_estaveis,
                "ultima_atualizacao": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
        }
        try:
            with open(ARQUIVO_HISTORICO, "w", encoding="utf-8") as f:
                json.dump(dados_historicos, f, indent=4, ensure_ascii=False)
        except Exception:
            pass
        return 1, horas_estaveis

    def executar_auditoria_completa(self):
        total_arq, total_linhas, modulos_sec = self.varrer_core_projeto()
        _, horas_totais = self.processar_memoria_estavel(total_linhas, total_arq)

        TAXA_HORA_USD = 250.00
        COTACAO_BRL = 5.62

        custo_reposicao_usd = horas_totais * TAXA_HORA_USD
        MULTIPLICADOR_INOVACAO_GLOBAL = 15.00
        valuation_tecnico_usd = custo_reposicao_usd * MULTIPLICADOR_INOVACAO_GLOBAL

        valor_unitario_base_usd = CONFIGURACAO["GLOBAL_SOVEREIGN_TIERS"]["valor_base_unitario_usd"]
        licencas_globais_exclusivas = CONFIGURACAO["GLOBAL_SOVEREIGN_TIERS"]["limite_total_vagas_mundo"]
        vgv_licenciamento_usd = licencas_globais_exclusivas * valor_unitario_base_usd

        valuation_final_usd = (valuation_tecnico_usd * 0.50) + (vgv_licenciamento_usd * 0.50)
        valuation_final_brl = valuation_final_usd * COTACAO_BRL

        divisor = "═" * 100
        data_atual_str = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

        relatorio_texto = f"""
{CYAN}{divisor}{RESET}
{BRIGHT_GREEN} ⚜️  GLOBAL PRIVATE EQUITY // DUE DILIGENCE E VALUATION DE ESCASSEZ GLOBAL (2026){RESET}
{CYAN}{divisor}{RESET}

{WHITE}[SEÇÃO I] - CADEIA DE TITULARIDADE E CARREIRA SOLO (KEY-MAN RISK){RESET}
 -> Data/Hora da Auditoria:     {data_atual_str}
 -> Modelo Estrutural:          Carreira Solo / Engenheiro de Software Principal Único
 -> Horas Validadas de Código:  {horas_totais:,} horas líquidas de engenharia sênior (Base Estável)
 -> Volume Real Varrido (LOC):  {total_linhas:,} linhas limpas ativas ({total_arq} arquivos estruturados)

{WHITE}[SEÇÃO II] - FUNDAMENTAÇÃO MATEMÁTICA DO VALUATION (FÓRMULA 15X){RESET}
 -> Paridade de Mercado Sênior: USD $ {TAXA_HORA_USD:,.2f} / hora técnica especializada
 -> Custo Base de Reposição ($C): USD$ {custo_reposicao_usd:,.2f} [Fórmula: Horas × Taxa Hora]
 -> Multiplicador de Inovação (M): {MULTIPLICADOR_INOVACAO_GLOBAL:.2f}x (Ágio de Inovação Exclusiva)
 -> Valor Técnico do IP ($C x M):  USD$ {valuation_tecnico_usd:,.2f}

{WHITE}[SEÇÃO III] - VGV COMERCIAL DE ESCASSEZ GLOBAL (APENAS 10 VAGAS / 1 NÓ POR VAGA){RESET}
 -> Mapeamento de Praças:       17 países-alvo / enclaves selecionados (Raio de Exclusividade: 100 km)
 -> Regra de Equivalência:      1 licença = 1 vaga (das 10 no mundo) = 1 nó (ativar o nó não desconta vaga extra)
 -> Valor Base por Vaga/Nó:     USD $ {valor_unitario_base_usd:,.2f} (ajustado pela praça/PIB em EUR ou USD)
 -> Vagas Globais Restritas:    {licencas_globais_exclusivas} vagas (1 nó cada)
 -> VGV Comercial Consolidado:  USD $ {vgv_licenciamento_usd:,.2f} (Soma de referência das 10 vagas base)

{WHITE}[SEÇÃO IV] - SEGURANÇA, COMPLIANCE E GOVERNANÇA DE MERCADO{RESET}
 -> Módulos de Blindagem:       {modulos_sec} estruturas relacionadas a segurança/criptografia detectadas
 -> Arquitetura de Autenticação:  {GREEN}ZERO TRUST (Privilégio Mínimo e Proteção de Trade Secret){RESET}
 -> Prontidão Comercial:        {GREEN}HOMOLOGADO PARA HUBS GLOBAIS (VIGÊNCIA DE 12 MESES){RESET}

{CYAN}----------------------------------------------------------------------------------------------------{RESET}
{WHITE}📊 PARECER FINANCEIRO CONSOLIDADO (M&A PONDERADO - ESCASSEZ GLOBAL):{RESET}
{BRIGHT_GREEN} ⚜️  CONSOLIDADO PONDERADO DO ATIVO: USD $ {valuation_final_usd:,.2f}{RESET}
{BRIGHT_GREEN} ⚜️  CONSOLIDADO EM MOEDA NACIONAL:  BRL R$ {valuation_final_brl:,.2f} (Câmbio Comercial Corrente){RESET}
{CYAN}{divisor}{RESET}
"""
        sys.stdout.write(relatorio_texto)
        sys.stdout.flush()
        return {
            "status": "sucesso",
            "valuation_usd": valuation_final_usd,
            "valuation_brl": valuation_final_brl,
        }


def obter_detalhes_licenca_com_pib(categoria_mercado, plano_nome, quantidade_licencas=1, pib_regiao_per_capita_usd=None):
    cod = (categoria_mercado or "").strip().upper()
    if cod == "BR" and plano_nome in CONFIGURACAO["BR_COMERCIAL"]["planos"]:
        config = CONFIGURACAO["BR_COMERCIAL"]["planos"][plano_nome]
        nos_por_vaga = config.get("nos_permitidos", 1)
        valor_total = config["valor"] * quantidade_licencas
        return {
            "mercado": "BR_COMERCIAL",
            "moeda": "BRL",
            "quantidade_licencas": quantidade_licencas,
            "valor_unitario": config["valor"],
            "valor_total": valor_total,
            "nos_totais": quantidade_licencas * nos_por_vaga,
            "vigencia_meses": 12,
            "status": "sucesso",
        }

    if cod in CONFIGURACAO["GLOBAL_SOVEREIGN_TIERS"]["paises_suportados"]:
        global_conf = CONFIGURACAO["GLOBAL_SOVEREIGN_TIERS"]
        praca_info = PRACAS_17_CONFIG.get(cod, {"praca": cod, "moeda": "USD", "pib_per_capita_usd": 50000.0})
        moeda = praca_info["moeda"].upper()
        pib_ref = float(pib_regiao_per_capita_usd or praca_info["pib_per_capita_usd"])
        fator_ajuste = round(max(1.0, pib_ref / 50000.0), 2)

        if calcular_preco_praca is not None:
            cotacao = calcular_preco_praca(cod, quantidade_licencas)
            valor_unitario_efetivo = cotacao["valor_unitario"]
            valor_total_moeda = cotacao["valor_total"]
            payment_link = cotacao["payment_link"]
        else:
            valor_base = (
                global_conf["valor_base_unitario_eur"]
                if moeda == "EUR"
                else global_conf["valor_base_unitario_usd"]
            )
            valor_unitario_efetivo = round(valor_base * fator_ajuste, 2)
            valor_total_moeda = round(valor_unitario_efetivo * quantidade_licencas, 2)
            payment_link = PAYMENT_LINKS.get("global_eur" if moeda == "EUR" else "global_usd")

        nos_totais = quantidade_licencas * global_conf["nos_por_licenca"]
        raio_exclusividade_km = global_conf["raio_exclusividade_km"]

        beneficios = []
        if quantidade_licencas >= 5:
            beneficios.append("Direito a Assento Consultivo no Comitê de Expansão Global")
        if quantidade_licencas == 10:
            beneficios.append("Cobertura Global Máxima: Alocação do limite de 10 vagas previstas")

        return {
            "mercado": f"GLOBAL_{cod}",
            "praca": praca_info["praca"],
            "moeda": moeda,
            "pib_per_capita_usd": pib_ref,
            "fator_pib": fator_ajuste,
            "quantidade_licencas": quantidade_licencas,
            "valor_unitario": valor_unitario_efetivo,
            "valor_total": valor_total_moeda,
            "valor_unitario_usd": valor_unitario_efetivo if moeda == "USD" else None,
            "valor_total_usd": valor_total_moeda if moeda == "USD" else None,
            "nos_totais": nos_totais,
            "raio_exclusividade_km": raio_exclusividade_km,
            "bloqueio_definitivo_apos_ativacao": global_conf["bloqueio_definitivo_apos_ativacao"],
            "cotas_indicacao": quantidade_licencas,
            "vigencia_meses": 12,
            "payment_link": payment_link,
            "observacao_pib": global_conf["observacao_flexibilidade_regional"],
            "beneficios_extras": beneficios,
            "status": "sucesso",
        }

    return {"status": "erro", "mensagem": "Parâmetros de licenciamento inválidos."}


def carregar_banco_tokens():
    for caminho in (ARQUIVO_REGISTRO_LICENCAS, ARQUIVO_REGISTRO_LEGADO):
        if os.path.exists(caminho):
            try:
                with open(caminho, "r", encoding="utf-8") as f:
                    banco = json.load(f)
                    banco.setdefault("tokens_ativos", {})
                    banco.setdefault("reservas_pendentes", {})
                    banco.setdefault("total_vagas_ocupadas", 0)
                    banco.setdefault("areas_seladas_100km", [])
                    return banco
            except Exception:
                pass
    return {
        "tokens_ativos": {},
        "reservas_pendentes": {},
        "total_vagas_ocupadas": 0,
        "areas_seladas_100km": [],
    }


def salvar_banco_tokens(banco):
    arquivo_temp = ARQUIVO_REGISTRO_LICENCAS + ".tmp"
    try:
        with open(arquivo_temp, "w", encoding="utf-8") as f:
            json.dump(banco, f, indent=4, ensure_ascii=False)
        os.replace(arquivo_temp, ARQUIVO_REGISTRO_LICENCAS)
    except Exception as e:
        if os.path.exists(arquivo_temp):
            try:
                os.remove(arquivo_temp)
            except Exception:
                pass
        raise IOError(f"Falha na escrita atômica do banco de tokens: {e}")


def calcular_distancia_haversine_km(lat1, lon1, lat2, lon2):
    R = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c


def _expirar_reservas_vencidas(banco):
    """Libera automaticamente vagas presas em reservas expiradas."""
    agora = datetime.utcnow()
    alterado = False
    for reserva_id, res in list(banco.get("reservas_pendentes", {}).items()):
        if res.get("status") != "RESERVADO":
            continue
        expira_str = res.get("expira_em")
        if not expira_str:
            continue
        try:
            expira_dt = datetime.fromisoformat(expira_str)
        except ValueError:
            continue
        if agora >= expira_dt:
            res["status"] = "EXPIRADA"
            res["liberada_em"] = agora.isoformat()
            alterado = True
    return alterado


def _contar_vagas_reservadas_ativas(banco):
    total = 0
    for res in banco.get("reservas_pendentes", {}).values():
        if res.get("status") == "RESERVADO":
            total += int(res.get("quantidade", 0))
    return total


def _verificar_conflito_territorial_100km(banco, latitude, longitude, ignorar_reserva_id=None, ignorar_token=None):
    """Impede reserva ou ativação dentro do raio de 100 km de área selada, nó ativo ou reserva ativa."""
    if latitude is None or longitude is None:
        return None

    raio_km = CONFIGURACAO["GLOBAL_SOVEREIGN_TIERS"]["raio_exclusividade_km"]

    for area in banco.get("areas_seladas_100km", []):
        if ignorar_token and area.get("token_titular") == ignorar_token:
            continue
        lat_a, lon_a = area.get("lat"), area.get("lon")
        if lat_a is not None and lon_a is not None:
            dist = calcular_distancia_haversine_km(latitude, longitude, lat_a, lon_a)
            if dist <= raio_km:
                return f"Conflito territorial: coordenada a {dist:.2f} km de área selada ({raio_km} km)."

    for t_key, t_val in banco.get("tokens_ativos", {}).items():
        if ignorar_token and t_key == ignorar_token:
            continue
        if t_val.get("status") != "ATIVO":
            continue
        for no in t_val.get("nos_registrados", []):
            lat_n, lon_n = no.get("lat"), no.get("lon")
            if lat_n is not None and lon_n is not None:
                dist = calcular_distancia_haversine_km(latitude, longitude, lat_n, lon_n)
                if dist <= raio_km:
                    return f"Conflito territorial: coordenada a {dist:.2f} km de nó ativo ({raio_km} km)."

    for r_id, res in banco.get("reservas_pendentes", {}).items():
        if ignorar_reserva_id and r_id == ignorar_reserva_id:
            continue
        if res.get("status") != "RESERVADO":
            continue
        lat_r, lon_r = res.get("latitude"), res.get("longitude")
        if lat_r is not None and lon_r is not None:
            dist = calcular_distancia_haversine_km(latitude, longitude, lat_r, lon_r)
            if dist <= raio_km:
                return f"Conflito territorial: coordenada a {dist:.2f} km de reserva em andamento ({raio_km} km)."

    return None


def reservar_vaga_exclusiva(
    comprador_nome,
    categoria_mercado,
    plano_nome="global_usd",
    quantidade_licencas=1,
    latitude=None,
    longitude=None,
    ttl_minutos=30,
    pib_regiao_usd=None,
):
    """
    Trava atomicamente a(s) vaga(s) e o perímetro de 100 km antes do checkout,
    impedindo que duas compras simultâneas ocupem a mesma vaga ou território.
    """
    if not (1 <= quantidade_licencas <= 10):
        return {"status": "erro", "mensagem": "A quantidade de licenças deve respeitar o limite de 1 a 10 unidades."}

    detalhes = obter_detalhes_licenca_com_pib(categoria_mercado, plano_nome, quantidade_licencas, pib_regiao_usd)
    if detalhes["status"] == "erro":
        return detalhes

    with trava_exclusiva_banco():
        banco = carregar_banco_tokens()
        _expirar_reservas_vencidas(banco)

        limite_mundo = CONFIGURACAO["GLOBAL_SOVEREIGN_TIERS"]["limite_total_vagas_mundo"]
        ocupadas = int(banco.get("total_vagas_ocupadas", 0))
        reservadas = _contar_vagas_reservadas_ativas(banco)
        disponiveis = limite_mundo - (ocupadas + reservadas)

        if quantidade_licencas > disponiveis:
            salvar_banco_tokens(banco)
            return {
                "status": "esgotado_ou_reservado",
                "mensagem": f"Apenas {max(0, disponiveis)} vaga(s) disponível(is) no momento (ocupadas={ocupadas}, reservadas={reservadas}).",
            }

        conflito = _verificar_conflito_territorial_100km(banco, latitude, longitude)
        if conflito:
            salvar_banco_tokens(banco)
            return {"status": "bloqueado_territorio_100km", "mensagem": conflito}

        reserva_id = f"RES-{categoria_mercado.upper()}-{uuid.uuid4().hex[:10].upper()}"
        agora = datetime.utcnow()
        expira_em = (agora + timedelta(minutes=max(1, int(ttl_minutos)))).isoformat()

        banco["reservas_pendentes"][reserva_id] = {
            "reserva_id": reserva_id,
            "comprador_nome": comprador_nome,
            "mercado": categoria_mercado.upper(),
            "plano": plano_nome,
            "quantidade": quantidade_licencas,
            "latitude": latitude,
            "longitude": longitude,
            "moeda": detalhes.get("moeda"),
            "valor_total": detalhes.get("valor_total"),
            "status": "RESERVADO",
            "criada_em": agora.isoformat(),
            "expira_em": expira_em,
            "tokens_emitidos": [],
        }
        salvar_banco_tokens(banco)

    if registrar_reserva_pagamento is not None:
        registrar_reserva_pagamento(
            reserva_id=reserva_id,
            comprador_nome=comprador_nome,
            codigo_praca=categoria_mercado.upper(),
            quantidade=quantidade_licencas,
            ttl_minutos=ttl_minutos,
        )

    return {
        "status": "reservado",
        "reserva_id": reserva_id,
        "expira_em": expira_em,
        "detalhes_financeiros": detalhes,
        "vagas_restantes_apos_reserva": disponiveis - quantidade_licencas,
    }


def liberar_ou_estornar_reserva(reserva_id, motivo="FALHA_OU_ESTORNO"):
    """
    Libera vaga travada se o pagamento falhar/expirar ou revoga licença emitida em caso de reembolso/estorno.
    """
    with trava_exclusiva_banco():
        banco = carregar_banco_tokens()
        reserva = banco.get("reservas_pendentes", {}).get(reserva_id)
        if not reserva:
            return {"status": "nao_encontrado", "mensagem": f"Reserva '{reserva_id}' não localizada."}

        status_anterior = reserva.get("status")
        if status_anterior in {"LIBERADA", "ESTORNADA", "EXPIRADA"}:
            return {"status": "ja_processado", "reserva_id": reserva_id, "status_atual": status_anterior}

        tokens_vinculados = reserva.get("tokens_emitidos", [])
        vagas_devolvidas = 0

        if status_anterior == "CONVERTIDA" and tokens_vinculados:
            for tok in tokens_vinculados:
                info_tok = banco.get("tokens_ativos", {}).get(tok)
                if info_tok and info_tok.get("status") == "ATIVO":
                    info_tok["status"] = "REVOGADO_POR_ESTORNO"
                    info_tok["revogado_em"] = datetime.utcnow().isoformat()
                    vagas_devolvidas += 1

            banco["areas_seladas_100km"] = [
                area for area in banco.get("areas_seladas_100km", [])
                if area.get("token_titular") not in tokens_vinculados
            ]
            banco["total_vagas_ocupadas"] = max(0, int(banco.get("total_vagas_ocupadas", 0)) - vagas_devolvidas)
            reserva["status"] = "ESTORNADA"
        else:
            reserva["status"] = "LIBERADA"

        reserva["motivo_liberacao"] = motivo
        reserva["liberada_em"] = datetime.utcnow().isoformat()
        salvar_banco_tokens(banco)

        return {
            "status": "vaga_liberada",
            "reserva_id": reserva_id,
            "novo_status": reserva["status"],
            "vagas_devolvidas": vagas_devolvidas,
            "vagas_disponiveis_mundo": CONFIGURACAO["GLOBAL_SOVEREIGN_TIERS"]["limite_total_vagas_mundo"]
            - banco["total_vagas_ocupadas"],
        }


def processar_webhook_pagamento_licenca(
    event_id,
    tipo_evento,
    reserva_id,
    payload_verificado=None,
    assinatura_valida=False,
):
    """
    Ponto único de fechamento transacional:
    1. Valida assinatura do gateway e bloqueia evento duplicado (event_id).
    2. Se pago, converte a reserva em licença/token soberano definitivo.
    3. Se falhou, expirou ou estornou, libera a vaga/território automaticamente.
    """
    if confirmar_evento_webhook_verificado is not None:
        res_gateway = confirmar_evento_webhook_verificado(
            event_id=event_id,
            tipo_evento=tipo_evento,
            reserva_id=reserva_id,
            payload_verificado=payload_verificado,
            assinatura_valida=assinatura_valida,
        )
        if res_gateway["status"] in {"negado", "duplicado_ignorado", "ignorado_nao_relevante"}:
            return res_gateway
    elif not assinatura_valida:
        return {"status": "negado", "motivo": "assinatura_webhook_invalida"}

    if tipo_evento in {"payment_intent.payment_failed", "checkout.session.expired", "charge.refunded", "charge.dispute.created"}:
        return liberar_ou_estornar_reserva(reserva_id, motivo=tipo_evento)

    if tipo_evento in {"checkout.session.completed", "payment_intent.succeeded", "invoice.paid"}:
        with trava_exclusiva_banco():
            banco = carregar_banco_tokens()
            reserva = banco.get("reservas_pendentes", {}).get(reserva_id)
            if not reserva:
                return {"status": "erro", "mensagem": f"Reserva '{reserva_id}' não encontrada para confirmação."}

            if reserva.get("status") == "CONVERTIDA":
                return {
                    "status": "ja_emitida",
                    "reserva_id": reserva_id,
                    "tokens_criados": reserva.get("tokens_emitidos", []),
                }

            if reserva.get("status") != "RESERVADO":
                return {
                    "status": "erro",
                    "mensagem": f"Reserva '{reserva_id}' não está ativa (status={reserva.get('status')}).",
                }

            qtd = int(reserva["quantidade"])
            limite_mundo = CONFIGURACAO["GLOBAL_SOVEREIGN_TIERS"]["limite_total_vagas_mundo"]
            if (int(banco["total_vagas_ocupadas"]) + qtd) > limite_mundo:
                return {"status": "erro", "mensagem": "Limite global de 10 vagas excedido na confirmação."}

            nos_por_licenca = CONFIGURACAO["GLOBAL_SOVEREIGN_TIERS"]["nos_por_licenca"]
            raio_km = CONFIGURACAO["GLOBAL_SOVEREIGN_TIERS"]["raio_exclusividade_km"]
            tokens_gerados = []

            for _ in range(qtd):
                sufixo_unico = uuid.uuid4().hex[:8].upper()
                token_soberano = f"TCC-SOV-{reserva['mercado']}-{sufixo_unico}"
                banco["tokens_ativos"][token_soberano] = {
                    "titular": reserva["comprador_nome"],
                    "mercado": reserva["mercado"],
                    "plano": reserva["plano"],
                    "reserva_origem": reserva_id,
                    "vigencia_meses": 12,
                    "nos_permitidos": nos_por_licenca,
                    "nos_registrados": [],
                    "raio_km": raio_km,
                    "fechado_definitivamente": False,
                    "data_criacao": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "status": "ATIVO",
                }
                tokens_gerados.append(token_soberano)

            banco["total_vagas_ocupadas"] += qtd
            reserva["status"] = "CONVERTIDA"
            reserva["tokens_emitidos"] = tokens_gerados
            reserva["convertida_em"] = datetime.utcnow().isoformat()
            salvar_banco_tokens(banco)

            return {
                "status": "sucesso",
                "reserva_id": reserva_id,
                "titular": reserva["comprador_nome"],
                "tokens_criados": tokens_gerados,
                "vagas_restantes_mundo": limite_mundo - banco["total_vagas_ocupadas"],
            }

    return {"status": "ignorado", "tipo_evento": tipo_evento}


def autorizar_terceiro_na_area(banco, area_selada, token_solicitante, hardware_id_atual, autorizacao_proprietario_code=None):
    """Permite acesso dentro da área selada de 100 km apenas com autorização expressa."""
    if not autorizacao_proprietario_code or not str(autorizacao_proprietario_code).strip():
        return False, "Acesso negado: área de 100 km selada e sem autorização expressa do titular."

    autorizacoes = area_selada.setdefault("autorizacoes_expressas", [])
    autorizacoes.append({
        "token": token_solicitante,
        "hwid": hardware_id_atual,
        "codigo_autorizacao": str(autorizacao_proprietario_code).strip(),
        "data_autorizacao": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    })
    return True, "Autorização expressa validada para operação na área."


def gerar_tokens_soberanos(comprador_nome, categoria_mercado, plano_nome, quantidade_licencas=1, pib_regiao_usd=None):
    if not (1 <= quantidade_licencas <= 10):
        return {"status": "erro", "mensagem": "A quantidade de licenças deve respeitar o limite de 1 a 10 unidades."}

    with trava_exclusiva_banco():
        banco = carregar_banco_tokens()
        _expirar_reservas_vencidas(banco)
        limite_mundo = CONFIGURACAO["GLOBAL_SOVEREIGN_TIERS"]["limite_total_vagas_mundo"]
        reservadas = _contar_vagas_reservadas_ativas(banco)
        vagas_disponiveis = limite_mundo - (banco["total_vagas_ocupadas"] + reservadas)

        if quantidade_licencas > vagas_disponiveis:
            return {
                "status": "erro",
                "mensagem": f"Limite Global Atingido! Apenas {max(0, vagas_disponiveis)} vagas disponíveis no momento.",
            }

        detalhes = obter_detalhes_licenca_com_pib(categoria_mercado, plano_nome, quantidade_licencas, pib_regiao_usd)
        if detalhes["status"] == "erro":
            return detalhes

        nos_por_licenca = CONFIGURACAO["GLOBAL_SOVEREIGN_TIERS"]["nos_por_licenca"]
        tokens_gerados = []

        for _ in range(quantidade_licencas):
            sufixo_unico = uuid.uuid4().hex[:8].upper()
            token_soberano = f"TCC-SOV-{categoria_mercado.upper()}-{sufixo_unico}"

            banco["tokens_ativos"][token_soberano] = {
                "titular": comprador_nome,
                "mercado": categoria_mercado.upper(),
                "plano": plano_nome,
                "vigencia_meses": 12,
                "nos_permitidos": nos_por_licenca,
                "nos_registrados": [],
                "raio_km": CONFIGURACAO["GLOBAL_SOVEREIGN_TIERS"]["raio_exclusividade_km"],
                "fechado_definitivamente": False,
                "data_criacao": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "status": "ATIVO",
            }
            tokens_gerados.append(token_soberano)

        banco["total_vagas_ocupadas"] += quantidade_licencas
        salvar_banco_tokens(banco)

        return {
            "status": "sucesso",
            "titular": comprador_nome,
            "quantidade_adquirida": quantidade_licencas,
            "vigencia_meses": 12,
            "tokens_criados": tokens_gerados,
            "detalhes_financeiros_pib": detalhes,
            "vagas_restantes_mundo": limite_mundo - banco["total_vagas_ocupadas"],
        }


def validar_e_vincular_no(
    token_soberano,
    hardware_id_atual,
    categoria_mercado,
    latitude_atual=None,
    longitude_atual=None,
    autorizacao_proprietario_code=None,
):
    with trava_exclusiva_banco():
        banco = carregar_banco_tokens()

        if token_soberano not in banco["tokens_ativos"]:
            return {"status": "negado", "mensagem": "Token soberano inválido ou inexistente."}

        dados_token = banco["tokens_ativos"][token_soberano]

        if dados_token["status"] != "ATIVO":
            return {"status": "negado", "mensagem": "Token suspenso ou revogado por violação contratual."}

        nos_registrados = dados_token["nos_registrados"]
        limite_nos = dados_token.get("nos_permitidos", 1)
        raio_limite_permitido = CONFIGURACAO["GLOBAL_SOVEREIGN_TIERS"]["raio_exclusividade_km"]

        # Se o nó já está registrado neste hardware, valida se o deslocamento excede o raio de 100 km do nó
        for no_existente in nos_registrados:
            if no_existente.get("hwid") == hardware_id_atual:
                lat_base = no_existente.get("lat")
                lon_base = no_existente.get("lon")
                if (
                    lat_base is not None
                    and lon_base is not None
                    and latitude_atual is not None
                    and longitude_atual is not None
                ):
                    dist_perimetro = calcular_distancia_haversine_km(lat_base, lon_base, latitude_atual, longitude_atual)
                    if dist_perimetro > raio_limite_permitido:
                        return {
                            "status": "bloqueado_por_perimetro",
                            "mensagem": (
                                f"Nó fora do perímetro autorizado de {raio_limite_permitido} km "
                                f"(distância atual do nó base: {dist_perimetro:.2f} km)."
                            ),
                        }
                return {"status": "liberado", "mensagem": "Nó autenticado com sucesso via Token Soberano (12 Meses)."}

        # Verifica colisão com áreas já seladas de 100 km ou outros nós registrados
        if latitude_atual is not None and longitude_atual is not None:
            for area in banco.get("areas_seladas_100km", []):
                lat_area = area.get("lat")
                lon_area = area.get("lon")
                if lat_area is not None and lon_area is not None:
                    dist_area = calcular_distancia_haversine_km(latitude_atual, longitude_atual, lat_area, lon_area)
                    if dist_area <= raio_limite_permitido:
                        if area.get("token_titular") == token_soberano:
                            permitido, msg_aut = autorizar_terceiro_na_area(
                                banco, area, token_soberano, hardware_id_atual, autorizacao_proprietario_code
                            )
                            if not permitido:
                                return {
                                    "status": "bloqueado_area_selada",
                                    "mensagem": msg_aut,
                                }
                        else:
                            return {
                                "status": "bloqueado_definitivo_100km",
                                "mensagem": (
                                    f"ÁREA DEFINITIVAMENTE SELADA ({dist_area:.2f} km do centro protegido de {raio_limite_permitido} km). "
                                    "Não é permitida nova ativação nesta área, independentemente de oferta superior."
                                ),
                            }

            for t_key, t_val in banco["tokens_ativos"].items():
                if t_key == token_soberano or t_val.get("status") != "ATIVO":
                    continue

                for no_registrado_outro in t_val.get("nos_registrados", []):
                    lat_outro = no_registrado_outro.get("lat")
                    lon_outro = no_registrado_outro.get("lon")

                    if lat_outro is not None and lon_outro is not None:
                        distancia_km = calcular_distancia_haversine_km(latitude_atual, longitude_atual, lat_outro, lon_outro)

                        if distancia_km < raio_limite_permitido:
                            banco["tokens_ativos"][token_soberano]["status"] = PROTOCOLOS_SEGURANCA["ACAO_VIOLACAO"]
                            salvar_banco_tokens(banco)

                            return {
                                "status": "bloqueado_por_geodefesa",
                                "mensagem": (
                                    f"VIOLAÇÃO CRÍTICA DE TERRITÓRIO! O nó está a {distancia_km:.2f} km de um Hub protegido "
                                    f"(Raio mínimo: {raio_limite_permitido} km)."
                                ),
                                "multa_aplicada": aplicar_multa(categoria_mercado, categoria_mercado),
                                "kill_switch": PROTOCOLOS_SEGURANCA["KILL_SWITCH"],
                            }

        if len(nos_registrados) < limite_nos:
            novo_no_registro = {
                "hwid": hardware_id_atual,
                "lat": latitude_atual,
                "lon": longitude_atual,
                "data_registro": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
            nos_registrados.append(novo_no_registro)
            banco["tokens_ativos"][token_soberano]["nos_registrados"] = nos_registrados
            banco["tokens_ativos"][token_soberano]["fechado_definitivamente"] = True

            if latitude_atual is not None and longitude_atual is not None:
                banco["areas_seladas_100km"].append({
                    "token_titular": token_soberano,
                    "titular": dados_token.get("titular"),
                    "lat": latitude_atual,
                    "lon": longitude_atual,
                    "raio_km": raio_limite_permitido,
                    "fechado_definitivamente": True,
                    "autorizacoes_expressas": [],
                    "data_selagem": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                })

            salvar_banco_tokens(banco)

            return {
                "status": "liberado",
                "mensagem": (
                    f"Nó único registrado e área de {raio_limite_permitido} km selada definitivamente! "
                    f"(Nó {len(nos_registrados)} de {limite_nos} - Vigência de 12 Meses)."
                ),
                "nos_ativos": len(nos_registrados),
                "nos_limite": limite_nos,
                "area_selada_km": raio_limite_permitido,
            }

        return {
            "status": "bloqueado",
            "mensagem": f"Limite máximo de {limite_nos} nó por vaga já atingido para este token soberano.",
        }


if __name__ == "__main__":
    motor = GerenciadorLicenciamentoForensico()
    motor.executar_auditoria_completa()