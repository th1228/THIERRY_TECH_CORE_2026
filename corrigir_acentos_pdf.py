import re
import unicodedata
from pathlib import Path
alvo = Path("core/tricologia_ultra_avancada.py")
backup = alvo.with_suffix(".py.bak_antes_acentos")
texto = alvo.read_text(encoding="utf-8", errors="replace")
backup.write_text(texto, encoding="utf-8")
# Remove caracteres de controle/substituicao e combinacoes de acento soltas
texto = texto.replace("\ufffd", "").replace("■", "")
texto = re.sub(r"[\u0300-\u036f]", "", texto)
# Garante simbolos tecnicos limpos
simbolos = {
    "\u2022": "-",
    "\u2014": "-",
    "\u2013": "-",
    "\u00b2": "2",
    "\u00b0": "o",
    "\u20ac": "EUR",
}
for k, v in simbolos.items():
    texto = texto.replace(k, v)
# Normaliza NFC para evitar caracteres combinantes escondidos
texto = unicodedata.normalize("NFC", texto)
alvo.write_text(texto, encoding="utf-8")
print("Arquivo atualizado com sucesso. Backup:", backup.name)
