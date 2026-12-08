# -*- coding: utf-8 -*-
"""
THIERRY TECHNOLOGY CONCEPT GLOBAL - MASTER SOVEREIGN AUDIT & VALUATION ENGINE
Varre config_pagamentos.py (raiz), legal/licenca.py, pasta security (raiz)
e busca automaticamente um dicionário existente de PIB/enclaves dentro da pasta 'config/'.
"""

import ast
import importlib.util
import json
import os
import re
import sys
import textwrap
from pathlib import Path

# --- CORES ANSI DO TERMINAL (ALL-BLACK / NEON / GOLD) ---
COR_RESET = "\033[0m"
COR_NEON_VERDE = "\033[92m"
COR_CYAN = "\033[96m"
COR_DOURADO = "\033[93m"
COR_BRANCO_BRILHANTE = "\033[1;97m"
COR_VERMELHO = "\033[91m"
COR_CINZA = "\033[90m"

BASE_DIR = Path(__file__).resolve().parent

PASTA_CONFIG = BASE_DIR / "config"
PASTA_SECURITY = BASE_DIR / "security"
PASTA_PAISES = BASE_DIR / "paises"
ARQUIVO_INDEX = BASE_DIR / "index.html"
ARQUIVO_PAGAMENTOS_RAIZ = BASE_DIR / "config_pagamentos.py"
ARQUIVO_LICENCA_LEGAL = BASE_DIR / "legal" / "licenca.py"

PASTAS_IGNORADAS = {
    ".git",
    "__pycache__",
    "venv",
    ".venv",
    "env",
    "node_modules",
    ".vs",
    ".vscode",
    "_archive",
    "_simulacao_cenario",
    "_backup_pre_correcao",
}

EXTENSOES_CODIGO = {".py", ".js", ".ts", ".html", ".css"}
EXTENSOES_TEXTO = EXTENSOES_CODIGO | {".json", ".txt", ".md", ".env", ".yaml", ".yml", ".ini", ".toml"}

REFERENCIA_HORAS_POR_LOC = 3.2
REFERENCIA_VALOR_HORA_USD = 250.00

TOTAL_VAGAS_GLOBAIS = 10
VALUATION_UNITARIO_USD_FALLBACK = 2_500_000.00
VALUATION_UNITARIO_EUR_FALLBACK = 2_300_000.00
VALUATION_UNITARIO_BRL_FALLBACK = 12_500_000.00

ENCLAVES_PADRAO = [
    "Monaco (Principado UHNW)",
    "Suica - Zurique",
    "Suica - Genebra",
    "Estados Unidos - Nova York (Manhattan)",
    "Estados Unidos - Vale do Silicio",
    "Reino Unido - Londres (Mayfair)",
    "Japao - Toquio",
    "Franca - Paris",
    "Singapura",
    "Alemanha - Frankfurt",
    "Italia - Milao",
    "China - Hong Kong",
    "Canada - Toronto",
    "Emirados Arabes - Dubai",
    "Australia - Sydney",
    "Coreia do Sul - Seul",
    "Brasil - Sao Paulo (Jardins / Faria Lima)",
]


def limpar_tela():
    os.system("cls" if os.name == "nt" else "clear")


def exibir_banner():
    banner = (
        f"{COR_CYAN}  ====================================================================={COR_RESET}\n"
        f"{COR_DOURADO}    THIERRY TECHNOLOGY CONCEPT GLOBAL (TCC GLOBAL) - MASTER NODE{COR_RESET}\n"
        f"{COR_NEON_VERDE}    AUDITORIA SOBERANA UHNW (PADRAO MONACO) - \"JOIA TECNOLOGICA\"{COR_RESET}\n"
        f"{COR_CYAN}  ====================================================================={COR_RESET}"
    )
    print(banner)


def formatar_bloco(texto: str, largura: int = 68) -> str:
    linhas = textwrap.wrap(texto, width=largura)
    return "\n".join(f"    {linha}" for linha in linhas)


def normalizar_nome(texto: str) -> str:
    mapa = str.maketrans("áàâãéêíóôõúçÁÀÂÃÉÊÍÓÔÕÚÇ", "aaaaeeioooucAAAAEEIOOOUC")
    return texto.translate(mapa).lower()


