import ast
from pathlib import Path
import re
import unicodedata
alvo = Path("core/tricologia_ultra_avancada.py")
if not alvo.exists():
    raise FileNotFoundError(f"Arquivo nao encontrado: {alvo}")
backup = alvo.with_suffix(".py.bak_antes_ultimos_ajustes")
original = alvo.read_text(encoding="utf-8", errors="replace")
backup.write_text(original, encoding="utf-8")
texto = original
# 1. Remove qualquer quadradinho \u25a0 ou replacement char \ufffd
texto = texto.replace("\u25a0", "").replace("\ufffd", "")
# 2. Corrige palavras especificas vistas nas fotos quando vierem com caractere corrompido ou acento
substituicoes_regex = [
    (r"cen.{1,2}rio", "cenario"),
    (r"Cen.{1,2}rio", "Cenario"),
    (r"par.{1,2}metro", "parametro"),
    (r"Par.{1,2}metro", "Parametro"),
    (r"audit.{1,2}vel", "auditavel"),
    (r"Audit.{1,2}vel", "Auditavel"),
    (r"enzim.{1,2}tica", "enzimatica"),
    (r"Enzim.{1,2}tica", "Enzimatica"),
    (r"\bacAes\b", "acoes"),
    (r"\bAcAes\b", "Acoes"),
    (r"\bprojecAes\b", "projecoes"),
    (r"\bProjecAes\b", "Projecoes"),
    (r"\bintervencaEs\b", "intervencoes"),
    (r"\bIntervencaEs\b", "Intervencoes"),
]
for padrao, destino in substituicoes_regex:
    texto = re.sub(padrao, destino, texto)
# 3. Remove caracteres combinantes residuais
texto = re.sub(r"[\u0300-\u036f]", "", texto)
ast.parse(texto, filename=str(alvo))
alvo.write_text(texto, encoding="utf-8")
print("OK! Ultimos ajustes aplicados e sintaxe validada. Backup:", backup.name)
