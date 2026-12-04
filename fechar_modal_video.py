import datetime
import re
import shutil
from pathlib import Path

ROOT = Path(".")
INDEX_PATH = ROOT / "index.html"
BACKUP_ROOT = ROOT / "backups_video_local"

NOVO_BLOCO = (
    "function abrirVideoDemonstracaoModal() { "
    "const modal = document.getElementById('video-demo-modal'); "
    "const video = document.getElementById('main-demo-video'); "
    "if (modal) modal.classList.add('active-modal'); "
    "if (video) { video.src = '/video-demo'; video.load(); } } "
    "function fecharVideoDemonstracaoModal() { "
    "const modal = document.getElementById('video-demo-modal'); "
    "const video = document.getElementById('main-demo-video'); "
    "if (modal) modal.classList.remove('active-modal'); "
    "if (video) { video.pause(); video.removeAttribute('src'); video.load(); } }"
)


def main() -> None:
    if not INDEX_PATH.exists():
        print("[ERRO] index.html não encontrado na pasta atual.")
        return

    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    bkp_dir = BACKUP_ROOT / stamp
    bkp_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(INDEX_PATH, bkp_dir / "index.html")

    texto = INDEX_PATH.read_text(encoding="utf-8")

    # Procura desde function abrirVideoDemonstracaoModal() até o fechamento de fecharVideoDemonstracaoModal()
    padrao = re.compile(
        r"function\s+abrirVideoDemonstracaoModal\s*\(\)\s*\{.*?"
        r"function\s+fecharVideoDemonstracaoModal\s*\(\)\s*\{.*?\}",
        re.DOTALL,
    )

    m = padrao.search(texto)
    if not m:
        print("[AVISO] Não localizei o bloco de abrir/fecharVideoDemonstracaoModal no index.html.")
        print(f"[BACKUP] Cópia salva em: {bkp_dir / 'index.html'}")
        return

    antes = m.group(0)
    novo_texto = texto[: m.start()] + NOVO_BLOCO + texto[m.end() :]
    INDEX_PATH.write_text(novo_texto, encoding="utf-8")

    linhas = novo_texto.splitlines()
    pos_novo = novo_texto.find(NOVO_BLOCO)
    linha_num = novo_texto[:pos_novo].count("\n") + 1

    print("=" * 64)
    print("RELATÓRIO FINAL — COMO FICOU O MODAL DE VÍDEO NO index.html")
    print("=" * 64)
    print(f"• Backup criado em : {bkp_dir / 'index.html'}")
    print(f"• Posição no HTML  : linha aproximada {linha_num} de {len(linhas)}")
    print("• Antes            :")
    print(f"  {antes[:220]}{'...' if len(antes) > 220 else ''}")
    print("• Depois (atual)   :")
    print(f"  {NOVO_BLOCO}")
    print(
        "• Comportamento    : ao abrir, carrega '/video-demo' no <video id='main-demo-video'>; "
        "ao fechar, pausa e remove o 'src' sem deixar áudio/vídeo rodando."
    )
    print("=" * 64)


if __name__ == "__main__":
    main()