import datetime
import re
import shutil
import sys
from pathlib import Path

import re as _re_raiz_tric_en

def _normalizar_decimal_raiz_en(texto: str, idioma:

str = 'EN') -> str:
    if not isinstance(texto, str) or not texto:
        return

texto
if not (idioma or '').strip().upper().startswith('EN'):
        return

texto
    protegido = _re_raiz_tric_en.sub(r'\b(\d{1.3}),(\d{3})(?!,\d{3})\b',

r'\1__RMIL__\2', texto)
    sem_data =

_re_raiz_tric_en.sub(r'\b(\d{1.2})\.(\d{1.2})\.(\d{2.4})\b',

r'\1__RDT__\2__RDT__\3', protegido)
    convertido =

_re_raiz_tric_en.sub(r'(?<![A-Za-z0-9_.])(\d+),(\d+)(?![A-Za-z0-9_])', r'\1.\2',

sem_data)
    return convertido.replace('__RDT__', '.').replace('__RMIL__', ',')ROOT = Path(".")
INDEX_PATH = ROOT / "index.html"
BACKUP_ROOT = ROOT / "backups_modal_voltar"

MARCADOR = "<!-- BOTAO_VOLTAR_SISTEMA_VIDEO_DEMO -->"
BLOCO_VOLTAR = f"""
{MARCADOR}
<div id="video-demo-footer-voltar" style="display:flex;justify-content:flex-end;align-items:center;padding:12px 16px 6px 16px;">
    <button type="button" id="btn-voltar-sistema-video" onclick="fecharVideoDemonstracaoModal()" style="padding:10px 18px;border-radius:8px;border:1px solid rgba(255,255,255,0.22);background:#111827;color:#ffffff;font-weight:600;cursor:pointer;">
        Voltar ao sistema
    </button>
</div>
"""


def fazer_backup() -> Path:
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    destino = BACKUP_ROOT / stamp
    destino.mkdir(parents=True, exist_ok=True)
    shutil.copy2(INDEX_PATH, destino / INDEX_PATH.name)
    return destino


def restaurar_ultimo_backup() -> None:
    if not BACKUP_ROOT.exists():
        print("[ERRO] Nenhuma pasta de backup encontrada em backups_modal_voltar.")
        return
    pastas = sorted([p for p in BACKUP_ROOT.iterdir() if p.is_dir()])
    if not pastas:
        print("[ERRO] Nenhuma pasta de backup disponível para restaurar.")
        return
    ultimo = pastas[-1]
    origem = ultimo / INDEX_PATH.name
    if not origem.exists():
        print(f"[ERRO] Arquivo de backup não encontrado em: {origem}")
        return
    shutil.copy2(origem, INDEX_PATH)
    print(f"[RESTAURADO] index.html <- {origem}")


def simular_insercao_botao(texto: str) -> tuple[str, bool, str]:
    if MARCADOR in texto or 'id="btn-voltar-sistema-video"' in texto:
        return texto, False, "O botão 'Voltar ao sistema' já existe dentro do modal de vídeo."

    # Procura o fechamento do <video id="main-demo-video" ... </video> dentro do modal
    padrao_video_close = re.compile(
        r'(<video\b[^>]*id=["\']main-demo-video["\'][^>]*>.*?</video>)',
        re.IGNORECASE | re.DOTALL,
    )
    m = padrao_video_close.search(texto)
    if not m:
        return texto, False, "Não encontrei <video id='main-demo-video'> no index.html."

    novo_texto = texto[: m.end()] + BLOCO_VOLTAR + texto[m.end() :]
    linha_inserida = texto[: m.end()].count("\n") + 1
    return novo_texto, True, f"Será inserido logo após <video id='main-demo-video'> (perto da linha {linha_inserida})."


def main() -> None:
    args = {a.lower() for a in sys.argv[1:]}
    if args & {"--reverter", "reverter", "--rollback"}:
        restaurar_ultimo_backup()
        return

    aplicar = bool(args & {"--apply", "apply"})

    if not INDEX_PATH.exists():
        print("[ERRO] index.html não encontrado na pasta atual.")
        return

    texto_orig = INDEX_PATH.read_text(encoding="utf-8")
    total_antes = len(texto_orig.splitlines())

    print("=== ETAPA 1: SIMULAÇÃO EM MEMÓRIA (SEM ALTERAR ARQUIVOS) ===")
    texto_sim, pode_alterar, detalhe = simular_insercao_botao(texto_orig)
    total_depois = len(texto_sim.splitlines())

    print(f"Status simulação : {'PRONTO PARA APLICAR' if pode_alterar else 'NADA A ALTERAR'}")
    print(f"Detalhe          : {detalhe}")
    print(f"Linhas antes     : {total_antes}")
    print(f"Linhas depois    : {total_depois}")

    if not pode_alterar:
        return

    if not aplicar:
        print("\n[SIMULAÇÃO APENAS] Nenhum arquivo foi alterado.")
        print("Para criar o backup e aplicar de verdade, rode:")
        print("  python .\\adicionar_botao_voltar_modal.py --apply")
        return

    print("\n=== ETAPA 2: BACKUP AUTOMÁTICO E APLICAÇÃO ===")
    bkp_dir = fazer_backup()
    print(f"[BACKUP] Cópia salva em: {bkp_dir / INDEX_PATH.name}")

    INDEX_PATH.write_text(texto_sim, encoding="utf-8")
    print("[OK] Botão 'Voltar ao sistema' adicionado abaixo do vídeo no modal.")
    print("Para desfazer: python .\\adicionar_botao_voltar_modal.py --reverter")


if __name__ == "__main__":
    main()