def _extrair_numero(valor) -> float | None:
    if isinstance(valor, (int, float)) and not isinstance(valor, bool):
        return float(valor)
    if isinstance(valor, str):
        limpo = re.sub(r"[^\d.,-]", "", valor)
        if not limpo:
            return None
        if "," in limpo and "." in limpo:
            limpo = limpo.replace(".", "").replace(",", ".")
        elif "," in limpo:
            limpo = limpo.replace(",", ".")
        try:
            return float(limpo)
        except ValueError:
            return None
    return None


def _normalizar_entrada_enclave(item) -> dict | None:
    if isinstance(item, dict):
        pib = None
        peso = None
        v_usd = None
        v_eur = None
        v_brl = None

        for chave, val in item.items():
            k = normalizar_nome(str(chave))
            num = _extrair_numero(val)
            if num is None:
                continue
            if "pib" in k or "gdp" in k:
                pib = num
            elif "peso" in k or "fator" in k or "mult" in k:
                peso = num
            elif "usd" in k or "dolar" in k or k in {"valor", "preco", "price", "valuation"}:
                v_usd = num
            elif "eur" in k or "euro" in k:
                v_eur = num
            elif "brl" in k or "real" in k:
                v_brl = num

        if v_usd is None and v_eur is None and v_brl is None and pib is None:
            return None

        if v_usd is None:
            if v_eur is not None:
                v_usd = round(v_eur / 0.92, 2)
            elif v_brl is not None:
                v_usd = round(v_brl / 5.00, 2)
            else:
                v_usd = VALUATION_UNITARIO_USD_FALLBACK

        if v_eur is None:
            v_eur = round(v_usd * 0.92, 2)
        if v_brl is None:
            v_brl = round(v_usd * 5.00, 2)

        return {
            "pib_usd_bi": pib if pib is not None else 0.0,
            "peso_pib": peso if peso is not None else 1.0,
            "valor_usd": float(v_usd),
            "valor_eur": float(v_eur),
            "valor_brl": float(v_brl),
        }

    num_direto = _extrair_numero(item)
    if num_direto is not None:
        return {
            "pib_usd_bi": 0.0,
            "peso_pib": 1.0,
            "valor_usd": float(num_direto),
            "valor_eur": round(float(num_direto) * 0.92, 2),
            "valor_brl": round(float(num_direto) * 5.00, 2),
        }

    return None


def _avaliar_dicionario_enclaves(dicionario: dict) -> dict[str, dict[str, float]]:
    if not isinstance(dicionario, dict) or not dicionario:
        return {}

    convertido: dict[str, dict[str, float]] = {}
    for chave, valor in dicionario.items():
        if not isinstance(chave, str) or not chave.strip():
            continue
        entrada = _normalizar_entrada_enclave(valor)
        if entrada is not None:
            convertido[chave.strip()] = entrada

    # Exige ao menos 2 entradas válidas para considerar o dicionário como mapa de enclaves/países
    return convertido if len(convertido) >= 2 else {}


def _inspecionar_literais_ast(caminho_py: Path) -> dict[str, dict[str, float]]:
    try:
        codigo = caminho_py.read_text(encoding="utf-8", errors="ignore")
        arvore = ast.parse(codigo)
    except (OSError, SyntaxError):
        return {}

    for no in ast.walk(arvore):
        if isinstance(no, ast.Dict):
            try:
                avaliado = ast.literal_eval(no)
                validado = _avaliar_dicionario_enclaves(avaliado)
                if validado:
                    return validado
            except (ValueError, SyntaxError):
                continue
    return {}


