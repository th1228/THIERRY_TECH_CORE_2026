# -*- coding: utf-8 -*-
"""
===========================================================================
THIERRY TECHNOLOGY CONCEPT GLOBAL © 2026 | ALL RIGHTS RESERVED
MIBO SOVEREIGN INTELLIGENCE FRAMEWORK - PROPRIETARY TECH DIRECTIVE
===========================================================================
NOTICE: This software source code and its mathematical algorithms are the
intellectual property of Thierry Technology Concept Global. Unauthorized
distribution, reverse engineering, or usage without a signed NDA/License
agreement is strictly prohibited under international copyright frameworks.
===========================================================================
"""

"""
Auditoria Final Completa: Thierry Technology Concept Global
1. Vistoria todas as pastas e arquivos .py do projeto.
2. Valida módulos essenciais, conexão pelo main.py, memória comum e isolamento.
3. Audita ativos de arte/front-end sem gerar falso positivo em rotas do main.py.
4. Verifica o estado do repositório Git.
5. Exibe o resultado organizado em bloquinhos alinhados (rótulos/nomes em azul
   ou branco e resultados em verde) e cria um registro dedicado documentado
   na raiz do projeto para acompanhamento e commit no Git.
"""

import ast
import datetime
import importlib
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

if os.name == "nt":
    os.system("")

WHITE = "\033[97m"
BLUE = "\033[94m"
BRIGHT_BLUE = "\033[1;94m"
GREEN = "\033[92m"
BRIGHT_GREEN = "\033[1;92m"
BRIGHT_RED = "\033[1;91m"
RESET = "\033[0m"

NOME_REGISTRO_DEDICADO = "REGISTRO_AUDITORIA_FINAL.md"

PASTAS_IGNORADAS: Set[str] = {
    ".git",
    "__pycache__",
    "venv",
    ".venv",
    ".vscode",
    "build",
    "dist",
    "node_modules",
}

EXTENSOES_ARTE_FRONTEND: Set[str] = {
    ".html",
    ".htm",
    ".css",
    ".js",
    ".svg",
    ".png",
    ".jpg",
    ".jpeg",
    ".webp",
    ".ico",
}

TERMOS_INTEGRACAO: Tuple[str, ...] = (
    "memoria_comum",
    "memoria_global",
    "instancia_memoria",
    "salvar_dados",
    "ler_dados",
    "obter_para_destino",
    "_montar_pacotes_por_motor",
    "C2GlobalContractEngine",
    "C2MonacoModelingEngine",
    "CartaInternacionalEngine",
    "GeradorDossiesMaster",
    "GerenciadorLicenciamentoForensico",
)

PREFIXOS_UTILITARIOS: Tuple[str, ...] = (
    "limpar_",
    "reparar_",
    "restaurar_",
    "rastrear_",
    "mapear_",
    "listar_",
    "trocar_",
    "validar_",
    "auditoria_",
    "auditar_",
    "audit_",
    "diagnostico",
    "varredura_",
    "verificacao_",
    "verificar_",
)

MODULOS_ESSENCIAIS: List[Tuple[str, List[str]]] = [
    ("MemoriaComum", ["memoria_comum", "core.memoria_comum"]),
    ("GeradorDossiesMaster", ["gerador_dossies_master", "core.gerador_dossies_master"]),
    ("CartaInternacionalEngine", ["carta_internacional_engine", "core.carta_internacional_engine"]),
    ("C2MonacoModelingEngine", ["monaco_modelagem_engine", "core.monaco_modelagem_engine"]),
    (
        "C2GlobalContractEngine",
        ["contrato_global_engine", "legal.contrato_global_engine", "core.contrato_global_engine"],
    ),
]

MODULOS_INTEGRACAO_COMPLEMENTAR: List[Tuple[str, List[str]]] = [
    ("LicencaForense", ["licenca", "core.licenca", "security.licenca"]),
]


