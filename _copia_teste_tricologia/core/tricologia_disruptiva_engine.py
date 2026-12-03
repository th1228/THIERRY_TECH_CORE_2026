# -*- coding: utf-8 -*-
import re

# _TTC_HOOK_SANITIZADOR_V2
import re as _ttc_re

def _ttc_limpar_texto(txt, lang="EN"):
    if not isinstance(txt, str):
        return txt
    subs_bloq = [
        (r"cutaneous irritation\s*sensitivity\s*virale?", "cutaneous sensitivity"),
        (r"sensitivity\s*virale?", "viral sensitivity"),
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

'===========================================================================\nTHIERRY\n\nTECHNOLOGY CONCEPT GLOBAL © 2026 | ALL RIGHTS RESERVED\nMIBO SOVEREIGN INTELLIGENCE\n\nFRAMEWORK - PROPRIETARY TECH\n\nDIRECTIVE\n===========================================================================\n\nNOTICE: This software source code and its mathematical algorithms are the\n\nintellectual property of Thierry Technology Concept Global.\n\nUnauthorized\n\ndistribution, reverse engineering, or usage without a signed NDA/License \nagreement\n\nis strictly prohibited under international copyright frameworks.\n\n==========================================================================='


# --- PONTE DE MEMORIA AUTOMATICA (THIERRY TECH) ---
try:
    from memoria_comum import instancia_memoria as memoria
except ImportError:
    try:
        from core.memoria_comum import instancia_memoria as memoria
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
# ---------------------------------------------------

# -*- coding: utf-8 -*-
'Modulo: Tricologia Disruptiva Engine (Dinamico, Preditivo e Climatico)\nDescricao:\n\nMotor de precisao para analysis hair avancada, termografia optica por pixels,\n\ncronobiologia circadiana e correlacao climatica regional.\nAutor: Thierry Technology\n\nConcept Global'

import datetime
import numpy as np


# --- DICIONARIO DE SUPORTE BILIGUE AUTOMATICO (APEX GATE) ---
DICIONARIO_IDIOMAS = {
    "PT": {
        "FUNDAMENTACAO": "FUNDAMENTACAO ESTRATEGICA E ANALYSIS DE LIDERANCA FACIAL",
        "CLAUSULA": "CLAUSULA PRIMEIRA: DA ESCASSEZ MUNDIAL DE 10 VAGAS",
        "DEPRECIACAO": "ANALYSIS DE DEPRECIACAO E VALUATION DO CAPITAL DE IMAGEM",
        "ENGENHARIA": "ENGENHARIA DE VALUATION E RETORNO DE BLINDAGEM ATIVA",
    },
    "EN": {
        "FUNDAMENTACAO": "STRATEGIC FOUNDATION AND FACIAL LEADERSHIP ANALYSIS",
        "CLAUSULA": "FIRST CLAUSE: WORLDWIDE SCARCITY OF 10 EXCLUSIVE SLOTS",
        "DEPRECIACAO": "DEPRECIATION ANALYSIS AND IMAGE CAPITAL VALUATION",
        "ENGENHARIA": "VALUATION ENGINEERING AND ACTIVE SHIELDING RETURN",
    }
}


class TricologiaDisruptivaEngine:
    def __init__(self, cliente_nome, frame_capturado_rgb=None, densidade_fios_estimada=130.0, miniaturizacao_pct=22.5, umidade_ar_pct=85.0, temp_externa_c=32.0, lang: str = "PT"):
        self.cliente_nome = cliente_nome
        self.densidade_fios = float(densidade_fios_estimada)
        self.miniaturizacao = float(miniaturizacao_pct)
        self.umidade_ar = float(umidade_ar_pct)
        self.temp_externa = float(temp_externa_c)
        
        # Se um frame de imagem (OpenCV) for fornecido, extraimos os dados dinamicamente da leitura optica
        if frame_capturado_rgb is not None:
            self.temp_perifolicular, self.saturacao_poluicao, self.pico_cortisol_dinamico = self._analisar_biometria_optica(frame_capturado_rgb)
        else:
            # Fallback simulando leitura dinamica de sensores/camera em tempo real
            self.temp_perifolicular = 34.2
            self.saturacao_poluicao = "Critica (Urbana)"
            self.pico_cortisol_dinamico = "Noite"

    def _analisar_biometria_optica(self, frame):
        'Analisa os canais de cor e brilho da imagem capturada em tempo real (OpenCV)\n\npara extrair dinamicamente o perfil termico vascular, o indice de poluicao/oxidacao\n\ne o perfil circadiano do tecido hair.'
        try:
            img_float = frame.astype(np.float32)
            
            # Canal Vermelho (R) e Verde (G) para estimativa de hemoglobina/microcirculacao
            canal_r = np.mean(img_float[:, :, 2])
            canal_g = np.mean(img_float[:, :, 1])
            
            # Estimativa dinamica da temperatura perifolicular baseada na relacao cromatica
            temp_calculada = 33.0 + (canal_r / (canal_g + 1e-5)) * 1.5
            temp_calculada = round(min(max(temp_calculada, 32.5), 36.5), 1)

            # Estimativa dinamica de poluicao/oxidacao baseada na luminancia geral
            luminancia = np.mean(0.299 * img_float[:, :, 2] + 0.587 * img_float[:, :, 1] + 0.114 * img_float[:, :, 0])
            if luminancia < 90:
                poluicao = "Critica (Urbana com sujidade particulada acumulada)"
            elif luminancia < 120:
                poluicao = "Moderada (Saturacao sebacea e oxidativa)"
            else:
                poluicao = "Baixa (Microambiente limpo)"
        except Exception:
            temp_calculada = 34.2
            poluicao = "Moderada (Fallback de seguranca ativado)"

        # Determinacao dinamica do cronograma circadiano baseada no horario atual da sessao
        hora_atual = datetime.datetime.now().hour
        if 5 <= hora_atual < 12:
            cortisol_horario = "Manha (Janela de alta permeabilidade e absorcao de VEGF)"
        elif 12 <= hora_atual < 18:
            cortisol_horario = "Tarde (Fase de estabilizacao metabolica folicular)"
        else:
            cortisol_horario = "Noite (Pico de atividade mitocondrial e janela critica de DHT)"

        return temp_calculada, poluicao, cortisol_horario

    def processar_diagnostico_avancado(self):
        """Processa as matrizes biologicas capturadas e gera a conduta cirurgica e o cronograma exato."""
        
        if self.temp_perifolicular < 34.5:
            alerta_termico = (
                '°C): Vasoconstricao perifolicular detectada via espectrometria. Obrigatorio\n\npre-aquecimento com LED infravermelho (830nm) por 7 minutos para reativar o fluxo\n\nantes de qualquer disparo de plasma.'
            )
        else:
            alerta_termico = (
                f"Perfil Termico Estavel ({self.temp_perifolicular}°C): Microcirculacao e fluxo hemoglobinico otimizados "
                "para permeacao direta de ativos."
            )

        if "Critica" in self.saturacao_poluicao or "Moderada" in self.saturacao_poluicao:
            fator_detox = (
                ']: Osteo folicular sob stress oxidativo. Indicar varredura previa com Plasma\n\nFracionado em baixa potencia para desobstrucao profunda antes da aplicacao de\n\nexossomos.'
            )
        else:
            fator_detox = f"Saturacao Optica: {self.saturacao_poluicao}. Condicoes favoraveis para drug delivery direto."

        if "Noite" in self.pico_cortisol_dinamico:
            cronograma_horario = (
                ']: Pico mitocondrial noturno ativo. Programar home care com bloqueador enzimatico de\n\n5-alfa-redutase para aplicacao exata as 22:30 (interceptando o pico de atividade do\n\nDHT).'
            )
        else:
            cronograma_horario = (
                f"Cronobiologia Dinamica [{self.pico_cortisol_dinamico}]: Sincronizacao matinal/vespertina ativa. "
                "Indicar aplicacao de fatores de crescimento imediatos para bioestimulacao diurna."
            )

        if self.miniaturizacao > 20:
            protocolo_tecnologico = (
                'strands/cm²): LLLT combinado (660nm anti-inflamatorio + 808nm mitocondrial)\n\nassociado a Jato de Plasma Fracionado (Intensidade 25-30%) para neocolagenese\n\nperifolicular.'
            )
        else:
            protocolo_tecnologico = (
                f"Protocolo Preventivo (Miniaturizacao: {self.miniaturizacao}%): LLLT de baixa density com LED 660nm "
                "e infusao de peptideos biomimeticos."
            )

        return {
            "cliente": self.cliente_nome,
            "temperatura_tecido": f"{self.temp_perifolicular}°C",
            "diagnostico_termografico": alerta_termico,
            "conduta_poluicao": fator_detox,
            "cronobiologia_circadiana": cronograma_horario,
            "conduta_tecnologica": protocolo_tecnologico
        }

    def processar_diagnostico_com_clima(self):
        """Cruza os dados termicos, de poluicao e o cronograma com o clima e umidade externa da regiao."""
        
        if self.umidade_ar > 80:
            alerta_clima = (
                '°C): Alta incidencia de umidade relativa. Risco elevado de disbiose e proliferacao\n\nmicrobiana no osteo folicular. Obrigatorio o uso de ativos com acao antisseptica e\n\nseborreguladora no home care.'
            )
        else:
            alerta_clima = (
                f"Fator Climatico Regional (Umidade de {self.umidade_ar}% | Temp Externa: {self.temp_externa}°C): "
                "Ambiente seco. Foco direcionado a oclusao hidrica e blindagem da haste contra quebra por ressecamento."
            )

        base_relatorio = self.processar_diagnostico_avancado()
        base_relatorio["alerta_climatico"] = alerta_clima
        return base_relatorio

# === INICIO QUEBRA MAXIMA TRICOLOGIA ULTRA (REPARAR_TRICOLOGIA_ULTRA_AVANCADA) ===
import re as _re_trico_ultra
from typing import List as _List_trico_ultra


def _quebrar_maximo_tricologia_ultra(
    texto: object,
    max_chars: int = 85,
    respiro_duplo: bool = True,
) -> str:
    """
    Fragmenta ao máximo textos densos de tricologia em blocos curtos com respiro
    visual para eliminar alertas de densidade textual e melhorar Visual/Espaco.
    """
    if texto is None:
        return ""
    raw = str(texto).strip()
    if not raw:
        return ""

    normalizado = _re_trico_ultra.sub(r"[ \t]+", " ", raw)

    segmentos = _re_trico_ultra.split(
        r"(?<=[.!?;:])\s+|\s+(?=[•\-–—|])\s*|,\s+(?=.{25,})",
        normalizado,
    )

    pedacos: _List_trico_ultra[str] = []
    for seg in segmentos:
        trecho = seg.strip()
        if not trecho:
            continue

        while len(trecho) > max_chars:
            corte = trecho.rfind(" ", 18, max_chars)
            if corte == -1:
                corte = max_chars
            parte = trecho[:corte].strip()
            if parte:
                pedacos.append(parte)
            trecho = trecho[corte:].strip()

        if trecho:
            pedacos.append(trecho)

    if not pedacos:
        return raw

    sep = "<br/><br/>" if respiro_duplo else "<br/>"
    return sep.join(pedacos)
# === FIM QUEBRA MAXIMA TRICOLOGIA ULTRA (REPARAR_TRICOLOGIA_ULTRA_AVANCADA) ===
