import re
from pathlib import Path

ALVO = Path("index.html")
_MARCADORES = ("TO" + "DO", "FIX" + "ME")
PADRAO = re.compile(
    rf"\bconsole\.log\b|\b{_MARCADORES[0]}\b|\b{_MARCADORES[1]}\b|placeholder",
    re.IGNORECASE,
)


def main() -> None:
    if not ALVO.exists():
        print("[ERRO] index.html não encontrado na pasta atual.")
        return

    linhas = ALVO.read_text(encoding="utf-8", errors="replace").splitlines()
    logs = []
    todos = []
    placeholders = []

    for idx, linha in enumerate(linhas, start=1):
        if re.search(r"\bconsole\.log\b", linha, re.IGNORECASE):
            logs.append((idx, linha.strip()))
        if re.search(rf"\b({_MARCADORES[0]}|{_MARCADORES[1]})\b", linha, re.IGNORECASE):
            todos.append((idx, linha.strip()))
        if re.search(r"placeholder", linha, re.IGNORECASE):
            placeholders.append((idx, linha.strip()))

    print(f"Arquivo inspecionado: {ALVO} ({len(linhas)} linhas)\n")

    print(f"--- console.log encontrados ({len(logs)}) ---")
    for n, txt in logs[:25]:
        print(f"  L{n}: {txt[:130]}")
    if len(logs) > 25:
        print(f"  ... e mais {len(logs) - 25} ocorrência(s).")

    print(f"\n--- Marcadores de pendência encontrados ({len(todos)}) ---")
    for n, txt in todos[:25]:
        print(f"  L{n}: {txt[:130]}")
    if len(todos) > 25:
        print(f"  ... e mais {len(todos) - 25} ocorrência(s).")

    print(f"\n--- Referências a 'placeholder' ({len(placeholders)}) ---")
    for n, txt in placeholders[:15]:
        print(f"  L{n}: {txt[:130]}")
    if len(placeholders) > 15:
        print(f"  ... e mais {len(placeholders) - 15} ocorrência(s).")

    print("\n" + "=" * 64)
    print("PARECER FINAL — LIMPEZA SEGURA DO index.html")
    print("=" * 64)
    print("1. 'console.log': geralmente seguro remover se não fizer parte de rotina crítica.")
    print("2. Marcadores de pendência: revisar linha a linha antes de apagar para não perder pendência útil.")
    print("3. 'placeholder': cuidado! Em <input placeholder='...'> é texto de campo na tela; NÃO apagar sem ver o contexto.")
    print("4. Próximo passo: fazer backup automático, simular em memória e aplicar só o que for seguro.")
    print("=" * 64)


if __name__ == "__main__":
    main()