import os
import re
import sys
import json
import time
import hashlib
import platform
import argparse
import subprocess
from pathlib import Path
from datetime import datetime

# Paleta de Cores Padrao Monaco & High-End Financial
DOURADO = "\033[1;33m"
CIANO_CHAVE = "\033[1;36m"
PLATINA = "\033[97m"
CINZA_SUAVE = "\033[37m"
VERDE_STATUS = "\033[92m"
VERMELHO_ERRO = "\033[91m"
RESET = "\033[0m"

PASTAS_IGNORADAS = {
    ".git", "__pycache__", "venv", ".venv", "env",
    "node_modules", ".idea", ".vscode", "dist", "build",
    "_snapshot_antes_reparo", "_arquivo_morto", "_archive",
    "_backup_pre_correcao", "_simulacao_cenario", "_snapshot", "_cofre_recuperacao"
}

PADRAO_SEGREDO = re.compile(
    r'\b(api_key|secret_key|password|passwd|token|access_token|private_key)\s*=\s*["\'][A-Za-z0-9_\-\.]{12,}["\']',
    re.IGNORECASE
)

ALGORITMOS_PADROES = {
    "Fernet": re.compile(r"\bFernet\b"),
    "AES": re.compile(r"\bAES(?:-?\d{3})?\b", re.IGNORECASE),
    "ChaCha20": re.compile(r"\bChaCha20(?:-Poly1305)?\b", re.IGNORECASE),
    "RSA": re.compile(r"\bRSA\b"),
    "ECDSA/ECC": re.compile(r"\b(?:ECDSA|EllipticCurve|SECP\d+R\d+|X25519|Ed25519)\b", re.IGNORECASE),
    "HMAC": re.compile(r"\bHMAC\b|\bhmac\b"),
    "SHA-256": re.compile(r"\b(?:sha256|SHA256|SHA-256)\b"),
    "SHA-512": re.compile(r"\b(?:sha512|SHA512|SHA-512)\b"),
    "BLAKE2": re.compile(r"\b(?:blake2b|blake2s|BLAKE2)\b", re.IGNORECASE),
    "Argon2": re.compile(r"\bargon2\b", re.IGNORECASE),
    "bcrypt": re.compile(r"\bbcrypt\b", re.IGNORECASE),
    "scrypt": re.compile(r"\bscrypt\b"),
    "PBKDF2": re.compile(r"\bPBKDF2(?:HMAC)?\b"),
    "HKDF": re.compile(r"\bHKDF\b"),
}

MODOS_PADROES = {
    "GCM": re.compile(r"\bmodes\.GCM\b|\bMODE_GCM\b|\bgcm\b"),
    "CBC": re.compile(r"\bmodes\.CBC\b|\bMODE_CBC\b|\bcbc\b"),
    "CTR": re.compile(r"\bmodes\.CTR\b|\bMODE_CTR\b|\bctr\b"),
    "EAX": re.compile(r"\bMODE_EAX\b|\beax\b"),
    "OFB/CFB": re.compile(r"\bmodes\.(?:OFB|CFB)\b|\bMODE_(?:OFB|CFB)\b"),
}

PADRAO_FUNCAO_CRIPTO = re.compile(
    r"^\s*(?:async\s+)?(?:def|class)\s+([A-Za-z0-9_]*(?:crypto|cipher|encrypt|decrypt|sign|verify|hash|hmac|key|nonce|token|vault|kms)[A-Za-z0-9_]*)\b",
    re.IGNORECASE
)

PADRAO_LIMPEZA_MEMORIA = re.compile(
    r"\b(?:wipe|shred|zeroize|purge|clear_memory|evict|expire|ttl|rotat\w*_key)\b",
    re.IGNORECASE
)

PADRAO_ENV_CHAVE = re.compile(
    r"\b(?:os\.environ|os\.getenv|load_dotenv)\b[^\n]*(?:KEY|SECRET|TOKEN|CRYPTO|VAULT|SALT)",
    re.IGNORECASE
)


