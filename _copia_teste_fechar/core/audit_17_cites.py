from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List
import json


@dataclass
class CityAuditProfile:
    city: str
    country: str
    region_bloc: str          # Ex.: BR, EU, UAE_DUBAI, US, APAC, LATAM
    currency: str
    privacy_framework: str    # Ex.: LGPD, GDPR, PDPL/DIFC, HIPAA/State, etc.
    health_interop_mode: str  # "OPTIONAL_FHIR_HL7", "CLINICAL_FHIR_HL7", "AESTHETIC_TRICHOLOGY_CORE"
    telemed_strictness: str   # "HIGH", "MEDIUM", "LOW"
    notes: str


# 17 cidades de exemplo (ajuste qualquer cidade conforme o seu mapa real de 17 cidades)
CITIES_CATALOG: List[CityAuditProfile] = [
    CityAuditProfile("São Luís", "Brasil", "BR", "BRL", "LGPD", "OPTIONAL_FHIR_HL7", "MEDIUM", "Base local e operação inicial no Brasil."),
    CityAuditProfile("São Paulo", "Brasil", "BR", "BRL", "LGPD", "OPTIONAL_FHIR_HL7", "HIGH", "Hub clínico e corporativo no Brasil; atenção a telemedicina e dados sensíveis."),
    CityAuditProfile("Rio de Janeiro", "Brasil", "BR", "BRL", "LGPD", "OPTIONAL_FHIR_HL7", "MEDIUM", "Mercado relevante; manter termos, consentimento e clareza de escopo."),
    CityAuditProfile("Dubai", "Emirados Árabes Unidos", "UAE_DUBAI", "AED", "PDPL / DIFC", "CLINICAL_FHIR_HL7", "HIGH", "Ambiente de saúde exige atenção a interoperabilidade (HL7/FHIR), dados e licenciamento local."),
    CityAuditProfile("Abu Dhabi", "Emirados Árabes Unidos", "UAE_ABU_DHABI", "AED", "PDPL / ADHICS", "CLINICAL_FHIR_HL7", "HIGH", "Regulação de saúde e segurança de dados rigorosa em fluxos clínicos."),
    CityAuditProfile("Monte Carlo", "Mônaco", "EU", "EUR", "GDPR / Mônaco", "OPTIONAL_FHIR_HL7", "HIGH", "Público de alto padrão; privacidade rigorosa e transparência contratual."),
    CityAuditProfile("Frankfurt", "Alemanha", "EU", "EUR", "GDPR", "OPTIONAL_FHIR_HL7", "HIGH", "Conformidade GDPR estrita, minimização de dados e base legal clara."),
    CityAuditProfile("Paris", "França", "EU", "EUR", "GDPR / HDS", "OPTIONAL_FHIR_HL7", "HIGH", "Dados de saúde na França têm exigências adicionais (ex.: hospedagem/HDS quando aplicável)."),
    CityAuditProfile("Londres", "Reino Unido", "UK", "GBP", "UK GDPR", "OPTIONAL_FHIR_HL7", "HIGH", "Separar bem bem-estar/estética de prestação de serviço clínico/médico."),
    CityAuditProfile("Lisboa", "Portugal", "EU", "EUR", "GDPR", "OPTIONAL_FHIR_HL7", "MEDIUM", "Ponte de idioma português; seguir regras europeias de privacidade e saúde digital."),
    CityAuditProfile("Nova York", "Estados Unidos", "US", "USD", "HIPAA / State Laws", "CLINICAL_FHIR_HL7", "HIGH", "Exigências estaduais de telessaúde, licenciamento e HIPAA se houver dados clínicos protegidos."),
    CityAuditProfile("New Jersey", "Estados Unidos", "US", "USD", "HIPAA / State Laws", "OPTIONAL_FHIR_HL7", "HIGH", "Validar regras estaduais de telessaúde e proteção de dados antes de operar."),
    CityAuditProfile("Miami", "Estados Unidos", "US", "USD", "HIPAA / State Laws", "OPTIONAL_FHIR_HL7", "HIGH", "Forte apelo estético/clínico; atenção à fronteira entre estética e ato médico."),
    CityAuditProfile("Seul", "Coreia do Sul", "APAC", "KRW", "PIPA", "OPTIONAL_FHIR_HL7", "HIGH", "Regras rígidas de privacidade e restrições em telemedicina/diagnóstico."),
    CityAuditProfile("Tóquio", "Japão", "APAC", "JPY", "APPI", "OPTIONAL_FHIR_HL7", "HIGH", "Alta exigência de qualidade, privacidade e clareza regulatória em saúde/estética."),
    CityAuditProfile("Singapura", "Cingapura", "APAC", "SGD", "PDPA / HCSA", "OPTIONAL_FHIR_HL7", "HIGH", "Regulação digital e de serviços de saúde bem estruturada."),
    CityAuditProfile("Cidade do México", "México", "LATAM", "MXN", "LFPDPPP", "OPTIONAL_FHIR_HL7", "MEDIUM", "Ajustar idioma/termos locais, privacidade e regras de teleorientação/telemedicina."),
]


