# -*- coding: utf-8 -*-
import unicodedata
from typing import Any, Dict, Iterable, List, Optional, Tuple

try:
    from .c2_sovereign_intelligence import (
        C2SovereignIntelligenceEngine,
        aplicar_vocabulario_externo,
        gerar_dossie_auditoria,
    )
except ImportError:
    from c2_sovereign_intelligence import (
        C2SovereignIntelligenceEngine,
        aplicar_vocabulario_externo,
        gerar_dossie_auditoria,
    )

_MAPA_EXTRAS = str.maketrans({
    "ø": "o",
    "Ø": "O",
    "æ": "ae",
    "Æ": "AE",
    "ß": "ss",
    "–": "-",
    "—": "-",
    "•": "-",
})

SUBSTITUICOES_EN: List[Tuple[str, str]] = [
    ("Consolidado Plurianual", "Pluriannual Consolidated"),
    ("Marcos de Curto e Médio Prazo (3M, 6M, 1A e 3A)", "Short & Medium-Term Milestones (3M, 6M, 1Y and 3Y)"),
    ("Marcos Evolutivos e Comportamento Biométrico Registrado:", "Evolutionary Milestones and Recorded Biometric Behavior:"),
    ("Snapshots de Evolução Registrados no Cofre Local:", "Evolution Snapshots Stored in Local Vault:"),
    ("Governanca e Precaucao Atuarial:", "Governance and Actuarial Precaution:"),
    ("Parecer Atuarial & Evolutivo", "Actuarial & Evolutionary Assessment"),
    ("Evaluation Biometrica Inicial", "Initial Biometric Assessment"),
    ("Evaluation Biometrica e Protocolo Global C2", "Biometric Assessment and C2 Global Protocol"),
    ("Evaluation Estetica", "Aesthetic Assessment"),
    ("Sessão Anterior", "Previous Session"),
    ("Execução #", "Run #"),
    ("Regeneração", "Regeneration"),
    ("Idade Bio.", "Bio Age"),
    ("Adesão", "Adherence"),
    ("strands/cm2", "strands/cm2"),
    ("Strands", "Strands"),
    ("strands", "strands"),
    ("Anos", "Years"),
    ("anos", "years"),
    ("Ano", "Year"),
    ("ano", "year"),
    ("Milhões", "Million"),
    ("Horizonte", "Horizon"),
    ("Density", "Density"),
    ("Estabilidade", "Stability"),
    ("Recuperação", "Recovery"),
    ("Integr.", "Integr."),
    ("Ganho Líq.", "Net Gain"),
    ("Perf.", "Perf."),
    ("Parecer C2", "C2 Opinion"),
    ("Titular do Protocolo:", "Protocol Titular:"),
    ("Setor Alvo / Horizonte:", "Target Sector / Horizon:"),
    ("AUM Global UHNW:", "UHNW Global AUM:"),
    ("Índice Preditivo (IEP):", "Predictive Index (IEP):"),
    ("Modulo Psiquico & Frequencia:", "Psychic & Frequency Module:"),
    ("Coerência Biogênica & Laudo:", "Biogenic Coherence & Report:"),
    ("Assinatura PQC (SHA-256):", "PQC Signature (SHA-256):"),
    ("Timestamp de Issuance Global:", "Global Issuance Timestamp:"),
    (
        "Dossiê Executivo de Nexo Biológico-Financeiro & Cronoestética Quântica UHNW",
        "Executive Dossier of Biological-Financial Nexus & UHNW Quantum Chronoesthetics",
    ),
    ("Matriz de Impacto Financeiro: Valuation x IEP Clínico", "Financial Impact Matrix: Valuation vs. Clinical IEP"),
    ("Projeção baseada na mitigação de WACC através do IEP de", "Projection based on WACC mitigation through IEP of"),
    ("e oximetria de", "and oximetry of"),
    ("Classificado", "Classified"),
    ("PÁGINA", "PAGE"),
    ("Dia Ápice Regenerativo", "Peak Regenerative Day"),
    ("Janela de Ouro (830nm)", "Golden Window (830nm)"),
    ("Pico Circadiano", "Circadian Peak"),
    ("Frequência Sônica 528Hz", "Sonic Frequency 528Hz"),
    ("Ressonância Biogênica", "Biogenic Resonance"),
    ("Frequência de Deus", "Harmonic Resonance"),
    ("Hidratação Intercelular", "Intercellular Hydration"),
    ("Manto Hidrolipídico", "Hydrolipidic Barrier"),
    ("Resiliência Cutânea", "Cutaneous Resilience"),
    ("Integridade do Manto", "Barrier Integrity"),
    ("Escudo Epidérmico", "Epidermal Shield"),
    ("Historico Clinico Detalhado & Parecer Clinico/Paciente", "Detailed Clinical History & Clinical/Patient Opinion"),
    ("Perfil Neurológico:", "Neurological Profile:"),
    ("Data da Coleta/Procedimento:", "Collection/Procedure Date:"),
    ("Histórico de Tratamentos:", "Treatment History:"),
    ("Aptidão a Procedimentos:", "Procedure Suitability:"),
    ("Recomendação de Retorno:", "Return Recommendation:"),
    ("Diretriz Tática Profissional:", "Professional Tactical Directive:"),
    ("Telemetria Clínica Interna & Assessment Avançado", "Internal Clinical Telemetry & Advanced Assessment"),
    ("Estabilidade Microvascular:", "Microvascular Stability:"),
    ("Balanço Higrométrico:", "Hygrometric Balance:"),
    ("Índice Global de Fadiga:", "Global Fatigue Score:"),
    ("Tônus Muscular:", "Muscle Tone:"),
    ("Vetores de Assessment Forense & Tricologia", "Forensic Assessment & Trichology Vectors"),
    ("Anatomia Muscular:", "Muscular Anatomy:"),
    ("Visagismo & Tricologia:", "Visagism & Trichology:"),
    ("Planos de Ação de Alta Performance", "High-Performance Action Plans"),
    ("Pilar I (Modulação):", "Pillar I (Modulation):"),
    ("Pilar II (Escultura):", "Pillar II (Sculpting):"),
    ("Pilar III (Estímulo):", "Pillar III (Stimulation):"),
    ("Registro Temporal Global:", "Global Timestamp:"),
    ("Durabilidade", "Durability"),
    ("Atendimento", "Session"),
    ("Ativo", "Active"),
    ("Zona Verde", "Green Zone"),
    ("Resiliência Máxima", "Maximum Resilience"),
    ("Análise de Sensibilidade (3 Cenários)", "Sensitivity Analysis (3 Scenarios)"),
    ("Cronograma de Implantação e Retorno (Payback)", "Deployment & Payback Schedule"),
    ("Matriz de Riscos e Mitigação", "Risk & Mitigation Matrix"),
    ("Notas Metodológicas e Premissas", "Methodological Notes & Assumptions"),
    ("Conservador", "Conservative"),
    ("Base", "Base"),
    ("Agressivo", "Aggressive"),
    ("Licenças", "Licenses"),
    ("Margem Líq.", "Net Margin"),
    ("Estável / Alta Performance", "Stable / High Performance"),
    (
        "Classificação: Confidencial / Nível C-Suite (UHNW Restricted)",
        "Classification: Confidential / C-Suite Level (UHNW Restricted)",
    ),
    ("Fator Térmico:", "Thermal Factor:"),
    ("Umidade Relativa:", "Relative Humidity:"),
    ("Baixo", "Low"),
    ("oscilações/min", "oscillations/min"),
    ("Equilibrado", "Balanced"),
    ("Coerência Biogênica:", "Biogenic Coherence:"),
    (
        "Toxina Botulínica no Terço Superior com controle de simetria e dinâmica expressiva.",
        "Botulinum Toxin in Upper Third with symmetry and expressive dynamics control.",
    ),
    (
        "Geometria da Barba mapeada por guia a laser e proporção facial áurea.",
        "Beard geometry mapped by guia a laser and golden facial proportion.",
    ),
    ("para bioestimulação celular.", "for cellular biostimulation."),
    ("INDICADORES EXECUTIVOS & GOVERNANÇA ESTRATÉGICA", "EXECUTIVE INDICATORS & STRATEGIC GOVERNANCE"),
    ("MARGEM BRUTA", "GROSS MARGIN"),
    ("CAP GLOBAL", "GLOBAL CAP"),
    ("PAYBACK ALVO", "TARGET PAYBACK"),
    ("10 Vagas", "10 Seats"),
    ("7.5 Meses", "7.5 Months"),
    ("9.0 Meses", "9.0 Months"),
    ("Trimestre", "Quarter"),
    ("Ativação", "Activation"),
    ("Marco Operacional", "Operational Milestone"),
    ("Status de Retorno", "Return Status"),
    ("Eixo de Risco", "Risk Axis"),
    ("Exposição", "Exposure"),
    ("Garantia & Mitigação", "Guarantee & Mitigation"),
    ("Monitoramento Climático Ativo", "Active Climate Monitoring"),
    ("ANEXO TECNICO: TELEMETRIA, AVALIAÇÃO & PLANOS DE ACAO", "TECHNICAL ANNEX: TELEMETRY, ASSESSMENT & ACTION PLANS"),
    ("Auditoria UHNW Global", "Global UHNW Audit"),
]


