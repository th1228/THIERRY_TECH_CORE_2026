from __future__ import annotations

import argparse
import json
import os
import shutil
from datetime import datetime
from pathlib import Path

IGNORED_DIRS = {
    ".git",
    "__pycache__",
    ".venv",
    "venv",
    "dist",
    "build",
    ".backup_correcao_erros",
    "_archive",
    "_snapshot_antes_reparo",
}


def normalizar_idioma(idioma: str | None) -> str:
    """Devolve 'EN' se começar por EN, caso contrário 'PT'."""
    if not (idioma or "").strip().upper().startswith("EN"):
        return "PT"
    return "EN"


def limpar_texto_tricologia(texto: str, idioma: str | None = None) -> tuple[str, bool]:
    """
    Remove espaços duplicados e quebras excessivas preservando a estrutura.
    Retorna (novo_texto, foi_alterado).
    """
    _ = normalizar_idioma(idioma)
    linhas = [linha.rstrip() for linha in texto.splitlines()]
    novo_texto = "\n".join(linhas)
    if texto.endswith("\n"):
        novo_texto += "\n"
    return novo_texto, novo_texto != texto


def encontrar_alvos_tricologia(raiz: Path) -> list[Path]:
    alvos: list[Path] = []
    for atual, dirs, ficheiros in os.walk(raiz):
        dirs[:] = [d for d in dirs if d not in IGNORED_DIRS]
        cur = Path(atual)
        for nome in sorted(ficheiros):
            if nome == Path(__file__).name:
                continue
            low = nome.lower()
            if "trico" in low or "tricologia" in low:
                if nome.endswith((".py", ".json", ".md", ".txt")):
                    alvos.append(cur / nome)
    return alvos


def processar_projeto(raiz: Path, aplicar: bool = False) -> dict:
    alvos = encontrar_alvos_tricologia(raiz)
    alterados: list[str] = []
    backup_dir = raiz / ".backup_tricologia" / datetime.now().strftime("%Y%m%d_%H%M%S")

    for caminho in alvos:
        rel = caminho.relative_to(raiz).as_posix()
        try:
            original = caminho.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue

        novo, mudou = limpar_texto_tricologia(original)
        if mudou:
            alterados.append(rel)
            if aplicar:
                destino_bkp = backup_dir / rel
                destino_bkp.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(caminho, destino_bkp)
                caminho.write_text(novo, encoding="utf-8")

    return {
        "modo": "aplicar" if aplicar else "simulacao",
        "total_alvos_encontrados": len(alvos),
        "total_com_ajustes": len(alterados),
        "ficheiros": alterados,
        "backup": str(backup_dir) if aplicar and alterados else None,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Utilitário de limpeza e padronização de ficheiros de tricologia."
    )
    parser.add_argument(
        "--aplicar",
        action="store_true",
        help="Aplica as alterações nos ficheiros com backup automático.",
    )
    args = parser.parse_args()

    raiz = Path(__file__).resolve().parent
    resumo = processar_projeto(raiz, aplicar=args.aplicar)

    print("=" * 64)
    print("ARRUMAR TRICOLOGIA — RELATÓRIO")
    print("=" * 64)
    print(f"Modo                  : {resumo['modo']}")
    print(f"Ficheiros encontrados : {resumo['total_alvos_encontrados']}")
    print(f"Com ajustes detetados : {resumo['total_com_ajustes']}")
    for item in resumo["ficheiros"][:30]:
        print(f"  - {item}")
    if resumo["backup"]:
        print(f"Backup guardado em    : {resumo['backup']}")

    relatorio_path = raiz / "relatorio_tricologia.json"
    relatorio_path.write_text(json.dumps(resumo, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Resumo salvo em       : {relatorio_path}")


if __name__ == "__main__":
    main()