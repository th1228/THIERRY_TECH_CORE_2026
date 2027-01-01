import json, ast, hashlib
from pathlib import Path
G='\033[92m'; Y='\033[93m'; R='\033[91m'; C='\033[96m'; B='\033[1m'; X='\033[0m'
rep = json.loads(Path('andamentos/auditoria_b2b/relatorio_fechamento_b2b.json').read_text(encoding='utf-8'))
targets = [Path(f) for f, m in rep.get('syntax_errors_py', []) if 'U+FEFF' in m]
blindados = {'main.py': '6dcd381a26d5', 'legal/licenca.py': 'd67f63c5c6b6'}
print(f'{B}{Y}=== TTC GLOBAL | VERIFICACAO DE INTEGRIDADE (ANSI) ==={X}')
b_ok = True
for k, exp in blindados.items():
    p = Path(k)
    got = hashlib.sha256(p.read_bytes()).hexdigest()[:12] if p.exists() else 'MISSING'
    ok = (got == exp)
    b_ok = b_ok and ok
    lbl = 'OK' if ok else 'FAIL'
    col = G if ok else R
    print(f'  {col}[{lbl}]{X} BLINDADO {C}{k}{X} -> {got}')
bom_ok = ast_ok = 0
fails = []
for p in targets:
    if not p.exists():
        fails.append((str(p), 'MISSING')); continue
    raw = p.read_bytes()
    has_bom = raw.startswith(b'\xef\xbb\xbf')
    try:
        ast.parse(raw.decode('utf-8'))
        ok_ast = True
    except Exception as e:
        ok_ast = False; fails.append((str(p), f'AST:{e}'))
    if not has_bom: bom_ok += 1
    else: fails.append((str(p), 'HAS_BOM'))
    if ok_ast: ast_ok += 1
    tag = f'{G}[OK]{X}' if (not has_bom and ok_ast) else f'{R}[FAIL]{X}'
    print(f'  {tag} {p}  {C}sha256={hashlib.sha256(raw).hexdigest()[:12]}{X}')
total = len(targets)
print(f'{B}{Y}--- RESUMO ---{X}')
c_bom = G if bom_ok == total else R
c_ast = G if ast_ok == total else R
print(f'  Sem BOM: {c_bom}{bom_ok}/{total}{X} | AST OK: {c_ast}{ast_ok}/{total}{X}')
if b_ok and bom_ok == total and ast_ok == total:
    print(f'{B}{G}>>> TUDO INTEGRO E OK PARA FECHAMENTO <<<{X}')
else:
    print(f'{B}{R}>>> PENDENCIAS DETECTADAS ({len(fails)}) <<<{X}')
    for f in fails: print('  -', f)