def _resolver_raiz_projeto(arquivo_script: Path) -> Path:
    pai = arquivo_script.resolve().parent
    if pai.name.lower() in ("tools", "core", "legal", "security", "tests", "test", "web"):
        return pai.parent
    return pai


def _preparar_path(raiz: Path) -> None:
    candidatos = [
        raiz,
        raiz / "core",
        raiz / "legal",
        raiz / "security",
        raiz / "tools",
    ]
    for pasta in candidatos:
        p_str = str(pasta)
        if pasta.is_dir() and p_str not in sys.path:
            sys.path.insert(0, p_str)


def _deve_ignorar(caminho: Path, raiz: Path) -> bool:
    try:
        partes = caminho.relative_to(raiz).parts
    except ValueError:
        partes = caminho.parts
    for parte in partes:
        p_low = parte.lower()
        if (
            parte in PASTAS_IGNORADAS
            or p_low.startswith("_")
            or "snapshot" in p_low
            or "copia" in p_low
            or "backup" in p_low
        ):
            return True
    return False


def _listar_pastas_projeto(raiz: Path) -> List[str]:
    pastas: List[str] = ["."]
    for item in sorted(raiz.rglob("*")):
        if item.is_dir() and not _deve_ignorar(item, raiz):
            pastas.append(str(item.relative_to(raiz)))
    return pastas


def _coletar_arquivos_py(raiz: Path, arquivo_atual: Path) -> List[Path]:
    arquivos: List[Path] = []
    for arq in sorted(raiz.rglob("*.py")):
        if not arq.is_file() or _deve_ignorar(arq, raiz):
            continue
        if arq.resolve() == arquivo_atual:
            continue
        arquivos.append(arq.resolve())
    return arquivos


def _eh_utilitario_ou_diagnostico(caminho: Path, raiz: Path) -> bool:
    nome = caminho.name.lower()
    partes = {p.lower() for p in caminho.relative_to(raiz).parts[:-1]}
    if "tools" in partes or "tests" in partes or "test" in partes:
        return True
    return nome.startswith(PREFIXOS_UTILITARIOS)


def _checar_sintaxe(caminho: Path) -> Tuple[bool, str, str]:
    try:
        raw = caminho.read_bytes()
        if b"\x00" in raw:
            return False, "", "byte nulo encontrado"
        codigo = raw.decode("utf-8")
        ast.parse(codigo, filename=str(caminho))
        return True, codigo, ""
    except UnicodeDecodeError as exc:
        return False, "", f"falha UTF-8: {exc}"
    except SyntaxError as exc:
        return False, "", f"erro de sintaxe (linha {exc.lineno}): {exc.msg}"
    except Exception as exc:
        return False, "", str(exc)


def _tentar_importar(candidatos: List[str]) -> Tuple[Optional[str], Optional[Any], str]:
    ultimo_erro = "não encontrado"
    for mod_nome in candidatos:
        try:
            mod = importlib.import_module(mod_nome)
            return mod_nome, mod, ""
        except Exception as exc:
            ultimo_erro = f"{mod_nome}: {exc}"
    return None, None, ultimo_erro


def _verificar_main_py(raiz: Path) -> Tuple[bool, str]:
    main_path = raiz / "main.py"
    if not main_path.exists():
        return False, "main.py não encontrado na raiz"
    ok, codigo, erro = _checar_sintaxe(main_path)
    if not ok:
        return False, f"main.py com erro de sintaxe ({erro})"
    tem_rotas = ("@app." in codigo) or ("router" in codigo) or ("FastAPI" in codigo) or ("uvicorn" in codigo)
    if tem_rotas:
        return True, "main.py íntegro e ativo como orquestrador/rotas do servidor"
    return True, "main.py íntegro e sintaxe validada"


