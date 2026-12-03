# -*- coding: utf-8 -*-
"""
Adiciona cache simples por parâmetros na chamada de compilar_pdf_especifico
dentro de main.py para acelerar pedidos repetidos em /gerar-pdf.
Idempotente e com backup automático (.bak_cache).
"""

from pathlib import Path
import re
import shutil
import time


ALVO = Path("main.py")
MARCA = "# --- PATCH CACHE GERAR_PDF MAIN ---"
TTL_SEGUNDOS = 600  # 10 minutos de validade do cache em memória


def aplicar() -> None:
    if not ALVO.exists():
        raise FileNotFoundError("Não encontrei main.py na pasta atual.")

    codigo = ALVO.read_text(encoding="utf-8")
    if MARCA in codigo:
        print("Cache em /gerar-pdf já aplicado em main.py.")
        return

    bloco_cache_init = f"""{MARCA}
_CACHE_PDF_MAIN: dict[tuple, tuple[float, Path]] = {{}}
"""

    if "app = FastAPI(" in codigo:
        codigo = codigo.replace("app = FastAPI(", bloco_cache_init + "\napp = FastAPI(", 1)
    else:
        codigo = bloco_cache_init + "\n" + codigo

    padrao = re.compile(
        r"^(?P<indent>[ \t]*)caminho_gerado\s*=\s*Path\(\s*compilar_pdf_especifico\(.*?\)\s*\)",
        re.MULTILINE | re.DOTALL,
    )
    match = padrao.search(codigo)
    if not match:
        raise RuntimeError(
            "Não foi possível localizar a chamada compilar_pdf_especifico em main.py."
        )

    ind = match.group("indent")
    chamada_original = match.group(0).strip()
    chamada_indentada = "\n".join(
        (ind + "    " + linha if idx > 0 else linha)
        for idx, linha in enumerate(chamada_original.splitlines())
    )

    novo_bloco = (
        f"{ind}{MARCA}\n"
        f"{ind}_chave_cache = (\n"
        f"{ind}    tipo_limpo,\n"
        f"{ind}    idioma_escolhido,\n"
        f"{ind}    nome_cliente_real or \"\",\n"
        f"{ind}    empresa_cliente_real or \"\",\n"
        f"{ind}    bool(inline),\n"
        f"{ind})\n"
        f"{ind}_agora_cache = time.monotonic()\n"
        f"{ind}_item_cache = _CACHE_PDF_MAIN.get(_chave_cache)\n"
        f"{ind}if _item_cache and (_agora_cache - _item_cache[0]) <= {TTL_SEGUNDOS} and _item_cache[1].exists():\n"
        f"{ind}    caminho_gerado = _item_cache[1]\n"
        f"{ind}else:\n"
        f"{ind}    {chamada_indentada}\n"
        f"{ind}    if caminho_gerado.exists():\n"
        f"{ind}        _CACHE_PDF_MAIN[_chave_cache] = (_agora_cache, caminho_gerado)"
    )

    backup = ALVO.with_suffix(ALVO.suffix + ".bak_cache")
    shutil.copy2(ALVO, backup)

    codigo_atualizado = codigo[: match.start()] + novo_bloco + codigo[match.end() :]
    ALVO.write_text(codigo_atualizado, encoding="utf-8")
    print(f"Cache aplicado com sucesso em {ALVO}. Backup salvo em {backup}.")


if __name__ == "__main__":
    aplicar()