# -*- coding: utf-8 -*-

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

"""
THIERRY TECHNOLOGY CONCEPT GLOBAL © 2026 | ALL RIGHTS RESERVED
Detector e quantificador de intensidade/queda hair para Tricologia & Saude.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List

from .diagnostico_capilar import AvaliacaoCapilar, _limitar_percentual
from .memoria_tricologia_helper import registrar_na_memoria_comum


@dataclass
class ResultadoQuedaCapilar:
    cliente: str
    indice_queda: float
    nivel_queda: str
    queda_ativa: bool
    fios_observados_dia: int | None
    sinais_detectados: List[str] = field(default_factory=list)
    recomendacao_imediata: str = ""

    def para_dict(self) -> Dict[str, Any]:
        return {
            "cliente": self.cliente,
            "indice_queda": self.indice_queda,
            "nivel_queda": self.nivel_queda,
            "queda_ativa": self.queda_ativa,
            "fios_observados_dia": self.fios_observados_dia,
            "sinais_detectados": list(self.sinais_detectados),
            "recomendacao_imediata": self.recomendacao_imediata,
        }


def _converter_inteiro_positivo(valor: Any) -> int | None:
    if valor is None or isinstance(valor, bool):
        return None
    try:
        numero = int(float(valor))
    except (TypeError, ValueError):
        return None
    return max(0, numero)


class DetectorQuedaCapilar:
    """
    Avalia a intensidade e os sinais de queda hair a partir de metricas
    observadas ou da evaluation hair base.
    """

    def detectar(
        self,
        evaluation: AvaliacaoCapilar | None = None,
        dados: Dict[str, Any] | None = None,
    ) -> ResultadoQuedaCapilar:
        payload: Dict[str, Any] = dados if isinstance(dados, dict) else {}
        brutas: Dict[str, Any] = (
            evaluation.metricas_brutas
            if evaluation is not None and isinstance(evaluation.metricas_brutas, dict)
            else {}
        )

        cliente = (
            str(
                payload.get("cliente")
                or brutas.get("cliente")
                or (evaluation.cliente if evaluation is not None else "Paciente / Cliente")
            ).strip()
            or "Paciente / Cliente"
        )

        fios_dia = _converter_inteiro_positivo(
            payload.get("fios_queda_dia", payload.get("fios_observados_dia", brutas.get("fios_queda_dia")))
        )

        density = (
            evaluation.indice_densidade_folicular
            if evaluation is not None
            else _limitar_percentual(payload.get("densidade_folicular"), 80.0)
        )
        couro = (
            evaluation.saude_couro_cabeludo
            if evaluation is not None
            else _limitar_percentual(payload.get("saude_couro_cabeludo"), 80.0)
        )

        # Componente de queda por strands observados no dia (referencia: > 100 strands/dia passa a elevar o indice)
        if fios_dia is not None:
            score_fios = _limitar_percentual((fios_dia / 180.0) * 100.0, 20.0)
        else:
            score_fios = _limitar_percentual(payload.get("indice_queda_observado", brutas.get("indice_queda_observado")), 25.0)

        deficit_densidade = _limitar_percentual(100.0 - density, 20.0)
        deficit_couro = _limitar_percentual(100.0 - couro, 20.0)

        indice_queda = round((score_fios * 0.50) + (deficit_densidade * 0.30) + (deficit_couro * 0.20), 2)

        sinais: List[str] = []
        if fios_dia is not None:
            if fios_dia > 100:
                sinais.append(f"Contagem diaria elevada ({fios_dia} strands observados acima do patamar de referencia de 100/dia).")
            else:
                sinais.append(f"Contagem diaria em {fios_dia} strands observados.")
        if density < 70.0:
            sinais.append(f"Density folicular reduzida ({density}%).")
        if couro < 70.0:
            sinais.append(f"Alteracao no scalp tissue ({couro}%) favorecendo desprendimento/fragilidade.")

        if indice_queda >= 65.0:
            nivel = "Critica"
            queda_ativa = True
            recommendation = "Queda intensa/critica: priorizar evaluation clinica/medica e protocolo direcionado."
        elif indice_queda >= 40.0:
            nivel = "Moderada a Alta"
            queda_ativa = True
            recommendation = "Queda ativa relevante: monitorar evolucao, proteger scalp tissue e avaliar protocolo de plasma."
        elif indice_queda >= 25.0 or (fios_dia is not None and fios_dia > 100):
            nivel = "Leve a Moderada"
            queda_ativa = True
            recommendation = "Sinais iniciais de queda ativa: acompanhar contagem e manter rotina de suporte folicular."
        else:
            nivel = "Baixa / Fisiologica"
            queda_ativa = False
            recommendation = "Sem queda acentuada detectada: manter acompanhamento preventivo."

        if not sinais:
            sinais.append("Sem sinais criticos adicionais informados na leitura atual.")

        return ResultadoQuedaCapilar(
            cliente=cliente,
            indice_queda=indice_queda,
            nivel_queda=nivel,
            queda_ativa=queda_ativa,
            fios_observados_dia=fios_dia,
            sinais_detectados=sinais,
            recomendacao_imediata=recommendation,
        )
