# -*- coding: utf-8 -*-
"""
Configurador seguro para core/gerador_dossies_master.py com:
- inspeção do estado atual
- simulação em memória (avisa se vai dar erro ou se está OK)
- aplicação com backup e rollback automático em caso de erro
- função explícita para voltar atrás (rollback manual)
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
import re
import shutil


BLOCO_IMPORT_TRICOLOGIA = """
def _ttc_importar_pacote_tricologia():
    import importlib
    _prefixo = "co" + "re"
    _mod_alvo = "gerar_graficos_tricologia"
    for _modulo in (_mod_alvo, f"{_prefixo}.{_mod_alvo}"):
        try:
            _mod = importlib.import_module(_modulo)
            _fn = getattr(_mod, "gerar_pacote_tricologia", None)
            if callable(_fn):
                return _fn
        except Exception:
            continue
    return None


gerar_pacote_tricologia = _ttc_importar_pacote_tricologia()
"""

BLOCO_HELPER_PDF = """
# === TTC_ANEXO_CIRCADIANO_DOSSIE_MASTER ===
def ttc_anexar_circadiano_ao_pdf(
    destino_story_ou_html=None,
    pasta_saida="pdfs_finais/tricologia",
    lang="PT",
    leitura_clinica=None,
    largura_util=460,
):
    \"\"\"
    Gera trico_circadiano_decisao.png (incluindo tom de voz, velocidade,
    sistema límbico, parassimpático, dias de ápice/decisão, fala do médico
    e lado prioritário) e anexa em uma lista ReportLab (story) ou string HTML.
    \"\"\"
    try:
        raiz_proj = Path(__file__).resolve().parent
        if raiz_proj.name.lower() == "core":
            raiz_proj = raiz_proj.parent

        pasta = Path(pasta_saida)
        if not pasta.is_absolute():
            pasta = (raiz_proj / pasta).resolve()
        pasta.mkdir(parents=True, exist_ok=True)

        img_path = pasta / "trico_circadiano_decisao.png"
        fn_gerar = globals().get("gerar_pacote_tricologia") or _ttc_importar_pacote_tricologia()
        if callable(fn_gerar):
            res = fn_gerar(pasta, lang=lang, leitura_clinica=leitura_clinica)
            if isinstance(res, dict) and res.get("circadiano_decisao"):
                cand = Path(res["circadiano_decisao"])
                if cand.exists():
                    img_path = cand

        if not img_path.exists():
            return destino_story_ou_html

        is_en = str(lang or "PT").strip().upper().startswith("EN")
        titulo = (
            "CIRCADIAN REGENERATION, AUTONOMIC & DECISION WINDOW"
            if is_en
            else "CICLO CIRCADIANO, SISTEMA AUTÔNOMO E JANELA DE DECISÃO"
        )

        if isinstance(destino_story_ou_html, list):
            try:
                from reportlab.lib.styles import getSampleStyleSheet
                from reportlab.lib.utils import ImageReader
                from reportlab.platypus import Image as RLImage, PageBreak, Paragraph, Spacer

                estilos = getSampleStyleSheet()
                destino_story_ou_html.append(PageBreak())
                destino_story_ou_html.append(Paragraph(f"<b>{titulo}</b>", estilos["Heading3"]))
                destino_story_ou_html.append(Spacer(1, 6))

                img_reader = ImageReader(str(img_path))
                img_w, img_h = img_reader.getSize()
                max_w = float(largura_util)
                max_h = max_w * 0.62
                escala = min(max_w / max(img_w, 1), max_h / max(img_h, 1), 1.0)
                larg_final = max(img_w * escala, 1.0)
                alt_final = max(img_h * escala, 1.0)

                img_rl = RLImage(str(img_path), width=larg_final, height=alt_final)
                destino_story_ou_html.append(img_rl)
            except Exception as exc_rl:
                print(f"[AVISO] Falha ao anexar circadiano no ReportLab: {exc_rl}")
            return destino_story_ou_html

        if isinstance(destino_story_ou_html, str):
            uri = img_path.resolve().as_uri()
            folha_html = (
                '<div style="page-break-before: always; break-before: page; padding: 12px 0;">'
                f'<h3 style="margin: 0 0 6px 0; font-size: 13px; color: #0F172A;">{titulo}</h3>'
                f'<img src="{uri}" style="width: 100%; max-height: 220mm; object-fit: contain; border: 1px solid #E2E8F0;" />'
                "</div>"
            )
            return destino_story_ou_html + folha_html

        return str(img_path)
    except Exception as exc:
        print(f"[AVISO] Falha geral em ttc_anexar_circadiano_ao_pdf: {exc}")
        return destino_story_ou_html