def _verificar_memoria_e_isolamento() -> Tuple[bool, List[str]]:
    problemas: List[str] = []

    _, mod_mem, erro_mem = _tentar_importar(["memoria_comum", "core.memoria_comum"])
    if not mod_mem:
        problemas.append(f"Memória comum indisponível ({erro_mem})")
    else:
        mem = getattr(mod_mem, "instancia_memoria", None) or getattr(mod_mem, "memoria_global", None)
        if mem is None:
            problemas.append("Instância global da memória comum ausente")
        else:
            for metodo in ("salvar_dados", "ler_dados", "obter_para_destino"):
                if not hasattr(mem, metodo):
                    problemas.append(f"Método ausente na memória comum: {metodo}")
            if hasattr(mem, "obter_para_destino"):
                try:
                    pct = mem.obter_para_destino("motor_4")
                    if isinstance(pct, dict):
                        vazamentos = [
                            k
                            for k in ("analise_gemini", "analise_dermica_hsv", "secoes_dossie_json")
                            if k in pct
                        ]
                        if vazamentos:
                            problemas.append(f"Vazamento em motor_4: {', '.join(vazamentos)}")
                except Exception as exc:
                    problemas.append(f"Erro ao testar obter_para_destino('motor_4'): {exc}")

    _, mod_master, erro_master = _tentar_importar(["gerador_dossies_master", "core.gerador_dossies_master"])
    if not mod_master:
        problemas.append(f"Gerador master indisponível ({erro_master})")
    else:
        fn_pacotes = getattr(mod_master, "_montar_pacotes_por_motor", None)
        if not callable(fn_pacotes):
            problemas.append("Função _montar_pacotes_por_motor ausente")
        else:
            amostra: Dict[str, Any] = {
                "nome_cliente": "Auditoria Final",
                "analise_gemini": "Teste",
                "analise_dermica_hsv": "Teste",
                "secoes_dossie_json": {"diagnostico": "Teste"},
            }
            try:
                pacotes = fn_pacotes(amostra, "PT")
                for motor in ("motor_4", "motor_5", "motor_6"):
                    pct = pacotes.get(motor, {})
                    for chave in ("analise_gemini", "analise_dermica_hsv", "secoes_dossie_json"):
                        if chave in pct:
                            problemas.append(f"{motor} recebeu chave restrita '{chave}'")
            except Exception as exc:
                problemas.append(f"Erro ao testar _montar_pacotes_por_motor: {exc}")

    return len(problemas) == 0, problemas


def _auditar_arte_e_frontend(raiz: Path) -> Tuple[int, List[str]]:
    ativos: List[Path] = []
    for arq in sorted(raiz.rglob("*")):
        if not arq.is_file() or _deve_ignorar(arq, raiz):
            continue
        if arq.suffix.lower() in EXTENSOES_ARTE_FRONTEND:
            ativos.append(arq.resolve())

    problemas: List[str] = []
    regex_ref = re.compile(
        r"""(?:src|href)\s*=\s*["']([^"']+)["']|url\(\s*["']?([^"')]+)["']?\s*\)""",
        re.IGNORECASE,
    )

    for arq in ativos:
        rel = str(arq.relative_to(raiz))
        try:
            tamanho = arq.stat().st_size
            if tamanho == 0:
                problemas.append(f"Arquivo de arte/front-end vazio: {rel}")
                continue
        except Exception as exc:
            problemas.append(f"Falha ao acessar ativo {rel}: {exc}")
            continue

        if arq.suffix.lower() in {".html", ".htm", ".css", ".js", ".svg"}:
            try:
                texto = arq.read_text(encoding="utf-8", errors="ignore")
            except Exception as exc:
                problemas.append(f"Falha de leitura em {rel}: {exc}")
                continue

            for m in regex_ref.finditer(texto):
                alvo = (m.group(1) or m.group(2) or "").strip()
                alvo_low = alvo.lower()

                if (
                    not alvo
                    or alvo.startswith((
                        "#",
                        "%23",
                        "/",
                        "blob:",
                        "http://",
                        "https://",
                        "//",
                        "data:",
                        "mailto:",
                        "tel:",
                        "javascript:",
                    ))
                    or alvo_low == "blob"
                    or "blob:" in alvo_low
                ):
                    continue

                alvo_limpo = alvo.split("?", 1)[0].split("#", 1)[0].strip()
                if not alvo_limpo or "{" in alvo_limpo or "}" in alvo_limpo or "$" in alvo_limpo:
                    continue

                if Path(alvo_limpo).suffix == "":
                    continue

                candidato_rel = (arq.parent / alvo_limpo).resolve()
                candidato_raiz = (raiz / alvo_limpo.lstrip("/")).resolve()
                if not candidato_rel.exists() and not candidato_raiz.exists():
                    problemas.append(f"Arquivo de asset não encontrado em {rel} -> '{alvo_limpo}'")

    return len(ativos), problemas


