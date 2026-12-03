# -*- coding: utf-8 -*-
"""
Diagnóstico rápido de latência para endpoints de geração/entrega de PDF.
Mede TTFB, tempo total de download, tamanho do arquivo e valida assinatura %PDF.
"""

import json
import time
import urllib.error
import urllib.request


URL_ENDPOINT = "http://127.0.0.1:801/gerar-pdf?tipo=c2&lang=pt&inline=false"
METODO = "GET"
PAYLOAD = None
HEADERS = {
    "Content-Type": "application/json",
    "Accept": "application/pdf, application/json, */*",
}


def medir_requisicao(url: str, metodo: str, headers: dict, payload: dict | None) -> None:
    corpo = (
        json.dumps(payload).encode("utf-8")
        if (payload is not None and metodo.upper() != "GET")
        else None
    )
    req = urllib.request.Request(
        url=url,
        data=corpo,
        headers=headers,
        method=metodo.upper(),
    )

    t_inicio = time.perf_counter()
    t_primeiro_byte = None
    dados = bytearray()
    status = None
    resp_headers = {}

    print(f"A testar {metodo.upper()} {url} ...")
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            status = resp.status
            resp_headers = dict(resp.headers)
            while True:
                t_leitura = time.perf_counter()
                bloco = resp.read(65536)
                if t_primeiro_byte is None and bloco:
                    t_primeiro_byte = t_leitura
                if not bloco:
                    break
                dados.extend(bloco)
    except urllib.error.HTTPError as exc:
        t_fim = time.perf_counter()
        corpo_erro = exc.read().decode("utf-8", errors="replace")
        print(f"\n[ERRO HTTP {exc.code}] em {t_fim - t_inicio:.2f}s")
        print(f"Detalhe da resposta: {corpo_erro[:600]}")
        return
    except urllib.error.URLError as exc:
        t_fim = time.perf_counter()
        print(f"\n[FALHA DE CONEXÃO] em {t_fim - t_inicio:.2f}s -> {exc.reason}")
        return

    t_fim = time.perf_counter()
    ttfb = (t_primeiro_byte - t_inicio) if t_primeiro_byte else (t_fim - t_inicio)
    tempo_total = t_fim - t_inicio
    tempo_transferencia = max(0.0, tempo_total - ttfb)
    tamanho_kb = len(dados) / 1024.0
    eh_pdf = bytes(dados[:4]) == b"%PDF"

    print("\n=== RESULTADO DO DIAGNÓSTICO ===")
    print(f"Status HTTP         : {status}")
    print(f"TTFB (espera server): {ttfb:.2f} s")
    print(f"Transferência corpo  : {tempo_transferencia:.2f} s")
    print(f"Tempo total         : {tempo_total:.2f} s")
    print(f"Tamanho recebido    : {tamanho_kb:.1f} KB ({len(dados)} bytes)")
    print(f"Content-Type        : {resp_headers.get('Content-Type', 'não informado')}")
    print(f"Assinatura %PDF     : {'Sim' if eh_pdf else 'Não (pode ser JSON com URL, erro ou HTML)'}")

    if not eh_pdf and dados:
        print(f"Prévia do conteúdo  : {bytes(dados[:300]).decode('utf-8', errors='replace')}")


if __name__ == "__main__":
    medir_requisicao(URL_ENDPOINT, METODO, HEADERS, PAYLOAD)