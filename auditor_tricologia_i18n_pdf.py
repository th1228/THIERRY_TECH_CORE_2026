from __future__ import annotations

import argparse
import datetime
import json
import re
import shutil
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, TypedDict, cast


RAIZ: Path = Path(__file__).resolve().parent
CORE_DIR: Path = RAIZ / "core"
BACKUP_DIR: Path = RAIZ / ".auditor_tricologia_backups"

RE_DECIMAL_VIRGULA_SIMPLES: re.Pattern[str] = re.compile(r"(?<!\d,)\b\d+,\d+\b(?!,\d)")
RE_MILHAR_EN_VALIDO: re.Pattern[str] = re.compile(r"\b\d{1,3}(?:,\d{3})+(?:\.\d+)?\b")
RE_P_BARRA_OU_TARGET: re.Pattern[str] = re.compile(
    r"(?:p/\s*target|p/\s*\n\s*target|\bp/\b|target)",
    re.IGNORECASE,
)
RE_80_OU_FORMAT: re.Pattern[str] = re.compile(
    r"(?:\b80[.,]0\b|\b80,\d+\b|\b80\s*pts\b|\breplace\s*\(|\:\.[12]f)",
    re.IGNORECASE,
)


class AchadoItem(TypedDict):
    arquivo: str
    linha: int
    decimais_virgula: List[str]
    p_ou_target: List[str]
    sinais_80_fmt: List[str]
    antes: str
    depois: str
    mudou: bool


class RelatorioAuditoria(TypedDict):
    timestamp: str
    arquivos_inspecionados: List[str]
    achados: List[AchadoItem]
    alteracoes_aplicadas: int
    backup: Optional[str]


def log_cor(nivel: str, msg: str) -> None:
    cores: Dict[str, str] = {
        "OK": "\033[92m[OK]\033[0m",
        "AVISO": "\033[93m[AVISO]\033[0m",
        "ERRO": "\033[91m[ERRO]\033[0m",
        "INFO": "\033[96m[INFO]\033[0m",
    }
    prefixo: str = cores.get(nivel, f"[{nivel}]")
    print(f"{prefixo} {msg}", flush=True)


def localizar_arquivos_alvo() -> List[Path]:
    candidatos: List[Path] = []
    vistos: set[str] = set()

    prioritarios: List[Path] = [
        CORE_DIR / "tricologia_ultra_avancada.py",
        CORE_DIR / "tricologia_dicionario.py",
        CORE_DIR / "traducoes_ttc.py",
        CORE_DIR / "tricologia_disruptiva_engine.py",
        CORE_DIR / "i18n_catalogo.py",
        CORE_DIR / "gerador_dossies_master.py",
        CORE_DIR / "tricologia_saude" / "memoria_tricologia_helper.py",
        CORE_DIR / "tricologia_saude" / "analise_eletricidade_volume_densidade.py",
        CORE_DIR / "tricologia_saude" / "detector_queda_capilar.py",
    ]
    for p in prioritarios:
        chave_p: str = str(p.resolve())
        if p.exists() and p.is_file() and chave_p not in vistos:
            vistos.add(chave_p)
            candidatos.append(p)

    palavras_chave: List[str] = ["tricolog", "traduc", "i18n", "dossie", "locale"]
    if CORE_DIR.exists() and CORE_DIR.is_dir():
        arquivos_core: List[Path] = sorted(CORE_DIR.rglob("*.py"))
        for arq in arquivos_core:
            arq_path: Path = Path(arq)
            chave_a: str = str(arq_path.resolve())
            if chave_a in vistos:
                continue
            nome_arq: str = str(arq_path.name).lower()
            casou: bool = False
            for palavra in palavras_chave:
                if palavra in nome_arq:
                    casou = True
                    break
            if casou:
                vistos.add(chave_a)
                candidatos.append(arq_path)

    return candidatos


def inverter_separadores_ptbr(texto_base: str) -> str:
    sem_virgula: str = texto_base.replace(",", "_")
    com_virgula_decimal: str = sem_virgula.replace(".", ",")
    final: str = com_virgula_decimal.replace("_", ".")
    return final


def _encontrar_pdf_tricologia_en() -> Optional[Path]:
    possiveis_pdfs: List[Path] = [
        RAIZ / "pdfs_finais" / "03_Dossie_Tricologia_Avancada_EN.pdf",
        RAIZ / "03_Dossie_Tricologia_Avancada_EN.pdf",
    ]
    for candidato in possiveis_pdfs:
        if candidato.exists() and candidato.is_file():
            return candidato
    return None


