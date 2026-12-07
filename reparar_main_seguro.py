from __future__ import annotations

import argparse
import json
import py_compile
import re
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any


RAIZ = Path(__file__).resolve().parent
ALVO = RAIZ / "main.py"
PASTA_BACKUP = RAIZ / "backups_patches" / "reparo_main"
ARQUIVO_PLANO = RAIZ / "ajustes_auditoria" / "plano_reparo_main.json"


def mostrar_janela(linhas: list[str], linha_centro: int, raio: int = 2) -> list[str]:
    inicio = max(1, linha_centro - raio)
    fim = min(len(linhas), linha_centro + raio)
    return [f"{i}: {linhas[i - 1].rstrip()}" for i in range(inicio, fim + 1)]


def localizar_alvo_base_dir(linhas: list[str]) -> int | None:
    """Procura _tcc_base usando BASE_DIR na janela inicial do arquivo."""
    limite = min(len(linhas), 120)
    for idx in range(1, limite + 1):
        limpa = linhas[idx - 1].rstrip("\r\n")
        if "_tcc_base" in limpa and re.search(r"\bBASE_DIR\b", limpa):
            return idx
    return None


def localizar_alvo_event_dict(linhas: list[str]) -> int | None:
    """Procura payload_verificado=dict(event) perto da linha 1206."""
    for idx, linha in enumerate(linhas, start=1):
        if "payload_verificado" in linha and "dict(event)" in linha:
            return idx
    inicio = max(1, 1195)
    fim = min(len(linhas), 1215)
    for idx in range(inicio, fim + 1):
        if "payload_verificado" in linhas[idx - 1]:
            return idx
    return None


def montar_ajustes(linhas: list[str]) -> list[dict[str, Any]]:
    ajustes: list[dict[str, Any]] = []

    # 1) BASE_DIR: substitui apenas o identificador BASE_DIR fora de aspas
    idx_base = localizar_alvo_base_dir(linhas)
    if idx_base is not None:
        raw = linhas[idx_base - 1]
        fim_linha = "\r\n" if raw.endswith("\r\n") else "\n"
        limpa = raw.rstrip("\r\n")
        correta = (
            '    _tcc_base = str(globals().get("BASE_DIR")) '
            'if "BASE_DIR" in globals() '
            'else str(_TCCPath(__file__).resolve().parent)'
        )
        # Preserva indentação original da linha
        indent = re.match(r"^\s*", limpa).group(0) if re.match(r"^\s*", limpa) else ""
        nova_limpa = f"{indent}{correta.lstrip()}"

        # Evita re-aplicar se já estiver exatamente nesse formato limpo
        if limpa != nova_limpa:
            ajustes.append(
                {
                    "id": f"BASE_DIR_L{idx_base}",
                    "linha": idx_base,
                    "descricao": "Lê BASE_DIR via globals().get('BASE_DIR') mantendo 'BASE_DIR' intacto no 'in globals()'.",
                    "antes": limpa,
                    "depois": nova_limpa,
                    "nova_linha_raw": nova_limpa + fim_linha,
                    "contexto": mostrar_janela(linhas, idx_base, raio=2),
                }
            )

    # 2) payload_verificado=dict(event): mantém # type: ignore[arg-type] no fim da linha
    idx_evt = localizar_alvo_event_dict(linhas)
    if idx_evt is not None:
        raw = linhas[idx_evt - 1]
        fim_linha = "\r\n" if raw.endswith("\r\n") else "\n"
        limpa = raw.rstrip("\r\n")

        # Remove qualquer # type: ignore anterior para reformatar limpo no final
        sem_ignore = re.sub(r"\s*#\s*type:\s*ignore(?:\[[^\]]*\])?\s*$", "", limpa).rstrip()
        # Garante vírgula no final quando faz parte de chamada de função com argumentos seguintes
        if "payload_verificado=dict(event)" in sem_ignore and not sem_ignore.endswith(","):
            sem_ignore_virgula = f"{sem_ignore},"
        else:
            sem_ignore_virgula = sem_ignore

        nova_limpa = f"{sem_ignore_virgula}  # type: ignore[arg-type]"
        if limpa != nova_limpa:
            ajustes.append(
                {
                    "id": f"EVENT_DICT_L{idx_evt}",
                    "linha": idx_evt,
                    "descricao": "Posiciona # type: ignore[arg-type] com segurança no final da linha.",
                    "antes": limpa,
                    "depois": nova_limpa,
                    "nova_linha_raw": nova_limpa + fim_linha,
                    "contexto": mostrar_janela(linhas, idx_evt, raio=2),
                }
            )

    return ajustes


