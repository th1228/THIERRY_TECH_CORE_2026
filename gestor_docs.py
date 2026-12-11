import os
import re
import sys
from datetime import datetime

import re as _re_raiz_tric_en

def _normalizar_decimal_raiz_en(texto: str, idioma:

str = 'EN') -> str:
    if not isinstance(texto, str) or not texto:
        return

texto
if not (idioma or '').strip().upper().startswith('EN'):
        return

texto
    protegido = _re_raiz_tric_en.sub(r'\b(\d{1.3}),(\d{3})(?!,\d{3})\b',

r'\1__RMIL__\2', texto)
    sem_data =

_re_raiz_tric_en.sub(r'\b(\d{1.2})\.(\d{1.2})\.(\d{2.4})\b',

r'\1__RDT__\2__RDT__\3', protegido)
    convertido =

_re_raiz_tric_en.sub(r'(?<![A-Za-z0-9_.])(\d+),(\d+)(?![A-Za-z0-9_])', r'\1.\2',

sem_data)
    return convertido.replace('__RDT__', '.').replace('__RMIL__', ',')PASTA_DOCS = "Docs"
ARQUIVO_INDICE = os.path.join(PASTA_DOCS, "00_INDICE_GERAL.md")

PASTAS_IGNORADAS = {
    ".git",
    "__pycache__",
    "venv",
    ".venv",
    "env",
    "node_modules",
    ".pytest_cache",
    ".mypy_cache",
    "backups_video_local",
    "backups_limpeza_html",
    "backups_modal_voltar",
    "_archive",
    "_copia_teste_ajuste_final",
    "_copia_teste_definitivo",
    "_copia_teste_fechar",
    "_copia_teste_limpo",
    "_copia_teste_reparo",
    "_copia_teste_tricologia",
    "_copia_teste_trinca",
    "_snapshot_antes_reparo",
    "tmp_simulacao_tricologia",
    PASTA_DOCS,
}

HTML_OFICIAIS = {
    "abertura_index.html",
    "index.html",
}

EXTENSOES_CODIGO_E_DOCS = {
    ".py",
    ".html",
    ".htm",
    ".js",
    ".ts",
    ".css",
    ".yaml",
    ".yml",
    ".toml",
    ".ini",
    ".md",
}

PADROES_SENSIVEIS = re.compile(
    r"(api[_-]?key|secret|password|passwd|private[_-]?key|sk_live_|sk_test_|whsec_|bearer\s+[a-z0-9\-_.]+)",
    re.IGNORECASE,
)

CONDUTA_PADRAO = {
    "01_FLUXO_COMPRA_E_LICENCAS.md": """## Conduta Oficial — Compra, Licenciamento e Falhas
- **Origem e confirmação:** Contratação iniciada na interface (`index.html`), processada via Stripe e validada por webhook (`main.py`, `conectar_webhook_main.py`, `config_pagamentos.py`).
- **Emissão:** Liberação de acesso e token gerenciada por `legal/licenca.py` vinculada às regras contratuais e de NDA em `legal/contrato_global_engine.py`.
- **Falhas, pendências e estornos:** Sem confirmação válida ou com estorno/cancelamento, a licença não libera ou é bloqueada/revogada e registrada no log de auditoria.
- **Objeto B2B:** O cliente adquire licença de uso/acesso a análises, metodologias e dossiês/relatórios digitais — nunca propriedade irrestrita do código-fonte ou PI.""",
    "02_BLOQUEIOS_E_SEGURANCA.md": """## Conduta Oficial — Bloqueios, Acesso e Integridade
- **Controle operacional:** Bloqueios e permissões em execução protegem recursos não licenciados, sessões inválidas e licenças revogadas/vencidas.
- **Integridade e auditoria:** Hashes, registros de auditoria e verificações de integridade servem para rastreabilidade e validação forense, sem substituir o bloqueio funcional de acesso.""",
    "03_HTML_E_INTERFACE.md": """## Conduta Oficial — Interface e Referência Visual
- **Arquivos oficiais:** `abertura_index.html` (abertura) e `index.html` (painel principal) são as referências oficiais do frontend.
- **Isolamento:** Arquivos alternativos (`index_otimizado.html`) e pastas de teste/backup permanecem fora da linha oficial de operação.""",
    "04_CONDUTA_E_OPERACAO.md": """## Conduta Oficial — Operação, Consentimento e Escopo Geográfico
- **Produtos intangíveis B2B:** Entrega focada em análises, metodologias e dossiês digitais (visagismo, tricologia e módulos ativos) com arquitetura `local-first`.
- **Consentimento e privacidade:** Consentimento explícito exigido antes da captura/processamento de imagem e emissão do relatório, com minimização de dados e conformidade aplicável (LGPD / diretrizes de privacidade e GDPR no recorte europeu).
- **Expansão gradual:** Iniciar pelos mercados prioritários definidos antes de ampliar para os demais destinos.""",
}

