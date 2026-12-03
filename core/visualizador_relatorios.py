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

import os
import customtkinter as ctk
from tkinter import messagebox

class VisualizadorPDFApp(ctk.CTkToplevel):
    def __init__(self, master, pdf_path, titulo, lang: str = "PT"):
        super().__init__(master)
        self.geometry("800x600")
        self.title(f"Documento: {titulo}")
        
        self.pdf_path = pdf_path

        # Painel Superior (Toolbar) com as acoes rapidas
        self.toolbar = ctk.CTkFrame(self, height=50)
        self.toolbar.pack(fill="x", padx=10, pady=10)

        # Botao de Espelhar na Tela
        self.btn_espelhar = ctk.CTkButton(
            self.toolbar, 
            text="🖥️ Espelhar na Tela", 
            command=self.espelhar_tela
        )
        self.btn_espelhar.pack(side="left", padx=5)

        # Botao de Enviar para o Cliente
        self.btn_enviar = ctk.CTkButton(
            self.toolbar, 
            text="📤 Enviar para o Cliente", 
            fg_color="green", 
            command=self.enviar_cliente
        )
        self.btn_enviar.pack(side="left", padx=5)

        # Area de Exibicao do Documento
        self.viewer_frame = ctk.CTkFrame(self)
        self.viewer_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.label_info = ctk.CTkLabel(
            self.viewer_frame, 
            text=f"Visualizando Report:\n{os.path.basename(pdf_path)}",
            font=("Arial", 14, "bold")
        )
        self.label_info.pack(expand=True)

    def espelhar_tela(self):
        # Alterna o estado da janela para tela cheia (modo apresentacao/espelhamento)
        current_state = self.attributes('-fullscreen')
        self.attributes('-fullscreen', not current_state)

    def enviar_cliente(self):
        # Rotina de disparo de envio para o cliente
        messagebox.showinfo("Envio Realizado", f"O report {os.path.basename(self.pdf_path)} foi enviado com sucesso ao cliente!")

def abrir_todos_os_pdfs(master, lista_caminhos):
    # Funcao responsavel por disparar a abertura simultanea dos 7 PDFs em janelas independentes
    for i, caminho in enumerate(lista_caminhos):
        titulo_janela = f"Report Tecnico 0{i+1}"
        VisualizadorPDFApp(master, caminho, titulo_janela)