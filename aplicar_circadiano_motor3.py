# -*- coding: utf-8 -*-
from __future__ import annotations

from datetime import datetime
from pathlib import Path
import py_compile
import shutil


ALVO_BLOCO = (
    "    dados_retorno: dict = dados if isinstance(dados, dict) else {}\n"
    "    return dados_retorno"
)

INJECAO_BLOCO = """    dados_retorno: dict = dados if isinstance(dados, dict) else {}
    try:
        gt = dados_retorno.get("graficos_tricologia")
        if not isinstance(gt, dict):
            gt = {}
            dados_retorno["graficos_tricologia"] = gt
        if not gt.get("circadiano_decisao"):
            img_circ = ttc_anexar_circadiano_ao_pdf(
                None,
                pasta_saida=pasta_graficos,
                lang=lang,
                leitura_clinica=dados_retorno,
            )
            if img_circ and Path(str(img_circ)).is_file():
                gt["circadiano_decisao"] = str(img_circ)
    except Exception as _exc_circ:
        print(f"[AVISO CIRCADIANO] {_exc_circ}")
    return dados_retorno"""


def simular() -> bool:
    master = Path("core/gerador_dossies_master.py")
    if not master.exists():
        print("[SIMULACAO][ERRO] core/gerador_dossies_master.py não encontrado.")
        return False

    texto = master.read_text(encoding="utf-8", errors="replace")
    if ALVO_BLOCO not in texto:
        print("[SIMULACAO][ERRO] Bloco alvo em _preparar_pacote_motor_3 não encontrado.")
        return False

    if 'gt["circadiano_decisao"]' in texto:
        print("[SIMULACAO][OK] Ligação do circadiano já parece estar presente.")
        return True

    candidato = texto.replace(ALVO_BLOCO, INJECAO_BLOCO, 1)
    try:
        compile(candidato, str(master), "exec")
        print("[SIMULACAO][OK] Compilou em memória sem erros. Seguro para aplicar.")
        return True
    except SyntaxError as exc:
        print(f"[SIMULACAO][VAI DAR ERRO] Linha {exc.lineno}: {exc.msg}")
        return False


def aplicar() -> bool:
    if not simular():
        print("[APLICAR][ABORTADO] Simulação não passou.")
        return False

    master = Path("core/gerador_dossies_master.py")
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = Path(f"{master}.bak_motor3_{stamp}")
    shutil.copy2(master, backup)
    print(f"[BACKUP] Criado em: {backup.name}")

    original = master.read_text(encoding="utf-8", errors="replace")
    novo = original.replace(ALVO_BLOCO, INJECAO_BLOCO, 1)

    try:
        master.write_text(novo, encoding="utf-8")
        py_compile.compile(str(master), doraise=True)
        print("[APLICAR][OK] Aplicado e validado com sucesso.")
        return True
    except Exception as exc:
        shutil.copy2(backup, master)
        print(f"[ROLLBACK] Falhou ({exc}). Backup restaurado automaticamente.")
        return False


def voltar_atras() -> bool:
    backups = sorted(
        Path("core").glob("gerador_dossies_master.py.bak_motor3_*"),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    if not backups:
        print("[ROLLBACK][ERRO] Nenhum backup .bak_motor3 encontrado.")
        return False
    master = Path("core/gerador_dossies_master.py")
    shutil.copy2(backups[0], master)
    print(f"[ROLLBACK][OK] Restaurado a partir de: {backups[0].name}")
    return True


if __name__ == "__main__":
    aplicar()