def carregar_dicionario_da_pasta_config(pasta_config: Path = PASTA_CONFIG) -> tuple[dict[str, dict[str, float]], str]:
    """
    Localiza e carrega um dicionário existente de enclaves/PIB/valuation dentro de `config/`.
    """
    candidatos_pasta = [pasta_config, Path.cwd() / "config", BASE_DIR.parent / "config"]
    pasta_alvo = next((p for p in candidatos_pasta if p.exists() and p.is_dir()), None)

    if not pasta_alvo:
        return {}, "fallback (pasta 'config' nao encontrada)"

    for root, dirs, files in os.walk(pasta_alvo):
        dirs[:] = [
            d for d in dirs
            if d not in PASTAS_IGNORADAS and normalizar_nome(d) not in PASTAS_IGNORADAS
        ]
        for nome in sorted(files):
            caminho = Path(root) / nome
            sufixo = caminho.suffix.lower()

            if sufixo == ".json":
                try:
                    dados_json = json.loads(caminho.read_text(encoding="utf-8", errors="ignore"))
                    if isinstance(dados_json, dict):
                        # Procura no nível raiz ou em sub-dicionários
                        validado = _avaliar_dicionario_enclaves(dados_json)
                        if validado:
                            return validado, f"dicionario em config/{nome}"
                        for sub in dados_json.values():
                            if isinstance(sub, dict):
                                validado_sub = _avaliar_dicionario_enclaves(sub)
                                if validado_sub:
                                    return validado_sub, f"dicionario em config/{nome}"
                except (OSError, json.JSONDecodeError):
                    continue

            elif sufixo == ".py":
                spec = importlib.util.spec_from_file_location(f"cfg_{caminho.stem}", caminho)
                if spec and spec.loader:
                    try:
                        modulo = importlib.util.module_from_spec(spec)
                        spec.loader.exec_module(modulo)
                        for attr_nome, attr_val in vars(modulo).items():
                            if attr_nome.startswith("_"):
                                continue
                            if isinstance(attr_val, dict):
                                validado = _avaliar_dicionario_enclaves(attr_val)
                                if validado:
                                    return validado, f"variavel '{attr_nome}' em config/{nome}"
                    except Exception:
                        pass

                validado_ast = _inspecionar_literais_ast(caminho)
                if validado_ast:
                    return validado_ast, f"dicionario literal em config/{nome}"

    return {}, "fallback (nenhum dicionario de enclaves/PIB encontrado em 'config')"


def localizar_arquivo_alvo(raiz: Path, nome_arquivo: str, caminho_preferencial: Path) -> Path | None:
    if caminho_preferencial.exists() and caminho_preferencial.is_file():
        return caminho_preferencial

    candidatos_diretos = [
        raiz / nome_arquivo,
        raiz / "legal" / nome_arquivo,
        Path.cwd() / nome_arquivo,
        Path.cwd() / "legal" / nome_arquivo,
    ]
    for cand in candidatos_diretos:
        if cand.exists() and cand.is_file():
            return cand

    alvo_norm = normalizar_nome(nome_arquivo)
    for base in (raiz, Path.cwd()):
        for root, dirs, files in os.walk(base):
            dirs[:] = [
                d for d in dirs
                if d not in PASTAS_IGNORADAS and normalizar_nome(d) not in PASTAS_IGNORADAS
            ]
            for f in files:
                if normalizar_nome(f) == alvo_norm:
                    return Path(root) / f
    return None


def localizar_pasta_security(raiz: Path = BASE_DIR) -> Path | None:
    candidatos = [
        raiz / "security",
        Path.cwd() / "security",
        raiz.parent / "security",
    ]
    for candidato in candidatos:
        if candidato.exists() and candidato.is_dir():
            return candidato

    for base in (raiz, Path.cwd()):
        for root, dirs, _ in os.walk(base):
            dirs[:] = [
                d for d in dirs
                if d not in PASTAS_IGNORADAS and normalizar_nome(d) not in PASTAS_IGNORADAS
            ]
            for d in dirs:
                if normalizar_nome(d) == "security":
                    return Path(root) / d
    return None


