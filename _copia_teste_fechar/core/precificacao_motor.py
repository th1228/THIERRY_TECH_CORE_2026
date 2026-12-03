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
"""
SISTEMA DE INVENTARIO TECNICO E PARECER PATRIMONIAL - THIERRY TECH CORE (2026)
ABORDAGEM HIBRIDA REGULATORIA: CUSTO DE REPOSICAO (CPC 04 / IAS 38) + MAPA DE SUBSISTEMAS CRITICOS
"""

import os
import json
from pathlib import Path

class AuditoriaPatrimonialEstrategica:
    def __init__(self, diretorio_raiz=".", custo_mensal_engenharia=30000.00):
        """
        :param custo_mensal_engenharia: Custo real comprovavel em folha/balancete (BRL)
        de uma celula de desenvolvimento proporcional ao tamanho do projeto.
        """
        self.raiz = Path(diretorio_raiz)
        self.custo_base_brl = custo_mensal_engenharia
        self.ignorar_pastas = {".git", "__pycache__", "node_modules", "venv", "env"}
        
        # Inventario Tecnico por Camada de Codigo
        self.inventario = {
            ".py": {"nome": "Backend / Motores Core", "linhas_logicas": 0, "arquivos": 0},
            ".html": {"nome": "Interfaces de Controle / UI", "linhas_logicas": 0, "arquivos": 0},
            ".js": {"nome": "Logica de Interface / Scripts", "linhas_logicas": 0, "arquivos": 0},
            ".json": {"nome": "Matrizes de Configuracao / Paises", "linhas_logicas": 0, "arquivos": 0}
        }
        
        # Subsistemas Estrategicos Identificados (Mapeamento Qualitativo para Due Diligence)
        self.subsistemas_criticos = [
            "C2 Sovereign (Orquestracao Autonoma & Descentralizada)",
            "Motor Biometrico & Espectrofotometria (Processamento Local em Memoria RAM)",
            "Motor de Tricologia Computacional (Assessment de Padroes)",
            "Motor de Carta Internacional (Validacao Transfronteirica)",
            "Engenharia Financeira / Yield (Otimizacao de Retorno)",
            "Monaco Modelagem Preditiva (Simulacao de Cenarios)",
            "Geodefense / Restricao Territorial (Cercamento Digital Ativo)"
        ]

    def executar_inventario(self):
        """Varre o projeto mensurando o tamanho fisico real do ativo de software."""
        for caminho in self.raiz.rglob("*"):
            if any(parte in self.ignorar_pastas for parte in caminho.parts) or not caminho.is_file():
                continue
                
            ext = caminho.suffix.lower()
            if ext in self.inventario:
                try:
                    with open(caminho, "r", encoding="utf-8", errors="ignore") as f:
                        linhas_efetivas = [l for l in f.readlines() if l.strip()]
                        
                    self.inventario[ext]["arquivos"] += 1
                    self.inventario[ext]["linhas_logicas"] += len(linhas_efetivas)
                except Exception:
                    continue

    def calcular_esforco_cocomo_ii(self):
        """Aplica o COCOMO II de forma agregada para sistemas integrados de alta complexidade."""
        lloc_total = sum(dados["linhas_logicas"] for dados in self.inventario.values())
        if lloc_total == 0:
            return 0, 0
            
        kloc_logico = lloc_total / 1000.0
        A = 2.94
        E = 1.12  # Expoente ponderado para sistemas modulares de alta complexidade
        
        person_months = A * (kloc_logico ** E)
        horas_estimadas = person_months * 152
        
        return person_months, int(horas_estimadas)

    def gerar_laudo_definitivo(self):
        self.executar_inventario()
        pm, horas = self.calcular_esforco_cocomo_ii()
        
        # Valoracao estritamente baseada no Custo Historico/Reposicao (CPC 04 / IAS 38)
        valor_ativo_brl = pm * self.custo_base_brl
        
        lloc_total = sum(dados["linhas_logicas"] for dados in self.inventario.values())
        arquivos_totais = sum(dados["arquivos"] for dados in self.inventario.values())

        print("=" * 105)
        print(" LAUDO DE INVENTARIO TECNICO E VALORACAO PATRIMONIAL - THIERRY TECH CORE")
        print(" BASE NORMATIVA: CPC 04 / IAS 38 (CUSTO DE REPOSICAO) + ARQUITETURA DE ESCASSEZ MONACO")
        print("=" * 105)
        
        print(f"\n[+] 1. COMPOSICAO ESTRUTURAL DO ATIVO (Mapeamento Fisico de Codigo):")
        for ext, dados in self.inventario.items():
            print(f"    - [{ext}] {dados['nome']:<35}: {dados['arquivos']:<4} arqs | {dados['linhas_logicas']:<6} LLOC")
            
        print(f"\n[+] 2. SUBSISTEMAS ESTRATEGICOS INTEGRADOS (Seguranca & Geodefense):")
        for sub in self.subsistemas_criticos:
            print(f"    - [Protegido/Ativo] {sub}")
        print(f"    - Modelo de Escassez Global          : Teto absoluto de 10 licencas operacionais (2 nos por licenca).")

        print(f"\n[+] 3. METRICAS DE ESFORCO DE ENGENHARIA (COCOMO II):")
        print(f"    - Volumetria Agregada do Ecossistema : {lloc_total} Linhas Logicas de Codigo (LLOC)")
        print(f"    - Total de Modulos Analisados        : {arquivos_totais} arquivos estruturais")
        print(f"    - Estimativa de Esforco Cientifico   : {pm:.2f} Homens-Mes (~{horas} horas tecnicas dedicadas)")

        print(f"\n[+] 4. PARECER FINANCEIRO E PATRIMONIAL AUDITAVEL:")
        print(f"    - Premissa de Custo Interno (Folha + Encargos)  : R$ {self.custo_base_brl:,.2f} / mes")
        print(f"    - Rastreabilidade de Mercado                     : Baseado em indices salariais de engenharia senior")
        print(f"    - VALOR PATRIMONIAL CAPITALIZAVEL DO ATIVO (BRL) : R$ {valor_ativo_brl:,.2f}")
        print("=" * 105)
        print("[AVISO CONTABIL E ESTRATEGICO] O valor financeiro reflete estritamente o custo de fabricacao")
        print("tecnica do ativo (Principio da Prudencia - CPC 04). Os subsistemas de seguranca (Geodefense),")
        print("os motores proprietarios e o modelo restrito de 10 licencas globais integram a blindagem")
        print("estrutural e o diferencial competitivo intangivel do ecossistema.")

if __name__ == "__main__":
    auditor = AuditoriaPatrimonialEstrategica(diretorio_raiz=".", custo_mensal_engenharia=32000.00)
    auditor.gerar_laudo_definitivo()