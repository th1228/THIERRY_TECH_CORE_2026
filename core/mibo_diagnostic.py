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
===========================================================================
THIERRY TECHNOLOGY CONCEPT GLOBAL © 2026 | ALL RIGHTS RESERVED
MIBO SOVEREIGN INTELLIGENCE FRAMEWORK - PROPRIETARY TECH DIRECTIVE
===========================================================================
NOTICE: This software source code and its mathematical algorithms are the 
intellectual property of Thierry Technology Concept Global.

Unauthorized 
distribution, reverse engineering, or usage without a signed NDA/License 
agreement is strictly prohibited under international copyright frameworks.
===========================================================================
"""

# -*- coding: utf-8 -*-
import sys
import os
import json

# --- CORRECAO DE CAMINHO ---
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.append(current_dir)

# --- IMPORTACOES SEGURAS DO NUCLEO (CORE) ---
try:
    from core.memoria_comum import instancia_memoria as memoria
    print("[INTEGRADOR] Memoria comum carregada com sucesso.")
except Exception as e:
    memoria = None
    print(f"[ERRO MEMORIA] Falha ao carregar memoria_comum: {e}")

try:
    from core.protocolo_logica import processar_protocolo
except ImportError:
    processar_protocolo = None

try:
    from core import motor_biometrico
except ImportError:
    motor_biometrico = None

# Importacao correta apontando para a pasta core onde o Sovereign esta localizado
try:
    from core.c2_sovereign_intelligence import SovereignC2DefenseEngine
    print("[INTEGRADOR] SovereignC2DefenseEngine carregado com sucesso da pasta core!")
except Exception as e:
    SovereignC2DefenseEngine = None
    print(f"[ERRO DE IMPORTACAO] Falha ao carregar SovereignC2DefenseEngine: {e}")

class MonacoIntegrador:
    def __init__(self):
        print("[INTEGRADOR] Motor de consolidacao de dados ativado.")

    def processar(self):
        """Ponto de convergencia: consolida tudo o que foi gravado pelos modulos."""
        print("[INTEGRADOR] Consolidando resultados de todos os modulos...")
        return self.integrar_resultados()

    def integrar_resultados(self):
        """Unifica os dados e dispara a geracao do report."""
        print("[INTEGRADOR] Unificando pericia e gerando estrutura final...")
        
        # 1. Coleta dados com seguranca do motor biometrico
        emg = motor_biometrico.get_emg() if motor_biometrico and hasattr(motor_biometrico, 'get_emg') else 0
        vfc = motor_biometrico.get_vfc() if motor_biometrico and hasattr(motor_biometrico, 'get_vfc') else 0
        fase = processar_protocolo(emg, vfc, True) if processar_protocolo else "Fase Base"
        
        # 2. Estrutura
        dados_biometricos = {
            "CLIENTE": "Thierry",
            "SCANNER_OSTEOMETRIA": str(emg),
            "STATUS_SISTEMA": fase
        }
        
        if memoria and hasattr(memoria, 'salvar_dados'):
            try:
                memoria.salvar_dados("BIOMETRIA", dados_biometricos)
            except Exception as e:
                print(f"[AVISO MEMORIA] Erro ao salvar dados biometricos: {e}")
        
        # 3. Consolidacao final
        dados_ambiente = memoria.ler_dados("ambiente") if memoria and hasattr(memoria, 'ler_dados') else {}
        dados_consciencia = memoria.ler_dados("consciencia") if memoria and hasattr(memoria, 'ler_dados') else {}
        dados_eminencia = memoria.ler_dados("eminencia") if memoria and hasattr(memoria, 'ler_dados') else {}

        relatorio_consolidado = {
            "BIOMETRIA": dados_biometricos,
            "ambiente": dados_ambiente,
            "consciencia": dados_consciencia,
            "eminencia": dados_eminencia,
            "fase_protocolo": fase
        }
        
        if memoria and hasattr(memoria, 'salvar_dados'):
            try:
                memoria.salvar_dados("integrador", relatorio_consolidado)
            except Exception as e:
                print(f"[AVISO MEMORIA] Erro ao salvar integrador: {e}")
        
        # 4. GERACAO SEGURA DO DOSSIE MASTER (SOVEREIGN C2 DEFENSE ENGINE)
        try:
            print("[INTEGRADOR] Disparando Sovereign C2 Defense Engine...")
            if SovereignC2DefenseEngine:
                engine = SovereignC2DefenseEngine(
                    codinome_lider="Thierry (Diretor Executivo)",
                    entidade_soberana="Thierry Technology Concept Global",
                    setor_atuacao="Infraestrutura Tecnologica & Soberania Digital",
                    aum_bilhoes_eur=25.0,
                    fator_ameaca_mercado=0.35
                )
                
                if hasattr(engine, 'gerar_pdf_defensivo_soberano'):
                    pdf_gerado = engine.gerar_pdf_defensivo_soberano("c2_sovereign_intelligence_dossier.pdf")
                    print(f"[INTEGRADOR] Dossie gerado com sucesso em: {pdf_gerado}")
                else:
                    print("[AVISO] Metodo de geracao de PDF nao encontrado no motor soberano.")
            else:
                print("[AVISO] SovereignC2DefenseEngine nao foi carregado corretamente.")
        except Exception as e:
            print(f"[ERRO NO GERADOR DE REPORT] Detalhes: {e}")

        # 5. DESPEJO DE TELEMETRIA DA MEMORIA COMUM NO TERMINAL
        print("\n" + "="*60)
        print("[MEMORIA COMUM] ESTADO ATUAL DOS DADOS INTEGRADOS NO SISTEMA:")
        print("="*60)
        if memoria and hasattr(memoria, 'obter_todos_dados'):
            for chave, valor in memoria.obter_todos_dados().items():
                print(f" -> [{chave}]: {valor}")
        elif memoria and hasattr(memoria, 'dados'):
            for chave, valor in memoria.dados.items():
                print(f" -> [{chave}]: {valor}")
        else:
            print(json.dumps(relatorio_consolidado, indent=2, ensure_ascii=False))
        print("="*60 + "\n")
        
        print("[INTEGRADOR] Estrutura final gerada com sucesso.")
        return True

# --- INSTANCIA DO SERVICO ---
service_integrador = MonacoIntegrador()

# --- INTERFACES DE EXECUCAO ---
def rodar():
    return service_integrador.processar()

def sincronizar():
    return service_integrador.processar()

def iniciar():
    return service_integrador.processar()

if __name__ == "__main__":
    service_integrador.processar()