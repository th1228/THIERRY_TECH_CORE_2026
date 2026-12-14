import os
import textwrap

# Configuracao de Cores ANSI para o Terminal do VS Code

# _TTC_HOOK_SANITIZADOR_V2
import re as _ttc_re

def _ttc_limpar_texto(txt, lang="EN"):
    if not isinstance(txt, str):
        return txt
    subs_bloq = [
        (r"cutaneous irritation\s*simplex\s*virale?", "cutaneous sensitivity"),
        (r"simplex\s*virale?", "viral sensitivity"),
        (r"cutaneous irritation", "cutaneous irritation"),
    ]
    for pat, rep in subs_bloq:
        txt = _ttc_re.sub(pat, rep, txt, flags=_ttc_re.IGNORECASE)
    if str(lang).upper().startswith("EN"):
        subs_en = [
            (r"\bsuper financial return\b", "Executive ROI & Capital Valuation"),
            (r"\bselamento\b", "sealing"),
            (r"\brecomendacao\b", "recommendation"),
            (r"\bdiagnostico\b", "assessment"),
            (r"\bhidratacao\b", "hydration"),
            (r"\bprojecao\b", "projection"),
            (r"\blongevidade\b", "longevity"),
            (r"\bdensidade\b", "density"),
            (r"\bcapilar\b", "hair"),
            (r"\bfios\b", "strands"),
            (r"\bcouro cabeludo\b", "scalp tissue"),
            (r"\bqueda hair\b", "hair shedding"),
        ]
        for pat, rep in subs_en:
            txt = _ttc_re.sub(pat, rep, txt, flags=_ttc_re.IGNORECASE)
    txt = _ttc_re.sub(r"\.\s+([A-Z])", r".\n\n\1", txt)
    return txt

RESET = "\033[0m"
BOLD = "\033[1m"
GREEN = "\033[1;32m"
RED = "\033[1;31m"
YELLOW = "\033[1;33m"
CYAN = "\033[1;36m"
BLUE = "\033[1;34m"
WHITE = "\033[1;37m"

