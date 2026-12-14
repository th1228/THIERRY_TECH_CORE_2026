# -*- coding: utf-8 -*-

# _TTC_HOOK_SANITIZADOR_V2
import re as _ttc_re

def _ttc_limpar_texto(txt, lang="EN"):
    if not isinstance(txt, str):
        return txt
    subs_bloq = [
        (r"cutaneous irritation\s*simplex\s*virale?", "cutaneous sensitivity"),
        (r"simplex\s*virale?", "viral sensitivity"),
        (r"cutaneous irritation", "cutaneous irritation"),
    ]
    for pat, rep in subs_bloq:
        txt = _ttc_re.sub(pat, rep, txt, flags=_ttc_re.IGNORECASE)
    if str(lang).upper().startswith("EN"):
        subs_en = [
            (r"\bsuper financial return\b", "Executive ROI & Capital Valuation"),
            (r"\bselamento\b", "sealing"),
            (r"\brecomendacao\b", "recommendation"),
            (r"\bdiagnostico\b", "assessment"),
            (r"\bhidratacao\b", "hydration"),
            (r"\bprojecao\b", "projection"),
            (r"\blongevidade\b", "longevity"),
            (r"\bdensidade\b", "density"),
            (r"\bcapilar\b", "hair"),
            (r"\bfios\b", "strands"),
            (r"\bcouro cabeludo\b", "scalp tissue"),
            (r"\bqueda hair\b", "hair shedding"),
        ]
        for pat, rep in subs_en:
            txt = _ttc_re.sub(pat, rep, txt, flags=_ttc_re.IGNORECASE)
    txt = _ttc_re.sub(r"\.\s+([A-Z])", r".\n\n\1", txt)
    return txt

"""
===========================================================================
THIERRY TECHNOLOGY CONCEPT GLOBAL © 2026 | ALL RIGHTS RESERVED
MIBO SOVEREIGN INTELLIGENCE FRAMEWORK - PROPRIETARY TECH DIRECTIVE
===========================================================================
NOTICE: This software source code and its mathematical algorithms are the 
intellectual property of Thierry Technology Concept Global.

Unauthorized 
distribution, reverse engineering, or usage without a signed NDA/License 
agreement is strictly prohibited under international copyright frameworks.
===========================================================================
"""

import sys
import os
import json
import asyncio
import random
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
import uvicorn
from dotenv import load_dotenv

# Carrega o .env
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '..', '.env'))

app = FastAPI()

def verificar_sessao_ativa():
    try:
        caminho_sessao = os.path.join(os.path.dirname(__file__), 'sessao.json')
        with open(caminho_sessao, 'r') as f:
            data = json.load(f)
            return data.get("ativo") == True
    except Exception:
        return False

# Interface Basica
INTERFACE_HUD_HTML = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <title>TTC Global</title>
</head>
<body style="background: #040814; color: white; display: flex; align-items: center; justify-content: center; height: 100vh; font-family: sans-serif;">
    <h1>SISTEMA TTC GLOBAL ONLINE</h1>
    <script>
        const socket = new WebSocket("ws://" + window.location.host + "/ws/dados");
        socket.onmessage = function(event) {
            const dados = JSON.parse(event.data);
            if(dados.status === "DENIED") { window.location.reload(); }
        };
    </script>
</body>
</html>
"""

@app.get("/")
async def pagina_principal():
    if not verificar_sessao_ativa():
        return HTMLResponse("<h1>ACESSO NEGADO</h1>", status_code=403)
    return HTMLResponse(INTERFACE_HUD_HTML)

@app.websocket("/ws/dados")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            if not verificar_sessao_ativa():
                await websocket.send_text(json.dumps({"status": "DENIED"}))
                break
            await asyncio.sleep(1)
    except WebSocketDisconnect:
        print("Sessao encerrada.")

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)