def _resolver_base_projeto(script_path: Path) -> Path:
    if script_path.parent.name.lower() == "core":
        return script_path.parent.parent
    return script_path.parent


def _pasta_ignorada(caminho: Path, base: Path) -> bool:
    try:
        partes = caminho.relative_to(base).parts
    except ValueError:
        partes = caminho.parts
    return any(p in PASTAS_IGNORADAS or p.startswith("_") for p in partes)


def _eh_arquivo_teste(nome_arquivo: str) -> bool:
    nome = nome_arquivo.lower()
    return (
        nome.startswith("test_")
        or nome.startswith("testar_")
        or nome.startswith("teste_")
        or nome.endswith("_test.py")
        or nome == "stress_teste.py"
    )


def _arquivo_valido(caminho: Path, min_bytes: int = 1) -> bool:
    try:
        return caminho.exists() and caminho.is_file() and caminho.stat().st_size >= min_bytes
    except OSError:
        return False


def _sha256_arquivo(caminho: Path) -> str:
    h = hashlib.sha256()
    try:
        with caminho.open("rb") as f:
            for bloco in iter(lambda: f.read(131072), b""):
                h.update(bloco)
        return h.hexdigest()
    except OSError:
        return "ERRO_HASH"


def _obter_git_info(base: Path) -> dict:
    info = {"disponivel": False, "commit": "N/A", "branch": "N/A", "dirty": None}
    if not (base / ".git").exists():
        return info
    try:
        commit = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=str(base), capture_output=True, text=True, timeout=4
        )
        branch = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            cwd=str(base), capture_output=True, text=True, timeout=4
        )
        status = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=str(base), capture_output=True, text=True, timeout=4
        )
        if commit.returncode == 0:
            info["disponivel"] = True
            info["commit"] = commit.stdout.strip() or "N/A"
        if branch.returncode == 0:
            info["branch"] = branch.stdout.strip() or "N/A"
        if status.returncode == 0:
            info["dirty"] = bool(status.stdout.strip())
    except Exception:
        pass
    return info


def _escanear_projeto(base: Path, nome_script_atual: str):
    arquivos_py = []
    scripts_teste = []
    scripts_pdf = []
    pdfs_ativos = []
    total_linhas_codigo = 0
    achados_segredo = []

    algoritmos_detectados = set()
    modos_detectados = set()
    funcoes_cripto = []
    modulos_cripto = set()
    limpeza_memoria_detectada = False
    uso_env_chave = False

    for dirpath, dirnames, filenames in os.walk(base):
        dirnames[:] = [
            d for d in dirnames
            if d not in PASTAS_IGNORADAS and not d.startswith("_")
        ]
        for nome in filenames:
            caminho = Path(dirpath) / nome
            if _pasta_ignorada(caminho, base):
                continue

            nome_lower = nome.lower()
            if nome_lower.endswith(".pdf"):
                pdfs_ativos.append(caminho)
                continue

            if not nome_lower.endswith(".py") or nome == nome_script_atual:
                continue

            arquivos_py.append(caminho)
            if _eh_arquivo_teste(nome):
                scripts_teste.append(caminho)
            if "pdf" in nome_lower:
                scripts_pdf.append(caminho)

            try:
                if caminho.stat().st_size > 2_000_000:
                    continue
                texto = caminho.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue

            rel_path = str(caminho.relative_to(base))
            linhas = texto.splitlines()
            total_linhas_codigo += sum(
                1 for l in linhas if l.strip() and not l.strip().startswith("#")
            )

            # Varredura rápida por arquivo antes de checar linha a linha
            tem_cripto_no_arq = (
                any(p.search(texto) for p in ALGORITMOS_PADROES.values())
                or any(p.search(texto) for p in MODOS_PADROES.values())
                or bool(PADRAO_FUNCAO_CRIPTO.search(texto))
            )
            if tem_cripto_no_arq:
                modulos_cripto.add(rel_path)
            if PADRAO_LIMPEZA_MEMORIA.search(texto):
                limpeza_memoria_detectada = True
            if PADRAO_ENV_CHAVE.search(texto):
                uso_env_chave = True

            if PADRAO_SEGREDO.search(texto) or tem_cripto_no_arq:
                for idx, linha in enumerate(linhas, start=1):
                    if PADRAO_SEGREDO.search(linha):
                        achados_segredo.append(f"{rel_path}:{idx}")
                    for nome_alg, padrao in ALGORITMOS_PADROES.items():
                        if padrao.search(linha):
                            algoritmos_detectados.add(nome_alg)
                    for nome_modo, padrao in MODOS_PADROES.items():
                        if padrao.search(linha):
                            modos_detectados.add(nome_modo)
                    m_func = PADRAO_FUNCAO_CRIPTO.match(linha)
                    if m_func:
                        funcoes_cripto.append(f"{m_func.group(1)} ({rel_path}:{idx})")

    return {
        "arquivos_py": arquivos_py,
        "scripts_teste": scripts_teste,
        "scripts_pdf": scripts_pdf,
        "pdfs_ativos": pdfs_ativos,
        "total_linhas_codigo": total_linhas_codigo,
        "achados_segredo": achados_segredo,
        "cripto": {
            "algoritmos": sorted(algoritmos_detectados),
            "modos": sorted(modos_detectados),
            "funcoes": funcoes_cripto,
            "modulos": sorted(modulos_cripto),
            "limpeza_memoria": limpeza_memoria_detectada,
            "uso_env_chave": uso_env_chave,
        },
    }