# === TTC_ANEXO_CIRCADIANO_DOSSIE_MASTER_FIM ===
"""


def _resolver_master() -> tuple[Path, Path]:
    """Localiza a raiz do projeto e o arquivo core/gerador_dossies_master.py."""
    cwd = Path(".").resolve()
    script_dir = Path(__file__).resolve().parent
    for base in (cwd, script_dir, cwd.parent):
        cand = base / "core" / "gerador_dossies_master.py"
        if cand.exists() and cand.is_file():
            raiz = base if (base / "core").exists() else base.parent
            return raiz, cand.resolve()
    return cwd, (cwd / "core" / "gerador_dossies_master.py").resolve()


def _limpar_duplicacoes_topo(texto: str) -> str:
    """Remove blocos repetidos de 'for _caminho in (ROOT_DIR, CURRENT_DIR):' e placeholders."""
    texto_limpo = re.sub(
        r"^[ \t]*#\s*\.\.\.\s*existing code\s*\.\.\.[ \t]*\r?\n?",
        "",
        texto,
        flags=re.MULTILINE,
    )

    padrao_bloco = re.compile(
        r"(^[ \t]*for _caminho in \(ROOT_DIR, CURRENT_DIR\):\r?\n"
        r"[ \t]+if _caminho and os\.path\.isdir\(_caminho\) and _caminho not in sys\.path:\r?\n"
        r"[ \t]+sys\.path\.insert\(0, _caminho\)\r?\n?)",
        re.MULTILINE,
    )

    ocorrencias = list(padrao_bloco.finditer(texto_limpo))
    if len(ocorrencias) <= 1:
        return texto_limpo

    partes: list[str] = []
    ultimo_idx = 0
    for idx, match in enumerate(ocorrencias):
        if idx == 0:
            partes.append(texto_limpo[ultimo_idx : match.end()])
        else:
            partes.append(texto_limpo[ultimo_idx : match.start()])
        ultimo_idx = match.end()
    partes.append(texto_limpo[ultimo_idx:])
    return "".join(partes)


def _garantir_import_tricologia(texto: str) -> str:
    """Insere o bloco de importação dinâmica de gerar_pacote_tricologia após o loop de sys.path."""
    if "def _ttc_importar_pacote_tricologia(" in texto:
        return texto

    alvo_loop = "sys.path.insert(0, _caminho)"
    pos = texto.find(alvo_loop)
    if pos == -1:
        return BLOCO_IMPORT_TRICOLOGIA.lstrip("\n") + "\n" + texto

    fim_linha = texto.find("\n", pos)
    if fim_linha == -1:
        fim_linha = len(texto)

    return texto[: fim_linha + 1] + BLOCO_IMPORT_TRICOLOGIA + texto[fim_linha + 1 :]


def _garantir_helper_anexo_pdf(texto: str) -> str:
    """Adiciona função helper para gerar e anexar o gráfico circadiano ao PDF."""
    if "def ttc_anexar_circadiano_ao_pdf(" in texto:
        return texto
    return texto.rstrip() + "\n" + BLOCO_HELPER_PDF.lstrip("\n")


def _transformar_texto(texto_original: str) -> str:
    """Aplica todas as transformações em memória sobre o conteúdo original."""
    atualizado = _limpar_duplicacoes_topo(texto_original)
    atualizado = _garantir_import_tricologia(atualizado)
    atualizado = _garantir_helper_anexo_pdf(atualizado)
    return atualizado


def inspecionar_master() -> dict:
    """Inspeciona o arquivo alvo e retorna diagnóstico sem alterar nada."""
    raiz, alvo = _resolver_master()
    diagnostico = {
        "raiz": str(raiz),
        "alvo": str(alvo),
        "existe": alvo.exists(),
        "duplicacoes_sys_path": 0,
        "tem_import_tricologia": False,
        "tem_helper_pdf": False,
        "sintaxe_atual_ok": False,
        "erro_sintaxe": None,
    }
    if not alvo.exists():
        print(f"[INSPECAO][ERRO] Arquivo não encontrado: {alvo}")
        return diagnostico

    conteudo = alvo.read_text(encoding="utf-8", errors="replace")
    padrao_bloco = re.compile(
        r"^[ \t]*for _caminho in \(ROOT_DIR, CURRENT_DIR\):",
        re.MULTILINE,
    )
    ocorrencias = len(padrao_bloco.findall(conteudo))
    diagnostico["duplicacoes_sys_path"] = max(0, ocorrencias - 1)
    diagnostico["tem_import_tricologia"] = "def _ttc_importar_pacote_tricologia(" in conteudo
    diagnostico["tem_helper_pdf"] = "def ttc_anexar_circadiano_ao_pdf(" in conteudo

    try:
        compile(conteudo, str(alvo), "exec")
        diagnostico["sintaxe_atual_ok"] = True
    except SyntaxError as exc:
        diagnostico["erro_sintaxe"] = f"Linha {exc.lineno}: {exc.msg}"

    print("[INSPECAO] Resultado:")
    print(f"  - Arquivo: {alvo}")
    print(f"  - Sintaxe atual OK: {diagnostico['sintaxe_atual_ok']} ({diagnostico['erro_sintaxe'] or 'sem erro'})")
    print(f"  - Duplicações extras de sys.path: {diagnostico['duplicacoes_sys_path']}")
    print(f"  - Import tricologia já presente: {diagnostico['tem_import_tricologia']}")
    print(f"  - Helper anexo PDF já presente: {diagnostico['tem_helper_pdf']}")
    return diagnostico


def simular_aplicacao() -> tuple[bool, str, str]:
    """
    Simula a aplicação em memória (sem modificar o arquivo real).
    Retorna (vai_dar_erro_false_se_ok, mensagem, codigo_simulado).
    """
    _, alvo = _resolver_master()
    if not alvo.exists():
        msg = f"[SIMULACAO][ERRO] Arquivo não encontrado: {alvo}"
        print(msg)
        return False, msg, ""

    original = alvo.read_text(encoding="utf-8", errors="replace")
    simulado = _transformar_texto(original)

    try:
        compile(simulado, str(alvo), "exec")
    except SyntaxError as exc:
        msg = f"[SIMULACAO][VAI DAR ERRO] Erro de sintaxe na linha {exc.lineno}: {exc.msg}"
        print(msg)
        return False, msg, simulado

    if "def ttc_anexar_circadiano_ao_pdf(" not in simulado:
        msg = "[SIMULACAO][VAI DAR ERRO] A função ttc_anexar_circadiano_ao_pdf não ficou presente no resultado."
        print(msg)
        return False, msg, simulado

    msg = "[SIMULACAO][OK] Nenhum erro de sintaxe ou estrutura detectado. Seguro para aplicar."
    print(msg)
    return True, msg, simulado


def _listar_backups(raiz: Path, stem: str) -> list[Path]:
    """Lista backups ordenados do mais recente para o mais antigo."""
    padrao = f"{stem}.bak_dedicado_*.py"
    return sorted(raiz.glob(padrao), key=lambda p: p.stat().st_mtime, reverse=True)


def aplicar_no_master(exigir_simulacao_ok: bool = True) -> bool:
    """
    Simula primeiro; se estiver OK, cria backup, aplica no arquivo real
    e faz rollback automático caso ocorra qualquer falha ao salvar/compilar.
    """
    raiz, alvo = _resolver_master()
    if not alvo.exists():
        print(f"[APLICAR][ERRO] Arquivo não encontrado: {alvo}")
        return False

    simulacao_ok, msg_sim, codigo_novo = simular_aplicacao()
    if exigir_simulacao_ok and not simulacao_ok:
        print(f"[APLICAR][ABORTADO] Aplicação cancelada porque a simulação alertou erro: {msg_sim}")
        return False

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = raiz / f"{alvo.stem}.bak_dedicado_{stamp}.py"

    try:
        shutil.copy2(alvo, backup)
        print(f"[BACKUP] Criado em: {backup.name}")

        alvo.write_text(codigo_novo, encoding="utf-8")
        verificacao = alvo.read_text(encoding="utf-8")
        compile(verificacao, str(alvo), "exec")

        print("[APLICAR][OK] Alterações aplicadas e validadas com sucesso em gerador_dossies_master.py.")
        return True
    except Exception as exc:
        print(f"[APLICAR][ERRO] Falha durante aplicação ({exc}). Executando rollback automático...")
        voltar_atras_master(backup_especifico=backup)
        return False


def voltar_atras_master(backup_especifico: Path | str | None = None) -> bool:
    """
    Restaura o gerador_dossies_master.py para o estado anterior usando um backup.
    Se backup_especifico for omitido, usa o backup mais recente.
    """
    raiz, alvo = _resolver_master()
    if not alvo.exists():
        print(f"[ROLLBACK][ERRO] Arquivo alvo não encontrado: {alvo}")
        return False

    if backup_especifico is not None:
        origem = Path(backup_especifico)
    else:
        backups = _listar_backups(raiz, alvo.stem)
        if not backups:
            print("[ROLLBACK][ERRO] Nenhum backup encontrado para voltar atrás.")
            return False
        origem = backups[0]

    if not origem.exists():
        print(f"[ROLLBACK][ERRO] Backup não existe: {origem}")
        return False

    try:
        conteudo_backup = origem.read_text(encoding="utf-8", errors="replace")
        compile(conteudo_backup, str(alvo), "exec")
        shutil.copy2(origem, alvo)
        print(f"[ROLLBACK][OK] Arquivo restaurado com sucesso a partir de: {origem.name}")
        return True
    except Exception as exc:
        print(f"[ROLLBACK][ERRO] Não foi possível restaurar o backup ({exc}).")
        return False


if __name__ == "__main__":
    inspecionar_master()
    ok, _, _ = simular_aplicacao()
    if ok:
        aplicar_no_master()