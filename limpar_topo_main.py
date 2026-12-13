import ast
from pathlib import Path
alvo = Path("main.py")
if not alvo.exists():
    raise FileNotFoundError("main.py nao encontrado na pasta atual.")
original = alvo.read_text(encoding="utf-8", errors="replace")
backup = alvo.with_suffix(".py.bak_topo")
backup.write_text(original, encoding="utf-8")
marcador_inicio = "import re as _re_raiz_tric_en"
marcador_fim = "==========================================================================="
if marcador_inicio in original and marcador_fim in original:
    idx_ini = original.index(marcador_inicio)
    idx_fim = original.index(marcador_fim, idx_ini)
    atualizado = original[:idx_ini] + original[idx_fim:]
else:
    raise RuntimeError("Marcadores do topo nao encontrados; confira as primeiras 30 linhas do main.py.")
ast.parse(atualizado, filename=str(alvo))
alvo.write_text(atualizado, encoding="utf-8")
print("OK! Trecho solto no topo removido e validado. Backup salvo em:", backup.name)