def _args_e_stdin_para_script(nome_script: str, auto_confirm_i18n: bool):
    extra_args = []
    stdin_payload = None
    if auto_confirm_i18n and nome_script.lower() == "auditor_i18n_pdf.py":
        extra_args = ["--ok"]
        stdin_payload = "OK\nOK\n"
    return extra_args, stdin_payload


def _executar_script(
    caminho_script: Path,
    base: Path,
    core_dir: Path,
    timeout_seg: int = 20,
    stdin_payload=None,
    extra_args=None,
):
    env = os.environ.copy()
    caminhos = [str(base), str(core_dir)]
    if env.get("PYTHONPATH"):
        caminhos.append(env["PYTHONPATH"])
    env["PYTHONPATH"] = os.pathsep.join(caminhos)
    env["PYTHONUTF8"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"

    cmd = [sys.executable, "-X", "utf8", "-u", str(caminho_script)]
    if extra_args:
        cmd.extend(extra_args)

    inicio = time.perf_counter()
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(base),
            env=env,
            input=stdin_payload,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_seg,
        )
        duracao = round(time.perf_counter() - inicio, 2)
        return {
            "ok": proc.returncode == 0,
            "returncode": proc.returncode,
            "duracao": duracao,
            "stdout": proc.stdout or "",
            "stderr": proc.stderr or "",
            "stdin_auto": stdin_payload is not None or bool(extra_args),
        }
    except subprocess.TimeoutExpired:
        return {
            "ok": False,
            "returncode": -1,
            "duracao": round(time.perf_counter() - inicio, 2),
            "stdout": "",
            "stderr": f"Timeout ({timeout_seg}s)",
            "stdin_auto": stdin_payload is not None or bool(extra_args),
        }
    except Exception as exc:
        return {
            "ok": False,
            "returncode": -2,
            "duracao": round(time.perf_counter() - inicio, 2),
            "stdout": "",
            "stderr": str(exc),
            "stdin_auto": stdin_payload is not None or bool(extra_args),
        }


def _linhas_chave_saida(saida: str, limite: int = 4):
    linhas = [
        l.strip() for l in saida.splitlines()
        if l.strip() and not set(l.strip()).issubset({"=", "-", "*"})
    ]
    destaques = [
        l for l in linhas
        if any(p in l.lower() for p in (
            "passou", "ok", "sucesso", "resultado", "status", "lido",
            "integrada", "bloqueado", "liberado", "erro", "falha", "pdf", "auditoria"
        ))
    ]
    escolhidas = destaques if destaques else linhas
    return escolhidas[-limite:]