def extrair_texto_pdf_se_existir() -> Optional[str]:
    pdf_alvo: Optional[Path] = _encontrar_pdf_tricologia_en()
    if pdf_alvo is None:
        return None

    caminho_str: str = str(pdf_alvo)

    try:
        import pypdf  # type: ignore

        reader = pypdf.PdfReader(cast(Any, caminho_str))
        paginas: List[str] = []
        idx: int = 0
        for page in reader.pages:
            idx += 1
            extraido: Any = page.extract_text()
            txt: str = str(extraido) if extraido is not None else ""
            paginas.append(f"\n=== PAGINA {idx} ===\n{txt}")
        return "\n".join(paginas)
    except Exception:
        pass

    try:
        import fitz  # type: ignore

        doc = fitz.open(cast(Any, caminho_str))
        partes: List[str] = []
        idx_fitz: int = 0
        for page in doc:
            idx_fitz += 1
            raw: Any = page.get_text("text")
            txt2: str = str(raw) if raw is not None else ""
            partes.append(f"\n=== PAGINA {idx_fitz} ===\n{txt2}")
        doc.close()
        return "\n".join(partes)
    except Exception:
        return None


def mostrar_contexto_pdf(texto_pdf: str) -> None:
    print("\n--- CONTEXTO REAL NO PDF TRICOLOGIA EN (80,0 / p/ target / target) ---")
    padrao_ctx: re.Pattern[str] = re.compile(r"(?:80,\d+|p/\s*\n?\s*target|target)", re.IGNORECASE)
    encontrados: int = 0
    for m in padrao_ctx.finditer(texto_pdf):
        inicio: int = max(0, m.start() - 45)
        fim: int = min(len(texto_pdf), m.end() + 45)
        trecho: str = texto_pdf[inicio:fim].replace("\r", " ").replace("\n", " | ")
        print(f"  [{m.group(0)}] -> ...{trecho}...")
        encontrados += 1
        if encontrados >= 25:
            print("  (limitado aos primeiros 25 trechos)")
            break
    if encontrados == 0:
        print("  Nenhum trecho encontrado.")


def limpar_decimais_em_trecho_en(trecho: str) -> str:
    marcadores: List[str] = []

    def _guardar_milhar(m: re.Match[str]) -> str:
        marcadores.append(str(m.group(0)))
        return f"__MILHAR_EN_{len(marcadores) - 1}__"

    temporario: str = RE_MILHAR_EN_VALIDO.sub(_guardar_milhar, trecho)
    temporario = RE_DECIMAL_VIRGULA_SIMPLES.sub(lambda m: str(m.group(0)).replace(",", "."), temporario)

    for idx, original in enumerate(marcadores):
        temporario = temporario.replace(f"__MILHAR_EN_{idx}__", original)

    return temporario


def escanear_ocorrencias(arquivos: List[Path], aplicar: bool) -> RelatorioAuditoria:
    achados: List[AchadoItem] = []
    alteracoes_aplicadas: int = 0

    relatorio: RelatorioAuditoria = {
        "timestamp": datetime.datetime.now().isoformat(),
        "arquivos_inspecionados": [str(p.relative_to(RAIZ)) for p in arquivos],
        "achados": achados,
        "alteracoes_aplicadas": alteracoes_aplicadas,
        "backup": None,
    }

    for arq in arquivos:
        try:
            texto_original: str = arq.read_text(encoding="utf-8", errors="replace")
        except Exception as exc:
            log_cor("ERRO", f"Não foi possível ler {arq}: {exc}")
            continue

        linhas: List[str] = texto_original.splitlines(keepends=True)
        novas_linhas: List[str] = list(linhas)
        modificado: bool = False

        for idx, linha in enumerate(linhas, start=1):
            achados_virgula: List[str] = [
                str(m.group(0))
                for m in RE_DECIMAL_VIRGULA_SIMPLES.finditer(linha)
                if not RE_MILHAR_EN_VALIDO.search(str(m.group(0)))
            ]
            achados_ptarg: List[str] = [str(m.group(0)) for m in RE_P_BARRA_OU_TARGET.finditer(linha)]
            sinais_80: List[str] = [str(m.group(0)) for m in RE_80_OU_FORMAT.finditer(linha)]

            if achados_virgula or achados_ptarg or sinais_80:
                linha_corrigida: str = linha
                if achados_virgula and (
                    '"en"' in linha.lower()
                    or "'en'" in linha.lower()
                    or "target" in linha.lower()
                    or "%" in linha
                    or "80" in linha
                ):
                    linha_corrigida = limpar_decimais_em_trecho_en(linha_corrigida)

                mudou: bool = linha_corrigida != linha
                achados.append(
                    {
                        "arquivo": str(arq.relative_to(RAIZ)),
                        "linha": idx,
                        "decimais_virgula": achados_virgula,
                        "p_ou_target": achados_ptarg,
                        "sinais_80_fmt": sinais_80,
                        "antes": linha.rstrip("\r\n"),
                        "depois": linha_corrigida.rstrip("\r\n"),
                        "mudou": mudou,
                    }
                )

                if aplicar and mudou:
                    novas_linhas[idx - 1] = linha_corrigida
                    modificado = True
                    alteracoes_aplicadas += 1

        if aplicar and modificado:
            arq.write_text("".join(novas_linhas), encoding="utf-8")

    relatorio["alteracoes_aplicadas"] = alteracoes_aplicadas
    return relatorio


