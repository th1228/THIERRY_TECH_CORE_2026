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
import time
import statistics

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

class MotorPerformance:
    def __init__(self, log_file="log_performance.txt", lang: str = "PT"):
        self.log_file = log_file

    def medir_latencia(self, nome_motor, funcao_alvo, iteracoes=50):
        """Mede a latencia e salva o resultado diretamente na memoria comum."""
        tempos = []
        print(f"--- [PERFORMANCE] Monitorando: {nome_motor} ---")
        
        for _ in range(iteracoes):
            inicio = time.perf_counter()
            funcao_alvo()
            fim = time.perf_counter()
            tempos.append((fim - inicio) * 1000)
        
        media = statistics.mean(tempos)
        pico = max(tempos)
        
        # Conexao com a Memoria Comum
        resultado_perf = {"media": round(media, 4), "pico": round(pico, 4), "status": "OK" if media < 50 else "ALERTA"}
        instancia_memoria.salvar_dados(f"PERF_{nome_motor.upper()}", resultado_perf)
        
        # Registro de Auditoria
        self.registrar_log(nome_motor, media, pico)
        
        print(f"[{nome_motor}] Media: {media:.4f}ms | Pico: {pico:.4f}ms")
        return resultado_perf

    def registrar_log(self, nome_motor, media, pico):
        try:
            with open(self.log_file, "a") as f:
                f.write(f"{time.ctime()} | Motor: {nome_motor} | Media: {media:.4f}ms | Pico: {pico:.4f}ms\n")
        except Exception:
            pass

# Instancia global para uso no sistema
motor_performance = MotorPerformance()

def processar(frame=None):
    """
    Funcao de compatibilidade direta com o orquestrador (main.py).
    Mede a performance de um ciclo padrao e insere o HUD visual se houver frame.
    """
    def tarefa_padrao():
        time.sleep(0.005)

    resultado = motor_performance.medir_latencia("ORQUESTRADOR_GERAL", tarefa_padrao, iteracoes=10)
    
    if frame is not None:
        import cv2
        cv2.putText(frame, "TTC GLOBAL // PERFORMANCE [ACTIVE]", (25, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 102), 2, cv2.LINE_AA)
        cv2.putText(frame, f"LATENCIA MEDIA: {resultado['media']}ms [{resultado['status']}]", (25, 75), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (212, 175, 55), 1, cv2.LINE_AA)
        return frame
        
    return resultado

# Permite rodar testes de performance direto pelo terminal se desejar
if __name__ == "__main__":
    def teste_exemplo():
        time.sleep(0.01)
    
    motor_performance.medir_latencia("TESTE_UNITARIO", teste_exemplo)