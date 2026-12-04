import ast
import datetime
import py_compile
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(".")
INDEX_PATH = ROOT / "index.html"
MAIN_PATH = ROOT / "main.py"
VIDEO_DIR = ROOT / "static" / "video"
VIDEO_TARGET = VIDEO_DIR / "demonstracao.mp4"
BACKUP_ROOT = ROOT / "backups_video_local"

ROTA_MARKER = "# === ROTA LOCAL VIDEO DEMONSTRACAO (TCC GLOBAL) ==="
ROTA_BLOCO = f"""
{ROTA_MARKER}
@app.get("/video-demo")
async def video_demo_local():
    caminho_video = Path("static/video/demonstracao.mp4")
    if not caminho_video.exists() or not caminho_video.is_file():
        raise HTTPException(
            status_code=404,
            detail="Vídeo ainda não anexado. Salve o arquivo em static/video/demonstracao.mp4 quando estiver pronto.",
        )
    return FileResponse(
        path=str(caminho_video),
        media_type="video/mp4",
        filename="demonstracao.mp4",
    )
# === FIM ROTA LOCAL VIDEO DEMONSTRACAO ===
""".strip(
    "\n"
)

NOVO_VIDEO_TAG = (
    '<video id="main-demo-video" controls preload="metadata" '
    'style="width:100%;height:100%;border-radius:8px;background:#000;">'
    "Seu navegador não suporta reprodução de vídeo HTML5.</video>"
)

NOVAS_FUNCOES_JS = """function abrirVideoDemonstracaoModal() {
            const modal = document.getElementById('video-demo-modal');
            const video = document.getElementById('main-demo-video');
            if (modal) modal.classList.add('active-modal');
            if (video) {
                video.src = '/video-demo';
                video.load();
            }
        }
        function fecharVideoDemonstracaoModal() {
            const modal = document.getElementById('video-demo-modal');
            const video = document.getElementById('main-demo-video');
            if (modal) modal.classList.remove('active-modal');
            if (video) {
                video.pause();
                video.removeAttribute('src');
                video.load();
            }
        }"""


def fazer_backup() -> Path:
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    destino = BACKUP_ROOT / stamp
    destino.mkdir(parents=True, exist_ok=True)
    for arq in (INDEX_PATH, MAIN_PATH):
        if arq.exists():
            shutil.copy2(arq, destino / arq.name)
    return destino


def restaurar_ultimo_backup() -> None:
    if not BACKUP_ROOT.exists():
        print("[ERRO] Nenhuma pasta de backup encontrada em backups_video_local.")
        return
    pastas = sorted([p for p in BACKUP_ROOT.iterdir() if p.is_dir()])
    if not pastas:
        print("[ERRO] Nenhum backup disponível para restaurar.")
        return
    ultimo = pastas[-1]
    for arq in (INDEX_PATH, MAIN_PATH):
        origem = ultimo / arq.name
        if origem.exists():
            shutil.copy2(origem, arq)
            print(f"[RESTAURADO] {arq.name} <- {origem}")
    try:
        py_compile.compile(str(MAIN_PATH), doraise=True)
        print("[OK] Sintaxe do main.py verificada após restauração.")
    except py_compile.PyCompileError as exc:
        print(f"[AVISO] Erro de compilação no main.py: {exc}")
    print(f"[OK] Tudo revertido para: {ultimo}")


def preparar_pasta_video() -> None:
    VIDEO_DIR.mkdir(parents=True, exist_ok=True)
    leia_me = VIDEO_DIR / "LEIA_ME_VIDEO.txt"
    if not leia_me.exists():
        leia_me.write_text(
            "Quando o profissional entregar o vídeo de demonstração:\n"
            "1. Converta/exporte em MP4 (H.264 + AAC).\n"
            "2. Salve exatamente neste caminho:\n"
            "   static/video/demonstracao.mp4\n",
            encoding="utf-8",
        )


def simular_main(conteudo: str) -> tuple[str, bool, list[str]]:
    avisos: list[str] = []
    if ROTA_MARKER in conteudo:
        avisos.append("Rota /video-demo já existe no main.py; nada duplicado.")
        return conteudo, False, avisos

    if "FileResponse" not in conteudo:
        avisos.append("'FileResponse' não apareceu no main.py; verifique os imports antes de rodar.")

    linhas = conteudo.splitlines(keepends=True)
    ultimo_app_idx = None
    for idx, linha in enumerate(linhas):
        if re.match(r"^\s*@app\.(get|post|put|delete|patch)\(", linha):
            ultimo_app_idx = idx

    if ultimo_app_idx is None:
        avisos.append("Não encontrei rotas @app.* no main.py para encaixar com segurança.")
        return conteudo, False, avisos

    inserir_em = len(linhas)
    for idx in range(ultimo_app_idx + 1, len(linhas)):
        if re.match(r"^\s*(@app\.|if __name__|uvicorn\.run)", linhas[idx]):
            inserir_em = idx
            break

    bloco = "\n\n" + ROTA_BLOCO + "\n\n"
    simulado = "".join(linhas[:inserir_em]) + bloco + "".join(linhas[inserir_em:])

    try:
        ast.parse(simulado)
    except SyntaxError as exc:
        avisos.append(f"Simulação do main.py falhou na sintaxe AST: {exc}")
        return conteudo, False, avisos

    return simulado, True, avisos