def extrair_dados_arquivo(caminho: Path | None, base_ref: Path = BASE_DIR) -> dict:
    if not caminho or not caminho.exists():
        return {
            "encontrado": False,
            "caminho": None,
            "linhas": 0,
            "valores": [],
            "regras": [],
        }

    try:
        conteudo = caminho.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        conteudo = ""

    linhas_lista = conteudo.splitlines()
    valores = []
    regras = []

    chaves_relevantes = (
        "valor", "preco", "price", "vaga", "vagas", "licenca", "license",
        "no", "nos", "node", "stripe", "pagamento", "payment", "plano",
        "tier", "usd", "eur", "brl", "moeda", "currency", "limite", "max"
    )
    termos_ignorar = ("all rights reserved", "intellectual property", "reverse engineering", "notice:")

    for idx, linha in enumerate(linhas_lista, 1):
        limpa = linha.strip()
        if not limpa or limpa.startswith("#"):
            continue

        limpa_norm = normalizar_nome(limpa)
        if any(t in limpa_norm for t in termos_ignorar):
            continue

        if any(k in limpa_norm for k in chaves_relevantes):
            regras.append(f"L{idx}: {limpa[:115]}")

        for achado in re.findall(
            r"(?:R\$|US\$|\$|€)\s*[\d.,]+|\b\d+(?:[.,]\d+)?\s*(?:USD|EUR|BRL|vagas?|licencas?|nos?|nodes?)\b",
            limpa,
            flags=re.IGNORECASE,
        ):
            achado_limpo = achado.strip()
            if achado_limpo not in valores:
                valores.append(achado_limpo)

    try:
        rel_str = str(caminho.resolve().relative_to(base_ref.resolve()))
    except ValueError:
        rel_str = str(caminho)

    return {
        "encontrado": True,
        "caminho": rel_str,
        "linhas": len(linhas_lista),
        "valores": valores[:20],
        "regras": regras[:12],
    }


def varrer_pasta_security(pasta: Path | None, base_ref: Path = BASE_DIR) -> dict:
    if not pasta or not pasta.exists() or not pasta.is_dir():
        return {
            "existe": False,
            "caminho": None,
            "total_arquivos": 0,
            "arquivos_codigo": 0,
            "linhas": 0,
            "exemplos": [],
            "destaques": [],
        }

    total_arquivos = 0
    arquivos_codigo = 0
    total_linhas = 0
    exemplos = []
    destaques = []

    padroes_seguranca = (
        "zero_trust", "zero-trust", "zerotrust", "vault", "crypto", "cripto",
        "hash", "token", "spoof", "anti_", "ram", "purge", "purga", "audit",
        "sentinel", "secret", "guard", "confidential"
    )

    for root, dirs, files in os.walk(pasta):
        dirs[:] = [
            d for d in dirs
            if d not in PASTAS_IGNORADAS and normalizar_nome(d) not in PASTAS_IGNORADAS
        ]
        for nome in sorted(files):
            total_arquivos += 1
            caminho = Path(root) / nome
            try:
                rel = str(caminho.resolve().relative_to(base_ref.resolve()))
            except ValueError:
                rel = str(caminho)
            exemplos.append(rel)

            sufixo = caminho.suffix.lower()
            if sufixo in EXTENSOES_CODIGO:
                arquivos_codigo += 1

            if sufixo in EXTENSOES_TEXTO:
                try:
                    texto = caminho.read_text(encoding="utf-8", errors="ignore")
                    total_linhas += len(texto.splitlines())
                    if any(p in normalizar_nome(rel) or p in normalizar_nome(texto[:2000]) for p in padroes_seguranca):
                        destaques.append(rel)
                except OSError:
                    continue

    try:
        pasta_rel = str(pasta.resolve().relative_to(base_ref.resolve()))
    except ValueError:
        pasta_rel = str(pasta)

    return {
        "existe": True,
        "caminho": pasta_rel,
        "total_arquivos": total_arquivos,
        "arquivos_codigo": arquivos_codigo,
        "linhas": total_linhas,
        "exemplos": exemplos[:10],
        "destaques": destaques[:10],
    }