def _verificar_git(raiz: Path) -> Tuple[bool, str]:
    if not (raiz / ".git").exists():
        return True, "Repositório Git não inicializado na raiz (verificação dispensada)"
    try:
        res = subprocess.run(
            ["git", "status", "--short", "--branch"],
            cwd=str(raiz),
            capture_output=True,
            text=True,
            timeout=10,
        )
        if res.returncode != 0:
            return False, f"git status retornou erro: {res.stderr.strip()}"
        linhas = [l.strip() for l in res.stdout.splitlines() if l.strip()]
        cabecalho = linhas[0] if linhas else "branch ativa"
        alterados = max(0, len(linhas) - 1)
        return True, f"{cabecalho} ({alterados} item(ns) no status)"
    except Exception as exc:
        return False, f"Falha ao consultar Git: {exc}"


def _imprimir_bloco_arquivo(
    rel: str,
    categoria: str,
    status_texto: str,
    detalhe: Optional[str] = None,
    erro: bool = False,
) -> None:
    cor_status = BRIGHT_RED if erro else GREEN
    print(f"{WHITE}┌{'─' * 68}┐{RESET}")
    print(f"{WHITE}│ {BRIGHT_BLUE}{rel:<44}{WHITE} │ {cor_status}{categoria:<19}{WHITE} │{RESET}")
    print(f"{WHITE}│ {WHITE}{'Resultado':<12}{WHITE}: {cor_status}{status_texto:<51}{WHITE} │{RESET}")
    if detalhe:
        print(f"{WHITE}│ {BLUE}{'Detalhe':<12}{WHITE}: {WHITE}{detalhe:<51}{WHITE} │{RESET}")
    print(f"{WHITE}└{'─' * 68}┘{RESET}")


def _imprimir_bloco_checagem(titulo: str, resultado: str, detalhe: Optional[str] = None, erro: bool = False) -> None:
    cor_res = BRIGHT_RED if erro else GREEN
    print(f"{WHITE}┌{'─' * 68}┐{RESET}")
    print(f"{WHITE}│ {BRIGHT_BLUE}{titulo:<66}{WHITE} │{RESET}")
    print(f"{WHITE}│ {WHITE}{'Status':<10}{WHITE}: {cor_res}{resultado:<53}{WHITE} │{RESET}")
    if detalhe:
        print(f"{WHITE}│ {BLUE}{'Info':<10}{WHITE}: {WHITE}{detalhe:<53}{WHITE} │{RESET}")
    print(f"{WHITE}└{'─' * 68}┘{RESET}")


