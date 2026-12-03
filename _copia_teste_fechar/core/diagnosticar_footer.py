import os
import re


# _TTC_HOOK_SANITIZADOR_V2
import re as _ttc_re

def _ttc_limpar_texto(txt, lang="EN"):
    if not isinstance(txt, str):
        return txt
    subs_bloq = [
        (r"cutaneous irritation\s*simplex\s*virale?", "cutaneous sensitivity"),
        (r"simplex\s*virale?", "viral sensitivity"),
        (r"cutaneous irritation", "cutaneous irritation"),
    ]
    for pat, rep in subs_bloq:
        txt = _ttc_re.sub(pat, rep, txt, flags=_ttc_re.IGNORECASE)
    if str(lang).upper().startswith("EN"):
        subs_en = [
            (r"\bsuper financial return\b", "Executive ROI & Capital Valuation"),
            (r"\bselamento\b", "sealing"),
            (r"\brecomendacao\b", "recommendation"),
            (r"\bdiagnostico\b", "assessment"),
            (r"\bhidratacao\b", "hydration"),
            (r"\bprojecao\b", "projection"),
            (r"\blongevidade\b", "longevity"),
            (r"\bdensidade\b", "density"),
            (r"\bcapilar\b", "hair"),
            (r"\bfios\b", "strands"),
            (r"\bcouro cabeludo\b", "scalp tissue"),
            (r"\bqueda hair\b", "hair shedding"),
        ]
        for pat, rep in subs_en:
            txt = _ttc_re.sub(pat, rep, txt, flags=_ttc_re.IGNORECASE)
    txt = _ttc_re.sub(r"\.\s+([A-Z])", r".\n\n\1", txt)
    return txt

def analisar_projeto():
    print("=" * 60)
    print("ASSESSMENT AUTOMATIZADO DE RODAPE (MODO ESCURO VS CLARO)")
    print("=" * 60)

    # Procura arquivos html na pasta atual
    arquivos_html = [f for f in os.listdir('.') if f.endswith('.html')]
    
    if not arquivos_html:
        print("[ERRO] Nenhum arquivo .html encontrado na raiz do projeto.")
        return

    for arquivo in arquivos_html:
        print(f"\n[+] Analisando arquivo: {arquivo}")
        with open(arquivo, 'r', encoding='utf-8') as f:
            conteudo = f.read()

        # 1. Verifica se a variavel de cor do rodape esta presente
        if '--id-footer-color' in conteudo:
            print("  -> [OK] Variavel '--id-footer-color' encontrada.")
        else:
            print("  -> [FALHA] Variavel '--id-footer-color' NAO foi encontrada no CSS!")

        # 2. Verifica se existe seletor de Dark Mode configurado
        if 'dark-mode' in conteudo or 'prefers-color-scheme: dark' in conteudo:
            print("  -> [OK] Regras de Dark Mode detectadas.")
        else:
            print("  -> [FALHA] Nenhuma regra clara de Dark Mode para textos foi localizada.")

        # 3. Analisa o bloco de classes do rodape
        if '.cell-footer-security' in conteudo:
            print("  -> [OK] Classe '.cell-footer-security' presente.")
            # Extrai o trecho da classe para verificar se herda cor errada
            match = re.search(r'\.cell-footer-security\s*\{([^}]+)\}', conteudo)
            if match:
                estilos = match.group(1)
                print(f"     Estilos atuais: {estilos.strip()}")
                if 'color:' not in estilos:
                    print("     [ALERTA] A classe do rodape nao define uma regra explicita de 'color!', dependendo de heranca.")
        else:
            print("  -> [FALHA] Classe '.cell-footer-security' nao encontrada.")

    print("\n" + "=" * 60)
    print("CAUSA RAIZ DO PROBLEMA NO MODO ESCURO:")
    print("=" * 60)
    print("No seu codigo atual, o container e o fundo geral do terminal mudam para escuro,")
    print("mas o fundo dos cartoes (.grid-cell) continua branco/claro (#f8fafc).")
    print("Se a cor do texto do rodape estiver vinculada a uma variavel global que se")
    print("transforma em branco ou cinza claro no modo escuro, ela se funde com o fundo branco")
    print("do cartao e desaparece da sua visao!")
    print("\nSOLUCAO DEFINITIVA:")
    print("Garanta que a cor do rodape no modo escuro aponte para um verde esmeralda vibrante")
    print("(ex: #34d399) ou um escuro forte, independente do fundo geral da tela.")
    print("=" * 60)

if __name__ == '__main__':
    analisar_projeto()