# -*- coding: utf-8 -*-
"""Patch defensivo para injetar governança biométrica em gerar_pdf_direto_painel."""

from __future__ import annotations

import argparse
import hashlib
import shutil
import sys
from pathlib import Path

MARCADOR_INICIO = "# === TTC_GOV_PAINEL_START ==="
MARCADOR_FIM = "# === TTC_GOV_PAINEL_END ==="

BLOCO_INJETADO = """        # === TTC_GOV_PAINEL_START ===
        try:
            import gerador_pdf as _ttc_gp
            from core.memoria_comum import memoria_comum as _ttc_mem

            _mem_bio = _ttc_mem.obter_dados("motor_biometrico_atual") or {}
            _gov_pdf = _ttc_gp.montar_bloco_governanca_pdf(_mem_bio, idioma=idioma_escolhido)
            payload_llm["telemetria_biometrica"] = _mem_bio
            payload_llm["governanca_pdf"] = _gov_pdf
            payload_llm["hash_integridade"] = _gov_pdf.get("hash_integridade", "NAO_GERADO")
        except Exception as _ttc_gov_err:
            payload_llm["governanca_pdf_erro"] = str(_ttc_gov_err)
        # === TTC_GOV_PAINEL_END ==="""


def sha256_arquivo(caminho: Path) -> str:
    h = hashlib.sha256()
    with caminho.open("rb") as f:
        for bloco in iter(lambda: f.read(65536), b""):
            h.update(bloco)
    return h.hexdigest()


def aplicar_patch(main_path: Path, aplicar: bool) -> int:
    if not main_path.exists():
        print(f"[ERRO] main.py não encontrado em {main_path}")
        return 1

    original = main_path.read_text(encoding="utf-8", errors="replace")
    if MARCADOR_INICIO in original:
        print("[OK] Patch já está aplicado no main.py.")
        return 0

    alvo = "payload_llm: Dict[str, Any] = {}"
    idx = original.find(alvo)
    if idx == -1:
        print("[ERRO] Linha 'payload_llm: Dict[str, Any] = {}' não encontrada em gerar_pdf_direto_painel.")
        return 1

    fim_linha = original.find("\n", idx)
    novo_conteudo = original[: fim_linha + 1] + BLOCO_INJETADO + original[fim_linha + 1 :]

    if not aplicar:
        print("[DRY-RUN] Patch válido. Trecho que será inserido:")
        print(BLOCO_INJETADO)
        return 0

    backup_path = main_path.with_name(f"{main_path.name}.bak_gov_20261223")
    shutil.copy2(main_path, backup_path)
    hash_bak = sha256_arquivo(backup_path)
    backup_path.with_suffix(backup_path.suffix + ".sha256").write_text(hash_bak + "\n", encoding="ascii")

    tmp_path = main_path.with_name(f"{main_path.name}.tmp_gov")
    tmp_path.write_text(novo_conteudo, encoding="utf-8")
    tmp_path.replace(main_path)

    print(f"[OK] Backup: {backup_path} (SHA-256: {hash_bak})")
    print(f"[OK] main.py atualizado com SHA-256: {sha256_arquivo(main_path)}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--main", default="main.py")
    parser.add_argument("--aplicar", action="store_true")
    args = parser.parse_args()
    return aplicar_patch(Path(args.main).resolve(), aplicar=args.aplicar)


if __name__ == "__main__":
    sys.exit(main())