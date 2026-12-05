# -*- coding: utf-8 -*-
import argparse
import ast
import importlib.util
import os
import shutil
import sys
import tempfile
from datetime import datetime

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
MAIN_PATH = os.path.join(SCRIPT_DIR, "main.py")
BACKUP_DIR = os.path.join(SCRIPT_DIR, "backups_webhook_conexao")
MARCADOR_INICIO = "# === CONEXAO_LICENCAS_WEBHOOK_TCC ==="
MARCADOR_FIM = "# === FIM_CONEXAO_LICENCAS_WEBHOOK_TCC ==="

BLOCO_IMPORT = f"""{MARCADOR_INICIO}
from pathlib import Path as _TCCPath
_tcc_base = str(BASE_DIR) if "BASE_DIR" in globals() else str(_TCCPath(__file__).resolve().parent)
for _p in (_tcc_base, str(_TCCPath(_tcc_base) / "legal"), str(_TCCPath(_tcc_base) / "core")):
    if os.path.isdir(_p) and _p not in sys.path:
        sys.path.insert(0, _p)

try:
    from licenca import processar_webhook_pagamento_licenca, reservar_vaga_exclusiva  # type: ignore
except ImportError:
    try:
        from licencas import processar_webhook_pagamento_licenca, reservar_vaga_exclusiva  # type: ignore
    except ImportError:
        processar_webhook_pagamento_licenca = None
        reservar_vaga_exclusiva = None
{MARCADOR_FIM}"""