TEMAS_AUDITORIA = {
    "01_FLUXO_COMPRA_E_LICENCAS.md": {
        "titulo": "01 - Fluxo de Compra e Licenciamento",
        "resumo": "Auditoria limpa do código ativo sobre checkout, pagamentos, licenças, falhas e entrega de produtos intangíveis.",
        "keywords": [
            "stripe", "checkout", "pagamento", "payment", "compra", "billing",
            "licenca", "licença", "license", "plano", "assinatura", "subscription",
            "webhook", "reembolso", "refund", "falha", "erro"
        ],
    },
    "02_BLOQUEIOS_E_SEGURANCA.md": {
        "titulo": "02 - Bloqueios e Segurança",
        "resumo": "Auditoria limpa do código ativo sobre bloqueios, criptografia, hashes/auditoria e proteções.",
        "keywords": [
            "bloque", "block", "ban", "lock", "fernet", "sha256", "sha_256",
            "hash", "audit", "auditoria", "honeypot", "geofenc", "bandit",
            "segur", "security", "encrypt", "cripto", "token", "permiss"
        ],
    },
    "03_HTML_E_INTERFACE.md": {
        "titulo": "03 - Estrutura HTML e Interface",
        "resumo": "Auditoria limpa da interface oficial (abertura_index.html e index.html), rotas, templates e componentes visuais.",
        "keywords": [
            "<html", "<!doctype", "template", "route", "router", "websocket",
            "plotly", "radar", "canvas", "ui", "interface", "frontend", "render"
        ],
    },
    "04_CONDUTA_E_OPERACAO.md": {
        "titulo": "04 - Conduta e Operação",
        "resumo": "Auditoria limpa sobre consentimento, privacidade, produtos intangíveis B2B e operação.",
        "keywords": [
            "consent", "consentimento", "lgpd", "gdpr", "privacidade", "privacy",
            "intangiv", "intangible", "visag", "tricol", "rppg", "mesh",
            "relatorio", "relatório", "pdf", "clinica", "clínica", "b2b"
        ],
    },
}


def sanitizar_linha(texto):
    texto_limpo = texto.strip()
    if PADROES_SENSIVEIS.search(texto_limpo):
        return "[LINHA OMITIDA POR SEGURANÇA - POSSÍVEL CHAVE/SEGREDO]"
    if len(texto_limpo) > 150:
        texto_limpo = texto_limpo[:147] + "..."
    return texto_limpo


def listar_arquivos_ativos(raiz):
    encontrados = []
    for atual, dirs, files in os.walk(raiz):
        dirs[:] = [d for d in dirs if d not in PASTAS_IGNORADAS and not d.startswith(".")]
        for nome in sorted(files):
            caminho = os.path.join(atual, nome)
            rel = os.path.relpath(caminho, raiz)
            _, ext = os.path.splitext(nome.lower())
            if ext in EXTENSOES_CODIGO_E_DOCS:
                encontrados.append(rel)
    return encontrados


def extrair_conduta_existente(caminho_md, arq_md):
    padrao = CONDUTA_PADRAO.get(arq_md, "")
    if not os.path.exists(caminho_md):
        return padrao, False

    try:
        with open(caminho_md, "r", encoding="utf-8", errors="ignore") as f:
            conteudo = f.read()
    except OSError:
        return padrao, False

    marcador = "## Conduta Oficial"
    pos = conteudo.find(marcador)
    if pos == -1:
        return padrao, False

    trecho = conteudo[pos:].strip()
    prox_h2 = trecho.find("\n## ", len(marcador))
    if prox_h2 != -1:
        trecho = trecho[:prox_h2].strip()

    return (trecho if trecho else padrao), True


