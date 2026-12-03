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

# --- PONTE DE MEMORIA AUTOMATICA (THIERRY TECH) ---
try:
    from memoria_comum import instancia_memoria as memoria
except ImportError:
    try:
        from core.memoria_comum import instancia_memoria as memoria
    except ImportError:
        class MemoriaMock:
            def __init__(self):
                self._dados = {}

            def salvar_dados(self, chave, valor):
                self._dados[chave] = valor
                return True

            def registrar(self, chave, valor):
                self._dados[chave] = valor
                return True

            def ler_dados(self, chave):
                return self._dados.get(chave)
        memoria = MemoriaMock()
# ---------------------------------------------------

# -*- coding: utf-8 -*-
"""
THIERRY TECHNOLOGY CONCEPT GLOBAL - GARCOM/PONTE (FLASK APP)
Responsavel por servir o painel HTML, escutar os gatilhos dos botoes
e delegar a compilacao soberana para o main.py / motores de Monaco.
"""

from flask import Flask, render_template, request, send_file, jsonify
import os
import sys
from pathlib import Path

# Garante a resolucao correta dos caminhos na raiz do projeto
BASE_DIR = Path(__file__).resolve().parent
sys.path.append(str(BASE_DIR))

# Importa o script principal de orquestracao (main.py)
import main

app = Flask(__name__, template_folder='templates', static_folder='static')

@app.route('/')
def pagina_inicial():
    """Renderiza o painel web principal do ecossistema TCC Global."""
    return render_template('painel_web.html')

@app.route('/gerar-pdf', methods=['POST'])
def acao_gerar_pdf():
    """
    Rota acionada pelo painel HTML. 
    Captura os parametros do formulario/botao e delega a compilacao para o orquestrador do main.py.
    """
    try:
        # 1. Pega as informacoes enviadas pelo painel HTML (via form ou JSON)
        dados_html = request.form.to_dict()
        if not dados_html and request.is_json:
            dados_html = request.get_json() or {}

        print(f"[FLASK PONTE] Recebidos dados do painel HTML: {dados_html}")
        
        # Extrai os parametros com valores padrao seguros
        tipo_relatorio = dados_html.get('tipo', dados_html.get('report', 'modelo_matematico'))
        cliente = dados_html.get('cliente', 'THIERRY RODRIGUES')
        empresa = dados_html.get('empresa', 'TTC Global Corp')
        email = dados_html.get('email', 'theiry10rd@gmail.com')

        # 2. Delega a compilacao cirurgica diretamente para a funcao oficial do main.py
        caminho_do_pdf_str = main.compilar_pdf_especifico(
            tipo_limpo=tipo_relatorio,
            nome_cli=cliente,
            empresa_cli=empresa,
            email_cli=email
        )
        
        caminho_do_pdf = Path(caminho_do_pdf_str)

        # 3. Retorna o PDF gerado diretamente para o navegador do usuario
        if caminho_do_pdf and caminho_do_pdf.exists():
            return send_file(
                str(caminho_do_pdf), 
                mimetype='application/pdf',
                as_attachment=True,
                download_name=caminho_do_pdf.name
            )
        else:
            return jsonify({"status": "erro", "detalhe": "O arquivo PDF gerado nao foi encontrado no cofre."}), 404

    except (ValueError, KeyError, TypeError) as e:
        import traceback
        traceback.print_exc()
        return jsonify({"status": "erro", "detalhe": str(e)}), 500
    except (FileNotFoundError, PermissionError, OSError) as e:
        import traceback
        traceback.print_exc()
        return jsonify({"status": "erro", "detalhe": str(e)}), 500
    except RuntimeError as e:
        import traceback
        traceback.print_exc()
        return jsonify({"status": "erro", "detalhe": str(e)}), 500

if __name__ == '__main__':
    print("[FLASK APP] Inicializando Ponte Garcom na porta 5000...")
    app.run(host='127.0.0.1', port=5000, debug=True)