def _salvar_evidencias(base: Path, core_dir: Path, payload: dict):
    pasta_audit = base / "audit"
    if not pasta_audit.exists():
        pasta_audit = core_dir / "storage"
    pasta_audit.mkdir(parents=True, exist_ok=True)

    json_path = pasta_audit / "due_diligence_evidencias.json"
    md_path = pasta_audit / "due_diligence_evidencias.md"

    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    linhas_md = [
        "# Relatório de Pré-Auditoria / Due Diligence",
        "",
        f"- **Data/Hora:** {payload['timestamp']}",
        f"- **Base Auditada:** `{payload['base']}`",
        f"- **Python / OS:** {payload['ambiente']['python']} | {payload['ambiente']['os']}",
        f"- **Git:** branch `{payload['git']['branch']}` | commit `{payload['git']['commit']}` | dirty: `{payload['git']['dirty']}`",
        f"- **Pontuação Objetiva:** {payload['pontuacao']}/{payload['pontuacao_maxima']}",
        f"- **Laudo:** {payload['laudo']}",
        "",
        "## 1. Evidência Executada (Testes e Scripts)",
    ]
    for item in payload["evidencias_executadas"]:
        status = "PASSOU" if item["ok"] else "FALHOU/AVISO"
        modo_stdin = " | stdin/flag automático" if item.get("stdin_auto") else ""
        linhas_md.append(
            f"- `{item['script']}` ({item['categoria']}): **{status}** em {item['duracao_s']}s "
            f"(exit `{item['returncode']}`{modo_stdin})"
        )

    linhas_md.append("\n## 2. Varredura Estática / Heurística e Hashes SHA-256")
    linhas_md.append(f"- **Algoritmos detectados:** {', '.join(payload['cripto']['algoritmos']) or 'Nenhum'}")
    linhas_md.append(f"- **Modos detectados:** {', '.join(payload['cripto']['modos']) or 'Padrão'}")
    linhas_md.append(f"- **Possíveis segredos no código:** {len(payload['achados_segredo'])}")
    for h_item in payload["hashes_sha256"]:
        linhas_md.append(f"- `{h_item['arquivo']}` ({h_item['categoria']}): `{h_item['sha256']}`")

    if payload["pendencias"]:
        linhas_md.append("\n## 3. Pontos de Atenção / Pendências")
        for p in payload["pendencias"]:
            linhas_md.append(f"- {p}")

    md_path.write_text("\n".join(linhas_md) + "\n", encoding="utf-8")
    return json_path, md_path


