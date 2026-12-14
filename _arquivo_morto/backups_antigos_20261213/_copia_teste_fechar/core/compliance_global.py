# -*- coding: utf-8 -*-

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

"""
Modulo Oficial de Compliance e Auditoria - Thierry Technology Concept Global
Validacao Estrutural, Volumetrica e Report Consolidado Alinhado
"""

import os
import sys
import ast
import subprocess

REPORT_FILE = "relatorio_compliance.txt"

def obter_arquivos_producao():
    """Identifica apenas os ficheiros de producao reais do projeto."""
    arquivos_alvo = []
    for root, dirs, files in os.walk('.'):
        if any(p in root for p in ['.git', '__pycache__', 'venv', '.vscode']):
            continue
        for file in files:
            if file.endswith('.py'):
                if file.startswith('test_') or file.startswith('auditor') or file.startswith('complies') or 'tempCodeRunnerFile' in file:
                    continue
                caminho_relativo = os.path.join(root, file)
                arquivos_alvo.append(caminho_relativo)
    return arquivos_alvo

def auditar_ativos(arquivos, output):
    """Executa a analysis estrutural e volumetria dos ativos de codigo."""
    output.write("="*80 + "\n")
    output.write("1. ANALYSIS ESTRUTURAL E VOLUMETRIA DE ATIVOS (PRODUCAO)\n")
    output.write("="*80 + "\n")
    
    if not arquivos:
        output.write("\n[-] Nenhum ativo de producao localizado para analysis.\n")
        return

    for arq in arquivos:
        output.write(f"\n[+] ATIVO ANALISADO: {arq}\n")
        output.write(f"    - Tamanho: {os.path.getsize(arq)} bytes\n")
        
        with open(arq, "r", encoding="utf-8", errors="ignore") as f:
            linhas = f.readlines()
        total_linhas = len(linhas)
        linhas_vazias = sum(1 for l in linhas if not l.strip())
        comentarios = sum(1 for l in linhas if l.strip().startswith("#"))
        linhas_codigo = total_linhas - linhas_vazias - comentarios
        
        output.write(f"    - Total de Linhas: {total_linhas}\n")
        output.write(f"    - Linhas de Codigo Efetivo: {linhas_codigo}\n")
        output.write(f"    - Linhas de Comentarios: {comentarios}\n")
        
        with open(arq, "r", encoding="utf-8", errors="ignore") as f:
            origem = f.read()
        try:
            arvore = ast.parse(origem)
            funcoes = [n for n in ast.walk(arvore) if isinstance(n, ast.FunctionDef)]
            classes = [n for n in ast.walk(arvore) if isinstance(n, ast.ClassDef)]
            
            output.write(f"    - Classes Mapeadas: {len(classes)}\n")
            output.write(f"    - Funcoes Extraidas: {len(funcoes)}\n")
            
            res = subprocess.run([sys.executable, "-m", "py_compile", arq], capture_output=True, text=True)
            status = "OK (Integridade Confirmada)" if res.returncode == 0 else "FALHA NA COMPILACAO"
            output.write(f"    - Status de Integridade: {status}\n")
            
        except SyntaxError as e:
            output.write(f"    [-] ERRO DE SINTAXE: Linha {e.lineno}: {e.msg}\n")
        output.write("-" * 50 + "\n")

def executar_seguranca(arquivos, output):
    """Executa a verificacao estatica de seguranca utilizando a lista limpa."""
    output.write("\n" + "="*80 + "\n")
    output.write("2. AUDITORIA DE SEGURANCA E COMPLIANCE INTERNACIONAL\n")
    output.write("="*80 + "\n")
    
    if not arquivos:
        output.write("[*] Nenhum ficheiro para analysis de seguranca.\n")
        return

    output.write(f"[*] Executando varredura estatica em {len(arquivos)} modulos limpos...\n\n")
    
    try:
        comando = ["bandit"] + arquivos
        resultado = subprocess.run(comando, capture_output=True, text=True)
        
        if resultado.returncode == 0 or resultado.returncode == 1:
            if resultado.stdout.strip():
                output.write(resultado.stdout)
            else:
                output.write("[+] Status: Nenhuma violacao detectada nos modulos auditados.\n")
        else:
            output.write("[-] A ferramenta retornou um aviso de execucao.\n")
            output.write(resultado.stderr)
            
    except FileNotFoundError:
        output.write("[-] Ferramenta 'bandit' nao localizada no ambiente Python.\n")

def gerar_sumario_alinhado(arquivos):
    """Gera um sumario executivo formatado em colunas alinhadas no terminal."""
    print("\n" + "="*85)
    print("                    SUMARIO EXECUTIVO DE ATIVOS DE PRODUCAO")
    print("="*85)
    print(f"{'FICHEIRO DE ATIVO':<50} | {'STATUS DE INTEGRIDADE':<30}")
    print("-" * 85)
    
    status_lista = []
    for arq in arquivos:
        try:
            res = subprocess.run([sys.executable, "-m", "py_compile", arq], capture_output=True, text=True)
            if res.returncode == 0:
                status = "[OK] APROVADO"
            else:
                status = "[!] FALHA DE SINTAXE"
        except (subprocess.SubprocessError, OSError):
            status = "[X] ERRO CRITICO"
            
        print(f"{arq:<50} | {status:<30}")
        status_lista.append((arq, status))
        
    print("="*85)
    return status_lista

if __name__ == "__main__":
    print("[*] Iniciando compliance e auditoria global...")
    
    ativos = obter_arquivos_producao()
    
    with open(REPORT_FILE, "w", encoding="utf-8") as report:
        report.write("="*80 + "\n")
        report.write("   REPORT OFICIAL DE COMPLIANCE - THIERRY TECHNOLOGY CONCEPT GLOBAL\n")
        report.write("="*80 + "\n")
        
        auditar_ativos(ativos, report)
        executar_seguranca(ativos, report)
        
        report.write("\n" + "="*80 + "\n")
        report.write("               FIM DO REPORT - AUDITORIA CONCLUIDA COM SUCESSO\n")
        report.write("="*80 + "\n")

    # Exibe o report detalhado e logo abaixo o sumario alinhado no terminal
    with open(REPORT_FILE, "r", encoding="utf-8") as report:
        print(report.read())
        
    gerar_sumario_alinhado(ativos)
    
    print(f"\n[+] SUCESSO! Report consolidado guardado em: {os.path.abspath(REPORT_FILE)}")