def auditar_projeto():
    os.makedirs(PASTA_DOCS, exist_ok=True)
    raiz = os.getcwd()
    agora = datetime.now().strftime("%d/%m/%Y %H:%M")
    arquivos_projeto = listar_arquivos_ativos(raiz)

    arquivos_html = [f for f in arquivos_projeto if f.lower().endswith((".html", ".htm"))]
    html_oficiais_presentes = [
        f for f in arquivos_html if os.path.basename(f).lower() in HTML_OFICIAIS
    ]
    arquivos_py = [f for f in arquivos_projeto if f.lower().endswith(".py")]

    resultados = {
        arq_md: {
            "arquivos_ocorrencias": {},
            "total_matches": 0,
        }
        for arq_md in TEMAS_AUDITORIA
    }

    for rel_arq in arquivos_projeto:
        caminho_abs = os.path.join(raiz, rel_arq)
        try:
            with open(caminho_abs, "r", encoding="utf-8", errors="ignore") as f:
                linhas = f.readlines()
        except OSError:
            continue

        for arq_md, cfg in TEMAS_AUDITORIA.items():
            kws = cfg["keywords"]
            matches_no_arquivo = []
            for idx, linha in enumerate(linhas, 1):
                linha_low = linha.lower()
                hits = [k for k in kws if k in linha_low]
                if hits:
                    matches_no_arquivo.append((idx, hits, sanitizar_linha(linha)))
            if matches_no_arquivo:
                resultados[arq_md]["arquivos_ocorrencias"][rel_arq] = matches_no_arquivo
                resultados[arq_md]["total_matches"] += len(matches_no_arquivo)

    print("\n" + "=" * 60)
    print("AUDITORIA CONCLUÍDA COM PRESERVAÇÃO DE CONDUTA:")
    print("=" * 60)
    print(f"- Pasta ativa de documentação: '{PASTA_DOCS}/'")
    print(f"- Seções 'Conduta Oficial' preservadas/atualizadas sem apagar suas regras.")
    print(f"- Escaneados {len(arquivos_projeto)} arquivos ativos ({len(arquivos_py)} .py | {len(html_oficiais_presentes)} HTMLs oficiais).")
    print("-" * 60)

    for arq_md, cfg in TEMAS_AUDITORIA.items():
        dados = resultados[arq_md]
        ocorrencias = dados["arquivos_ocorrencias"]
        caminho_md = os.path.join(PASTA_DOCS, arq_md)
        conduta_texto, preservada = extrair_conduta_existente(caminho_md, arq_md)

        linhas_md = [
            f"# {cfg['titulo']}",
            "",
            f"> {cfg['resumo']}",
            f"> **Auditoria limpa gerada em:** {agora} | **Arquivos ativos escaneados:** {len(arquivos_projeto)} | **Ocorrências:** {dados['total_matches']}",
            "",
            conduta_texto,
            "",
            "## Resumo do que Foi Encontrado no Código Ativo",
        ]

        if arq_md == "03_HTML_E_INTERFACE.md":
            linhas_md.append("- **HTMLs oficiais do sistema:** `abertura_index.html` (abertura) e `index.html` (painel principal).")
            if html_oficiais_presentes:
                for h in html_oficiais_presentes:
                    linhas_md.append(f"  - Oficial presente: `{h}`")
            else:
                linhas_md.append("  - Nenhum HTML oficial encontrado.")

        if not ocorrencias:
            linhas_md.append("- **Status:** Nenhuma ocorrência direta encontrada no código ativo.")
        else:
            linhas_md.append(f"- **Arquivos ativos com referência direta:** {len(ocorrencias)}")
            for rel_arq, itens in sorted(ocorrencias.items(), key=lambda x: len(x[1]), reverse=True)[:15]:
                palavras_unicas = sorted({p for _, ps, _ in itens for p in ps})
                linhas_md.append(
                    f"  - `{rel_arq}` — **{len(itens)}** ocorrência(s) | termos: `{', '.join(palavras_unicas[:8])}`"
                )

        linhas_md.extend(["", "## Evidências Pontuais no Código Ativo (Amostra)"])
        if not ocorrencias:
            linhas_md.append("*Sem trechos capturados para este tema.*")
        else:
            mostrados = 0
            for rel_arq, itens in sorted(ocorrencias.items(), key=lambda x: len(x[1]), reverse=True):
                for num_linha, _, trecho in itens[:3]:
                    linhas_md.append(f"- `{rel_arq}` (linha {num_linha}): `{trecho}`")
                    mostrados += 1
                    if mostrados >= 20:
                        break
                if mostrados >= 20:
                    break

        linhas_md.append("")
        with open(caminho_md, "w", encoding="utf-8") as f:
            f.write("\n".join(linhas_md))

        status_conduta = "conduta preservada" if preservada else "conduta padrão inserida"
        print(f"[OK] {arq_md}: {dados['total_matches']} ocorrências ({status_conduta})")

    atualizar_indice(total_py=len(arquivos_py), total_html_oficiais=len(html_oficiais_presentes))
    print(f"[OK] {ARQUIVO_INDICE} atualizado.")
    print("=" * 60 + "\n")