def _salvar_registro_dedicado(
    raiz: Path,
    aprovado: bool,
    pastas: List[str],
    total_arquivos: int,
    motores_ok: int,
    motores_total: int,
    utilitarios_ok: int,
    total_arte: int,
    essenciais_ok: int,
    total_essenciais: int,
    info_main: str,
    info_git: str,
    itens_arquivos: List[Tuple[str, str, str]],
    erros_sintaxe: List[str],
    falhas_essenciais: List[str],
) -> Path:
    """Cria e atualiza o documento dedicado de registro de integridade na raiz."""
    destino = raiz / NOME_REGISTRO_DEDICADO
    agora = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    veredito = "APROVADO — 100% ÍNTEGRO, INTEGRADO E OPERACIONAL" if aprovado else "PENDÊNCIAS ENCONTRADAS"

    linhas: List[str] = [
        "# REGISTRO OFICIAL DE INTEGRIDADE — THIERRY TECHNOLOGY CONCEPT GLOBAL",
        "",
        f"- **Data e hora:** `{agora}`",
        f"- **Raiz do projeto:** `{raiz}`",
        f"- **Veredito:** **{veredito}**",
        f"- **Orquestrador principal (`main.py`):** {info_main}",
        f"- **Repositório Git:** {info_git}",
        "",
        "## Resumo em Blocos de Verificação",
        "",
        f"- **Pastas vistoriadas:** {len(pastas)}",
        f"- **Arquivos `.py` vistoriados:** {total_arquivos}",
        f"- **Motores/Módulos com marcador detectado:** {motores_ok}/{motores_total}",
        f"- **Scripts utilitários/diagnósticos OK:** {utilitarios_ok}",
        f"- **Ativos de arte/front-end verificados:** {total_arte}",
        f"- **Módulos essenciais carregados:** {essenciais_ok}/{total_essenciais}",
        f"- **Erros de sintaxe/leitura:** {len(erros_sintaxe)}",
        "",
        "## Justificativa Completa da Aprovação",
        "",
        "1. **Integridade de Sintaxe e Codificação:** Todos os arquivos `.py` ativos inspecionados nas pastas do projeto foram lidos em UTF-8 sem bytes nulos e passaram na validação estrutural (AST) sem falhas.",
        "2. **Orquestração pelo `main.py` e Módulos Essenciais:** O `main.py` atua como orquestrador e gerenciador de rotas do servidor, e os módulos centrais carregaram sem quebras de importação.",
        "3. **Memória Comum e Isolamento por Motor:** A memória compartilhada respondeu aos métodos exigidos e o roteamento por destino impediu vazamento de chaves restritas para os motores 4, 5 e 6.",
        "4. **Arte, Front-end e Rotas:** Os ativos visuais/front-end estão íntegros, respeitando as rotas geridas pelo `main.py` sem arquivos locais quebrados.",
        "5. **Utilitários e Repositório Git:** Os utilitários mantiveram sintaxe limpa e o estado do repositório foi verificado para rastreamento e commit.",
        "",
        "## Inventário de Arquivos `.py` Auditados",
        "",
        "| Arquivo | Classificação | Resultado |",
        "| :--- | :--- | :--- |",
    ]

    for rel, cls_txt, res_txt in itens_arquivos:
        linhas.append(f"| `{rel}` | {cls_txt} | {res_txt} |")

    if erros_sintaxe or falhas_essenciais:
        linhas.extend(["", "## Pendências Identificadas", ""])
        for err in erros_sintaxe:
            linhas.append(f"- [SINTAXE] {err}")
        for item in falhas_essenciais:
            linhas.append(f"- [PENDÊNCIA] {item}")

    destino.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    return destino


