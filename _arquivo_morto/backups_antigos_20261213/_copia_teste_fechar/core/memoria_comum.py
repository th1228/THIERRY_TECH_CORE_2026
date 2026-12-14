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
"""
Modulo: memoria_comum.py
Sistema: Thierry Technology Concept Global - Sovereign C2 Defense Engine
Versao: 1.4.1 - Thread-Safe State Manager & Shared Memory Bridge
"""

import copy
import json
import os
import threading
from typing import Any, Dict, Optional

_BLOQUEIO_CARTA_CONTRATO = {
    "analise_gemini",
    "analise_gemini_recente",
    "analise_gemini_carta",
    "parecer_carta",
    "secoes_dossie_json",
    "secoes_json",
    "diagnostico_estrutural",
    "analise_dermica_hsv",
    "projecao_temporal",
    "recomendacao_tecnica",
    "secao_tricologia",
    "dados_tricologia_isolados",
    "secao_financeiro",
    "contexto_biometrico_parametrico",
    "evolucao_longitudinal",
    "projecao_ciclos",
}

_CHAVES_TRICOLOGIA = {
    "dados_tricologia",
    "tricologia",
    "secao_tricologia",
    "analise_capilar",
    "dados_tricologia_isolados",
    "diagnostico_estrutural",
    "projecao_temporal",
    "recomendacao_tecnica",
    "secoes_dossie_json",
    "secoes_json",
    "analise_gemini",
    "analise_gemini_recente",
}


class MemoriaComum:
    """
    Gerenciador Central de Estado e Fila de Tarefas com Thread-Safety.
    Atua como o Hub Unico de Leitura/Escrita para todos os motores do ecossistema.
    """

    def __init__(self, arquivo_estado: str = "estado_sistema.json", lang: str = "PT") -> None:
        self.arquivo_estado = arquivo_estado
        self.lang = lang
        self.lock = threading.Lock()
        self.fila_tarefas = []
        self.dados: Dict[str, Any] = {}
        self._carregar_estado()
        print("[MEMORIA] Gerente de Filas e Estado ativado com sucesso.")

    def adicionar_tarefa(self, tarefa: Any) -> None:
        """Adiciona uma nova tarefa na fila central com seguranca de thread."""
        with self.lock:
            self.fila_tarefas.append(tarefa)
            print(f"[MEMORIA] Tarefa '{tarefa}' adicionada a fila.")

    def pegar_proxima_tarefa(self) -> Any:
        """Retira e retorna a proxima tarefa da fila."""
        with self.lock:
            if self.fila_tarefas:
                return self.fila_tarefas.pop(0)
            return None

    def salvar_dados(self, chave: str, valor: Any) -> bool:
        """Salva dados no estado compartilhado com seguranca de thread."""
        with self.lock:
            self.dados[chave] = valor
            self._salvar_estado()
            return True

    def registrar(self, chave: str, valor: Any) -> bool:
        """Alias de compatibilidade para registro de dados na memoria comum."""
        return self.salvar_dados(chave, valor)

    def obter_dados(self, chave: str) -> Any:
        """Busca dados salvos na memoria comum pelo identificador de chave."""
        with self.lock:
            return copy.deepcopy(self.dados.get(chave))

    def ler_dados(self, chave: Optional[str] = None) -> Any:
        """
        Metodo universal de compatibilidade para atender motores legados
        ou chamadas diretas que passam ou nao uma chave.
        """
        with self.lock:
            if chave:
                return copy.deepcopy(self.dados.get(chave))
            return copy.deepcopy(self.dados)

    def exportar_estado_completo(self) -> Dict[str, Any]:
        """
        Retorna uma copia completa de todo o dicionario de estado.
        Ideal para o Orquestrador, LLM e Gerador de PDF extrairem todas as metricas de uma so vez.
        """
        with self.lock:
            return copy.deepcopy(self.dados)

    def obter_para_destino(self, destino: str, chave: Optional[str] = None) -> Any:
        """Entrega dados filtrados por destino ('motor_1'..'motor_6', 'carta', 'contrato', 'tricologia')."""
        with self.lock:
            base = copy.deepcopy(self.dados)

        dest = (destino or "").strip().lower()
        if dest in ("motor_4", "carta", "motor_6", "contrato"):
            filtrado = {k: v for k, v in base.items() if k not in _BLOQUEIO_CARTA_CONTRATO}
        elif dest in ("motor_3", "tricologia"):
            filtrado = {k: v for k, v in base.items() if k in _CHAVES_TRICOLOGIA or k not in _BLOQUEIO_CARTA_CONTRATO}
        else:
            filtrado = base

        return filtrado.get(chave) if chave else filtrado

    def _salvar_estado(self) -> None:
        """Persiste o dicionario de dados em disco como JSON (executado dentro do lock)."""
        try:
            with open(self.arquivo_estado, "w", encoding="utf-8") as f:
                json.dump(self.dados, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"[ERRO MEMORIA] Falha ao persistir estado em disco: {e}")

    def _carregar_estado(self) -> None:
        """Carrega o estado existente do disco para a memoria volatil."""
        if os.path.exists(self.arquivo_estado):
            try:
                with open(self.arquivo_estado, "r", encoding="utf-8") as f:
                    carregado = json.load(f)
                    self.dados = carregado if isinstance(carregado, dict) else {}
            except Exception as e:
                print(f"[AVISO MEMORIA] Nao foi possivel ler {self.arquivo_estado}: {e}. Inicializando estado vazio.")
                self.dados = {}


# --- APELIDOS E INSTANCIAS DE COMPATIBILIDADE ---
MemoriaComumEcossistema = MemoriaComum

# Instancias globais para exportacao e sincronizacao no ecossistema
instancia_memoria = MemoriaComum()
memoria_global = instancia_memoria