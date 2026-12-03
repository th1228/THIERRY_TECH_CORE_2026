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

# -*- coding: utf-8 -*-
import sys
import os

# --- CORRECAO DE CAMINHO E CONEXAO ESTRUTURAL ---
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.append(ROOT_DIR)

try:
    from memoria_comum import instancia_memoria as memoria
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
# -----------------------------------------------

"""
TTC GLOBAL - MOTOR DE FATURAMENTO E ORDEM DE PAGAMENTO GLOBAL
Localizacao: core/gerador_faturamento.py
"""
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
import time
from core.precificacao_motor import GerenciadorCotasGlobais
from core.gerenciador_geografico import gerente_geo

class GeradorFaturamento:
    def __init__(self, lang: str = "PT"):
        self.output_dir = "output"
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
        self.gerenciador_cotas = GerenciadorCotasGlobais()

    def gerar_ordem_pagamento_global(self):
        """Identifica o contexto atual e gera a ordem de pagamento real baseada na cota e regiao (Blindado contra None)."""
        try:
            pais_codigo = gerente_geo.obter("codigo_pais") or "BR"
            pais_nome = gerente_geo.obter("nome_pais") or "Brasil"
            
            cotas = self.gerenciador_cotas.obter_dados_cotas()
            
            # Fallback de seguranca se as cotas nao carregarem corretamente
            if not cotas or not isinstance(cotas, list):
                cota_selecionada = {
                    "id": "COTA-FALLBACK",
                    "mercado": "Global Standard",
                    "valor_brl": 50000.0,
                    "moeda": "R$"
                }
            else:
                # Selecao segura baseada no pais ativo com checagem de limites
                if pais_codigo == "BR":
                    cota_selecionada = cotas[0] if len(cotas) > 0 else cotas[0]
                elif "Estados Unidos" in str(pais_nome) or pais_codigo == "US":
                    cota_selecionada = next((c for c in cotas if "Estados Unidos" in str(c.get('mercado', ''))), cotas[min(7, len(cotas)-1)])
                elif "Monaco" in str(pais_nome) or pais_codigo == "MC":
                    cota_selecionada = next((c for c in cotas if "Monaco" in str(c.get('mercado', ''))), cotas[min(9, len(cotas)-1)])
                else:
                    cota_selecionada = cotas[min(3, len(cotas)-1)]

            id_cota = cota_selecionada.get('id', 'COTA-01')
            mercado_nome = cota_selecionada.get('mercado', 'Global')
            valor = cota_selecionada.get('valor_brl', 50000.0)
            moeda = cota_selecionada.get('moeda', 'R$')

            nome_arquivo = os.path.join(self.output_dir, f"Ordem_Pagamento_{id_cota}_{pais_codigo}.pdf")
            
            c = canvas.Canvas(nome_arquivo, pagesize=A4)
            largura, altura = A4
            
            # Design All Black / High-End
            c.setFillColorRGB(0.04, 0.04, 0.04)
            c.rect(0, 0, largura, altura, fill=1)
            
            # Detalhes Dourados / Texto
            c.setFillColorRGB(0.77, 0.62, 0.35) # #C5A059
            c.setFont("Helvetica-Bold", 16)
            c.drawString(50, altura - 60, "THIERRY GLOBAL TECH — SOBERANIA E AQUISICAO")
            
            c.setFont("Helvetica", 11)
            c.setFillColorRGB(1, 1, 1)
            c.drawString(50, altura - 95, f"Cota Vinculada: {id_cota} — {mercado_nome}")
            c.drawString(50, altura - 120, f"Jurisdicao / Regiao: {pais_nome} ({pais_codigo})")
            
            valor_fmt = f"{moeda} {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
            c.drawString(50, altura - 145, f"Valor da Licenca Global: {valor_fmt}")
            c.drawString(50, altura - 170, f"Timestamp de Issuance: {time.strftime('%d/%m/%Y %H:%M:%S')}")
            
            # Instrucoes de Liquidacao com sua Chave Pix / CNPJ
            c.setFillColorRGB(0.77, 0.62, 0.35)
            c.setFont("Helvetica-Bold", 13)
            c.drawString(50, altura - 220, "PROTOCOLO DE LIQUIDACAO FINANCEIRA CORPORATIVA:")
            
            c.setFont("Helvetica", 10)
            c.setFillColorRGB(0.85, 0.85, 0.85)
            c.drawString(50, altura - 250, "• Modalidade: Pix Direto de Alta Governanca / Conta PJ")
            c.drawString(50, altura - 275, f"• Chave Pix (CNPJ): 57.646.942/0001-69")
            c.drawString(50, altura - 300, "• Criptografia do No: Injecao de Hash Air-Gapped apos confirmacao de custodia")
            
            c.drawString(50, altura - 360, "Documento gerado automaticamente pelo ecossistema central de governanca.")
            
            c.save()
            caminho_absoluto = os.path.abspath(nome_arquivo)
            
            # Sincronizacao automatica com a Memoria Comum 🧠
            try:
                memoria.salvar_dados("ordem_pagamento", {
                    "id_cota": id_cota,
                    "mercado": mercado_nome,
                    "valor": valor,
                    "caminho_pdf": caminho_absoluto,
                    "status": "GERADO_COM_SUCESSO"
                })
            except Exception:
                pass

            print(f"[FATURAMENTO REAL] Dossie gerado para {pais_nome} ({id_cota}): {nome_arquivo}")
            return caminho_absoluto
            
        except Exception as e:
            print(f"[ERRO CRITICO NO FATURAMENTO] {e}")
            return None

# Instancia global para uso no ecossistema
_faturamento_global = GeradorFaturamento()

def processar(frame=None):
    """Funcao de compatibilidade direta com o orquestrador (main.py) 💻."""
    return _faturamento_global.gerar_ordem_pagamento_global()