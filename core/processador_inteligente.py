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

import sys, os

import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# -*- coding: utf-8 -*-
import time
from core.banco_dados import salvar_cliente

class ProcessadorInteligente:
    def __init__(self, lang: str = "PT"):
        self.historico = []
        self.memoria = None
        self.perimetro_seguranca = 100.0  # KM
        self.bloqueado = False

    def conectar_memoria(self, instancia_memoria):
        self.memoria = instancia_memoria
        print("[MOTOR] Memoria integrada com sucesso.")

    def set_historico(self, dados_16_dias):
        self.historico = dados_16_dias

    def verificar_geodefense(self):
        """Monitora perimetro e bloqueios."""
        from memoria_comum import instancia_memoria as memoria
        if not self.memoria: self.memoria = memoria
        
        distancia = self.memoria.ler_dados("DISTANCIA_ATUAL")
        if distancia and distancia >= self.perimetro_seguranca:
            if not self.bloqueado:
                print("[ALERTA CRITICO] Perimetro de 100km atingido.")
                self.memoria.receber_dados("STATUS_SISTEMA", "BLOQUEADO")
                self.bloqueado = True
                salvar_cliente("GEODEFENSE_TRIGGER", 0.0, "BLOQUEIO_100KM")

    def analisar_estado_atual(self, bio, feedback, osteo):
        """Processa os inputs e gera o parecer estrategico."""
        from memoria_comum import instancia_memoria as memoria
        if not self.memoria: self.memoria = memoria
        
        score_atual = (bio.get('estabilidade', 0) * 0.4) + (feedback * 0.3) + (osteo.get('melhora', 0) * 0.3)
        melhor_dia = self._encontrar_dia_mais_semelhante(bio)
        
        if melhor_dia is None: 
            return {"status": "Aguardando historico..."}
            
        parecer = self._gerar_parecer(melhor_dia, score_atual)
        if self.memoria: 
            self.memoria.receber_dados("PARECER_ESTRATEGICO", parecer)
        return parecer

    def _encontrar_dia_mais_semelhante(self, bio_atual):
        if not self.historico: return None
        # Simula busca de padroes no historico
        return min(self.historico, key=lambda dia: abs(dia['bio']['pressao'] - bio_atual.get('pressao', 0)))

    def _gerar_parecer(self, referencia, score):
        """Gera a analysis estrategica com as frases de longevity."""
        parecer = {
            "decisao_estrategica": {
                "acao": "Intervencao osteometrica e neuroolfativa de efeito gravitacional",
                "sistema": "Sistema limbico e regenerativo para longevity ativo",
                "lado": referencia.get('lado', 'ND'), 
                "cor": referencia.get('cor', 'ND')
            },
            "protocolo_limbico": {
                "massagem": referencia.get('massagem', 'padrao'), 
                "musica": referencia.get('musica', 'padrao'), 
                "frequencia": referencia.get('frequencia', 0)
            },
            "status_regeneracao": "APICE" if score > 8.5 else "EM_CURSO"
        }
        
        # Impressao obrigatoria para confirmacao no terminal
        print(f"\n[MOTOR DE DECISAO] STATUS: {parecer['decisao_estrategica']['acao']} | {parecer['decisao_estrategica']['sistema']}\n")
        
        return parecer

    def iniciar_processamento(self):
        """Loop principal do motor."""
        print("[MOTOR] Processamento estrategico e Geodefense ativos.")
        while True:
            # O motor realiza verificacoes constantes aqui
            self.verificar_geodefense()
            time.sleep(5) # Intervalo aumentado para otimizacao de CPU