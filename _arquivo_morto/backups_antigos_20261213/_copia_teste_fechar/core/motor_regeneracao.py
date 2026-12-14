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
Motor de Gestao de Neuroplasticidade & Regeneracao Hair (Protocolo TTC-01)
Sistema: Thierry Technology Concept Global - Sovereign C2 Defense Engine
"""

import sys
import os
import datetime

# --- BLOCO DE CONEXAO ESTRUTURAL (NAO MEXER) ---
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    from memoria_comum import instancia_memoria
except ImportError:
    # Fallback para testes isolados
    class MemoriaMock:
        def __init__(self):
            self._dados = {}

        def salvar_dados(self, chave, valor):
            self._dados[chave] = valor
            return True

        def registrar(self, chave, valor):
            self._dados[chave] = valor
            return True

        def ler_dados(self, chave):
            return self._dados.get(chave)
    instancia_memoria = MemoriaMock()
# -----------------------------------------------

class MotorRegeneracao:
    """
    Motor de Gestao de Neuroplasticidade e Cronologia Hair (Protocolo TTC-01)
    Integrado com a Memoria Comum do sistema.
    """
    
    def __init__(self, log_path="prontuario_paciente.log", lang: str = "PT"):
        self.oximetria_ideal = 98.0
        self.log_path = log_path
        
    def _validar_clima(self, clima_status):
        return 1.0 if clima_status == "OTIMIZADO" else 0.5

    def calcular_fpn(self, oximetria_atual, clima_status, estado_parasimp):
        """
        Calcula o Fator de Plasticidade Neuro-Regenerativa (FPN).
        """
        # 1. Termo de Estresse 📊
        diferenca = max(0, (self.oximetria_ideal - oximetria_atual))
        fator_estresse = max(0, (self.oximetria_ideal - diferenca) / self.oximetria_ideal)
        
        # 2. Termo Metabolico 🧬
        fator_clima = self._validar_clima(clima_status)
        
        # 3. Fator Parassimpatico ⚡
        sp = 1.0 if estado_parasimp == "REPOUSO" else 0.2
        
        # 4. Calculo Final 🧮
        fpn = round(fator_estresse * fator_clima * sp, 3)
        
        # Registro e Gravacao 📝
        self._registrar_log(fpn, oximetria_atual)
        
        # Comunicacao Direta com a Memoria Comum 💾
        instancia_memoria.salvar_dados("FPN_ATUAL", fpn)
        
        print(f"[MOTOR REGENERACAO] FPN calculado e salvo: {fpn}")
        return fpn

    def calcular_ciclo_regeneracao_capilar(self, dano_atual_nivel="MODERADO", historico_quimica=True):
        """
        ✨ NOVA EXTENSAO: Cronologia e Ciclagem de Regeneracao Hair UHNW.
        Mapeia a saude do cortex, cuticula e ciclagens de protocol reconstrutor.
        """
        cronograma = {}
        
        if dano_atual_nivel.upper() == "CRITICO" or historico_quimica:
            cronograma = {
                "fase_atual": "Recuperacao Estrutural Intensiva (Fase 1)",
                "produtos_alvo": ["L'Oreal Metal Detox", "Wella Ultimate Repair"],
                "frequencia_semanal": "2x por semana",
                "tempo_ciclo_dias": 30,
                "previsao_restauracao_cortical": "95.4%",
                "status_corte": "Blindagem Termica e Glossing Nutritivo Obrigatorio"
            }
        else:
            cronograma = {
                "fase_atual": "Manutencao de Brilho e Protecao Epigenetica (Fase 2)",
                "produtos_alvo": ["Kerastase Chroma Absolu"],
                "frequencia_semanal": "1x por semana",
                "tempo_ciclo_dias": 15,
                "previsao_restauracao_cortical": "99.1%",
                "status_corte": "Equilibrio Hidrolipidico Estavel"
            }
            
        # Sincroniza o cronograma hair com a Memoria Comum 🧠
        try:
            instancia_memoria.salvar_dados("CRONOGRAMA_CAPILAR_STATUS", cronograma)
        except Exception:
            pass
            
        return cronograma

    def _registrar_log(self, fpn, ox):
        """ Gera registro de auditoria """
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        status = 'AUTORIZADO' if fpn > 0.7 else 'RESTRITO'
        log_entry = f"[{timestamp}] | FPN: {fpn} | Oximetria: {ox} | Status: {status}\n"
        
        try:
            with open(self.log_path, "a") as f:
                f.write(log_entry)
        except Exception:
            pass

    def obter_status_protocolo(self, fpn):
        if fpn > 0.7:
            return "JANELA_ABERTA: Protocolo de Renovacao Celular Iniciado"
        else:
            return "MODO_PROTECAO: Manter repouso metabolico"

# Instancia global para uso no sistema
motor_regeneracao = MotorRegeneracao()

def processar(frame=None, oximetria=97.0, clima="OTIMIZADO", parasimp="REPOUSO", dano_capilar="MODERADO"):
    """
    Funcao de ponte para integracao direta com o orquestrador (main.py).
    Calcula o FPN e executa a extensao hair simultaneamente.
    """
    fpn = motor_regeneracao.calcular_fpn(oximetria, clima, parasimp)
    status_proto = motor_regeneracao.obter_status_protocolo(fpn)
    ciclo_capilar = motor_regeneracao.calcular_ciclo_regeneracao_capilar(dano_capilar, True)
    
    if frame is not None:
        import cv2
        cv2.putText(frame, "TTC GLOBAL // REGENERACAO [ACTIVE]", (25, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 102), 2, cv2.LINE_AA)
        cv2.putText(frame, f"FPN: {fpn} | HAIR: {ciclo_capilar['fase_atual'][:22]}...", (25, 75), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (212, 175, 55), 1, cv2.LINE_AA)
        return frame
        
    return {
        "fpn": fpn,
        "status_protocolo": status_proto,
        "ciclo_capilar": ciclo_capilar
    }

# Permite rodar teste direto no terminal
if __name__ == "__main__":
    fpn_teste = motor_regeneracao.calcular_fpn(97.0, "OTIMIZADO", "REPOUSO")
    print(f"Status do Protocolo: {motor_regeneracao.obter_status_protocolo(fpn_teste)}")
    print("Cronograma Hair:", motor_regeneracao.calcular_ciclo_regeneracao_capilar("CRITICO", True))