def varrer_codigo_workspace(raiz: Path = BASE_DIR) -> dict:
    total_arquivos = 0
    total_arquivos_codigo = 0
    total_linhas_codigo = 0
    total_linhas_texto = 0

    for root, dirs, files in os.walk(raiz):
        dirs[:] = [
            d for d in dirs
            if d not in PASTAS_IGNORADAS and normalizar_nome(d) not in PASTAS_IGNORADAS
        ]

        for nome_arquivo in files:
            total_arquivos += 1
            caminho = Path(root) / nome_arquivo
            sufixo = caminho.suffix.lower()
            eh_codigo = sufixo in EXTENSOES_CODIGO

            if eh_codigo:
                total_arquivos_codigo += 1

            if sufixo in EXTENSOES_TEXTO:
                try:
                    with open(caminho, "r", encoding="utf-8", errors="ignore") as f:
                        qtd_linhas = sum(1 for _ in f)
                    total_linhas_texto += qtd_linhas
                    if eh_codigo:
                        total_linhas_codigo += qtd_linhas
                except OSError:
                    continue

    loc_efetivo = total_linhas_codigo if total_linhas_codigo > 0 else total_linhas_texto
    horas_estimadas = round(loc_efetivo / REFERENCIA_HORAS_POR_LOC) if loc_efetivo > 0 else 0
    valor_base_ip_estimado = horas_estimadas * REFERENCIA_VALOR_HORA_USD

    return {
        "arquivos_total": total_arquivos,
        "arquivos_codigo": total_arquivos_codigo,
        "loc_codigo": total_linhas_codigo,
        "loc_texto": total_linhas_texto,
        "loc_efetivo": loc_efetivo,
        "horas_estimadas": horas_estimadas,
        "valor_base_ip_estimado": valor_base_ip_estimado,
    }


def inspecionar_paises(mapa_config: dict) -> tuple[list[str], str]:
    if mapa_config:
        return list(mapa_config.keys()), "dicionario lido da pasta 'config'"
    if PASTA_PAISES.exists() and PASTA_PAISES.is_dir():
        itens = sorted(
            p.stem.replace("_", " ").title()
            for p in PASTA_PAISES.iterdir()
            if p.is_file()
        )
        if itens:
            return itens, "leitura real da pasta 'paises'"
    return ENCLAVES_PADRAO, "lista de referencia (17 enclaves UHNW)"


def inspecionar_index() -> str:
    if ARQUIVO_INDEX.exists() and ARQUIVO_INDEX.is_file():
        tamanho_kb = round(ARQUIVO_INDEX.stat().st_size / 1024, 2)
        return f"DETECTADO NO DISCO ({tamanho_kb} KB)"
    return "NAO LOCALIZADO NO DIRETORIO ATUAL"


