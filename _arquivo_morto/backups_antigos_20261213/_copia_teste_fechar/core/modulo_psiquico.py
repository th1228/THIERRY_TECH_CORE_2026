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
import math
import cv2
import numpy as np
from datetime import datetime

# Garante que o Python enxergue a raiz do projeto para importar a memoria comum
script_dir = os.path.dirname(os.path.abspath(__file__))
raiz_projeto = os.path.abspath(os.path.join(script_dir, ".."))
if raiz_projeto not in sys.path:
    sys.path.append(raiz_projeto)

# Importa a instancia real da memoria comum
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

# Constante da Frequencia de Sincronizacao Sonica (Frequencia de Deus - 528 Hz)
FREQUENCIA_BASE_DIVINA = 528.0

def calcular_ressonancia_biogenica():
    """Calcula a coerencia baseada na frequencia de 528Hz e no tempo atual."""
    fase_onda = math.sin(datetime.now().second * (FREQUENCIA_BASE_DIVINA / 1000.0))
    return round(abs(fase_onda), 4)

def obter_axioma_estoico(temperamento):
    """Mapeia o temperamento e a frequencia para um axioma estoico soberano."""
    acervo = {
        "Colerico": "A forca do comando reside no dominio das proprias emocoes perante o caos externo.",
        "Sanguineo": "A flexibilidade e o entusiasmo alinhados a clareza mental constroem imperios duradouros.",
        "Fleumatico / Melancolico": "A analysis profunda e a serenidade silenciosa revelam a verdadeira ordem das coisas.",
        "Equilibrado": "A mente em harmonia com a frequencia pura transcende qualquer perturbacao externa."
    }
    return acervo.get(temperamento, acervo["Equilibrado"])

def processar_analise(caminho_foto):
    """
    Modulo Psiquico: Le o status biometrico da memoria, infere o perfil temperamental,
    aplica a modulacao da Frequencia de Deus (528Hz) e sintetiza o axioma estoico.
    """
    # Le usando o metodo correto da instancia de memoria
    status_biometrico = str(memoria.ler_dados("ROSTO_STATUS") or "Desconhecido")
    
    # Logica de inferencia baseada na morfologia facial/status
    if "Triangular" in status_biometrico or "Invertido" in status_biometrico:
        temperamento = "Colerico"
    elif "Oval" in status_biometrico or "Redondo" in status_biometrico:
        temperamento = "Sanguineo"
    elif "Quadrado" in status_biometrico or "Retangular" in status_biometrico:
        temperamento = "Fleumatico / Melancolico"
    else:
        temperamento = "Equilibrado"

    # Aplicacao da Frequencia de Deus e Axioma Estoico
    coerencia = calcular_ressonancia_biogenica()
    axioma = obter_axioma_estoico(temperamento)
    
    laudo_completo = f"{temperamento} (Coerencia 528Hz: {coerencia} | Axioma: '{axioma}')"

    # Salva o laudo psiquico e os parametros na memoria para o motor consumir
    memoria.salvar_dados("laudo_psiquico", laudo_completo)
    memoria.salvar_dados("PSICO_STATUS", "Concluido")
    memoria.salvar_dados("FREQUENCIA_SONICA", FREQUENCIA_BASE_DIVINA)
    memoria.salvar_dados("COERENCIA_BIOGINICA", coerencia)
    
    print(f"\n🕊️ [MODULO PSIQUICO • 528Hz] SINTESE ESTOICA CONCLUIDA")
    print(f"   Perfil / Temperamento -> {temperamento}")
    print(f"   Ressonancia Sonica    -> {FREQUENCIA_BASE_DIVINA} Hz (Coerencia: {coerencia})")
    print(f"   Axioma de Sabedoria   -> \"{axioma}\"")
    print(f"   [INFO] Laudo gravado com sucesso na memoria.\n")
    
    return laudo_completo

def processar(frame):
    """
    Funcao de compatibilidade direta chamada pelo orquestrador principal (main.py).
    Processa o frame recebido, faz a inferencia e retorna o frame com HUD visual adaptado.
    """
    if frame is None:
        return frame

    # Le o status atual da memoria
    status_biometrico = str(memoria.ler_dados("ROSTO_STATUS") or "Perfil Padrao")
    
    if "Triangular" in status_biometrico:
        temperamento = "Colerico"
    elif "Oval" in status_biometrico:
        temperamento = "Sanguineo"
    else:
        temperamento = "Equilibrado"

    coerencia = calcular_ressonancia_biogenica()

    # HUD visual incorporado no frame para acompanhamento em tempo real (Padrao TTC Global)
    cv2.putText(frame, "TTC GLOBAL // MODULO PSIQUICO [ACTIVE 528Hz]", (25, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 102), 2, cv2.LINE_AA)
    cv2.putText(frame, f"PERFIL: {temperamento}", (25, 75), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (212, 175, 55), 2, cv2.LINE_AA)
    cv2.putText(frame, f"FREQUENCIA: 528Hz | COERENCIA: {coerencia}", (25, 110), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)

    return frame

def capturar_e_analisar():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("[ERRO] Camera nao acessivel para o Modulo Psiquico.")
        return

    print("Capturando para analysis psiquica e harmonia sonica... [Pressione ESPACO para capturar ou 'Q' para sair]")
    
    while True:
        ret, frame = cap.read()
        if not ret or frame is None:
            break
            
        # Aplica a interface visual
        frame_hud = processar(frame)
        cv2.imshow('TTC GLOBAL - Modulo Psiquico 528Hz', frame_hud)
        
        tecla = cv2.waitKey(1) & 0xFF
        if tecla == ord(' '):
            caminho_foto = os.path.join(script_dir, "foto_diaria.jpg")
            cv2.imwrite(caminho_foto, frame)
            print("[INFO] Foto capturada com sucesso.")
            processar_analise(caminho_foto)
            break
        elif tecla == ord('q'):
            break
            
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    capturar_e_analisar()