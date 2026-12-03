# -*- coding: utf-8 -*-
# =====================================================================
# THIERRY TECHNOLOGY CONCEPT GLOBAL © 2026
# MIBO SOVEREIGN INTELLIGENCE FRAMEWORK - MIGRATOR & AUDITOR DE INTEGRIDADE
# =====================================================================

import os
import ast
from pathlib import Path

# Cores ANSI para o padrao High-Tech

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

VERDE = "\033[92m"
AMARELO = "\033[93m"
VERMELHO = "\033[91m"
CIANO = "\033[96m"
BRANCO = "\033[97m"
CINZA = "\033[90m"
RESET = "\033[0m"

def verificar_sintaxe_projeto(raiz: Path) -> list:
    """Verifica se todos os arquivos Python do projeto compilam sem erros de sintaxe."""
    erros_sintaxe = []
    for arquivo in raiz.glob("**/*.py"):
        if any(p in arquivo.parts for p in [".git", "__pycache__", "venv", "env", "node_modules"]):
            continue
        try:
            conteudo = arquivo.read_text(encoding="utf-8")
            ast.parse(conteudo, filename=str(arquivo))
        except Exception as e:
            erros_sintaxe.append(f"{arquivo.relative_to(raiz)}: {e}")
    return erros_sintaxe

def executar_migracao_e_diagnostico() -> None:
    os.system('cls' if os.name == 'nt' else 'clear')
    
    print(VERDE + "=" * 85 + RESET)
    print(AMARELO + "   THIERRY TECHNOLOGY CONCEPT GLOBAL • MIGRADOR & AUDITOR DE INTEGRIDADE" + RESET)
    print(CIANO + "   ORGANIZACAO SEGURA PARA PASTA CORE & VALIDACAO COMPLETA DO SISTEMA" + RESET)
    print(VERDE + "=" * 85 + RESET + "\n")

    raiz = Path(".").resolve()
    pasta_core = raiz / "core"
    
    # 1. Criacao segura da pasta core e pacote Python
    try:
        pasta_core.mkdir(parents=True, exist_ok=True)
        init_core = pasta_core / "__init__.py"
        if not init_core.exists():
            init_core.write_text("# Pacote Core do Ecossistema Thierry Technology Concept Global\n", encoding="utf-8")
    except Exception as e:
        print(f"{VERMELHO}[ERRO CRITICO]{RESET} Falha ao preparar a pasta 'core/': {e}")
        return

    modulos_para_mover = [
        "mibo_auto_optimizer.py",
        "mibo_deep_valuation_engine.py",
        "mibo_diagnostic.py",
        "mibo_master_control.py",
        "mibo_predictive_diagnostic.py",
        "mibo_status_geral.py",
        "mibo_structure_auditor.py",
        "monaco_ambiente.py",
        "monaco_blindagem.py",
        "monaco_comunicacao.py",
        "monaco_consciencia.py",
        "monaco_core_final.py",
        "monaco_eminencia.py",
        "monaco_integrador.py",
        "monaco_nucleo_acesso.py",
        "monaco_plan.py",
        "monaco_ressonancia.py"
    ]

    print(f"{BRANCO}[1/3] A mover modulos soltos da raiz para a pasta 'core/'...{RESET}")
    movidos = 0
    ja_no_lugar = 0
    erros_movimentacao = []

    for nome_arq in modulos_para_mover:
        origem = raiz / nome_arq
        destino = pasta_core / nome_arq

        if origem.exists():
            try:
                origem.rename(destino)
                print(f"  {VERDE}[MOVIDO]{RESET} {nome_arq} -> core/{nome_arq}")
                movidos += 1
            except Exception as e:
                print(f"  {VERMELHO}[FALHA]{RESET} {nome_arq}: {e}")
                erros_movimentacao.append(f"{nome_arq}: {e}")
        elif destino.exists():
            ja_no_lugar += 1
        else:
            print(f"  {CINZA}[NAO ENCONTRADO]{RESET} {nome_arq} (nao existe na raiz nem em core/)")

    print(f"\n{BRANCO}[2/3] A verificar o modulo de seguranca (Quantum Shield)...{RESET}")
    shield_correto = (raiz / "security" / "mibo_quantum_shield.py").exists()
    if shield_correto:
        print(f"  {VERDE}[ OK ]{RESET} security/mibo_quantum_shield.py confirmado e blindado.")
    else:
        print(f"  {AMARELO}[AVISO]{RESET} security/mibo_quantum_shield.py nao encontrado no caminho esperado.")

    print(f"\n{BRANCO}[3/3] A executar varredura de sintaxe em todo o ecossistema...{RESET}")
    erros_sintaxe = verificar_sintaxe_projeto(raiz)

    # =====================================================================
    # REPORT FINAL CONSOLIDADO NO TERMINAL
    # =====================================================================
    tudo_ok = (len(erros_movimentacao) == 0) and (len(erros_sintaxe) == 0) and shield_correto

    print("\n" + VERDE + "=" * 85 + RESET)
    print(AMARELO + "                    RESULTADO FINAL E SITUACAO DO PROGRAMA" + RESET)
    print(VERDE + "=" * 85 + RESET)
    print(f" • Modulos movidos agora para 'core/'      : {VERDE}{movidos}{RESET}")
    print(f" • Modulos que ja estavam em 'core/'      : {CIANO}{ja_no_lugar}{RESET}")
    print(f" • Erros durante a movimentacao           : {VERMELHO if erros_movimentacao else VERDE}{len(erros_movimentacao)}{RESET}")
    print(f" • Quantum Shield em 'security/'          : {VERDE + 'OK (Ativo)' if shield_correto else VERMELHO + 'Pendente'}{RESET}")
    print(f" • Erros de sintaxe nos arquivos Python   : {VERMELHO if erros_sintaxe else VERDE}{len(erros_sintaxe)}{RESET}")
    print(VERDE + "-" * 85 + RESET)

    if erros_movimentacao:
        print(VERMELHO + " [!] DETALHES DOS ERROS DE MOVIMENTACAO:" + RESET)
        for err in erros_movimentacao:
            print(f"   - {err}")

    if erros_sintaxe:
        print(VERMELHO + " [!] DETALHES DOS ERROS DE SINTAXE ENCONTRADOS:" + RESET)
        for err in erros_sintaxe:
            print(f"   - {err}")

    if tudo_ok:
        print(f"\n {VERDE}✅ SITUACAO DO PROGRAMA: TUDO OK! SISTEMA INTEGRO E ORGANIZADO.{RESET}")
    else:
        print(f"\n {AMARELO}⚠️ SITUACAO DO PROGRAMA: ATENCAO NECESSARIA NOS PONTOS ACIMA.{RESET}")
    print(VERDE + "=" * 85 + RESET + "\n")

if __name__ == "__main__":
    resp = input("Deseja iniciar a organizacao segura e o assessment final do sistema? (s/n): ")
    if resp.strip().lower() == 's':
        executar_migracao_e_diagnostico()
    else:
        print("Operacao cancelada.")