def imprimir_relatorio(linhas: list[str], ajustes: list[dict[str, Any]], aplicado: bool) -> None:
    base_defs = [i for i, l in enumerate(linhas, 1) if re.match(r"^\s*BASE_DIR\s*=", l)]
    base_usos = sum(1 for l in linhas if "BASE_DIR" in l)
    evt_count = sum(1 for l in linhas if re.search(r"\bevent\b", l))

    print("=" * 80)
    print(f"{'APLICACAO CONCLUIDA' if aplicado else 'SIMULACAO E DIAGNOSTICO'} - main.py")
    print("=" * 80)
    print(f"Total de linhas        : {len(linhas)}")
    print(f"BASE_DIR definida em   : {base_defs if base_defs else 'nao encontrada'}")
    print(f"Linhas com BASE_DIR    : {base_usos}")
    print(f"Ocorrencias de event   : {evt_count}")
    print(f"Ajustes necessarios    : {len(ajustes)}")
    print("-" * 80)

    if not ajustes:
        print("Nenhum ajuste pendente encontrado.")
        return

    for item in ajustes:
        print(f"[{item['id']}] Linha {item['linha']} - {item['descricao']}")
        print("  Contexto ao redor:")
        for ctx in item["contexto"]:
            print(f"    {ctx}")
        print(f"  ANTES  : {item['antes']}")
        print(f"  DEPOIS : {item['depois']}")
        print("-" * 80)


def salvar_plano(ajustes: list[dict[str, Any]], aplicado: bool, backup_path: Path | None) -> None:
    ARQUIVO_PLANO.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "gerado_em": datetime.now().isoformat(timespec="seconds"),
        "arquivo_alvo": str(ALVO),
        "aplicado": aplicado,
        "backup": str(backup_path) if backup_path else None,
        "total_ajustes": len(ajustes),
        "ajustes": [
            {k: v for k, v in item.items() if k != "nova_linha_raw"}
            for item in ajustes
        ],
    }
    ARQUIVO_PLANO.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[OK] Plano salvo em: {ARQUIVO_PLANO}")


def aplicar_ajustes(linhas: list[str], ajustes: list[dict[str, Any]]) -> Path:
    PASTA_BACKUP.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = PASTA_BACKUP / f"main_{timestamp}.py.bak"
    shutil.copy2(ALVO, backup_path)
    print(f"[OK] Backup salvo em: {backup_path}")

    novas_linhas = list(linhas)
    for item in ajustes:
        novas_linhas[item["linha"] - 1] = item["nova_linha_raw"]

    ALVO.write_text("".join(novas_linhas), encoding="utf-8")
    print(f"[OK] Alteracoes aplicadas em: {ALVO}")

    try:
        py_compile.compile(str(ALVO), doraise=True)
        print("[OK] Validacao py_compile aprovada sem erros de sintaxe.")
    except py_compile.PyCompileError as exc:
        shutil.copy2(backup_path, ALVO)
        print(f"[ERRO] Falha de sintaxe detectada. Backup restaurado automaticamente: {backup_path}")
        print(exc)
        raise

    return backup_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Diagnostica, simula e aplica reparos seguros no main.py.")
    parser.add_argument("--apply", action="store_true", help="Aplica as alteracoes com backup e py_compile.")
    args = parser.parse_args()

    if not ALVO.exists():
        print(f"[ERRO] Arquivo nao encontrado: {ALVO}")
        return 1

    linhas = ALVO.read_text(encoding="utf-8").splitlines(keepends=True)
    ajustes = montar_ajustes(linhas)
    backup_path: Path | None = None

    if args.apply and ajustes:
        backup_path = aplicar_ajustes(linhas, ajustes)
        linhas_pos = ALVO.read_text(encoding="utf-8").splitlines(keepends=True)
        imprimir_relatorio(linhas_pos, ajustes, aplicado=True)
    else:
        imprimir_relatorio(linhas, ajustes, aplicado=False)
        if ajustes:
            print("[SIMULACAO] Nenhuma alteracao foi gravada no main.py.")
            print("Para aplicar com backup e validacao, rode:")
            print("  python .\\reparar_main_seguro.py --apply")

    salvar_plano(ajustes, aplicado=bool(args.apply and ajustes), backup_path=backup_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())