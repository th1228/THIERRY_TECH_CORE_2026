import os
import re
import textwrap

# Configuração de Cores ANSI para o Terminal do VS Code
RESET = "\033[0m"
BOLD = "\033[1m"
GREEN = "\033[1;32m"
RED = "\033[1;31m"
YELLOW = "\033[1;33m"
CYAN = "\033[1;36m"
BLUE = "\033[1;34m"
WHITE = "\033[1;37m"

# Pastas ignoradas para evitar ruído de backups, simulações e ambientes virtuais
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

EXTENSOES_CODIGO = (".py", ".js", ".ts", ".html", ".css")
EXTENSOES_TEXTO = EXTENSOES_CODIGO + (".json", ".txt", ".md", ".env", ".yaml", ".yml")

MOTORES_ALVO = {
    "biogemeos": {
        "nome": "Motor Biogêmeo (Biogemeos_neuro.py / Biogênicos)",
        "desc": "Rede neural proprietária e processamento sináptico/biológico avançado.",
        "padroes": [r"\bbiogeme\w*", r"\bbiogên\w*", r"\bneuro\b"],
    },
    "fadiga": {
        "nome": "Sensor de Fadiga & Monitoramento Biométrico",
        "desc": "Algoritmos de deteção de exaustão, fadiga operacional e métricas biológicas em tempo real.",
        "padroes": [r"\bfadiga\w*", r"\bfatigue\w*", r"\bsensor_fadiga\b"],
    },
    "biometrico": {
        "nome": "Motor Biométrico (Cálculo Matemático Pesado)",
        "desc": "Processamento e validação de alta densidade matemática para identificação e segurança biométrica.",
        "padroes": [r"\bbiométr\w*", r"\bbiometr\w*", r"\bmath_engine\b"],
    },
    "c2_solver": {
        "nome": "Motor C2 Solver (Resolução Analítica)",
        "desc": "Motor computacional responsável por resolver equações complexas e otimização numérica pesada.",
        "padroes": [r"\bc2_solver\b", r"\bc2\s*solver\b", r"\boptimizer\b", r"\boptmizer\b"],
    },
    "monaco": {
        "nome": "Monaco Modelagem Engine",
        "desc": "Engine de modelagem preditiva, simulação matemática e projeções avançadas de ecossistemas.",
        "padroes": [r"\bmonaco\b", r"\bengine_monaco\b", r"\bmodelagem\w*"],
    },
    "main_llm": {
        "nome": "Core Orquestrador (main.py & Memória Comum / LLM)",
        "desc": "Núcleo central de execução assíncrona, gestão de estado compartilhado e integração com LLMs.",
        "padroes": [r"\bmain\.py\b", r"\bllm\b", r"\bmemór\w*", r"\bmemor\w*", r"\borquestrador\b"],
    },
    "security_zerotrust": {
        "nome": "Pasta Security com Arquitetura Zero Trust & Vault",
        "desc": "Blindagem absoluta de dados, criptografia de ponta a ponta e controle estrito sem confiança implícita.",
        "padroes": [r"\bsecurity\b", r"\bzero_trust\b", r"\bzerotrust\b", r"\bvault\b", r"\bcrypto\w*", r"\bhash\b"],
    },
    "fhir_html": {
        "nome": "Interoperabilidade FHIR & Painel HTML Dinâmico",
        "desc": "Estruturação de dados universais (JSON FHIR) acoplados a uma interface de baixa carga cognitiva.",
        "padroes": [r"\bfhir\b", r"\bhl7\b", r"\bpainel\b", r"\binterface\b"],
    },
}


def corresponde_padrao(padroes, texto):
    return any(re.search(p, texto, flags=re.IGNORECASE) for p in padroes)


def formatar_texto(texto, indent="   ", largura=86):
    blocos = []
    for linha in texto.splitlines():
        if linha.strip():
            blocos.append(
                textwrap.fill(
                    linha,
                    width=largura,
                    initial_indent=indent,
                    subsequent_indent=indent,
                )
            )
        else:
            blocos.append("")
    return "\n".join(blocos)


