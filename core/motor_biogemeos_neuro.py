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
import hashlib
import requests
from datetime import datetime

class MotorBiogemeosNeuro:
    def __init__(self, memoria_compartilhada, lang: str = "PT"):
        self.memoria = memoria_compartilhada
        print("[MOTOR MESTRE] Ecossistema TCC Ativado: Neurociencia (Lent), Frequencias e Biogemeos.")

    def obter_clima_16_dias(self, latitude=-2.5307, longitude=-44.3068):
        """Consulta a API climatica para o prognostico de 16 dias da jurisdicao ativa (Sao Luis, MA)."""
        url = f"https://api.open-meteo.com/v1/forecast?latitude={latitude}&longitude={longitude}&daily=temperature_2m_max,temperature_2m_min,uv_index_max,precipitation_probability_max&timezone=auto"
        try:
            resposta = requests.get(url, timeout=10)
            if resposta.status_code == 200:
                return resposta.json().get("daily", {})
        except Exception as e:
            print(f"[ALERTA CLIMA] Usando padrao de seguranca local: {e}")
        return {"status": "Fallback Climatico Ativo"}

    def processar_sessao_completa(self, cliente_id, metrics_video_brutas):
        """
        Cruza telemetria de video (olhar, parassimpatico, respiracao diafragmatica, inflamacao),
        clima de 16 dias, protocolos de oleos terapeuticos, frequencias sonoras e 
        a matriz neurobiologica inspirada em 'Cem Bilhoes de Neuronios', incluindo
        os marcos temporais de projection cronologica de 5, 10 e 15 anos.
        """
        print(f"\n[PROCESSANDO ANALYSIS INTEGRAL] Alvo: {cliente_id}")

        # 1. Clima de 16 dias
        clima = self.obter_clima_16_dias()

        # 2. Metricas extraidas do video e do sistema parassimpatico
        bpm_resp = metrics_video_brutas.get("respiracao_bpm", 14.0)
        tonus_vagal = metrics_video_brutas.get("tonus_vagal", "Moderado")
        inflamacao_tecido = metrics_video_brutas.get("inflamacao_grau", 2.5) # 0 a 10
        descolamento_adiposo = metrics_video_brutas.get("descolamento_mm", 0.9) # mm

        # 3. Matriz Neurobiologica (Referencia: Plasticidade Sinaptica e Redes Neurais)
        indice_neuroplasticidade = round(100.0 - (inflamacao_tecido * 7.5), 2)
        
        # 4. Prescricao de Oleos Terapeuticos & Massagem Facial Biofisica
        if inflamacao_tecido > 3.0:
            protocolo_oleos = "Blend Calmante UHNW: Oleo de Rosa Mosqueta vetorizado com Lavanda Francesa e Camomila Alema (Foco em desinflamacao da fascia)"
            frequencia_sonora_hz = "432 Hz (Frequencia de Coerencia Celular e Alivio de Tensao Parassimpatica)"
        else:
            protocolo_oleos = "Blend Regenerador Semicondutor: Oleo de Jojoba com Gotu Kola e Extrato Folicular"
            frequencia_sonora_hz = "528 Hz (Frequencia de Reparo DNA e Estimulo Neurogenico)"

        # 5. Calculo dos Biogemeos estruturados com os Marcos Cronologicos (5, 10 e 15 Anos)
        matriz_biogemeos = []
        dia_do_apice = 0
        menor_inflamacao = 999.0

        # Marcos de projection estruturados para focar cirurgicamente em 5, 10 e 15 anos
        marcos_cronologicos = [1, 2, 3, 4, 5, 7, 10, 12, 15, 20]

        for i, anos_alvo in enumerate(marcos_cronologicos, start=1):
            inflamacao_projetada = max(0.4, inflamacao_tecido - (anos_alvo * 0.05))
            
            if inflamacao_projetada < menor_inflamacao:
                menor_inflamacao = inflamacao_projetada
                dia_do_apice = round(anos_alvo * 1.2, 1)

            dados_biogem = {
                "estagio_biogemeo": i,
                "marco_temporal_anos": f"{anos_alvo} Anos de Projection",
                "desgaste_tecido_projetado": f"{round(descolamento_adiposo * (anos_alvo * 0.45), 2)} mm",
                "inflamacao_celular": f"{round(inflamacao_projetada, 2)}%",
                "eficiencia_sinaptica_estimada": f"{round(max(50.0, 98.0 - (anos_alvo * 2.2)), 2)}%",
                "frequencia_ressonancia": frequencia_sonora_hz,
                "suporte_terapeutico": protocolo_oleos
            }

            string_hash = f"{cliente_id}-biogemeos-anos-{anos_alvo}-{inflamacao_projetada}-{frequencia_sonora_hz}"
            dados_biogem["hash_auditoria_sha256"] = hashlib.sha256(string_hash.encode()).hexdigest()
            matriz_biogemeos.append(dados_biogem)

        # 6. Report Consolidado Mestre
        relatorio_biocibernetico = {
            "cliente": cliente_id,
            "timestamp": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
            "fundamentacao_teorica": "Neurociencia Integrada (Base: Livro Cem Bilhoes de Neuronios / Plasticidade Sinaptica)",
            "telemetria_biometrica": metrics_video_brutas,
            "prognostico_ambiental_16_dias": clima,
            "protocolo_oleos_e_massagem": protocolo_oleos,
            "frequencia_sonora_diretriz": frequencia_sonora_hz,
            "cronograma_biogemeos": matriz_biogemeos,
            "dia_apse_regenerativa": f"Dia {dia_do_apice} do Ciclo (Pico Maximo de Neurogenese e Regeneracao Celular)",
            "assinatura_mestre_sha256": hashlib.sha256(f"{cliente_id}-APEX-MASTER-{datetime.now()}".encode()).hexdigest()
        }

        # 7. Salvamento direto na MemoriaComum
        chave_armazenamento = f"biogemeos_completo_neuro_{cliente_id.lower().replace(' ', '_')}"
        self.memoria.salvar_dados(chave_armazenamento, relatorio_biocibernetico)

        print(f"[SUCESSO ABSOLUTO] Matriz de Biogemeos com marcos de 5, 10 e 15 anos calculada!")
        print(f"[APICE REGENERATIVO] Identificado para o {relatorio_biocibernetico['dia_apse_regenerativa']}")
        print(f"[ESTADO GRAVADO] Chave na MemoriaComum: '{chave_armazenamento}'\n")
        return relatorio_biocibernetico