def fazer_backup():
    os.makedirs(BACKUP_DIR, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    destino = os.path.join(BACKUP_DIR, f"main_{stamp}.py.bak")
    shutil.copy2(MAIN_PATH, destino)
    return destino


def reverter_main():
    if not os.path.isdir(BACKUP_DIR):
        raise FileNotFoundError("Pasta de backups não encontrada.")
    backups = sorted(
        [f for f in os.listdir(BACKUP_DIR) if f.startswith("main_") and f.endswith(".py.bak")],
        reverse=True,
    )
    if not backups:
        raise FileNotFoundError("Nenhum backup encontrado para reverter.")
    mais_recente = os.path.join(BACKUP_DIR, backups[0])
    shutil.copy2(mais_recente, MAIN_PATH)
    with open(MAIN_PATH, "r", encoding="utf-8", errors="replace") as f:
        ast.parse(f.read())
    return mais_recente


def _limpar_blocos_antigos(codigo):
    while MARCADOR_INICIO in codigo and MARCADOR_FIM in codigo:
        i = codigo.find(MARCADOR_INICIO)
        j = codigo.find(MARCADOR_FIM, i) + len(MARCADOR_FIM)
        if j < len(codigo) and codigo[j : j + 1] == "\n":
            j += 1
        codigo = codigo[:i] + codigo[j:]
    return codigo


def conectar_main():
    if not os.path.isfile(MAIN_PATH):
        raise FileNotFoundError(f"main.py não encontrado em: {MAIN_PATH}")

    backup_path = fazer_backup()
    with open(MAIN_PATH, "r", encoding="utf-8", errors="replace") as f:
        codigo = _limpar_blocos_antigos(f.read())

    if "load_dotenv()" in codigo:
        codigo = codigo.replace("load_dotenv()", f"load_dotenv()\n{BLOCO_IMPORT}", 1)
    else:
        codigo = BLOCO_IMPORT + "\n\n" + codigo

    alvo_fn = "async def stripe_webhook_producao("
    idx_fn = codigo.find(alvo_fn)
    if idx_fn == -1:
        raise RuntimeError("Função stripe_webhook_producao não encontrada no main.py.")

    trecho_apos_fn = codigo[idx_fn:]
    linha_moeda = "moeda = data_object.get('currency', 'brl').upper()"
    if linha_moeda not in trecho_apos_fn:
        linha_moeda = 'moeda = data_object.get("currency", "brl").upper()'
    if linha_moeda not in trecho_apos_fn:
        raise RuntimeError("Linha 'moeda = ...' não encontrada dentro de stripe_webhook_producao.")

    pos_moeda_rel = trecho_apos_fn.find(linha_moeda)
    pos_moeda_abs = idx_fn + pos_moeda_rel
    inicio_linha = codigo.rfind("\n", 0, pos_moeda_abs) + 1
    indent = codigo[inicio_linha:pos_moeda_abs]
    fim_linha_moeda = codigo.find("\n", pos_moeda_abs)
    if fim_linha_moeda == -1:
        fim_linha_moeda = len(codigo)

    bloco_hook = (
        f"\n{indent}{MARCADOR_INICIO}\n"
        f"{indent}_meta = data_object.get('metadata') or {{}}\n"
        f"{indent}_reserva_id = _meta.get('reserva_id') or data_object.get('client_reference_id')\n"
        f"{indent}_assinatura_ok = bool(endpoint_secret and sig_header)\n"
        f"{indent}resultado_licenca = None\n"
        f"{indent}if _reserva_id and callable(processar_webhook_pagamento_licenca):\n"
        f"{indent}    resultado_licenca = processar_webhook_pagamento_licenca(\n"
        f"{indent}        event_id=event.get('id'),\n"
        f"{indent}        tipo_evento=event_type,\n"
        f"{indent}        reserva_id=_reserva_id,\n"
        f"{indent}        payload_verificado=dict(event),\n"
        f"{indent}        assinatura_valida=_assinatura_ok,\n"
        f"{indent}    )\n"
        f"{indent}{MARCADOR_FIM}"
    )

    codigo_novo = codigo[:fim_linha_moeda] + bloco_hook + codigo[fim_linha_moeda:]
    ast.parse(codigo_novo)

    with open(MAIN_PATH, "w", encoding="utf-8") as f:
        f.write(codigo_novo)

    return backup_path, "conectado_com_sucesso"


def simular_fluxo():
    spec = importlib.util.spec_from_file_location("main_sim", MAIN_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("Não foi possível criar ModuleSpec para main.py.")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    assert callable(mod.processar_webhook_pagamento_licenca), "processar_webhook_pagamento_licenca não carregou"
    assert callable(mod.reservar_vaga_exclusiva), "reservar_vaga_exclusiva não carregou"

    for _p in (SCRIPT_DIR, os.path.join(SCRIPT_DIR, "legal"), os.path.join(SCRIPT_DIR, "core")):
        if os.path.isdir(_p) and _p not in sys.path:
            sys.path.insert(0, _p)

    try:
        import licenca as lic_mod  # type: ignore
    except ImportError:
        import licencas as lic_mod  # type: ignore

    tmp = tempfile.TemporaryDirectory()
    try:
        lic_mod.ARQUIVO_REGISTRO_LICENCAS = os.path.join(tmp.name, "sim_tokens.json")
        lic_mod.ARQUIVO_LOCK_LICENCAS = os.path.join(tmp.name, "sim_tokens.lock")

        res = lic_mod.reservar_vaga_exclusiva("Simulacao Cliente", "MC", "global_eur", 1, 43.7384, 7.4246)
        assert res.get("status") == "reservado", f"Falha na reserva: {res}"

        ok = mod.processar_webhook_pagamento_licenca(
            event_id="evt_sim_100",
            tipo_evento="checkout.session.completed",
            reserva_id=res["reserva_id"],
            payload_verificado={"id": "evt_sim_100", "type": "checkout.session.completed"},
            assinatura_valida=True,
        )
        dup = mod.processar_webhook_pagamento_licenca(
            event_id="evt_sim_100",
            tipo_evento="checkout.session.completed",
            reserva_id=res["reserva_id"],
            payload_verificado={"id": "evt_sim_100", "type": "checkout.session.completed"},
            assinatura_valida=True,
        )
        ref = mod.processar_webhook_pagamento_licenca(
            event_id="evt_sim_101",
            tipo_evento="charge.refunded",
            reserva_id=res["reserva_id"],
            payload_verificado={"id": "evt_sim_101", "type": "charge.refunded"},
            assinatura_valida=True,
        )

        print("SIM_RESERVA:", res.get("status"), res.get("reserva_id"))
        print("SIM_PAGO:", ok.get("status"), ok.get("tokens_criados"))
        print("SIM_DUPLICADO:", dup.get("status"))
        print("SIM_ESTORNO:", ref.get("status"), "| VAGAS_DISP:", ref.get("vagas_disponiveis_mundo"))
    finally:
        tmp.cleanup()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--reverter", action="store_true", help="Restaura o main.py do backup mais recente")
    args = parser.parse_args()

    if args.reverter:
        restaurado = reverter_main()
        print("REVERTIDO_COM_SUCESSO:", restaurado)
    else:
        bak, status = conectar_main()
        print("BACKUP_CRIADO:", bak)
        print("STATUS_CONEXAO:", status)
        simular_fluxo()
        print("RESULTADO_FINAL: TUDO CONECTADO E SIMULADO SEM ERROS")