def criar_backup(arquivos: List[Path]) -> Path:
    stamp: str = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    destino: Path = BACKUP_DIR / stamp
    destino.mkdir(parents=True, exist_ok=True)

    for arq in arquivos:
        alvo: Path = destino / arq.relative_to(RAIZ)
        alvo.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(arq, alvo)

    return destino


def executar_rollback() -> bool:
    if not BACKUP_DIR.exists():
        log_cor("AVISO", "Nenhum backup encontrado para rollback.")
        return False

    backups: List[Path] = sorted([p for p in BACKUP_DIR.iterdir() if p.is_dir()])
    if not backups:
        log_cor("AVISO", "Pasta de backups está vazia.")
        return False

    ultimo: Path = backups[-1]
    restaurados: int = 0
    for origem in ultimo.rglob("*.py"):
        rel: Path = origem.relative_to(ultimo)
        destino: Path = RAIZ / rel
        destino.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(origem, destino)
        restaurados += 1

    log_cor("OK", f"Rollback concluído a partir de {ultimo.name} ({restaurados} arquivo(s) restaurado(s)).")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Auditor isolado I18N para diagnóstico, simulação e correção do Dossiê 03 (Tricologia)."
    )
    parser.add_argument("--simular", action="store_true", help="Simula correções sem alterar arquivos.")
    parser.add_argument("--aplicar", action="store_true", help="Aplica correções com backup automático.")
    parser.add_argument("--rollback", action="store_true", help="Restaura o último backup criado.")
    parser.add_argument("--json", dest="json_out", help="Salva relatório detalhado em arquivo JSON.")
    args = parser.parse_args()

    if args.rollback:
        return 0 if executar_rollback() else 1

    arquivos: List[Path] = localizar_arquivos_alvo()
    if not arquivos:
        log_cor("ERRO", "Nenhum arquivo de tricologia ou tradução encontrado em core/.")
        return 1

    texto_pdf: Optional[str] = extrair_texto_pdf_se_existir()
    if texto_pdf:
        mostrar_contexto_pdf(texto_pdf)

    aplicar_efetivo: bool = bool(args.aplicar and not args.simular)
    backup_path: Optional[Path] = None
    if aplicar_efetivo:
        backup_path = criar_backup(arquivos)
        log_cor("OK", f"Backup criado em: {backup_path}")

    relatorio: RelatorioAuditoria = escanear_ocorrencias(arquivos, aplicar=aplicar_efetivo)
    if backup_path is not None:
        relatorio["backup"] = str(backup_path)

    print("\n--- LINHAS SUSPEITAS NO CÓDIGO (80 / p/ / target / vírgula decimal / replace) ---")
    filtrados: List[AchadoItem] = [
        item
        for item in relatorio["achados"]
        if item["decimais_virgula"]
        or any(
            x.lower().startswith("p/") or "80" in x or "replace" in x
            for x in item["sinais_80_fmt"] + item["p_ou_target"]
        )
    ]

    if not filtrados:
        log_cor("OK", "Nenhuma linha específica encontrada.")
    else:
        for item in filtrados:
            marcador: str = (
                "APLICADO"
                if (aplicar_efetivo and item["mudou"])
                else ("SIMULADO" if item["mudou"] else "VER")
            )
            print(f"  [{marcador}] {item['arquivo']}:{item['linha']}")
            print(f"      linha: {item['antes']}")
            if item["mudou"]:
                print(f"      novo : {item['depois']}")

    if args.json_out:
        Path(str(args.json_out)).write_text(
            json.dumps(cast(Dict[str, Any], relatorio), indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        log_cor("INFO", f"Relatório JSON salvo em: {args.json_out}")

    return 0


if __name__ == "__main__":
    sys.exit(main())