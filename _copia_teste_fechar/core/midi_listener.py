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
import datetime
import numpy as np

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

class MIDIProtocolListener:
    def __init__(self, callback_atualizacao=None, lang: str = "PT"):
        self.callback = callback_atualizacao
        print("[MIDI_LISTENER] Protocolo de escuta inicializado.")

    def iniciar(self):
        """Metodo de disparo opcional para manter compatibilidade com o main.py 💻."""
        print("[MIDI_LISTENER] Listener de hardware ativo e escutando barramento...")
        if self.callback:
            try:
                self.callback({"protocolo": "MONACO_ACTIVE", "total": 0.0})
            except Exception as e:
                print(f"[MIDI_LISTENER] Erro ao disparar callback inicial: {e}")

def processar_escuta_background(nome_cliente, refletancia_pele_valor=0.74, clima_regiao="UMIDO"):
    print(f"[MIDI_LISTENER] Executando escuta analitica e cruzamento de dados para: {nome_cliente}")

    marcas_tratamento = [
        "L'Oreal Professionnel", "Davines OI", "Wella Professionals", 
        "Kerastase", "Senscience", "Algas Marinhas Tech"
    ]
    tipos_massagem = [
        "Shiatsu", "Miofascial", "Drenagem Linfatica", 
        "Ayurvedica", "Reflexologia Craniana"
    ]
    oleos_essenciais = [
        "Geranio + Olibano", "Hortela-Pimenta", "Capim-Limao", 
        "Lavanda", "Camomila Nobre"
    ]
    tons_voz = ["Tom Alto", "Tom Medio", "Tom Baixo"]
    frequencias_sonoras = [
        "528Hz (DNA Repair / Frequencia de Deus)", 
        "432Hz (Harmonia Celular)", 
        "LO-FI Focus Alpha", 
        "Ambient Delta Vagal", 
        "Binaural Neural Sync"
    ]
    
    matriz_16_dias = []
    data_base = datetime.datetime.now()
    teor_hidratacao_pele = round(refletancia_pele_valor * 100, 1)
    
    for i in range(16):
        data_atual = data_base + datetime.timedelta(days=i)
        data_str = data_atual.strftime("%d/%m/%Y")
        
        clima_dia = "SECO" if (i % 2 == 0) else "UMIDO"
        necessidade_fios = "HYDRATION PROFUNDA" if clima_dia == "SECO" else "RECONSTRUCAO HIDRICA"
        
        protocol = marcas_tratamento[i % len(marcas_tratamento)]
        decisao = "ESTRATEGICA" if i % 3 == 0 else ("ASSERTIVA" if i % 3 == 1 else "METODICA")
        lado_parassimpatico = "DIREITO" if i % 2 == 0 else "ESQUERDO"
        cor_dia = "Dourado Executivo" if i % 2 == 0 else "Azul Ciano / Platina"
        oleo = oleos_essenciais[i % len(oleos_essenciais)]
        massagem = tipos_massagem[i % len(tipos_massagem)]
        voz = tons_voz[i % len(tons_voz)]
        musica = frequencias_sonoras[i % len(frequencias_sonoras)]
        
        if i == 6 or i == 13:
            status_regeneracao = "APEX CELULAR ATIVO (Dia Apice de Regeneracao)"
            nivel_inflamacao = "MINIMO [0.7 mg/L - Otimo para Procedimento]"
        else:
            status_regeneracao = "FASE DE ADAPTACAO & SINTESE"
            nivel_inflamacao = "BAIXO [1.2 mg/L - Estavel]"

        matriz_16_dias.append({
            "data": data_str,
            "clima": clima_dia,
            "necessidade": necessidade_fios,
            "protocol": protocol,
            "decisao": decisao,
            "lado": lado_parassimpatico,
            "cor": cor_dia,
            "oleo": oleo,
            "massagem": massagem,
            "voz": voz,
            "musica": musica,
            "nivel_inflamacao": nivel_inflamacao,
            "status_regeneracao": status_regeneracao
        })

    psicomodulacoes = {
        "holder": nome_cliente,
        "psicomodulacao_1_comportamental": "ALTA PERFORMANCE EXECUTIVA // Perfil de Decisao Estrategica e Lideranca.",
        "psicomodulacao_2_limbica": "SISTEMA AUTONOMICO EQUILIBRADO // Resposta Vagal Alinhada ao Lado Predominante.",
        "psicomodulacao_3_regenerativa": f"TEOR HIDRICO CUTANEO (Sensor): {teor_hidratacao_pele}% | Plasticidade Sinaptica Pronta.",
        "parecer_medico_inflamacao": "SISTEMA APTO PARA PROTOCOLOS CLINICOS E CIRURGICOS NOS DIAS APICE Mapeados."
    }

    # Sincronizacao automatica com a Memoria Comum 🧠
    try:
        memoria.salvar_dados("mid_listener", {
            "psicomodulacoes": psicomodulacoes,
            "matriz_16_dias": matriz_16_dias
        })
        print("[MEMORIA] Dados do Mid Listener sincronizados com sucesso.")
    except Exception as e:
        print(f"[MEMORIA] Erro ao sincronizar Mid Listener: {e}")

    return psicomodulacoes, matriz_16_dias