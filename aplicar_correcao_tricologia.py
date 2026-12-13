from pathlib import Path
alvo = Path("core/tricologia_ultra_avancada.py")
backup = alvo.with_suffix(".py.bak_mojibake")
bruto = alvo.read_text(encoding="utf-8", errors="replace")
backup.write_text(bruto, encoding="utf-8")
substituicoes = [
    ("ÔÇó", "•"),
    ("ÔÇö", "—"),
    ("ÔÇô", "–"),
    ("Ôé¼", "€"),
    ("┬▓", "²"),
    ("┬░", "°"),
    ("├º", "ç"),
    ("├ç", "Ç"),
    ("├ú", "ã"),
    ("├Á", "Ã"),
    ("├é", "Â"),
    ("├¡", "í"),
    ("├ì", "Í"),
    ("├│", "ó"),
    ("├ô", "Ó"),
    ("├┤", "ô"),
    ("├®", "é"),
    ("├©", "É"),
    ("├¬", "ê"),
    ("├á", "á"),
    ("├à", "À"),
    ("├¢", "â"),
    ("├║", "ú"),
    ("├╝", "ü"),
]
corrigido = bruto
for errado, certo in substituicoes:
    corrigido = corrigido.replace(errado, certo)
alteradas = sum(1 for a, b in zip(bruto.splitlines(), corrigido.splitlines()) if a != b)
alvo.write_text(corrigido, encoding="utf-8")
print(f"Backup criado: {backup.name} | Linhas alteradas: {alteradas}")
