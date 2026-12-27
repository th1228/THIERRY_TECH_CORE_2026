# -*- coding: utf-8 -*-
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _canonical_json(payload: Dict[str, Any]) -> bytes:
    return json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


class RegistradorEvolutivoTTC:
    """
    Registra execuções biométricas, evoluções e eventos comerciais em pasta local,
    com encadeamento SHA-256 e separação de identidade (pseudonimização).
    """

    def __init__(self, base_dir: str = "audit_ttc_logs") -> None:
        self.base_dir = Path(base_dir)
        self.capturas_dir = self.base_dir / "capturas"
        self.comercial_dir = self.base_dir / "comercial"
        self.indices_dir = self.base_dir / "indices"

        for d in (self.capturas_dir, self.comercial_dir, self.indices_dir):
            d.mkdir(parents=True, exist_ok=True)

        self.chain_file = self.indices_dir / "chain_head.json"
        self.comercial_log = self.comercial_dir / "eventos_comerciais.jsonl"
        self.mapa_sujeitos = self.indices_dir / "sujeitos_pseudonimizados.json"

    def _get_prev_hash(self) -> str:
        if not self.chain_file.exists():
            return "GENESIS_SHA256_00000000000000000000000000000000000000000000000000000000"
        data = json.loads(self.chain_file.read_text(encoding="utf-8"))
        return data.get("last_hash", "GENESIS")

    def _set_prev_hash(self, new_hash: str, seq: int) -> None:
        tmp = self.chain_file.with_suffix(".tmp")
        payload = {
            "seq": seq,
            "last_hash": new_hash,
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }
        tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, self.chain_file)

    @staticmethod
    def pseudonimizar_sujeito(identificador_bruto: str, salt_local: str) -> str:
        """Gera um ID estável sem gravar nome/documento em texto puro no log de auditoria."""
        return _sha256_bytes(f"{salt_local}:{identificador_bruto.strip().lower()}".encode("utf-8"))[:16]

    def registrar_execucao_biometrica(
        self,
        sujeito_ref: str,
        salt_local: str,
        versao_motor: str,
        metricas: Dict[str, Any],
        condicoes_captura: Dict[str, Any],
        etapa_evolucao: str = "T0",
        rotulo_opcional_nao_sensivel: Optional[str] = None,
        arquivos_anexos: Optional[Dict[str, str]] = None,
    ) -> Dict[str, Any]:
        sujeito_id = self.pseudonimizar_sujeito(sujeito_ref, salt_local)
        agora = datetime.now(timezone.utc)
        dia_pasta = self.capturas_dir / agora.strftime("%Y-%m-%d") / sujeito_id
        dia_pasta.mkdir(parents=True, exist_ok=True)

        hashes_anexos: Dict[str, str] = {}
        if arquivos_anexos:
            for nome, caminho in arquivos_anexos.items():
                p = Path(caminho)
                if p.exists() and p.is_file():
                    hashes_anexos[nome] = _sha256_bytes(p.read_bytes())

        prev_hash = self._get_prev_hash()
        seq = 1
        if self.chain_file.exists():
            seq = int(json.loads(self.chain_file.read_text(encoding="utf-8")).get("seq", 0)) + 1

        registro = {
            "seq": seq,
            "timestamp_utc": agora.isoformat(),
            "sujeito_id": sujeito_id,
            "rotulo_sessao": rotulo_opcional_nao_sensivel,
            "etapa_evolucao": etapa_evolucao,
            "versao_motor": versao_motor,
            "condicoes_captura": condicoes_captura,
            "metricas": metricas,
            "hashes_anexos": hashes_anexos,
            "prev_hash": prev_hash,
        }

        raw_bytes = _canonical_json(registro)
        entry_hash = _sha256_bytes(raw_bytes)
        registro["entry_hash"] = entry_hash

        nome_arquivo = f"{agora.strftime('%H%M%S')}_{etapa_evolucao}_{entry_hash[:12]}.json"
        destino = dia_pasta / nome_arquivo
        tmp = destino.with_suffix(".tmp")
        tmp.write_text(json.dumps(registro, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, destino)

        self._set_prev_hash(entry_hash, seq)
        return {"arquivo": str(destino), "sujeito_id": sujeito_id, "entry_hash": entry_hash, "seq": seq}

    def registrar_evento_comercial(
        self,
        lead_ref: str,
        salt_local: str,
        segmento: str,
        status_compra: str,  # ex.: "comprou_poc", "comprou_licenca", "nao_comprou", "em_negociacao"
        valor_estimado: float = 0.0,
        moeda: str = "BRL",
        motivo_perda_ou_objecao: str = "",
        origem_canal: str = "",
    ) -> Dict[str, Any]:
        lead_id = self.pseudonimizar_sujeito(lead_ref, salt_local)
        agora = datetime.now(timezone.utc)
        prev_hash = self._get_prev_hash()
        seq = 1
        if self.chain_file.exists():
            seq = int(json.loads(self.chain_file.read_text(encoding="utf-8")).get("seq", 0)) + 1

        evento = {
            "seq": seq,
            "timestamp_utc": agora.isoformat(),
            "tipo": "evento_comercial",
            "lead_id": lead_id,
            "segmento": segmento,
            "status_compra": status_compra,
            "valor_estimado": valor_estimado,
            "moeda": moeda,
            "motivo_perda_ou_objecao": motivo_perda_ou_objecao,
            "origem_canal": origem_canal,
            "prev_hash": prev_hash,
        }
        entry_hash = _sha256_bytes(_canonical_json(evento))
        evento["entry_hash"] = entry_hash

        with self.comercial_log.open("a", encoding="utf-8") as f:
            f.write(json.dumps(evento, ensure_ascii=False) + "\n")

        self._set_prev_hash(entry_hash, seq)
        return {"lead_id": lead_id, "entry_hash": entry_hash, "seq": seq}