def _normalizar_ascii(texto: str) -> str:
    if not texto:
        return ""
    normalizado = unicodedata.normalize("NFKD", str(texto).translate(_MAPA_EXTRAS))
    sem_combinantes = "".join(ch for ch in normalizado if not unicodedata.combining(ch))
    return sem_combinantes.encode("ascii", "ignore").decode("ascii")


def sincronizar_vocabulario_c2(
    pares_extras: Optional[Iterable[Tuple[str, str]]] = None,
    substituir_existente: bool = False,
) -> List[Tuple[str, str]]:
    lista_final: List[Tuple[str, str]] = list(SUBSTITUICOES_EN)
    if pares_extras:
        mapa = {pt: en for pt, en in lista_final}
        for item in pares_extras:
            if isinstance(item, (list, tuple)) and len(item) >= 2:
                mapa[str(item[0])] = str(item[1])
        lista_final = list(mapa.items())
    return aplicar_vocabulario_externo(lista_final, substituir_existente=substituir_existente)


def traduzir_c2(
    texto: Any,
    lang: str = "PT",
    vocabulario_extra: Optional[Iterable[Tuple[str, str]]] = None,
) -> str:
    if texto is None or texto == "":
        return ""
    s = str(texto)
    if (lang or "PT").strip().upper() != "EN":
        return s

    pares: List[Tuple[str, str]] = list(SUBSTITUICOES_EN)
    if vocabulario_extra:
        pares.extend(
            (str(pt), str(en))
            for pt, en in vocabulario_extra
            if isinstance(pt, str) and isinstance(en, str)
        )

    for pt_termo, en_termo in pares:
        if pt_termo in s:
            s = s.replace(pt_termo, en_termo)
        pt_sem_acento = _normalizar_ascii(pt_termo)
        if pt_sem_acento and pt_sem_acento in s:
            s = s.replace(pt_sem_acento, en_termo)

    return _normalizar_ascii(s)


