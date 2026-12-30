import ast
import json
import os
from datetime import datetime, timezone
from pathlib import Path
RAIZ = Path(r"c:\projetos python\THIERRY_TECHNOLOGY_CORE\THIERRY_TECH_CORE_2026")
LICENCA_PY = RAIZ / "legal" / "licenca.py"
PAGAMENTOS_PY = RAIZ / "config_pagamentos.py"
SAIDA_JSON = RAIZ / "analise_global.json"
def contar_linhas(path: Path) -> int:
    if not path.exists():
        return 0
    return len(path.read_text(encoding="utf-8", errors="ignore").splitlines())
def extrair_constantes(path: Path, nomes: list[str]) -> dict:
    resultado = {}
    if not path.exists():
        return resultado
    src = path.read_text(encoding="utf-8", errors="ignore")
    tree = ast.parse(src, filename=str(path))
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id in nomes:
                    try:
                        resultado[target.id] = ast.literal_eval(node.value)
                    except Exception:
                        resultado[target.id] = "DEFINIDO_NO_CODIGO"
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.target.id in nomes:
            try:
                resultado[node.target.id] = ast.literal_eval(node.value)
            except Exception:
                resultado[node.target.id] = "DEFINIDO_NO_CODIGO"
    return resultado
def buscar_flags_codigo(path: Path, termos: list[str]) -> dict:
    if not path.exists():
        return {}
    src = path.read_text(encoding="utf-8", errors="ignore")
    return {t: (t in src) for t in termos}
const_lic = extrair_constantes(
    LICENCA_PY,
    [
        "PRAZO_BLOQUEIO_ATRASO_DIAS",
        "RAIO_PERIMETRO_NO_KM_PADRAO",
        "EVENTOS_FALHA_PAGAMENTO",
        "EVENTOS_CONFIRMACAO_PAGAMENTO",
        "PROTOCOLOS_SEGURANCA",
    ],
)
const_pag = extrair_constantes(
    PAGAMENTOS_PY,
    [
        "PIB_BASE_REFERENCIA_USD",
        "EVENTOS_CONFIRMACAO_STRIPE",
        "EVENTOS_REVERSAO_STRIPE",
        "PRACAS_17_CONFIG",
    ],
)
flags_lic = buscar_flags_codigo(
    LICENCA_PY,
    [
        "validar_e_vincular_no",
        "reservar_vaga_exclusiva",
        "liberar_ou_estornar_reserva",
        "processar_webhook_pagamento_licenca",
        "verificar_bloqueio_por_atraso",
        "calcular_distancia_haversine_km",
        "BLOCKED_BY_GEO_PERIMETER_100KM",
        "bloqueado_por_perimetro",
        "bloqueado_definitivo_100km",
        "bloqueado_por_geodefesa",
        "fallback_sem_ip_publico",
    ],
)
arquivos_legal = sorted(p.name for p in (RAIZ / "legal").glob("*.py")) if (RAIZ / "legal").exists() else []
pdfs_finais = sorted(p.name for p in (RAIZ / "pdfs_finais").glob("*.pdf")) if (RAIZ / "pdfs_finais").exists() else []
analise = {
    "titulo": "Analise Global — TTC Global (Alinhamento de Contrato)",
    "gerado_em_utc": datetime.now(timezone.utc).isoformat(),
    "raiz_projeto": str(RAIZ),
    "ambiente_offline": {
        "TTC_OFFLINE_MODE": os.environ.get("TTC_OFFLINE_MODE", "0"),
        "operacao_zero_internet": "Local-first via TTC_OFFLINE_MODE=1 (LOCAL_CONTINGENCY), sem chamadas externas de IA/rede obrigatorias.",
    },
    "arquivos_auditoria": {
        "legal_licenca_py_linhas": contar_linhas(LICENCA_PY),
        "config_pagamentos_py_linhas": contar_linhas(PAGAMENTOS_PY),
        "arquivos_py_em_legal": arquivos_legal,
        "pdfs_finais_gerados": pdfs_finais,
    },
    "regras_licenciamento_e_perimetro": {
        "vagas_globais": 10,
        "nos_por_vaga": 1,
        "vigencia_meses": 12,
        "prazo_bloqueio_atraso_dias": const_lic.get("PRAZO_BLOQUEIO_ATRASO_DIAS", 15),
        "raio_exclusividade_territorial_km": 100,
        "raio_perimetro_no_km_padrao": const_lic.get("RAIO_PERIMETRO_NO_KM_PADRAO", 15.0),
        "multa_automatica": False,
        "protocolos_seguranca": const_lic.get("PROTOCOLOS_SEGURANCA", {}),
        "funcoes_e_travas_detectadas": flags_lic,
    },
    "regras_pagamento_e_pracas": {
        "pib_base_referencia_usd": const_pag.get("PIB_BASE_REFERENCIA_USD", 50000.0),
        "total_pracas_configuradas": len(const_pag.get("PRACAS_17_CONFIG", {})) if isinstance(const_pag.get("PRACAS_17_CONFIG"), dict) else 17,
        "eventos_confirmacao_stripe": sorted(list(const_pag.get("EVENTOS_CONFIRMACAO_STRIPE", []))) if isinstance(const_pag.get("EVENTOS_CONFIRMACAO_STRIPE"), (set, list, tuple)) else [],
        "eventos_reversao_stripe": sorted(list(const_pag.get("EVENTOS_REVERSAO_STRIPE", []))) if isinstance(const_pag.get("EVENTOS_REVERSAO_STRIPE"), (set, list, tuple)) else [],
        "codigos_http_token": {
            "200": "valida (ativa ou em_carencia)",
            "401": "ausente",
            "403": "invalida / revogada / expirada",
            "503": "motor de licenca indisponivel",
        },
    },
}
texto_json = json.dumps(analise, indent=2, ensure_ascii=False)
SAIDA_JSON.write_text(texto_json, encoding="utf-8")
print(texto_json)
print(f"\n[OK] Salvo em: {SAIDA_JSON}")
