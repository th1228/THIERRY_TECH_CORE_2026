import hashlib
import inspect
import json
from datetime import datetime, timezone
from pathlib import Path

from core.tricologia_ultra_avancada import C2UltraAdvancedTrichologyEngine


import re as _re_raiz_tric_en

def _normalizar_decimal_raiz_en(texto: str, idioma:

str = 'EN') -> str:
    if not isinstance(texto, str) or not texto:
        return

texto
if not (idioma or '').strip().upper().startswith('EN'):
        return

texto
    protegido = _re_raiz_tric_en.sub(r'\b(\d{1.3}),(\d{3})(?!,\d{3})\b',

r'\1__RMIL__\2', texto)
    sem_data =

_re_raiz_tric_en.sub(r'\b(\d{1.2})\.(\d{1.2})\.(\d{2.4})\b',

r'\1__RDT__\2__RDT__\3', protegido)
    convertido =

_re_raiz_tric_en.sub(r'(?<![A-Za-z0-9_.])(\d+),(\d+)(?![A-Za-z0-9_])', r'\1.\2',

sem_data)
    return convertido.replace('__RDT__', '.').replace('__RMIL__', ',')def sha256_arquivo(caminho: Path) -> str:
    return hashlib.sha256(caminho.read_bytes()).hexdigest()


def rodar_cenario(nome: str, kwargs_init: dict, pasta_saida: Path) -> dict:
    motor = C2UltraAdvancedTrichologyEngine(**kwargs_init)
    telemetria = motor.calcular_telemetria_capilar()

    pdf_path = pasta_saida / f"dossier_tricologia_{nome}.pdf"
    pdf_erro = None
    try:
        sig_pdf = inspect.signature(motor.gerar_pdf_tricologia_avancada)
        params = list(sig_pdf.parameters.keys())
        if params:
            motor.gerar_pdf_tricologia_avancada(**{params[0]: str(pdf_path)})
        else:
            motor.gerar_pdf_tricologia_avancada()
    except Exception as exc:
        pdf_erro = f"{type(exc).__name__}: {exc}"

    evidencia_pdf = None
    if pdf_path.exists():
        evidencia_pdf = {
            "arquivo": str(pdf_path),
            "tamanho_bytes": pdf_path.stat().st_size,
            "sha256": sha256_arquivo(pdf_path),
        }

    return {
        "cenario": nome,
        "parametros_init": kwargs_init,
        "telemetria": telemetria,
        "pdf": evidencia_pdf,
        "pdf_erro": pdf_erro,
    }


def main() -> None:
    pasta = Path("evidencias_p2p_tricologia_ultra")
    pasta.mkdir(exist_ok=True)

    cenarios = [
        rodar_cenario(
            "cenario_base",
            {"miniaturizacao_pct": 10.0, "umidade_ar_pct": 50.0, "temp_externa_c": 26.0},
            pasta,
        ),
        rodar_cenario(
            "cenario_critico",
            {"miniaturizacao_pct": 35.0, "umidade_ar_pct": 88.0, "temp_externa_c": 34.0},
            pasta,
        ),
    ]

    relatorio = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "motor": "core.tricologia_ultra_avancada.C2UltraAdvancedTrichologyEngine",
        "cenarios": cenarios,
    }

    out_json = pasta / "fechamento_tricologia.json"
    out_json.write_text(json.dumps(relatorio, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[OK] Fechamento salvo em: {out_json}")
    for c in cenarios:
        t = c["telemetria"]
        print(
            f"- {c['cenario']}: miniaturizacao={t.get('taxa_miniaturizacao')} | "
            f"fluxo={t.get('fluxo_q')} | pdf={c['pdf']['arquivo'] if c['pdf'] else c['pdf_erro']}"
        )


if __name__ == "__main__":
    main()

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
