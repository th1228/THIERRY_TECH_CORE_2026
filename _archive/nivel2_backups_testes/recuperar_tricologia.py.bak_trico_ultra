# -*- coding: utf-8 -*-
"""
Script de recuperação do motor de Tricologia Avançada a partir do backup (.bak).
"""

from pathlib import Path
import datetime
import shutil


def localizar_backup(raiz: Path) -> Path:
    candidatos = [
        raiz / "core" / "tricologia_ultra_avancada.py.bak",
        raiz / "tricologia_ultra_avancada.py.bak",
    ]
    for c in candidatos:
        if c.exists():
            return c

    matches = sorted(raiz.rglob("tricologia_ultra_avancada.py.bak"))
    if matches:
        return matches[0]

    raise FileNotFoundError("Backup tricologia_ultra_avancada.py.bak não encontrado.")


def recuperar(raiz: Path) -> Path:
    backup = localizar_backup(raiz)
    destino = raiz / "core" / "tricologia_ultra_avancada.py"
    destino.parent.mkdir(parents=True, exist_ok=True)

    # Guarda um registo de segurança do ficheiro atual antes de restaurar
    if destino.exists():
        stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        pre_restore = destino.with_name(f"tricologia_ultra_avancada.pre_restore_{stamp}.bak")
        shutil.copy2(destino, pre_restore)
        print(f"[SEGURANÇA] Estado atual guardado em: {pre_restore}")

    shutil.copy2(backup, destino)
    print(f"[RECUPERADO] {destino} restaurado a partir de: {backup}")
    return destino


def main() -> None:
    raiz = Path(__file__).resolve().parent
    recuperar(raiz)


if __name__ == "__main__":
    main()