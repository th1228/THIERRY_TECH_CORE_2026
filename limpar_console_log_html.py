import datetime
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(".")
INDEX_PATH = ROOT / "index.html"
BACKUP_ROOT = ROOT / "backups_limpeza_html"
PADRAO_CONSOLE = re.compile(r"\bconsole\.log\b", re.IGNORECASE)


def fazer_backup() -> Path:
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    destino = BACKUP_ROOT / stamp
    destino.mkdir(parents=True, exist_ok=True)
    shutil.copy2(INDEX_PATH, destino / INDEX_PATH.name)
    return destino


def restaurar_ultimo_backup() -> None:
    if not BACKUP_ROOT.exists():
        print("[ERRO] Nenhuma pasta de backup encontrada em backups_limpeza_html.")
        return
    pastas = sorted([p for p in BACKUP_ROOT.iterdir() if p.is_dir()])
    if not pastas:
        print("[ERRO] Nenhuma pasta de backup disponível para restaurar.")
        return
    ultimo = pastas[-1]
    origem = ultimo / INDEX_PATH.name
    if not origem.exists():
        print(f"[ERRO] Ficheiro de backup não encontrado em: {origem}")
        return
    shutil.copy2(origem, INDEX_PATH)
    print(f"[RESTAURADO] index.html <- {origem}")


def simular_remocao_console(texto: str) -> tuple[str, list[tuple[int, str]]]:
    linhas_orig = texto.splitlines(keepends=True)
    removidas: list[tuple[int, str]] = []
    mantidas: list[str] = []

    for idx, linha in enumerate(linhas_orig, start=1):
        if PADRAO_CONSOLE.search(linha):
            removidas.append((idx, linha.rstrip("\r\n")))
        else:
            mantidas.append(linha)

    return "".join(mantidas), removidas


def main() -> None:
    args = {a.lower() for a in sys.argv[1:]}
    if args & {"--reverter", "reverter", "--rollback"}:
        restaurar_ultimo_backup()
        return

    aplicar = bool(args & {"--apply", "apply"})

    if not INDEX_PATH.exists():
        print("[ERRO] index.html não encontrado na pasta atual.")
        return

    texto_orig = INDEX_PATH.read_text(encoding="utf-8")
    total_antes = len(texto_orig.splitlines())

    print("=== ETAPA 1: SIMULAÇÃO EM MEMÓRIA (SEM ALTERAR FICHEIROS) ===")
    texto_sim, removidas = simular_remocao_console(texto_orig)
    total_depois = len(texto_sim.splitlines())

    print(f"Linhas antes     : {total_antes}")
    print(f"Linhas removidas : {len(removidas)}")
    print(f"Linhas depois    : {total_depois}")

    for num, conteudo in removidas:
        print(f"  - L{num}: {conteudo.strip()[:140]}")

    if not removidas:
        print("\n[INFO] Nenhuma linha de console.log encontrada. Nada alterado.")
        return

    if not aplicar:
        print("\n[SIMULAÇÃO APENAS] Nenhum ficheiro foi alterado.")
        print("Para fazer backup e aplicar de verdade, execute:")
        print("  python .\\limpar_console_log_html.py --apply")
        return

    print("\n=== ETAPA 2: BACKUP AUTOMÁTICO E APLICAÇÃO ===")
    bkp_dir = fazer_backup()
    print(f"[BACKUP] Cópia salva em: {bkp_dir / INDEX_PATH.name}")

    INDEX_PATH.write_text(texto_sim, encoding="utf-8")
    print("[OK] index.html atualizado com segurança.")
    print("Para desfazer: python .\\limpar_console_log_html.py --reverter")


if __name__ == "__main__":
    main()