# -*- coding: utf-8 -*-

# _TTC_HOOK_SANITIZADOR_V2
import copy
import hashlib
import json
import os
import re as _ttc_re
import threading
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


def _ttc_limpar_texto(txt, lang="EN"):
    if not isinstance(txt, str):
        return txt
    subs_bloq = [
        (r"cutaneous irritation\s*simplex\s*virale?", "cutaneous sensitivity"),
        (r"simplex\s*virale?", "viral sensitivity"),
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
            (r"\bqueda de cabelo\b", "hair shedding"),
            (r"\bqueda hair\b", "hair shedding"),
            (r"\bqueda\b", "shedding"),
        ]
        for pat, rep in subs_en:
            txt = _ttc_re.sub(pat, rep, txt, flags=_ttc_re.IGNORECASE)
    txt = _ttc_re.sub(r"\.\s+([A-Z])", r".\n\n\1", txt)
    return txt


"""
===========================================================================
THIERRY TECHNOLOGY CONCEPT GLOBAL © 2026 | ALL RIGHTS RESERVED
MIBO SOVEREIGN INTELLIGENCE FRAMEWORK - PROPRIETARY TECH DIRECTIVES
===========================================================================
Modulo: memoria_comum.py
Sistema: Thierry Technology Concept Global - Sovereign C2 Defense Engine
Versao: 1.5.0 - Thread-Safe State Manager, Chain Audit & Shared Memory Bridge
"""

MAX_HISTORICO_BIOMETRICO = 50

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

    def __init__(self, arquivo_estado: Optional[str] = None, lang: str = "PT") -> None:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        default_path = os.path.join(base_dir, "estado_sistema.json")
        self.arquivo_estado = arquivo_estado or default_path
        self.lang = lang
        self.lock = threading.Lock()
        self.fila_tarefas: List[Any] = []
        self.dados: Dict[str, Any] = {}
        self._carregar_estado()
        print("[MEMORIA] Gerente de Filas e Estado ativado com sucesso.")

    def adicionar_tarefa(self, tarefa: Any) -> None:
        with self.lock:
            self.fila_tarefas.append(tarefa)
            print(f"[MEMORIA] Tarefa '{tarefa}' adicionada a fila.")

    def pegar_proxima_tarefa(self) -> Any:
        with self.lock:
            if self.fila_tarefas:
                return self.fila_tarefas.pop(0)
            return None

    def salvar_dados(self, chave: str, valor: Any) -> bool:
        with self.lock:
            if chave == "motor_biometrico_atual" and isinstance(valor, dict):
                self._registrar_cadeia_biometrica_locked(valor)
            self.dados[chave] = valor
            self._salvar_estado()
            return True

    def registrar(self, chave: str, valor: Any) -> bool:
        return self.salvar_dados(chave, valor)

    def obter_dados(self, chave: str) -> Any:
        with self.lock:
            return copy.deepcopy(self.dados.get(chave))

    def ler_dados(self, chave: Optional[str] = None) -> Any:
        with self.lock:
            if chave:
                return copy.deepcopy(self.dados.get(chave))
            return copy.deepcopy(self.dados)

    def obter_historico_biometrico(self, limite: int = 20) -> List[Dict[str, Any]]:
        with self.lock:
            hist = self.dados.get("historico_biometrico")
            if not isinstance(hist, list):
                return []
            return copy.deepcopy(hist[-max(1, int(limite)) :])

    def exportar_estado_completo(self) -> Dict[str, Any]:
        with self.lock:
            return copy.deepcopy(self.dados)

    def obter_para_destino(self, destino: str, chave: Optional[str] = None) -> Any:
        with self.lock:
            base = copy.deepcopy(self.dados)

        dest = (destino or "").strip().lower()
        if dest in ("motor_4", "carta", "motor_6", "contrato"):
            filtrado = {k: v for k, v in base.items() if k not in _BLOQUEIO_CARTA_CONTRATO}
        elif dest in ("motor_3", "tricologia"):
            filtrado = {
                k: v
                for k, v in base.items()
                if k in _CHAVES_TRICOLOGIA or k not in _BLOQUEIO_CARTA_CONTRATO
            }
        else:
            filtrado = base

        return filtrado.get(chave) if chave else filtrado

    def _registrar_cadeia_biometrica_locked(self, payload: Dict[str, Any]) -> None:
        hist = self.dados.get("historico_biometrico")
        if not isinstance(hist, list):
            hist = []

        hash_atual = payload.get("hash_integridade")
        if not hash_atual:
            canon = json.dumps(payload, sort_keys=True, ensure_ascii=True, separators=(",", ":")).encode("utf-8")
            hash_atual = hashlib.sha256(canon).hexdigest()

        hash_anterior = hist[-1].get("hash_integridade") if hist else None
        gate = payload.get("quality_gate") if isinstance(payload.get("quality_gate"), dict) else {}
        pose = payload.get("pose_3d") if isinstance(payload.get("pose_3d"), dict) else {}
        assimetria = payload.get("assimetria") if isinstance(payload.get("assimetria"), dict) else {}

        registro = {
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "hash_integridade": hash_atual,
            "hash_anterior": hash_anterior,
            "fonte_ipd": payload.get("fonte_ipd"),
            "quality_gate_status": gate.get("status", "SEM_GATE"),
            "quality_gate_aprovado": bool(gate.get("aprovado", False)),
            "pose_3d": pose,
            "assimetria": assimetria,
            "refletancia_pele": payload.get("refletancia_pele"),
            "agua_estimada": payload.get("agua_estimada"),
        }

        if hist and hist[-1].get("hash_integridade") == hash_atual:
            return

        hist.append(registro)
        self.dados["historico_biometrico"] = hist[-MAX_HISTORICO_BIOMETRICO:]

    def _salvar_estado(self) -> None:
        try:
            pasta = os.path.dirname(self.arquivo_estado)
            if pasta:
                os.makedirs(pasta, exist_ok=True)
            tmp_path = f"{self.arquivo_estado}.tmp"
            with open(tmp_path, "w", encoding="utf-8") as f:
                json.dump(self.dados, f, indent=2, ensure_ascii=False)
            os.replace(tmp_path, self.arquivo_estado)
        except Exception as e:
            print(f"[ERRO MEMORIA] Falha ao persistir estado em disco: {e}")

    def _carregar_estado(self) -> None:
        if os.path.exists(self.arquivo_estado):
            try:
                with open(self.arquivo_estado, "r", encoding="utf-8") as f:
                    carregado = json.load(f)
                    self.dados = carregado if isinstance(carregado, dict) else {}
            except Exception as e:
                print(
                    f"[AVISO MEMORIA] Nao foi possivel ler {self.arquivo_estado}: {e}. "
                    "Inicializando estado vazio."
                )
                self.dados = {}


# --- APELIDOS E INSTANCIAS DE COMPATIBILIDADE ---
MemoriaComumEcossistema = MemoriaComum

instancia_memoria = MemoriaComum()
memoria_global = instancia_memoria
memoria_comum = instancia_memoria
memoria_de_escor_comum = instancia_memoria