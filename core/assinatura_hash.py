# -*- coding: utf-8 -*-
"""Hash SHA-256 e rodapé de verificação para PDFs."""

from datetime import datetime
import hashlib
import json
from pathlib import Path

HABILITAR_HASH_SHA256 = False
EMISSOR = "Verified by TCC Global Engine"


def calcular_sha256(caminho_pdf):
    """Retorna o SHA-256 completo de um arquivo."""
    arquivo = Path(caminho_pdf)
    h = hashlib.sha256()
    with arquivo.open("rb") as f:
        for bloco in iter(lambda: f.read(65536), b""):
            h.update(bloco)
    return h.hexdigest()


def montar_rodape_sha256(digest_hex):
    """Gera a linha de rodapé com o hash SHA-256."""
    return f"SHA-256: {digest_hex} | {EMISSOR}"


def registrar_manifesto(caminhos_pdf, saida_json="logs_auditoria/manifesto_sha256.json"):
    """Salva o hash de uma lista de PDFs em um JSON separado."""
    registros = []
    for item in caminhos_pdf:
        p = Path(item)
        if p.is_file():
            digest = calcular_sha256(p)
            registros.append({
                "arquivo": p.name,
                "caminho": str(p.resolve()),
                "sha256": digest,
                "rodape": montar_rodape_sha256(digest),
                "data": datetime.now().isoformat(timespec="seconds"),
            })

    destino = Path(saida_json)
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(json.dumps(registros, indent=2, ensure_ascii=False), encoding="utf-8")
    return destino


if __name__ == "__main__":
    print("Módulo assinatura_hash pronto. HABILITAR_HASH_SHA256 =", HABILITAR_HASH_SHA256)