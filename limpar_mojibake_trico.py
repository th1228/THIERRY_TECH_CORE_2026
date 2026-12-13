import ast
from pathlib import Path
import re
import unicodedata
alvo = Path("core/tricologia_ultra_avancada.py")
if not alvo.exists():
    raise FileNotFoundError(f"Arquivo nao encontrado: {alvo}")
backup = alvo.with_suffix(".py.bak_antes_limpeza_final")
original = alvo.read_text(encoding="utf-8", errors="replace")
backup.write_text(original, encoding="utf-8")
texto = original
mapa_mojibake = {
    "DIVIS\u251c\u0061O": "DIVISAO",
    "SUM\u251c\u0075RIO": "SUMARIO",
    "T\u251c\u0065CNICO": "TECNICO",
    "T\u251c\u0065CNICA": "TECNICA",
    "PROJEC\u251c\u0061O": "PROJECAO",
    "Cen\u251c\u0069rio": "Cenario",
    "CONDIC\u251c\u006fES": "CONDICOES",
    "NUTRAC\u251c\u0065UTICA": "NUTRACEUTICA",
    "an\u251c\u0069gena": "anagena",
    "Enzim\u251c\u0069tica": "Enzimatica",
    "ALOCAC\u251c\u0061O": "ALOCACAO",
    "DEPRECIAC\u251c\u0061O": "DEPRECIACAO",
    "INAC\u251c\u0061O": "INACAO",
    "AVALIAC\u251c\u0061O": "AVALIACAO",
    "BIOM\u251c\u0065TRICA": "BIOMETRICA",
    "INTERVENC\u251c\u0061O": "INTERVENCAO",
    "mensur\u251c\u0069veis": "mensuraveis",
    "intervencaEs": "intervencoes",
    "APROVAC\u251c\u0061O": "APROVACAO",
    "SEC\u251c\u0061O": "SECAO",
    "INTELIG\u251c\u0065NCIA": "INTELIGENCIA",
    "EVID\u251c\u0065NCIAS": "EVIDENCIAS",
    "GR\u251c\u0075FICAS": "GRAFICAS",
    "priorit\u251c\u0069rio": "prioritario",
    "Audit\u251c\u0069vel": "Auditavel",
    "P\u251c\u0069gina": "Pagina",
    "AN\u251c\u0075LISE": "ANALISE",
    "contr\u251c\u0069rio": "contrario",
    "projecAes": "projecoes",
    "pr\u251c\u0069tica": "pratica",
    "mec\u251c\u0061nica": "mecanica",
    "agressAes": "agressoes",
    "an\u251c\u0069lise": "analise",
    "gr\u251c\u0069ficos": "graficos",
    "par\u251c\u0065metros": "parametros",
    "criptogr\u251c\u0069fica": "criptografica",
}
for errado, certo in mapa_mojibake.items():
    texto = texto.replace(errado, certo)
texto = texto.replace("\ufffd", "").replace("\u25a0", "")
texto = re.sub(r"[\u0300-\u036f]", "", texto)
alvo_fn = "        s = _remover_acentos(s)\n    return s"
novo_fn = (
    "        s = _remover_acentos(s)\n"
    '    s = s.replace("\\ufffd", "").replace("\\u25a0", "")\n'
    "    s = _remover_acentos(s)\n"
    "    return s"
)
if alvo_fn in texto and novo_fn not in texto:
    texto = texto.replace(alvo_fn, novo_fn, 1)
ast.parse(texto, filename=str(alvo))
alvo.write_text(texto, encoding="utf-8")
print("OK! Arquivo limpo, sintaxe validada e backup salvo em:", backup.name)