def criar_engine_bilingue(
    lang: str = "PT",
    vocabulario_extra: Optional[Iterable[Tuple[str, str]]] = None,
    **kwargs: Any,
) -> C2SovereignIntelligenceEngine:
    sincronizar_vocabulario_c2()
    idioma = (str(lang or "PT").strip().upper()) or "PT"
    engine = C2SovereignIntelligenceEngine(
        lang=idioma,
        vocabulario_pt_en=SUBSTITUICOES_EN,
        **kwargs,
    )
    if vocabulario_extra:
        engine.definir_vocabulario_externo(vocabulario_extra, substituir_existente=False)
    return engine


def gerar_dossie_bilingue(
    dados: Dict[str, Any],
    lang: Optional[str] = None,
    vocabulario_extra: Optional[Iterable[Tuple[str, str]]] = None,
) -> str:
    sincronizar_vocabulario_c2(pares_extras=vocabulario_extra, substituir_existente=False)
    payload = dict(dados or {})
    idioma = (str(lang or payload.get("idioma") or payload.get("lang") or "PT").strip().upper()) or "PT"
    payload["idioma"] = idioma
    payload["lang"] = idioma
    return gerar_dossie_auditoria(payload)


def gerar_dossie_pt(
    dados: Dict[str, Any],
    vocabulario_extra: Optional[Iterable[Tuple[str, str]]] = None,
) -> str:
    return gerar_dossie_bilingue(dados, lang="PT", vocabulario_extra=vocabulario_extra)


def gerar_dossie_en(
    dados: Dict[str, Any],
    vocabulario_extra: Optional[Iterable[Tuple[str, str]]] = None,
) -> str:
    return gerar_dossie_bilingue(dados, lang="EN", vocabulario_extra=vocabulario_extra)


sincronizar_vocabulario_c2()


if __name__ == "__main__":
    base = {
        "nome": "Genilson Rodrigues",
        "empresa": "Thierry Technology Concept Global",
    }
    print("PT:", gerar_dossie_pt(base))
    print("EN:", gerar_dossie_en(base))