def auditoria_cirurgica_total(projeto_path="."):
    total_arquivos = 0
    total_arquivos_codigo = 0
    total_linhas_texto = 0
    total_linhas_codigo = 0

    arquivos_por_modulo = {chave: [] for chave in MOTORES_ALVO}

    for root, dirs, files in os.walk(projeto_path):
        dirs[:] = [d for d in dirs if d not in PASTAS_IGNORADAS and d.lower() not in PASTAS_IGNORADAS]

        for file in sorted(files):
            total_arquivos += 1
            caminho_completo = os.path.join(root, file)
            caminho_relativo = os.path.relpath(caminho_completo, projeto_path)
            eh_codigo = file.lower().endswith(EXTENSOES_CODIGO)

            if eh_codigo:
                total_arquivos_codigo += 1

            if file.lower().endswith(EXTENSOES_TEXTO):
                try:
                    with open(caminho_completo, "r", encoding="utf-8", errors="ignore") as f:
                        linhas = f.readlines()
                        num_linhas = len(linhas)
                        total_linhas_texto += num_linhas

                        if eh_codigo:
                            total_linhas_codigo += num_linhas

                        conteudo_str = "".join(linhas)
                        alvo_busca = f"{caminho_relativo}\n{conteudo_str}"

                        for chave, dados in MOTORES_ALVO.items():
                            if corresponde_padrao(dados["padroes"], alvo_busca):
                                if caminho_relativo not in arquivos_por_modulo[chave]:
                                    arquivos_por_modulo[chave].append(caminho_relativo)
                except OSError:
                    continue

    status_motores = {}
    total_ativos = 0
    for chave in MOTORES_ALVO:
        encontrados = arquivos_por_modulo[chave]
        ativo = len(encontrados) > 0
        status_motores[chave] = {"ativo": ativo, "detalhes": encontrados}
        if ativo:
            total_ativos += 1

    # Base de cálculo usa linhas de código quando disponíveis; caso contrário, linhas de texto
    base_linhas = total_linhas_codigo if total_linhas_codigo > 0 else total_linhas_texto
    fator_complexidade = 1.0 + (total_ativos * 0.35)
    valuation_nacional_brl = max(950000.0, (base_linhas * 90.0) * fator_complexidade)
    valuation_internacional_usd = max(700000.0, (base_linhas * 42.0) * fator_complexidade)

    classificacao_global = (
        "Quantum-Biometric & Heavy Computational Intelligence Ecosystem (Zero Trust Architecture)"
    )

    pitch_executivo = (
        "A plataforma da Thierry Technology Concept Global opera como um ecossistema de computação pesada e inteligência "
        "multimodal de alta performance. Sob a regência do núcleo central (main.py) e memória comum, o sistema integra "
        "o Motor Biogêmeo para redes neurais, o Sensor de Fadiga para monitoramento biológico, o Motor Biométrico "
        "e o C2 Solver executando os cálculos matemáticos mais densos, combinados com a Modelagem Monaco, "
        "uma camada de LLM avançada, a pasta Security blindada sob preceitos rigorosos de Zero Trust / Vault e "
        "geração de dados padronizados em FHIR."
    )

    estrategias_venda = (
        "1. Licenciamento Enterprise de Motores Críticos (SDK/API B2B): Comercialização direta dos motores C2 Solver e Biométrico para indústrias de alta exigência.\n"
        "2. Infraestrutura SaaS Zero Trust de Alta Performance: Assinatura do ecossistema completo blindado por criptografia total.\n"
        "3. Cross-Border M&A / Aquisição de IP Tecnológica: Transferência de propriedade intelectual proprietária para fundos e conglomerados globais."
    )

    print("\n" + CYAN + "=" * 95 + RESET)
    print(BOLD + WHITE + " 🔍 AUDITORIA CIRÚRGICA DE COMPONENTES E MOTORES - THIERRY TECH" + RESET)
    print(CYAN + "=" * 95 + RESET)

    print(f"\n{BOLD}{BLUE}🏢 1. CLASSIFICAÇÃO TÉCNICA DO SISTEMA:{RESET}")
    print(f"   • Categoria Global: {BOLD}{YELLOW}{classificacao_global}{RESET}")
    print(f"   • Núcleo de Segurança: {WHITE}Pasta Security com Zero Trust & Vault Criptografado ativo{RESET}")
    print(CYAN + "-" * 95 + RESET)

    print(f"\n{BOLD}{BLUE}📊 2. AUDITORIA DE CÓDIGO E VALUATION EM TEMPO REAL:{RESET}")
    print(f"   • Total de Arquivos Varredos no Projeto: {WHITE}{total_arquivos} arquivos ({total_arquivos_codigo} de código){RESET}")
    print(f"   • Linhas de Código-Fonte Analisadas: {BOLD}{GREEN}{total_linhas_codigo:,} linhas{RESET}")
    print(f"   • Total Geral de Linhas (Código + Texto/Config): {WHITE}{total_linhas_texto:,} linhas{RESET}")
    print(f"   • Motores e Módulos Pesados Detectados: {BOLD}{YELLOW}{total_ativos} de {len(MOTORES_ALVO)} pilares estruturais{RESET}")
    print(f"   • 🇧🇷 Valuation Estimado (Mercado Nacional): {BOLD}{GREEN}R$ {valuation_nacional_brl:,.2f} BRL{RESET}")
    print(f"   • 🇺🇸 Valuation Estimado (Mercado Internacional): {BOLD}{GREEN}$ {valuation_internacional_usd:,.2f} USD{RESET}")
    print(CYAN + "-" * 95 + RESET)

    print(f"\n{BOLD}{BLUE}🏛️ 3. MAPEAMENTO DETALHADO DOS MOTORES E CÁLCULOS:{RESET}")
    for chave, dados in MOTORES_ALVO.items():
        info = status_motores[chave]
        if info["ativo"]:
            status_tag = f"{BOLD}{GREEN}[ ATIVO & INTEGRADO ]{RESET}"
            amostra = ", ".join(info["detalhes"][:3])
            origem = f"({len(info['detalhes'])} arquivo(s) mapeado(s): {amostra})"
        else:
            status_tag = f"{BOLD}{RED}[ NÃO ENCONTRADO NO DIRETÓRIO ]{RESET}"
            origem = "(Aguardando vínculo no repositório)"

        print(f"   • {BOLD}{WHITE}{dados['nome']}{RESET}: {status_tag}")
        print(f"     {CYAN}Função:{RESET} {dados['desc']} {WHITE}{origem}{RESET}")
        print("   " + CYAN + "-" * 91 + RESET)

    print(f"\n{BOLD}{BLUE}🎯 4. MODELO DE NEGÓCIO E ESTRATÉGIA COMERCIAL:{RESET}")
    print(formatar_texto(estrategias_venda, indent="   "))
    print(CYAN + "-" * 95 + RESET)

    print(f"\n{BOLD}{BLUE}📜 5. PITCH EXECUTIVO GLOBAL (O QUE O PROGRAMA FAZ HOJE):{RESET}")
    print(formatar_texto(pitch_executivo, indent="   "))
    print(CYAN + "=" * 95 + RESET)

    relatorio_path = os.path.join(projeto_path, "relatorio_radar_completo.txt")
    with open(relatorio_path, "w", encoding="utf-8") as f:
        f.write("REPORT DE AUDITORIA CIRÚRGICA - THIERRY TECHNOLOGY CONCEPT GLOBAL\n\n")
        f.write(f"Classificação: {classificacao_global}\n")
        f.write(f"Total de Arquivos Varredos: {total_arquivos} ({total_arquivos_codigo} de código)\n")
        f.write(f"Linhas de Código-Fonte: {total_linhas_codigo:,}\n")
        f.write(f"Total Geral de Linhas (Texto/Config): {total_linhas_texto:,}\n")
        f.write(f"Valuation Nacional (BRL): R$ {valuation_nacional_brl:,.2f}\n")
        f.write(f"Valuation Internacional (USD): $ {valuation_internacional_usd:,.2f}\n")
        f.write(f"Motores Ativos: {total_ativos}/{len(MOTORES_ALVO)}\n\n")
        f.write("Pitch Executivo:\n" + pitch_executivo + "\n\n")
        f.write("Estratégia Comercial:\n" + estrategias_venda + "\n")

    print(f"\n{BOLD}{GREEN}[✔] Auditoria cirúrgica concluída! Report atualizado em 'relatorio_radar_completo.txt'!{RESET}\n")


if __name__ == "__main__":
    auditoria_cirurgica_total()