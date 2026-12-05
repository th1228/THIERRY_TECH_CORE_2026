# -*- coding: utf-8 -*-
import importlib.util
import os
import sys
import tempfile
from typing import Any, Callable, cast

os.system("")

VERDE = "\033[92m"
NEGRITO = "\033[1m"
RESET = "\033[0m"


def _verde(texto: str) -> str:
    return f"{VERDE}{NEGRITO}{texto}{RESET}"


raiz = os.getcwd()
for p in (raiz, os.path.join(raiz, "legal"), os.path.join(raiz, "core")):
    if os.path.isdir(p) and p not in sys.path:
        sys.path.insert(0, p)

spec = importlib.util.spec_from_file_location("main_test", os.path.join(raiz, "main.py"))
if spec is None or spec.loader is None:
    raise RuntimeError("Não foi possível carregar main.py")

mod = cast(Any, importlib.util.module_from_spec(spec))
spec.loader.exec_module(mod)

lic_mod: Any
try:
    import licenca as _lic_a  # type: ignore[import-not-found]
    lic_mod = _lic_a
except ImportError:
    import licencas as _lic_b  # type: ignore[import-not-found]
    lic_mod = _lic_b

reservar_fn = cast(Callable[..., dict[str, Any]], lic_mod.reservar_vaga_exclusiva)
processar_fn = cast(Callable[..., dict[str, Any]], mod.processar_webhook_pagamento_licenca)

tmp = tempfile.TemporaryDirectory()
try:
    lic_mod.ARQUIVO_REGISTRO_LICENCAS = os.path.join(tmp.name, "sim_tokens.json")
    lic_mod.ARQUIVO_LOCK_LICENCAS = os.path.join(tmp.name, "sim_tokens.lock")

    res = reservar_fn("Simulacao Main", "MC", "global_eur", 1, 43.7384, 7.4246)
    reserva_id = str(res["reserva_id"])

    ok = processar_fn(
        event_id="evt_main_sim_01",
        tipo_evento="checkout.session.completed",
        reserva_id=reserva_id,
        payload_verificado={"id": "evt_main_sim_01", "type": "checkout.session.completed"},
        assinatura_valida=True,
    )
    dup = processar_fn(
        event_id="evt_main_sim_01",
        tipo_evento="checkout.session.completed",
        reserva_id=reserva_id,
        payload_verificado={"id": "evt_main_sim_01", "type": "checkout.session.completed"},
        assinatura_valida=True,
    )
    ref = processar_fn(
        event_id="evt_main_sim_02",
        tipo_evento="charge.refunded",
        reserva_id=reserva_id,
        payload_verificado={"id": "evt_main_sim_02", "type": "charge.refunded"},
        assinatura_valida=True,
    )

    print(_verde(f"RESERVA: {res.get('status')} {res.get('reserva_id')}"))
    print(_verde(f"PAGO: {ok.get('status')} {ok.get('tokens_criados')}"))
    print(_verde(f"DUPLICADO: {dup.get('status')}"))
    print(_verde(f"ESTORNO: {ref.get('status')} | VAGAS_LIVRES: {ref.get('vagas_disponiveis_mundo')}"))
finally:
    tmp.cleanup()