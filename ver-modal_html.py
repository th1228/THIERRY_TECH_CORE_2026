import re
from pathlib import Path

ALVOS = ["index.html", "main.py"]
PADRAO = re.compile(
    r"video-demo-modal|main-demo-iframe|abrirVideoDemonstracaoModal|fecharVideoDemonstracaoModal|FileResponse|StreamingResponse|@app\.(get|post)|def video_feed|/painel|/video",
    re.I,
)


def main() -> None:
    encontrados = {nome: False for nome in ALVOS}

    for nome in ALVOS:
        p = Path(nome)
        if not p.exists():
            print(f"[INFO] {nome} não encontrado.")
            continue

        linhas = p.read_text(encoding="utf-8", errors="replace").splitlines()
        print(f"=== {nome} ({len(linhas)} linhas) ===")

        for i, linha in enumerate(linhas, start=1):
            if PADRAO.search(linha):
                encontrados[nome] = True
                inicio = max(1, i - 1)
                fim = min(len(linhas), i + 2)
                print(f"  -- Linha {i} --")
                for n in range(inicio, fim + 1):
                    marca = ">>>" if n == i else "   "
                    print(f"  {marca} L{n}: {linhas[n - 1][:140]}")

    print("\n" + "=" * 60)
    print("PARECER FINAL — O QUE FAZER PARA DAR CERTO SEM QUEBRAR")
    print("=" * 60)
    print("1. Fazer backup de index.html e main.py antes de alterar qualquer linha.")
    print("2. Salvar o vídeo final em formato .mp4 (H.264 + AAC) em static/video/demonstracao.mp4.")
    if encontrados["main.py"]:
        print("3. No main.py, criar a rota local /video-demo retornando FileResponse do .mp4 (e 404 limpo se ainda não existir).")
    else:
        print("3. No main.py, confirmar onde o app FastAPI/servidor é montado e adicionar a rota local /video-demo.")
    if encontrados["index.html"]:
        print("4. No index.html, trocar o <iframe> do YouTube por <video id='main-demo-video' controls> e ajustar abrir/fecharModal para src='/video-demo' e pause/limpar ao fechar.")
    else:
        print("4. Conferir o nome exato do arquivo HTML do painel antes de editar o modal.")
    print("5. Testar abrindo e fechando o modal e, se algo sair diferente, restaurar o backup.")
    print("=" * 60)


if __name__ == "__main__":
    main()