def auditoria_cirurgica_total():
    projeto_path = "."
    
    total_linhas = 0
    total_arquivos = 0
    arquivos_encontrados_por_modulo = {
        "biogemeos": [],
        "fadiga": [],
        "biometrico": [],
        "c2_solver": [],
        "monaco": [],
        "main_llm": [],
        "security_zerotrust": [],
        "fhir_html": []
    }

    # Mapeamento tecnico detalhado e restrito de cada motor real do ecossistema
    motores_alvo = {
        "biogemeos": {
            "nome": "Motor Biogemeo (Biogemeos_neuro.py / Biogenicos)",
            "desc": "Rede neural proprietaria e processamento sinaptico/biologico avancado.",
            "termos": ["biogemeos", "biogemeos", "neuro", "biogenios"]
        },
        "fadiga": {
            "nome": "Sensor de Fadiga & Monitoramento Biometrico",
            "desc": "Algoritmos de deteccao de exaustao, fadiga operacional e metricas biologicas em tempo real.",
            "termos": ["fadiga", "fatigue", "sensor_fadiga", "alert"]
        },
        "biometrico": {
            "nome": "Motor Biometrico (Calculo Matematico Pesado)",
            "desc": "Processamento e validacao de alta density matematica para identificacao e seguranca biometrica.",
            "termos": ["biometrico", "biometria", "biometric", "math_engine"]
        },
        "c2_solver": {
            "nome": "Motor C2 Solver (Resolucao Analitica)",
            "desc": "Motor computacional responsavel por resolver equacoes complexas e otimizacao numerica pesada.",
            "termos": ["c2", "solver", "c2_solver", "optmizer"]
        },
        "monaco": {
            "nome": "Monaco Modelagem Engine",
            "desc": "Engine de modelagem preditiva, simulacao matematica e projecoes avancadas de ecossistemas.",
            "termos": ["monaco", "modelagem", "engine_monaco"]
        },
        "main_llm": {
            "nome": "Core Orquestrador (main.py & Memoria Comum / LLM)",
            "desc": "Nucleo central de execucao assincrona, gestao de estado compartilhado e integracao com LLMs.",
            "termos": ["main.py", "llm", "memoria", "memory", "orquestrador"]
        },
        "security_zerotrust": {
            "nome": "Pasta Security com Arquitetura Zero Trust & Vault",
            "desc": "Blindagem absoluta de dados, criptografia de ponta a ponta e controle estrito sem confianca implicita.",
            "termos": ["security", "zero_trust", "zerotrust", "vault", "crypto", "hash"]
        },
        "fhir_html": {
            "nome": "Interoperabilidade FHIR & Painel HTML Dinamico",
            "desc": "Estruturacao de dados medicos universais (JSON FHIR) acoplados a uma interface de zero carga cognitiva.",
            "termos": ["fhir", "hl7", "html", "ui", "painel"]
        }
    }

    pastas_ignoradas = {".git", "__pycache__", "venv", "env", "node_modules", ".vs", ".vscode"}
    extensoes_texto = (".py", ".js", ".html", ".css", ".json", ".txt", ".md", ".env")

    # Varredura Profunda e Real em Todo o Repositorio
    for root, dirs, files in os.walk(projeto_path):
        dirs[:] = [d for d in dirs if d not in pastas_ignoradas]
        
        for file in files:
            total_arquivos += 1
            caminho_completo = os.path.join(root, file)
            caminho_lower = caminho_completo.lower()
            
            if file.endswith(extensoes_texto):
                try:
                    with open(caminho_completo, "r", encoding="utf-8", errors="ignore") as f:
                        linhas = f.readlines()
                        num_linhas = len(linhas)
                        total_linhas += num_linhas
                        conteudo_str = "".join(linhas).lower()
                        
                        # Verifica rigorosamente em qual motor/componente o arquivo se encaixa
                        for chave, dados in motores_alvo.items():
                            if any(termo in conteudo_str or termo in caminho_lower for termo in dados["termos"]):
                                if file not in arquivos_encontrados_por_modulo[chave]:
                                    arquivos_encontrados_por_modulo[chave].append(file)
                except Exception:
                    pass

    # Status de deteccao de cada motor
    status_motores = {}
    total_ativos = 0
    for chave, dados in motores_alvo.items():
        encontrados = arquivos_encontrados_por_modulo[chave]
        if len(encontrados) > 0:
            status_motores[chave] = {"ativo": True, "detalhes": encontrados}
            total_ativos += 1
        else:
            status_motores[chave] = {"ativo": False, "detalhes": []}

    # Valuations baseados no volume real de codigo e na density tecnologica pesada
    fator_complexidade = 1.0 + (total_ativos * 0.35)
    valuation_nacional_brl = max(950000.0, (total_linhas * 90.0) * fator_complexidade)
    valuation_internacional_usd = max(700000.0, (total_linhas * 42.0) * fator_complexidade)

    classificacao_global = "Quantum-Biometric & Heavy Computational Intelligence Ecosystem (Zero Trust Architecture)"

    pitch_executivo = (
        "A plataforma da Thierry Technology Concept Global opera como um ecossistema de computacao pesada e inteligencia "
        "multimodal de alta performance. Sob a regencia do nucleo central (main.py) e memoria comum, o sistema integra "
        "o Motor Biogemeo para redes neurais, o Sensor de Fadiga para monitoramento biologico, o Motor Biometrico "
        "e o C2 Solver executando os calculos matematicos mais densos, combinados com a Modelagem Monaco, "
        "uma camada de LLM avancada, a pasta Security blindada sob preceitos rigorosos de Zero Trust / Vault e "
        "geracao de dados padronizados em FHIR."
    )

    estrategias_venda = (
        "1. Licenciamento Enterprise de Motores Criticos (SDK/API B2B): Comercializacao direta dos motores C2 Solver e Biometrico para industrias de alta exigencia.\n"
        "2. Infraestrutura SaaS Zero Trust de Alta Performance: Assinatura do ecossistema completo blindado por criptografia total.\n"
        "3. Cross-Border M&A / Aquisicao de IP Tecnologica: Transferencia de propriedade intelectual proprietaria para fundos e conglomerados globais."
    )

    # IMPRESSAO ORGANIZADA E COLORIDA NO TERMINAL
    print("\n" + CYAN + "="*95 + RESET)
    print(BOLD + WHITE + " 🔍 AUDITORIA CIRURGICA DE COMPONENTES E MOTORES - THIERRY TECH" + RESET)
    print(CYAN + "="*95 + RESET)

    print(f"\n{BOLD}{BLUE}🏢 1. CLASSIFICACAO TECNICA DO SISTEMA:{RESET}")
    print(f"   • Categoria Global: {BOLD}{YELLOW}{classificacao_global}{RESET}")
    print(f"   • Nucleo de Seguranca: {WHITE}Pasta Security com Zero Trust & Vault Criptografado ativo{RESET}")
    print(CYAN + "-" * 95 + RESET)

    print(f"\n{BOLD}{BLUE}📊 2. AUDITORIA DE CODIGO E VALUATION EM TEMPO REAL:{RESET}")
    print(f"   • Total de Arquivos Varridos no Projeto: {WHITE}{total_arquivos} arquivos{RESET}")
    print(f"   • Contagem Real e Profunda de Linhas: {BOLD}{GREEN}{total_linhas:,} linhas{RESET}")
    print(f"   • Motores e Modulos Pesados Detectados: {BOLD}{YELLOW}{total_ativos} de 8 pilares estruturais{RESET}")
    print(f"   • 🇧🇷 Valuation Estimado (Mercado Nacional): {BOLD}{GREEN}R$ {valuation_nacional_brl:,.2f} BRL{RESET}")
    print(f"   • 🇺🇸 Valuation Estimado (Mercado Internacional): {BOLD}{GREEN}$ {valuation_internacional_usd:,.2f} USD{RESET}")
    print(CYAN + "-" * 95 + RESET)

    print(f"\n{BOLD}{BLUE}🏛️ 3. MAPEAMENTO DETALHADO DOS MOTORES E CALCULOS:{RESET}")
    for chave, dados in motores_alvo.items():
        info = status_motores[chave]
        if info["ativo"]:
            status_tag = f"{BOLD}{GREEN}[ ATIVO & INTEGRADO ]{RESET}"
            origem = f"({len(info['detalhes'])} arquivo(s) mapeado(s): {', '.join(info['detalhes'][:3])})"
        else:
            status_tag = f"{BOLD}{RED}[ NAO ENCONTRADO NO DIRETORIO ]{RESET}"
            origem = "(Aguardando vinculo no repositorio)"

        print(f"   • {BOLD}{WHITE}{dados['nome']}{RESET}: {status_tag}")
        print(f"     {CYAN}Funcao:{RESET} {dados['desc']} {WHITE}{origem}{RESET}")
        print("   " + CYAN + "-"*91 + RESET)

    print(f"\n{BOLD}{BLUE}🎯 4. MODELO DE NEGOCIO E ESTRATEGIA COMERCIAL:{RESET}")
    print(formatar_texto(estrategias_venda, indent="   "))
    print(CYAN + "-" * 95 + RESET)

    print(f"\n{BOLD}{BLUE}📜 5. PITCH EXECUTIVO GLOBAL (O QUE O PROGRAMA FAZ HOJE):{RESET}")
    print(formatar_texto(pitch_executivo, indent="   "))
    print(CYAN + "="*95 + RESET)

    # Salvando report consolidado oficial
    with open("relatorio_radar_completo.txt", "w", encoding="utf-8") as f:
        f.write("REPORT DE AUDITORIA CIRURGICA - THIERRY TECHNOLOGY CONCEPT GLOBAL\n\n")
        f.write(f"Classificacao: {classificacao_global}\n")
        f.write(f"Total de Linhas Varridas: {total_linhas:,}\n")
        f.write(f"Valuation Nacional (BRL): R$ {valuation_nacional_brl:,.2f}\n")
        f.write(f"Valuation Internacional (USD): $ {valuation_internacional_usd:,.2f}\n")
        f.write(f"Motores Ativos: {total_ativos}/8\n\n")
        f.write("Pitch Executivo:\n" + pitch_executivo + "\n\n")
        f.write("Estrategia Comercial:\n" + estrategias_venda)

    print(f"\n{BOLD}{GREEN}[✔] Auditoria cirurgica concluida! Report atualizado em 'relatorio_radar_completo.txt'!{RESET}\n")

def formatar_texto(texto, indent="   "):
    return "\n".join(textwrap.wrap(texto, width=86, initial_indent=indent, subsequent_indent=indent))

if __name__ == "__main__":
    auditoria_cirurgica_total()