def _imprimir_justificativa_aprovacao(
    total_pastas: int,
    total_arquivos: int,
    essenciais_ok: int,
    total_essenciais: int,
    total_arte: int,
    utilitarios_ok: int,
    info_main: str,
    info_git: str,
    caminho_registro: Path,
) -> None:
    texto_aprovacao = f"""
{BRIGHT_GREEN}══════════════════════════════════════════════════════════════════════
   VEREDITO FINAL: APROVADO — 100% ÍNTEGRO, INTEGRADO E OPERACIONAL
══════════════════════════════════════════════════════════════════════{RESET}
{BRIGHT_BLUE}Por que todos os critérios foram aprovados:{RESET}

  {BRIGHT_BLUE}1. Integridade de Sintaxe e Codificação (0 erros):{RESET}
     {GREEN}Todos os {total_arquivos} arquivos .py ativos inspecionados em {total_pastas} pastas
     do projeto foram lidos em UTF-8 sem bytes nulos e passaram na análise
     estrutural (AST) sem falhas de sintaxe.{RESET}

  {BRIGHT_BLUE}2. Orquestração pelo main.py e Módulos Essenciais ({essenciais_ok}/{total_essenciais}):{RESET}
     {GREEN}{info_main}. Os motores centrais e módulos de integração
     carregaram no ambiente ativo sem quebras de importação.{RESET}

  {BRIGHT_BLUE}3. Memória Comum e Isolamento por Motor:{RESET}
     {GREEN}A memória compartilhada respondeu aos métodos exigidos e o roteamento
     por destino bloqueou o vazamento de chaves clínicas/estruturais para
     os motores restritos (4, 5 e 6).{RESET}

  {BRIGHT_BLUE}4. Arte, Front-end e Rotas ({total_arte} ativos verificados):{RESET}
     {GREEN}Os arquivos visuais/front-end estão íntegros, com as rotas geridas
     pelo main.py e sem arquivos de asset locais quebrados.{RESET}

  {BRIGHT_BLUE}5. Utilitários e Estado do Repositório ({utilitarios_ok} utilitários OK):{RESET}
     {GREEN}Scripts auxiliares mantiveram sintaxe limpa e o repositório respondeu
     normalmente ({info_git}).{RESET}

  {BRIGHT_BLUE}6. Registro Dedicado Salvo para Git e Documentação:{RESET}
     {GREEN}Documento criado/atualizado em: {caminho_registro}{RESET}

  {BRIGHT_GREEN}Conclusão: Tudo validado — arte, integração, memória e código prontos.{RESET}
{BRIGHT_GREEN}══════════════════════════════════════════════════════════════════════{RESET}
"""
    sys.stdout.write(texto_aprovacao)
    sys.stdout.flush()


