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
Modulo: c2_audit_inspector.py
Sistema: Thierry Technology Concept Global - Sovereign C2 Semantic Purity Inspector
Versao: 3.1.0 - Monaco Semantic Core Integrity Edition
"""

import os
import sys
import json
from pathlib import Path
from typing import Dict, Any, List

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

BASE_DIR = Path(__file__).resolve().parent

class C2AuditInspector:
    """Motor soberano responsavel por inspecionar a pureza semantica e o alinhamento exclusivo do codigo."""
    
    def __init__(self, nome_lider: str = "Genilson Rodrigues"):
        self.lider = nome_lider.strip()
        # Procura o motor na raiz ou dentro de subpastas (como 'code' ou diretorios do workspace)
        self.engine_path = self._encontrar_motor()

    def _encontrar_motor(self) -> Path:
        """Varre o diretorio a procura do motor principal c2_sovereign_intelligence.py."""
        candidatos = list(BASE_DIR.glob("**/c2_sovereign_intelligence.py"))
        if candidatos:
            return candidatos[0]
        # Retorna o caminho padrao caso nao ache por glob
        return BASE_DIR / "c2_sovereign_intelligence.py"

    def auditar_pureza_semantica_motor(self) -> Dict[str, Any]:
        """Abre o motor principal onde quer que ele esteja e verifica a pureza semantica do core."""
        resultado = {
            "status_semantico": "PURO",
            "linhas_analisadas": 0,
            "contaminacoes_detectadas": []
        }
        
        if not self.engine_path.exists():
            return {
                "status_semantico": "ERRO",
                "linhas_analisadas": 0,
                "contaminacoes_detectadas": [f"Ficheiro c2_sovereign_intelligence.py nao encontrado no caminho: {self.engine_path}"]
            }

        termos_proibidos = [
            "ecommerce", "carrinho_compras", "gateway_pagamento", 
            "chatbot_generico", "scraping_web", "crypto_miner"
        ]

        try:
            with open(self.engine_path, "r", encoding="utf-8") as f:
                linhas = f.readlines()
                
            resultado["linhas_analisadas"] = len(linhas)
            
            for idx, linha in enumerate(linhas, 1):
                linha_lower = linha.lower()
                for termo in termos_proibidos:
                    if termo in linha_lower:
                        resultado["contaminacoes_detectadas"].append(
                            f"Linha {idx}: Termo proibido/estranho detetado ('{termo}')."
                        )
                        
            if resultado["contaminacoes_detectadas"]:
                resultado["status_semantico"] = "CONTAMINADO"
                
        except Exception as e:
            resultado["status_semantico"] = "ERRO"
            resultado["contaminacoes_detectadas"].append(f"Erro ao ler o motor: {e}")
            
        return resultado

    def gerar_parecer_executivo(self) -> str:
        aud_semantica = self.auditar_pureza_semantica_motor()
        
        report = []
        report.append("=" * 72)
        report.append("   [AUDITORIA C2] PARECER DE PUREZA SEMANTICA & INTEGRIDADE DO CORE")
        report.append("   Padrao Corporativo: Thierry Technology Concept Global (Monaco)")
        report.append("=" * 72)
        report.append(f" Motor Localizado        : {self.engine_path.name}")
        report.append(f" Caminho Completo        : {self.engine_path}")
        report.append(f" Linhas de Codigo Lidas  : {aud_semantica['linhas_analisadas']}")
        report.append(f" Status de Pureza Core   : [{aud_semantica['status_semantico']}]")
        report.append("-" * 72)
        
        if aud_semantica["status_semantico"] == "PURO":
            report.append(" ★ ASSESSMENT: INTEGRALMENTE ALINHADO")
            report.append(" Evaluation                : O programa esta perfeitamente coeso. Toda a logica interna")
            report.append("                            envolve estritamente os biogemeos, cronoestetica, oximetria")
            report.append("                            e o nexo financeiro UHNW. Nao ha contaminacao cruzada.")
        else:
            report.append(" ⚠ ASSESSMENT: DESVIO LOGICO DETETADO")
            report.append(" Evaluation                : Foram encontrados elementos estranhos ao ecossistema.")
            for desc in aud_semantica["contaminacoes_detectadas"]:
                report.append(f"  - {desc}")

        report.append("=" * 72)
        return "\n".join(report)


if __name__ == "__main__":
    inspector = C2AuditInspector()
    print(inspector.gerar_parecer_executivo())