def atualizar_indice(total_py=None, total_html_oficiais=None):
    os.makedirs(PASTA_DOCS, exist_ok=True)
    arquivos = sorted([f for f in os.listdir(PASTA_DOCS) if f.endswith(".md") and f != "00_INDICE_GERAL.md"])
    agora = datetime.now().strftime("%d/%m/%Y %H:%M")

    linhas = [
        "# 00 - Índice Geral de Direção e Conduta (TTC Global)",
        f"\n*Última atualização automática: {agora}*",
    ]
    if total_py is not None and total_html_oficiais is not None:
        linhas.append(f"*Base ativa auditada: {total_py} arquivos Python e {total_html_oficiais} HTMLs oficiais (`abertura_index.html` e `index.html`)*")

    linhas.extend(["", "## Documentos Mapeados", ""])

    for arq in arquivos:
        caminho = os.path.join(PASTA_DOCS, arq)
        titulo = arq
        with open(caminho, "r", encoding="utf-8") as f:
            for linha in f:
                if linha.startswith("# "):
                    titulo = linha.replace("# ", "").strip()
                    break
        linhas.append(f"- **[{titulo}](./{arq})** (`{arq}`)")

    with open(ARQUIVO_INDICE, "w", encoding="utf-8") as f:
        f.write("\n".join(linhas) + "\n")


def buscar(termo):
    if not os.path.exists(PASTA_DOCS):
        print("A pasta ainda não foi criada. Rode: python gestor_docs.py auditar")
        return

    termo_lower = termo.lower()
    encontrados = 0
    print(f"\nBuscando por '{termo}' em '{PASTA_DOCS}/':\n" + "-" * 50)

    for arq in sorted(os.listdir(PASTA_DOCS)):
        if not arq.endswith(".md"):
            continue
        caminho = os.path.join(PASTA_DOCS, arq)
        with open(caminho, "r", encoding="utf-8") as f:
            for num_linha, linha in enumerate(f, 1):
                if termo_lower in linha.lower():
                    print(f"[{arq} | Linha {num_linha}]: {linha.strip()}")
                    encontrados += 1

    if encontrados == 0:
        print("Nenhum resultado encontrado.")
    print("-" * 50)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso:")
        print("  python gestor_docs.py auditar          -> Atualiza os .md preservando a Conduta Oficial")
        print("  python gestor_docs.py indice           -> Atualiza o 00_INDICE_GERAL.md")
        print("  python gestor_docs.py buscar <termo>   -> Busca palavras nos arquivos da pasta")
    else:
        comando = sys.argv[1].lower()
        if comando == "auditar":
            auditar_projeto()
        elif comando == "indice":
            atualizar_indice()
            print("[OK] Índice atualizado!")
        elif comando == "buscar" and len(sys.argv) >= 3:
            buscar(" ".join(sys.argv[2:]))
        else:
            print("Comando inválido.")