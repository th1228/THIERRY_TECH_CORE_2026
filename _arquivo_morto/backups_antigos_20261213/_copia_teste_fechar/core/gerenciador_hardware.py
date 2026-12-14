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
import threading
import random
import time

# --- CORRECAO DE CAMINHO E CONEXAO ESTRUTURAL ---
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.append(ROOT_DIR)

try:
    from memoria_comum import instancia_memoria as memoria
except ImportError:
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
    memoria = MemoriaMock()
# -----------------------------------------------

try:
    import serial
except ImportError:
    serial = None

class GerenciadorHardwareBiometrico:
    def __init__(self, porta="COM3", baudrate=9600, lang: str = "PT"):
        self.porta = porta
        self.baudrate = baudrate
        self.conexao_ativa = False
        self.serial_conn = None
        
        self.dados_atuais = {
            "bpm": 76,
            "spo2": 99.0,
            "gsr": 1.2,
            "status": "SIMULADO (Aguardando Arduino)"
        }
        
        self.thread = threading.Thread(target=self._escutar_hardware, daemon=True)
        self.thread.start()

    def _escutar_hardware(self):
        while True:
            if serial is None:
                self._gerar_valores_simulados()
                self._sincronizar_memoria()
                time.sleep(0.5)
                continue

            try:
                if not self.conexao_ativa:
                    self.serial_conn = serial.Serial(self.porta, self.baudrate, timeout=1)
                    self.conexao_ativa = True
                    self.dados_atuais["status"] = "ARDUINO CONECTADO [AO VIVO]"
                
                linha = self.serial_conn.readline().decode('utf-8').strip()
                if linha:
                    partes = linha.split(",")
                    if len(partes) >= 3:
                        self.dados_atuais["bpm"] = int(partes[0])
                        self.dados_atuais["spo2"] = float(partes[1])
                        self.dados_atuais["gsr"] = float(partes[2])
            except Exception:
                self.conexao_ativa = False
                self._gerar_valores_simulados()
            
            self._sincronizar_memoria()
            time.sleep(0.5)

    def _gerar_valores_simulados(self):
        self.dados_atuais["bpm"] = 75 + random.randint(-2, 3)
        self.dados_atuais["spo2"] = 98 + (random.randint(0, 10) / 10.0)
        self.dados_atuais["gsr"] = 1.2 + (random.randint(-1, 1) / 10.0)

    def _sincronizar_memoria(self):
        """Salva os dados de hardware no barramento compartilhado 🧠."""
        try:
            memoria.salvar_dados("hardware_biometrico", self.dados_atuais)
        except Exception:
            pass

    def obter_dados(self):
        return self.dados_atuais

# Instancia global para uso no ecossistema
_gerenciador_global = GerenciadorHardwareBiometrico()

def processar(frame=None):
    """Funcao de compatibilidade direta com o orquestrador 💻."""
    return _gerenciador_global.obter_dados()