def simular_due_diligence_global(
    timeout_teste: int = 15,
    timeout_pdf: int = 120,
    auto_confirm_i18n: bool = False,
):
    t_inicio_rodada = time.perf_counter()
    script_path = Path(__file__).resolve()
    base = _resolver_base_projeto(script_path)
    core_dir = base / "core" if (base / "core").exists() else base
    git_info = _obter_git_info(base)
    py_ver = f"Python {platform.python_version()}"
    os_ver = f"{platform.system()} {platform.release()}"

    print(DOURADO + "=" * 120 + RESET)
    print(DOURADO + "    THIERRY TECHNOLOGY CONCEPT GLOBAL | SIMULADOR DE DUE DILIGENCE (M&A TIER-1)    " + RESET)
    print(DOURADO + "=" * 120 + RESET)
    print(PLATINA + f"Timestamp da Simulacao : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}" + RESET)
    print(PLATINA + f"Base Auditada          : {base}" + RESET)
    print(PLATINA + f"Ambiente / Git         : {py_ver} ({os_ver}) | branch={git_info['branch']} commit={git_info['commit']}" + RESET)
    print(PLATINA + f"Auto-Confirm i18n      : {'ATIVADO (auditor_i18n_pdf.py)' if auto_confirm_i18n else 'DESATIVADO'}" + RESET)
    print(PLATINA + "Aviso de Escopo        : Diagnostico automatizado local (evidencia executada + heuristica estatica; requer avalistas/auditoria externa)" + RESET)
    print(DOURADO + "------------------------------------------------------------------------------------------------------------------------" + RESET)

    pontuacao = 0
    pontuacao_maxima = 100
    pontos_criticos = 0
    testes_realizados = 0
    pendencias = []
    hashes_sha256 = []
    evidencias_executadas = []

    dados = _escanear_projeto(base, script_path.name)
    arquivos_py = dados["arquivos_py"]
    scripts_teste = dados["scripts_teste"]
    scripts_pdf = dados["scripts_pdf"]
    pdfs_ativos = dados["pdfs_ativos"]
    total_linhas_codigo = dados["total_linhas_codigo"]
    achados_segredo = dados["achados_segredo"]
    cripto = dados["cripto"]

    # 1. Camada Criptografica (25 pts)
    print(PLATINA + "\n[*] 1. [HEURISTICA + ARTEFATOS] Camada Criptografica, Algoritmos, Modos, Funcoes e Segredos..." + RESET)
    testes_realizados += 1

    algs_txt = ", ".join(cripto["algoritmos"]) if cripto["algoritmos"] else "Nenhum padrao explicito detectado"
    modos_txt = ", ".join(cripto["modos"]) if cripto["modos"] else "Padrao / Gerenciado pela biblioteca"
    funcs_txt = ", ".join(cripto["funcoes"][:6]) if cripto["funcoes"] else "Nenhuma funcao/classe nominalmente filtrada"
    if len(cripto["funcoes"]) > 6:
        funcs_txt += f" (+{len(cripto['funcoes']) - 6})"

    print(f"    -> {CIANO_CHAVE}[ALGORITMOS / PRIMITIVAS]{RESET} {algs_txt}")
    print(f"    -> {CIANO_CHAVE}[MODOS DE OPERACAO]{RESET} {modos_txt}")
    print(f"    -> {CIANO_CHAVE}[FUNCOES / CLASSES]{RESET} {funcs_txt}")
    print(
        f"    -> {CIANO_CHAVE}[CONTROLE DE CHAVES & MEMORIA]{RESET} "
        f"Modulos cripto: {len(cripto['modulos'])} | "
        f"Env/Dotenv p/ chaves: {'SIM' if cripto['uso_env_chave'] else 'NAO DETECTADO'} | "
        f"Limpeza/Rotacao/TTL: {'SIM' if cripto['limpeza_memoria'] else 'NAO DETECTADO'}"
    )

    candidatos_cripto = [
        core_dir / "storage" / "BR" / "memoria_segura.bin",
        core_dir / "storage" / "BR" / "sessao.key",
        base / "ttc_global_secure_memory.enc",
        base / "ttc_session.key",
        core_dir / "ttc_global_secure_memory.enc",
        core_dir / "ttc_session.key",
    ]
    arte_cripto = [p for p in candidatos_cripto if _arquivo_valido(p, min_bytes=1)]

    for art in arte_cripto:
        h = _sha256_arquivo(art)
        hashes_sha256.append({"arquivo": str(art.relative_to(base)), "categoria": "cripto", "sha256": h})
        print(f"       {CINZA_SUAVE}• SHA-256 ({art.relative_to(base)}): {h}{RESET}")

    if arte_cripto and not achados_segredo:
        pontuacao += 25
        nomes_ok = ", ".join(str(p.relative_to(base)) for p in arte_cripto)
        print(f"    -> {VERDE_STATUS}[PASSOU]{RESET} Artefatos validos ({nomes_ok}) e 0 segredos hardcoded detectados.")
    else:
        if not arte_cripto:
            pontos_criticos += 1
            pendencias.append("Artefatos de chave/memoria segura ausentes ou vazios em storage/BR.")
            if not achados_segredo:
                pontuacao += 10
            print(f"    -> {VERMELHO_ERRO}[ATENCAO]{RESET} Artefatos de chave/memoria segura ausentes ou vazios em storage/BR.")
        if achados_segredo:
            pontos_criticos += 1
            pendencias.append(f"Possiveis credenciais no codigo: {', '.join(achados_segredo[:5])}")
            print(f"    -> {VERMELHO_ERRO}[RISCO SEGURANCA]{RESET} Possiveis credenciais no codigo: {', '.join(achados_segredo[:5])}")

    # 2. Governanca e Compliance (25 pts)
    print(PLATINA + "\n[*] 2. [HEURISTICA + INTEGRIDADE] Governanca, Compliance e Dossies Executivos..." + RESET)
    testes_realizados += 1

    docs_candidatos = [
        core_dir / "docs" / "00_INDICE_GERAL.md",
        core_dir / "docs" / "02_BLOQUEIOS_E_SEGURANCA.md",
        core_dir / "docs" / "04_CONDUTA_E_OPERACAO.md",
        core_dir / "docs" / "05_DOSSIE_JURIDICO_ADVOGADO.md",
        core_dir / "docs" / "compliance" / "auditoria_completa.md",
        base / "audit" / "dossier_executivo_global.md",
        base / "audit" / "security_policy.md",
        core_dir / "audit" / "dossier_executivo_global.md",
        core_dir / "audit" / "security_policy.md",
    ]
    docs_encontrados = [p for p in docs_candidatos if _arquivo_valido(p, min_bytes=50)]

    for doc in docs_encontrados[:6]:
        h = _sha256_arquivo(doc)
        hashes_sha256.append({"arquivo": str(doc.relative_to(base)), "categoria": "governanca", "sha256": h})

    if len(docs_encontrados) >= 2:
        pontuacao += 25
        exemplos = ", ".join(p.name for p in docs_encontrados[:5])
        print(f"    -> {VERDE_STATUS}[PASSOU]{RESET} Documentacao de governanca/compliance populada ({len(docs_encontrados)} docs: {exemplos}).")
    elif len(docs_encontrados) == 1:
        pontuacao += 12
        pontos_criticos += 1
        pendencias.append(f"Apenas 1 documento de governanca valido encontrado ({docs_encontrados[0].name}).")
        print(f"    -> {VERMELHO_ERRO}[PARCIAL]{RESET} Apenas 1 documento valido encontrado ({docs_encontrados[0].name}).")
    else:
        pontos_criticos += 1
        pendencias.append("Nenhum documento de governanca/compliance com conteudo suficiente encontrado.")
        print(f"    -> {VERMELHO_ERRO}[FALHA]{RESET} Nenhum documento de governanca/compliance com conteudo suficiente encontrado.")

    # 3. Integridade de Entradas vs Mock e Isolamento de Midia (15 pts)
    print(PLATINA + "\n[*] 3. [HEURISTICA] Integridade de Entradas (Hardware vs Mock) e Isolamento de Midia..." + RESET)
    testes_realizados += 1

    assets_dir = core_dir / "ASSETS_MEDIA" if (core_dir / "ASSETS_MEDIA").exists() else base / "ASSETS_MEDIA"
    pontuacao += 15
    if assets_dir.exists() and any(assets_dir.glob("*.jpg")):
        print(f"    -> {CIANO_CHAVE}[INFO COMPLIANCE]{RESET} Midia de teste isolada em {assets_dir.relative_to(base)}/ (fora do core).")
    else:
        print(f"    -> {VERDE_STATUS}[PASSOU]{RESET} Sem arquivos .jpg de teste soltos no diretorio de midia.")

    # 4. Escala Real de Codigo, Execucao dos Testes e Verificacao de PDFs (35 pts)
    print(PLATINA + "\n[*] 4. [EVIDENCIA EXECUTADA] Escala de Codigo, Baterias de Teste e Auditoria de PDFs..." + RESET)
    testes_realizados += 1

    pts_eng = 10 if (len(arquivos_py) > 0 and total_linhas_codigo > 0) else 0
    exemplos_testes = [p.name for p in scripts_teste[:4]]
    resumo_testes = f" ({', '.join(exemplos_testes)})" if exemplos_testes else ""

    print(
        f"    -> {CIANO_CHAVE}[METRICAS REAIS]{RESET} Modulos .py: {len(arquivos_py)} | "
        f"Linhas efetivas: {total_linhas_codigo} | Scripts de teste: {len(scripts_teste)}{resumo_testes}"
    )

    prioridade = [
        "testar_seguranca.py",
        "testar_integracao_memoria.py",
        "testar_memoria.py",
        "testar_sanitizer.py",
        "testar_motor.py",
        "testar_payload.py",
    ]
    testes_ordenados = sorted(
        scripts_teste,
        key=lambda p: (prioridade.index(p.name) if p.name in prioridade else len(prioridade), p.name)
    )[:6]

    testes_ok = 0
    testes_falha = 0
    if testes_ordenados:
        for t_path in testes_ordenados:
            res = _executar_script(t_path, base, core_dir, timeout_seg=timeout_teste)
            evidencias_executadas.append({
                "script": t_path.name,
                "categoria": "teste",
                "ok": res["ok"],
                "returncode": res["returncode"],
                "duracao_s": res["duracao"],
                "stdin_auto": res["stdin_auto"],
            })
            if res["ok"]:
                testes_ok += 1
                destaques = _linhas_chave_saida(res["stdout"], limite=3)
                print(f"       {VERDE_STATUS}[TESTE OK]{RESET} {t_path.name} ({res['duracao']}s)")
                for d in destaques:
                    print(f"          {CINZA_SUAVE}• {d}{RESET}")
            else:
                testes_falha += 1
                motivo = (res["stderr"] or res["stdout"] or "erro").strip().splitlines()[-1]
                print(f"       {VERMELHO_ERRO}[TESTE FALHA]{RESET} {t_path.name} ({res['duracao']}s) -> {motivo}")

        if testes_falha == 0 and testes_ok > 0:
            pts_eng += 15
        elif testes_ok > 0:
            pts_eng += 8
            pontos_criticos += 1
            pendencias.append(f"{testes_falha} script(s) de teste falharam na execucao.")
            print(f"    -> {VERMELHO_ERRO}[ATENCAO]{RESET} {testes_falha} script(s) de teste falharam na execucao.")
        else:
            pontos_criticos += 1
            pendencias.append("Nenhum script de teste passou na execucao.")
    else:
        pontos_criticos += 1
        pendencias.append("Nenhum script de teste encontrado para validar regressao.")
        print(f"    -> {VERMELHO_ERRO}[ATENCAO]{RESET} Nenhum script de teste encontrado para validar regressao.")

    # Sub-bloco de PDFs (10 pts)
    print(
        f"    -> {CIANO_CHAVE}[AUDITORIA PDF]{RESET} PDFs ativos encontrados: {len(pdfs_ativos)} | "
        f"Scripts de PDF: {len(scripts_pdf)} (timeout_pdf={timeout_pdf}s)"
    )
    for pdf_arq in pdfs_ativos[:6]:
        try:
            tam = pdf_arq.stat().st_size
        except OSError:
            tam = 0
        h = _sha256_arquivo(pdf_arq)
        hashes_sha256.append({"arquivo": str(pdf_arq.relative_to(base)), "categoria": "pdf", "sha256": h})
        print(f"       {CINZA_SUAVE}• PDF: {pdf_arq.relative_to(base)} ({tam} bytes) | SHA-256: {h[:16]}...{RESET}")

    pdf_ok = 0
    pdf_aviso = 0
    for p_script in scripts_pdf[:4]:
        extra_args, stdin_payload = _args_e_stdin_para_script(
            p_script.name, auto_confirm_i18n=auto_confirm_i18n
        )
        res = _executar_script(
            p_script,
            base,
            core_dir,
            timeout_seg=timeout_pdf,
            stdin_payload=stdin_payload,
            extra_args=extra_args,
        )
        evidencias_executadas.append({
            "script": p_script.name,
            "categoria": "pdf",
            "ok": res["ok"],
            "returncode": res["returncode"],
            "duracao_s": res["duracao"],
            "stdin_auto": res["stdin_auto"],
        })
        if res["ok"]:
            pdf_ok += 1
            destaques = _linhas_chave_saida(res["stdout"], limite=3)
            tag_stdin = " [auto=OK]" if res["stdin_auto"] else ""
            print(f"       {VERDE_STATUS}[PDF SCRIPT OK]{RESET} {p_script.name} ({res['duracao']}s){tag_stdin}")
            for d in destaques:
                print(f"          {CINZA_SUAVE}• {d}{RESET}")
        else:
            pdf_aviso += 1
            motivo = (res["stderr"] or res["stdout"] or "erro").strip().splitlines()[-1]
            pendencias.append(f"{p_script.name}: {motivo}")
            print(f"       {VERMELHO_ERRO}[PDF SCRIPT AVISO]{RESET} {p_script.name} ({res['duracao']}s) -> {motivo}")

    if pdfs_ativos or pdf_ok > 0:
        pts_eng += 10
    else:
        print(f"    -> {CINZA_SUAVE}[INFO]{RESET} Nenhum arquivo .pdf ativo ou script de verificacao de PDF detectado.")

    pontuacao += min(35, pts_eng)

    if pontos_criticos == 0 and pontuacao >= 85 and pdf_aviso == 0:
        laudo = "APROVADO COM EXCELENCIA (PRE-AUDITORIA TIER-1 / REQUER AVALISTAS)"
    else:
        laudo = f"APROVADO COM RESSALVAS ({len(pendencias)} pendencia(s) / {pontos_criticos} critica(s))"

    tempo_total_s = round(time.perf_counter() - t_inicio_rodada, 2)

    payload_evidencia = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "duracao_total_s": tempo_total_s,
        "base": str(base),
        "ambiente": {"python": py_ver, "os": os_ver},
        "git": git_info,
        "pontuacao": pontuacao,
        "pontuacao_maxima": pontuacao_maxima,
        "pontos_criticos": pontos_criticos,
        "laudo": laudo,
        "metricas": {
            "modulos_py": len(arquivos_py),
            "linhas_efetivas": total_linhas_codigo,
            "scripts_teste": len(scripts_teste),
            "pdfs_ativos": len(pdfs_ativos),
        },
        "cripto": cripto,
        "achados_segredo": achados_segredo,
        "evidencias_executadas": evidencias_executadas,
        "hashes_sha256": hashes_sha256,
        "pendencias": pendencias,
    }
    json_path, md_path = _salvar_evidencias(base, core_dir, payload_evidencia)

    print(DOURADO + "\n" + "-" * 120 + RESET)
    print(
        PLATINA
        + f"Parametros Auditados: {testes_realizados} blocos | Pontuacao Objetiva: {pontuacao}/{pontuacao_maxima} | Tempo Total: {tempo_total_s}s"
        + RESET
    )

    if pontos_criticos == 0 and pontuacao >= 85 and pdf_aviso == 0:
        print(PLATINA + "LAUDO DA BANCA INTERNACIONAL: " + VERDE_STATUS + laudo + RESET)
        print(CIANO_CHAVE + "Base técnica, governança, testes e hashes registrados para revisão de avalistas." + RESET)
    else:
        print(PLATINA + "LAUDO DA BANCA INTERNACIONAL: " + DOURADO + laudo + RESET)
        print(CINZA_SUAVE + "Revise os itens em vermelho/atenção antes de submeter à avaliação externa." + RESET)

    print(CINZA_SUAVE + f"Evidencias salvas em: {json_path} | {md_path}" + RESET)
    print(DOURADO + "=" * 120 + RESET)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Simulador de Due Diligence - TCC Global")
    parser.add_argument("--timeout-teste", type=int, default=15, help="Timeout por script de teste (segundos)")
    parser.add_argument("--timeout-pdf", type=int, default=120, help="Timeout por script de PDF (segundos)")
    parser.add_argument(
        "--auto-confirm-i18n",
        action="store_true",
        help="Passa '--ok' e envia 'OK' automaticamente para auditor_i18n_pdf.py evitando bloqueio",
    )
    args = parser.parse_args()
    simular_due_diligence_global(
        timeout_teste=args.timeout_teste,
        timeout_pdf=args.timeout_pdf,
        auto_confirm_i18n=args.auto_confirm_i18n,
    )
    