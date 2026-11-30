# -*- coding: utf-8 -*-
"""
Script organizador independente para patches, backups e temporários do C2.
Não interfere no 'Organizador Mestre' nem no código principal.
Por padrão simula (--dry-run). Use --aplicar para mover os arquivos.
"""

from pathlib import Path
import argparse
import shutil


PASTA_AJUSTES = "ajustes_auditoria"
PASTA_BACKUPS = "backups_patches"

SCRIPTS_PATCH_C2 = {
    "aplicar_patch_c2.py",
    "patch_c2.py",
    "aplicar_marca_dagua_c2.py",
    "ajustar_visibilidade_marca_dagua.py",
}

PROTEGIDOS = {
    "organizador_c2_patches.py",
}


def coletar_acoes(raiz: Path):
    acoes = []

    # 1. Scripts de patch/marca d'água na raiz -> ajustes_auditoria/
    for nome in sorted(SCRIPTS_PATCH_C2):
        origem = raiz / nome
        if origem.exists() and origem.is_file() and nome not in PROTEGIDOS:
            destino = raiz / PASTA_AJUSTES / nome
            acoes.append((origem, destino, "script_patch"))

    # 2. Backups (.bak*) na raiz ou em core/ -> backups_patches/
    for pasta_busca in (raiz, raiz / "core"):
        if not pasta_busca.exists():
            continue
        for arq in sorted(pasta_busca.iterdir()):
            if not arq.is_file():
                continue
            if ".bak" in arq.name:
                destino = raiz / PASTA_BACKUPS / arq.name
                acoes.append((arq, destino, "backup"))

    # 3. PNGs temporários soltos na raiz ou em core/ -> backups_patches/
    for pasta_busca in (raiz, raiz / "core"):
        if not pasta_busca.exists():
            continue
        for arq in sorted(pasta_busca.iterdir()):
            if not arq.is_file():
                continue
            if arq.suffix.lower() == ".png" and (
                arq.name.startswith("c2_chart_") or arq.name == "chart_temp.png"
            ):
                destino = raiz / PASTA_BACKUPS / arq.name
                acoes.append((arq, destino, "temp_chart"))

    return acoes


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Organiza scripts de patch C2, backups e gráficos temporários sem tocar no Organizador Mestre."
    )
    parser.add_argument(
        "--aplicar",
        action="store_true",
        help="Executa a movimentação real dos arquivos (sem esta flag, apenas simula).",
    )
    args = parser.parse_args()

    raiz = Path.cwd().resolve()
    acoes = coletar_acoes(raiz)

    if not acoes:
        print("Nada pendente para mover por este organizador.")
        return

    modo = "APLICANDO" if args.aplicar else "SIMULAÇÃO (--dry-run)"
    print(f"=== {modo} | Raiz: {raiz} ===\n")

    for origem, destino, categoria in acoes:
        rel_orig = origem.relative_to(raiz)
        rel_dest = destino.relative_to(raiz)
        print(f"[{categoria}] {rel_orig}  -->  {rel_dest}")

        if args.aplicar:
            destino.parent.mkdir(parents=True, exist_ok=True)
            if destino.exists():
                destino.unlink()
            shutil.move(str(origem), str(destino))

    if not args.aplicar:
        print("\nNenhuma alteração foi feita. Para aplicar, rode:")
        print("  python organizador_c2_patches.py --aplicar")
    else:
        print("\nOrganização de patches e backups concluída.")


if __name__ == "__main__":
    main()