def simular_index(conteudo: str) -> tuple[str, bool, list[str]]:
    avisos: list[str] = []
    alterado = False
    simulado = conteudo

    padrao_iframe = re.compile(
        r'<iframe[^>]*id=["\']main-demo-iframe["\'][^>]*>.*?</iframe>',
        re.IGNORECASE | re.DOTALL,
    )
    if 'id="main-demo-video"' not in simulado and padrao_iframe.search(simulado):
        simulado, n_subs = padrao_iframe.subn(NOVO_VIDEO_TAG, simulado, count=1)
        if n_subs > 0:
            alterado = True
    elif 'id="main-demo-video"' in simulado:
        avisos.append("Tag <video id='main-demo-video'> já existe no index.html.")
    else:
        avisos.append("Não encontrei <iframe id='main-demo-iframe'> no index.html.")

    padrao_funcoes = re.compile(
        r"function\s+abrirVideoDemonstracaoModal\s*\(\)\s*\{.*?\n\s*\}\s*\n\s*function\s+fecharVideoDemonstracaoModal\s*\(\)\s*\{.*?\n\s*\}",
        re.DOTALL,
    )
    if padrao_funcoes.search(simulado):
        simulado, n_subs = padrao_funcoes.subn(NOVAS_FUNCOES_JS, simulado, count=1)
        if n_subs > 0:
            alterado = True
    else:
        avisos.append("Não casou o bloco de abrir/fecharVideoDemonstracaoModal no index.html.")

    return simulado, alterado, avisos


def main() -> None:
    args = {a.lower() for a in sys.argv[1:]}
    if args & {"--reverter", "reverter", "--rollback"}:
        restaurar_ultimo_backup()
        return

    so_simular = bool(args & {"--simular", "simular", "--dry-run"})

    if not INDEX_PATH.exists() or not MAIN_PATH.exists():
        print("[ERRO] index.html ou main.py não encontrados na pasta atual.")
        return

    main_orig = MAIN_PATH.read_text(encoding="utf-8")
    index_orig = INDEX_PATH.read_text(encoding="utf-8")

    print("=== ETAPA 1: SIMULAÇÃO EM MEMÓRIA (SEM ALTERAR ARQUIVOS) ===")
    main_sim, main_mudou, avisos_main = simular_main(main_orig)
    index_sim, index_mudou, avisos_index = simular_index(index_orig)

    print(f"Simulação main.py   : {'PRONTO PARA ALTERAR' if main_mudou else 'SEM ALTERAÇÃO'}")
    for av in avisos_main:
        print(f"  [OBS main.py] {av}")

    print(f"Simulação index.html: {'PRONTO PARA ALTERAR' if index_mudou else 'SEM ALTERAÇÃO'}")
    for av in avisos_index:
        print(f"  [OBS index.html] {av}")

    if so_simular:
        print("\n[MODO SIMULAÇÃO] Nenhum arquivo foi alterado no disco.")
        return

    print("\n=== ETAPA 2: PREPARAÇÃO DE CAMINHO, BACKUP E APLICAÇÃO ===")
    preparar_pasta_video()
    backup_dir = fazer_backup()
    print(f"[BACKUP] Cópia de segurança salva em: {backup_dir}")

    if main_mudou:
        MAIN_PATH.write_text(main_sim, encoding="utf-8")
        try:
            py_compile.compile(str(MAIN_PATH), doraise=True)
            print("[OK] main.py atualizado e compilado sem erros.")
        except py_compile.PyCompileError as exc:
            print(f"[ERRO] Falha ao compilar main.py: {exc}")
            print("[AUTO-REVERSÃO] Restaurando backup automaticamente...")
            restaurar_ultimo_backup()
            return

    if index_mudou:
        INDEX_PATH.write_text(index_sim, encoding="utf-8")
        print("[OK] index.html atualizado com player <video> e controle do modal.")

    print("\n--- RESUMO FINAL ---")
    print(f"Pasta do vídeo criada : {VIDEO_DIR}")
    print(f"Caminho futuro do MP4 : {VIDEO_TARGET} (quando o vídeo ficar pronto)")
    print("Simular sem gravar    : python .\\preparar_video_local.py --simular")
    print("Desfazer tudo         : python .\\preparar_video_local.py --reverter")


if __name__ == "__main__":
    main()