def required_paths_for_city(profile: CityAuditProfile) -> List[str]:
    # Caminhos base (rotas/endpoints conceituais da aplicação)
    paths = [
        "/health",
        "/api/v1/jurisdiction/resolve",
        "/api/v1/consent/record",
        "/api/v1/trichology/assessment",
        "/api/v1/telemedicine/session",
        "/api/v1/billing/checkout",
        "/api/v1/audit/integrity",
    ]

    if profile.health_interop_mode == "CLINICAL_FHIR_HL7":
        paths.extend([
            "/api/v1/interop/fhir/metadata",
            "/api/v1/interop/fhir/Patient",
            "/api/v1/interop/fhir/Observation",
            "/api/v1/interop/hl7/ingest",
        ])
    elif profile.health_interop_mode == "OPTIONAL_FHIR_HL7":
        paths.append("/api/v1/interop/fhir/export-ready")

    return paths


def international_checklist(profile: CityAuditProfile) -> List[str]:
    checklist = [
        f"Privacidade e dados sensíveis: validar conformidade com {profile.privacy_framework} (consentimento, retenção e exclusão).",
        f"Escopo clínico vs. tricologia/estética: deixar explícito no fluxo o que é avaliação/tricologia e o que é telemedicina.",
        f"Cobrança e câmbio: confirmar operação em {profile.currency}, políticas de reembolso e emissão fiscal/recibo.",
    ]

    if profile.telemed_strictness == "HIGH":
        checklist.append(
            "Telemedicina/saúde rigorosa: verificar habilitação profissional local, regras de atendimento remoto e restrições de país."
        )

    if profile.health_interop_mode == "CLINICAL_FHIR_HL7":
        checklist.append(
            "Interoperabilidade clínica: validar requisitos locais de troca de dados clínicos (HL7 / FHIR) e segurança de API."
        )

    return checklist


def run_audit(cities: List[CityAuditProfile], output_dir: str = "docs/compliance") -> Dict[str, object]:
    if len(cities) != 17:
        raise ValueError(f"Esperado catálogo de 17 cidades, recebido: {len(cities)}")

    audited_cities = []
    for c in cities:
        audited_cities.append({
            **asdict(c),
            "required_paths": required_paths_for_city(c),
            "international_requirements": international_checklist(c),
        })

    report = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "total_cities": len(audited_cities),
        "cities": audited_cities,
    }

    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    json_file = out_path / "audit_17_cities.json"
    md_file = out_path / "audit_17_cities.md"

    json_file.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = [
        "# Auditoria de 17 Cidades — Caminhos e Requisitos Internacionais",
        f"Gerado em (UTC): {report['generated_at_utc']}",
        "",
    ]
    for item in audited_cities:
        lines.append(f"## {item['city']} ({item['country']}) — [{item['region_bloc']}]")
        lines.append(f"- **Moeda:** {item['currency']} | **Privacidade:** {item['privacy_framework']} | **Modo Saúde/Interop:** {item['health_interop_mode']}")
        lines.append(f"- **Observação:** {item['notes']}")
        lines.append("- **Caminhos necessários:**")
        for p in item["required_paths"]:
            lines.append(f"  - `{p}`")
        lines.append("- **O que fazer a nível internacional:**")
        for req in item["international_requirements"]:
            lines.append(f"  - {req}")
        lines.append("")

    md_file.write_text("\n".join(lines), encoding="utf-8")
    return {
        "total_cities_audited": len(audited_cities),
        "json_report": str(json_file),
        "markdown_report": str(md_file),
    }


if __name__ == "__main__":
    summary = run_audit(CITIES_CATALOG)
    print(json.dumps(summary, ensure_ascii=False, indent=2))