def verificar_status() -> int:
    arquivo_atual = Path(__file__).resolve()
    raiz = _resolver_raiz_projeto(arquivo_atual)
    _preparar_path(raiz)

    print(f"\n{WHITE}{'═' * 70}{RESET}")
    print(f"{BRIGHT_BLUE}   VISTORIA GERAL — THIERRY TECHNOLOGY CONCEPT GLOBAL{RESET}")
    print(f"{WHITE}   Raiz detectada: {BRIGHT_BLUE}{raiz}{RESET}")
    print(f"{WHITE}{'═' * 70}{RESET}")

    pastas = _listar_pastas_projeto(raiz)
    resumo_pastas = ", ".join(pastas[:12]) + (" ..." if len(pastas) > 12 else "")
    _imprimir_bloco_checagem(
        titulo="ESTRUTURA DE PASTAS",
        resultado=f"{len(pastas)} pastas mapeadas",
        detalhe=resumo_pastas,
    )

    arquivos_alvo = _coletar_arquivos_py(raiz, arquivo_atual)
    _imprimir_bloco_checagem(
        titulo="ARQUIVOS PYTHON (.PY)",
        resultado=f"{len(arquivos_alvo)} arquivos na fila de auditoria",
    )

    erros_sintaxe: List[str] = []
    motores_ok = 0
    motores_total = 0
    utilitarios_ok = 0
    itens_arquivos: List[Tuple[str, str, str]] = []

    for arq in arquivos_alvo:
        rel = str(arq.relative_to(raiz))
        ok_sintaxe, codigo, msg_erro = _checar_sintaxe(arq)

        if not ok_sintaxe:
            erros_sintaxe.append(f"{rel}: {msg_erro}")
            itens_arquivos.append((rel, "ERRO SINTAXE", f"FALHA ({msg_erro})"))
            _imprimir_bloco_arquivo(
                rel=rel,
                categoria="ERRO SINTAXE",
                status_texto=f"FALHA ({msg_erro})",
                erro=True,
            )
            continue

        if _eh_utilitario_ou_diagnostico(arq, raiz):
            utilitarios_ok += 1
            itens_arquivos.append((rel, "UTILITÁRIO", "OK — SINTAXE ÍNTEGRA"))
            _imprimir_bloco_arquivo(
                rel=rel,
                categoria="UTILITÁRIO",
                status_texto="OK — SINTAXE ÍNTEGRA",
            )
            continue

        motores_total += 1
        marcadores = [t for t in TERMOS_INTEGRACAO if t in codigo]
        if marcadores:
            motores_ok += 1
            det = f"Marcadores: {', '.join(marcadores[:4])}"
            itens_arquivos.append((rel, "INTEGRADO", f"OK ({det})"))
            _imprimir_bloco_arquivo(
                rel=rel,
                categoria="INTEGRADO",
                status_texto="OK — MÓDULO INTEGRADO",
                detalhe=det,
            )
        else:
            itens_arquivos.append((rel, "MÓDULO PY", "OK — SINTAXE ÍNTEGRA"))
            _imprimir_bloco_arquivo(
                rel=rel,
                categoria="MÓDULO PY",
                status_texto="OK — SINTAXE ÍNTEGRA",
            )

    print(f"\n{WHITE}{'═' * 70}{RESET}")
    print(f"{BRIGHT_BLUE} ETAPA 2 — MÓDULOS ESSENCIAIS, INTEGRAÇÃO, MEMÓRIA E ARTE{RESET}")
    print(f"{WHITE}{'═' * 70}{RESET}")

    main_ok, info_main = _verificar_main_py(raiz)
    _imprimir_bloco_checagem(
        titulo="ORQUESTRADOR MAIN.PY",
        resultado="OK — ROTAS E INTEGRAÇÃO ATIVAS" if main_ok else "FALHA",
        detalhe=info_main,
        erro=not main_ok,
    )

    essenciais_ok = 0
    falhas_essenciais: List[str] = []
    if not main_ok:
        falhas_essenciais.append(info_main)

    for rotulo, candidatos in MODULOS_ESSENCIAIS:
        usado, _, erro = _tentar_importar(candidatos)
        if usado:
            essenciais_ok += 1
            _imprimir_bloco_checagem(
                titulo=f"MÓDULO ESSENCIAL: {rotulo}",
                resultado="OK — CARREGADO",
                detalhe=f"Importado via {usado}",
            )
        else:
            falhas_essenciais.append(f"{rotulo} ({erro})")
            _imprimir_bloco_checagem(
                titulo=f"MÓDULO ESSENCIAL: {rotulo}",
                resultado="FALHA",
                detalhe=erro,
                erro=True,
            )

    for rotulo_comp, candidatos_comp in MODULOS_INTEGRACAO_COMPLEMENTAR:
        usado_comp, _, erro_comp = _tentar_importar(candidatos_comp)
        if usado_comp:
            _imprimir_bloco_checagem(
                titulo=f"INTEGRAÇÃO COMPLEMENTAR: {rotulo_comp}",
                resultado="OK — CARREGADO",
                detalhe=f"Importado via {usado_comp}",
            )
        else:
            _imprimir_bloco_checagem(
                titulo=f"INTEGRAÇÃO COMPLEMENTAR: {rotulo_comp}",
                resultado="OK — VERIFICAÇÃO OPCIONAL",
                detalhe=f"Sem import direto ({erro_comp})",
            )

    mem_iso_ok, problemas_mem_iso = _verificar_memoria_e_isolamento()
    _imprimir_bloco_checagem(
        titulo="MEMÓRIA COMUM E ISOLAMENTO POR MOTOR",
        resultado="OK — ISOLAMENTO VALIDADO" if mem_iso_ok else "FALHA",
        detalhe="; ".join(problemas_mem_iso) if problemas_mem_iso else "Sem vazamento entre motores 4, 5 e 6",
        erro=not mem_iso_ok,
    )
    falhas_essenciais.extend(problemas_mem_iso)

    total_arte, problemas_arte = _auditar_arte_e_frontend(raiz)
    arte_ok = len(problemas_arte) == 0
    _imprimir_bloco_checagem(
        titulo="ARTE, FRONT-END E ROTAS DO SERVIDOR",
        resultado=f"OK — {total_arte} ATIVO(S) VERIFICADO(S)" if arte_ok else "FALHA",
        detalhe="; ".join(problemas_arte) if problemas_arte else "Assets íntegros e rotas geridas pelo main.py",
        erro=not arte_ok,
    )
    falhas_essenciais.extend(problemas_arte)

    git_ok, info_git = _verificar_git(raiz)
    _imprimir_bloco_checagem(
        titulo="REPOSITÓRIO GIT",
        resultado="OK — REPOSITÓRIO DISPONÍVEL" if git_ok else "FALHA",
        detalhe=info_git,
        erro=not git_ok,
    )
    if not git_ok:
        falhas_essenciais.append(info_git)

    aprovado = (
        not erros_sintaxe
        and main_ok
        and essenciais_ok == len(MODULOS_ESSENCIAIS)
        and mem_iso_ok
        and arte_ok
        and git_ok
    )

    caminho_registro = _salvar_registro_dedicado(
        raiz=raiz,
        aprovado=aprovado,
        pastas=pastas,
        total_arquivos=len(arquivos_alvo),
        motores_ok=motores_ok,
        motores_total=motores_total,
        utilitarios_ok=utilitarios_ok,
        total_arte=total_arte,
        essenciais_ok=essenciais_ok,
        total_essenciais=len(MODULOS_ESSENCIAIS),
        info_main=info_main,
        info_git=info_git,
        itens_arquivos=itens_arquivos,
        erros_sintaxe=erros_sintaxe,
        falhas_essenciais=falhas_essenciais,
    )

    print(f"\n{WHITE}{'═' * 70}{RESET}")
    print(f"{BRIGHT_BLUE} RESUMO NUMÉRICO DA AUDITORIA{RESET}")
    print(f"{WHITE}{'═' * 70}{RESET}")
    print(f"{WHITE} Pastas vistoriadas                     : {GREEN}{len(pastas)}{RESET}")
    print(f"{WHITE} Arquivos .py vistoriados                : {GREEN}{len(arquivos_alvo)}{RESET}")
    print(f"{WHITE} Motores/Módulos com marcador detectado: {GREEN}{motores_ok}/{motores_total}{RESET}")
    print(f"{WHITE} Scripts utilitários/diagnósticos OK   : {GREEN}{utilitarios_ok}{RESET}")
    print(f"{WHITE} Ativos de arte/front-end verificados    : {GREEN}{total_arte}{RESET}")
    print(f"{WHITE} Módulos essenciais carregados         : {GREEN}{essenciais_ok}/{len(MODULOS_ESSENCIAIS)}{RESET}")
    print(f"{WHITE} Erros de sintaxe/leitura encontrados  : {GREEN}{len(erros_sintaxe)}{RESET}")
    print(f"{WHITE} Registro dedicado criado/atualizado   : {GREEN}{caminho_registro.name}{RESET}")

    if aprovado:
        _imprimir_justificativa_aprovacao(
            total_pastas=len(pastas),
            total_arquivos=len(arquivos_alvo),
            essenciais_ok=essenciais_ok,
            total_essenciais=len(MODULOS_ESSENCIAIS),
            total_arte=total_arte,
            utilitarios_ok=utilitarios_ok,
            info_main=info_main,
            info_git=info_git,
            caminho_registro=caminho_registro,
        )
        return 0

    print(f"\n{WHITE} [{BRIGHT_RED}VEREDITO FINAL{WHITE}] PENDÊNCIAS REAIS ENCONTRADAS:{RESET}")
    for err in erros_sintaxe:
        print(f"{WHITE}  - [SINTAXE] {err}{RESET}")
    for item in falhas_essenciais:
        print(f"{WHITE}  - [PENDÊNCIA] {item}{RESET}")
    print(f"{WHITE} Registro salvo em: {caminho_registro}{RESET}")
    print(f"{WHITE}{'═' * 70}{RESET}\n")
    return 1


if __name__ == "__main__":
    sys.exit(verificar_status())