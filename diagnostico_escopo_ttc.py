import hashlib
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent

ALVOS_CRITICOS = [
    "main.py",
    "motor_biometrico.py",
    "index.html",
    "estado_sistema.json",
    "security/sentinel.py",
    "briefing_executivo_ttc.py",
    "audit_ttc_global.py",
    "avaliar_e_reparar_i18n.py",
]

PASTAS_CHAVE = [
    "core",
    "audit",
    "docs",
    "pdfs_finais",
    "pdfs_i18n",
    "static/video",
]

def sha256_curto(caminho: Path) -> str:
    h = hashlib.sha256()
    with caminho.open("rb") as f:
        for bloco in iter(lambda: f.read(65536), b""):
            h.update(bloco)
    return h.hexdigest()[:16]

def localizar_alvo(rel: str) -> Path | None:
    direto = BASE / rel
    if direto.is_file():
        return direto
    nome = Path(rel).name
    candidatos = [
        p for p in BASE.rglob(nome)
        if p.is_file() and not any(part in ("venv", ".venv", "__pycache__", ".git") for part in p.parts)
    ]
    if not candidatos:
        return None
    # Prioriza pastas de codigo (ex.: core/) antes de backups/arquivos antigos
    candidatos.sort(key=lambda p: (0 if "core" in p.parts else 1, len(p.parts), str(p)))
    return candidatos[0]

def contar_extensao(pasta: Path, exts: tuple[str, ...]) -> list[Path]:
    if not pasta.exists():
        return []
    return sorted(
        p for p in pasta.rglob("*")
        if p.is_file() and p.suffix.lower() in exts
    )

def main():
    print("=" * 72)
    print("  DIAGNOSTICO READ-ONLY | TTC GLOBAL (THIERRY_TECH_CORE_2026)")
    print(f"  Data/Hora: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    print(f"  Raiz: {BASE}")
    print("=" * 72)

    # 1. Modulos e scripts principais (raiz + subpastas, incluindo core/)
    print("\n[1] ARQUIVOS CRITICOS")
    encontrados = 0
    for rel in ALVOS_CRITICOS:
        p = localizar_alvo(rel)
        if p:
            encontrados += 1
            kb = p.stat().st_size / 1024
            rel_real = str(p.relative_to(BASE))
            print(f"  [OK] {rel_real:<36} {kb:>7.1f} KB | SHA256: {sha256_curto(p)}...")
        else:
            print(f"  [--] {rel:<36} NAO ENCONTRADO")
    print(f"  Resumo: {encontrados}/{len(ALVOS_CRITICOS)} arquivos criticos presentes.")

    # 1b. Motores encontrados dentro de core/
    core_dir = BASE / "core"
    if core_dir.is_dir():
        motores = sorted(
            p for p in core_dir.rglob("*")
            if p.is_file() and "motor" in p.name.lower() and p.suffix.lower() in (".py", ".json")
        )
        print("\n[1B] MOTORES EM core/")
        if motores:
            for m in motores[:20]:
                print(f"  [OK] {str(m.relative_to(BASE)):<44} {m.stat().st_size / 1024:>6.1f} KB")
            if len(motores) > 20:
                print(f"  ... (+{len(motores) - 20} arquivo(s) de motor em core/)")
        else:
            print("  [--] Nenhum arquivo com 'motor' em core/")

    # 2. Estrutura de pastas
    print("\n[2] PASTAS E VOLUME")
    for rel in PASTAS_CHAVE:
        p = BASE / rel
        if p.is_dir():
            qtd = sum(1 for x in p.rglob("*") if x.is_file())
            print(f"  [OK] {rel:<20} {qtd} arquivo(s)")
        else:
            print(f"  [--] {rel:<20} NAO ENCONTRADA")

    # 3. PDFs e i18n
    print("\n[3] DOCUMENTACAO PDF (PT / EN)")
    pdfs_finais = contar_extensao(BASE / "pdfs_finais", (".pdf",))
    pdfs_i18n = contar_extensao(BASE / "pdfs_i18n", (".pdf",))
    print(f"  pdfs_finais: {len(pdfs_finais)} PDF(s)")
    print(f"  pdfs_i18n  : {len(pdfs_i18n)} PDF(s)")

    # 4. Midia de demonstracao
    print("\n[4] VIDEOS DE DEMONSTRACAO (static/video)")
    videos = contar_extensao(BASE / "static/video", (".mp4", ".mov", ".webm"))
    if videos:
        for v in videos:
            mb = v.stat().st_size / (1024 * 1024)
            print(f"  [OK] {v.name:<30} {mb:>6.1f} MB")
    else:
        print("  [--] Nenhum video encontrado em static/video")

    # 5. Checagem simples de indicios de rede externa no codigo Python
    print("\n[5] VARREDURA RAPIDA DE CONEXAO EXTERNA (OFFLINE-FIRST)")
    padroes = ("requests.", "httpx.", "urllib.", "google.genai", "openai", "api.openai", "http://", "https://")
    alertas = []
    for py in BASE.rglob("*.py"):
        if py.name == Path(__file__).name:
            continue
        if any(parte in ("venv", ".venv", "__pycache__", ".git") for parte in py.parts):
            continue
        try:
            texto = py.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        achados = [pat for pat in padroes if pat in texto]
        if achados:
            alertas.append((py.relative_to(BASE), ", ".join(achados)))

    if alertas:
        for rel, hits in alertas[:15]:
            print(f"  [INFO] {str(rel):<35} -> {hits}")
        if len(alertas) > 15:
            print(f"  ... (+{len(alertas) - 15} arquivo(s) com referencias)")
    else:
        print("  [OK] Nenhuma chamada externa obvia encontrada nos .py")

    print("\n" + "=" * 72)
    print("  FIM DO DIAGNOSTICO (NENHUM ARQUIVO FOI ALTERADO)")
    print("=" * 72)

if __name__ == "__main__":
    main()