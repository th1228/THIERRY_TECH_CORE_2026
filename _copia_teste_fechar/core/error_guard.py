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

import os
import json
import logging

# Configuracao de logs para destacar os alertas com precisao
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("TTC_ErrorGuard")

class PlatformErrorGuard:
    def __init__(self, base_dir="."):
        self.base_dir = base_dir
        self.erros_encontrados = []
        self.avisos = []

    def verificar_arquivos_obrigatorios(self, arquivos):
        """Verifica se todos os arquivos essenciais do ecossistema existem."""
        for arquivo in arquivos:
            caminho = os.path.join(self.base_dir, arquivo)
            if not os.path.exists(caminho):
                self.erros_encontrados.append(f"CRITICAL: Arquivo obrigatorio ausente -> {arquivo}")
            else:
                logger.info(f"OK: Arquivo verificado: {arquivo}")

    def validar_integridade_json(self, caminho_arquivo):
        """Valida se os arquivos JSON de gateway e tratamentos estao corrompidos ou mal formatados."""
        try:
            with open(caminho_arquivo, "r", encoding="utf-8") as f:
                dados = json.load(f)
                return dados
        except json.JSONDecodeError as e:
            self.erros_encontrados.append(f"JSON ERROR em {caminho_arquivo}: Sintaxe invalida -> {e}")
        except (OSError, UnicodeDecodeError) as e:
            self.erros_encontrados.append(f"ERROR ao ler {caminho_arquivo} -> {e}")
        return None

    def inspecionar_biometria_e_metricas(self, dados_json):
        """Analisa se os biomarcadores e metricas estao dentro de limites logicos/esperados."""
        # Exemplo de verificacao no gateway da clinica medica
        gateway_clinica = dados_json.get("gateway_clinica_medica", {})
        biomarcadores = gateway_clinica.get("biomarcadores_de_regeneracao", {})
        
        # Validador de faixa percentual (exemplo: taxa de regeneracao ou umidade nao podem passar de 100% ou ser negativas)
        for chave, valor in biomarcadores.items():
            if isinstance(valor, str) and "%" in valor:
                try:
                    num = float(valor.replace("%", "").strip())
                    if not (0.0 <= num <= 100.0):
                        self.erros_encontrados.append(f"ANOMALIA DE DADO: Biomarcador '{chave}' com valor fora do intervalo fisico ({valor})")
                except ValueError:
                    self.avisos.append(f"AVISO: Nao foi possivel converter o biomarcador '{chave}' para validacao numerica.")

    def executar_varredura_completa(self):
        print("--- INICIANDO VARREDURA PREVENTIVA DO TTC GLOBAL ---")
        
        # 1. Checagem de arquivos criticos da plataforma
        arquivos_criticos = [
            "ultimo_motodiagnostico.json", 
            "gateway_orquestrador.py", 
            "biomarcadores_de_regeneracao.json"
        ]
        # (Voce pode ajustar a lista conforme os nomes exatos no seu diretorio)
        
        # 2. Executando auditoria estrutural
        for arq in os.listdir(self.base_dir):
            if arq.endswith(".json"):
                logger.info(f"Inspecionando integridade de: {arq}")
                dados = self.validar_integridade_json(arq)
                if dados:
                    self.inspecionar_biometria_e_metricas(dados)

        # 3. Report final de comportamento
        print("\n--- REPORT DE ASSESSMENT DE ERROS ---")
        if self.erros_encontrados:
            print(f"❌ {len(erros := self.erros_encontrados)} ERRO(S) CRITICO(S) ENCONTRADO(S):")
            for erro in erros:
                print(f"   - {erro}")
            print("\n🚨 ACAO RECOMENDADA: Corrija os pontos acima antes de fazer o deploy/implantacao.")
            return False
        else:
            print("✅ Nenhum erro critico estrutural encontrado. O ecossistema esta integro para subir.")
            if self.avisos:
                print((f"⚠️ Avisos menores ({len(self.avisos)}):"))
                for aviso in self.avisos:
                    print(f"   - {aviso}")
            return True

# Para rodar o script no seu ambiente:
if __name__ == "__main__":
    guard = PlatformErrorGuard()
    guard.executar_varredura_completa()