def executar_varredura_master():
    limpar_tela()
    exibir_banner()
    print(
        f"\n{COR_DOURADO}  [!] Varrendo config_pagamentos.py, legal/licenca.py, security e dicionario em config/...\n{COR_RESET}"
    )

    arq_pagamentos = localizar_arquivo_alvo(BASE_DIR, "config_pagamentos.py", ARQUIVO_PAGAMENTOS_RAIZ)
    arq_licenca = localizar_arquivo_alvo(BASE_DIR, "licenca.py", ARQUIVO_LICENCA_LEGAL)
    pasta_sec_encontrada = localizar_pasta_security(BASE_DIR)

    dados_pagamentos = extrair_dados_arquivo(arq_pagamentos, BASE_DIR)
    dados_licenca = extrair_dados_arquivo(arq_licenca, BASE_DIR)
    dados_security = varrer_pasta_security(pasta_sec_encontrada, BASE_DIR)
    stats = varrer_codigo_workspace(BASE_DIR)
    mapa_config, origem_pib = carregar_dicionario_da_pasta_config(PASTA_CONFIG)
    paises, origem_paises = inspecionar_paises(mapa_config)
    status_idx = inspecionar_index()

    # BLOCO 1 - PROPRIEDADE INTELECTUAL & WORKSPACE
    print(f"{COR_BRANCO_BRILHANTE}[ 1. PROPRIEDADE INTELECTUAL & ATIVO DE CARREIRA SOLO ]{COR_RESET}")
    print(f"  • Desenvolvedor Master: {COR_CYAN}Thierry (Carreira Solo - Arquitetura Exclusiva){COR_RESET}")
    print(f"  • Arquivos no Workspace:  {COR_DOURADO}{stats['arquivos_total']} arquivos ({stats['arquivos_codigo']} de codigo){COR_RESET}")
    print(f"  • Linhas de Codigo-Fonte: {COR_NEON_VERDE}{stats['loc_codigo']:,} linhas{COR_RESET} {COR_CINZA}(total texto/config: {stats['loc_texto']:,}){COR_RESET}")
    print(f"  • Horas Estimadas (Ref.): {COR_NEON_VERDE}{stats['horas_estimadas']:,} horas ({REFERENCIA_HORAS_POR_LOC} LOC/h){COR_RESET}")
    print(f"  • Estimativa IP por Hora: {COR_BRANCO_BRILHANTE}US$ {stats['valor_base_ip_estimado']:,.2f}{COR_RESET} {COR_CINZA}(base ref. US$ {REFERENCIA_VALOR_HORA_USD:.2f}/h){COR_RESET}\n")

    # BLOCO 2 - CONFIG_PAGAMENTOS.PY & LEGAL/LICENCA.PY
    print(f"{COR_BRANCO_BRILHANTE}[ 2. VARREDURA DE PAGAMENTOS & LICENCAS (config_pagamentos.py / legal/licenca.py) ]{COR_RESET}")
    if dados_pagamentos["encontrado"]:
        print(f"  • Pagamentos Arquivo:     {COR_NEON_VERDE}{dados_pagamentos['caminho']}{COR_RESET} {COR_CINZA}({dados_pagamentos['linhas']} linhas){COR_RESET}")
        if dados_pagamentos["valores"]:
            print(f"    - Valores/Limites:    {COR_DOURADO}{', '.join(dados_pagamentos['valores'])}{COR_RESET}")
    else:
        print(f"  • Pagamentos Arquivo:     {COR_VERMELHO}config_pagamentos.py nao encontrado{COR_RESET}")

    if dados_licenca["encontrado"]:
        print(f"  • Licenca Arquivo:        {COR_NEON_VERDE}{dados_licenca['caminho']}{COR_RESET} {COR_CINZA}({dados_licenca['linhas']} linhas){COR_RESET}")
        if dados_licenca["valores"]:
            print(f"    - Valores/Limites:    {COR_DOURADO}{', '.join(dados_licenca['valores'])}{COR_RESET}")
    else:
        print(f"  • Licenca Arquivo:        {COR_VERMELHO}legal/licenca.py nao encontrado{COR_RESET}")
    print()

    # BLOCO 3 - VARREDURA DA PASTA SECURITY
    print(f"{COR_BRANCO_BRILHANTE}[ 3. VARREDURA DA PASTA 'security' ]{COR_RESET}")
    if dados_security["existe"]:
        print(
            f"  • Status da Pasta:        {COR_NEON_VERDE}LOCALIZADA em '{dados_security['caminho']}' "
            f"({dados_security['total_arquivos']} arquivos | {dados_security['arquivos_codigo']} de codigo){COR_RESET}"
        )
        print(f"  • Linhas em 'security':   {COR_DOURADO}{dados_security['linhas']:,} linhas{COR_RESET}")
    else:
        print(f"  • Status da Pasta:        {COR_VERMELHO}PASTA 'security' NAO ENCONTRADA NO DIRETORIO ATUAL{COR_RESET}")
    print(f"  • Frontend (index.html):  {COR_NEON_VERDE}[{status_idx}]{COR_RESET}\n")

    # BLOCO 4 - ENCLAVES GLOBAIS & VALUATION POR PIB
    print(f"{COR_BRANCO_BRILHANTE}[ 4. ENCLAVES GLOBAIS & VALUATION ({len(paises)} MAPEADOS) ]{COR_RESET}")
    print(f"  {COR_CINZA}{formatar_bloco(f'Origem enclaves: {origem_paises} | Origem dados: {origem_pib}.')}{COR_RESET}")

    valores_enclaves_usd = []
    valores_enclaves_eur = []
    valores_enclaves_brl = []

    for idx, p in enumerate(paises, 1):
        info = mapa_config.get(p)
        if info:
            v_usd = float(info["valor_usd"])
            v_eur = float(info["valor_eur"])
            v_brl = float(info["valor_brl"])
            peso = float(info["peso_pib"])
            pib_bi = float(info["pib_usd_bi"])
            detalhe = f"(PIB {pib_bi:,.2f}B | peso {peso:.2f}x)" if pib_bi or peso != 1.0 else "(config/)"
            print(
                f"    {COR_CYAN}[{idx:02d}]{COR_RESET} {COR_BRANCO_BRILHANTE}{p}{COR_RESET} "
                f"{COR_CINZA}{detalhe}{COR_RESET} -> "
                f"{COR_DOURADO}US$ {v_usd:,.2f}{COR_RESET} | EUR {v_eur:,.2f} | R$ {v_brl:,.2f}"
            )
        else:
            v_usd = VALUATION_UNITARIO_USD_FALLBACK
            v_eur = VALUATION_UNITARIO_EUR_FALLBACK
            v_brl = VALUATION_UNITARIO_BRL_FALLBACK
            print(
                f"    {COR_CYAN}[{idx:02d}]{COR_RESET} {COR_BRANCO_BRILHANTE}{p}{COR_RESET} "
                f"{COR_CINZA}(fallback){COR_RESET} -> US$ {v_usd:,.2f}"
            )
        valores_enclaves_usd.append(v_usd)
        valores_enclaves_eur.append(v_eur)
        valores_enclaves_brl.append(v_brl)

    # BLOCO 5 - CONSOLIDAÇÃO DO PROGRAMA
    print(f"\n{COR_BRANCO_BRILHANTE}[ 5. VALUATION DO PROGRAMA ({TOTAL_VAGAS_GLOBAIS} VAGAS / ENCLAVES) ]{COR_RESET}")

    if mapa_config:
        qtd = min(TOTAL_VAGAS_GLOBAIS, len(valores_enclaves_usd))
        total_usd = sum(valores_enclaves_usd[:qtd])
        total_eur = sum(valores_enclaves_eur[:qtd])
        total_brl = sum(valores_enclaves_brl[:qtd])
        media_usd = total_usd / qtd if qtd else 0.0
        media_eur = total_eur / qtd if qtd else 0.0
        media_brl = total_brl / qtd if qtd else 0.0
    else:
        media_usd = VALUATION_UNITARIO_USD_FALLBACK
        media_eur = VALUATION_UNITARIO_EUR_FALLBACK
        media_brl = VALUATION_UNITARIO_BRL_FALLBACK
        total_usd = media_usd * TOTAL_VAGAS_GLOBAIS
        total_eur = media_eur * TOTAL_VAGAS_GLOBAIS
        total_brl = media_brl * TOTAL_VAGAS_GLOBAIS

    print(f"  {COR_NEON_VERDE}• Dolar Americano (USD):{COR_RESET}")
    print(f"    - Medio por Enclave/Vaga: {COR_BRANCO_BRILHANTE}US$ {media_usd:,.2f}{COR_RESET}")
    print(f"    - Soma ({TOTAL_VAGAS_GLOBAIS} Vagas):      {COR_BRANCO_BRILHANTE}US$ {total_usd:,.2f}{COR_RESET}\n")

    print(f"  {COR_NEON_VERDE}• Euro (EUR):{COR_RESET}")
    print(f"    - Medio por Enclave/Vaga: {COR_BRANCO_BRILHANTE}EUR {media_eur:,.2f}{COR_RESET}")
    print(f"    - Soma ({TOTAL_VAGAS_GLOBAIS} Vagas):      {COR_BRANCO_BRILHANTE}EUR {total_eur:,.2f}{COR_RESET}\n")

    print(f"  {COR_NEON_VERDE}• Real Brasileiro (BRL):{COR_RESET}")
    print(f"    - Medio por Enclave/Vaga: {COR_BRANCO_BRILHANTE}R$ {media_brl:,.2f}{COR_RESET}")
    print(f"    - Soma ({TOTAL_VAGAS_GLOBAIS} Vagas):      {COR_BRANCO_BRILHANTE}R$ {total_brl:,.2f}{COR_RESET}\n")

    txt_obs = f"AUDITORIA CONCLUIDA: fonte de valuation = {origem_pib}."
    print(f"{COR_CYAN}  ====================================================================={COR_RESET}")
    print(f"{COR_NEON_VERDE}{formatar_bloco(txt_obs)}{COR_RESET}")
    print(f"{COR_CYAN}  ====================================================================={COR_RESET}\n")


if __name__ == "__main__":
    try:
        executar_varredura_master()
    except KeyboardInterrupt:
        print(f"\n{COR_DOURADO}Execucao interrompida pelo usuario.{COR_RESET}")
        sys.exit(0)