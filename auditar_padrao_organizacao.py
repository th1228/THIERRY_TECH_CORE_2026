# -*- coding: utf-8 -*-
"""Check-up e auditoria somente leitura do projeto e do próprio auditar_padrao_organizacao.py."""

from __future__ import annotations

import ast
from dataclasses import dataclass, asdict
from datetime import datetime
import hashlib
import json
from pathlib import Path
import sys
from typing import Any


RAIZ_PROJETO = Path(__file__).resolve().parent
ARQUIVO_PROPRIO = Path(__file__).resolve()


@dataclass
class ItemCheckup:
    codigo: str
    nome: str
    peso: int
    pontos: int
    status: str
    detalhe: str


def _hash_sha256_arquivo(caminho: Path) -> str:
    h = hashlib.sha256()
    with caminho.open("rb") as f:
        for bloco in iter(lambda: f.read(65536), b""):
            h.update(bloco)
    return h.hexdigest()


def _localizar_master(raiz: Path, nome_arquivo: str = "gerador_dossies_master.py") -> Path | None:
    candidatos = [
        raiz / nome_arquivo,
        raiz / "Core" / nome_arquivo,
    ]
    for cand in candidatos:
        if cand.is_file():
            return cand.parent

    for encontrado in raiz.rglob(nome_arquivo):
        if encontrado.is_file():
            return encontrado.parent

    return None


def _checkup_proprio_script(arquivo: Path) -> tuple[list[ItemCheckup], dict[str, Any]]:
    itens: list[ItemCheckup] = []
    info_proprio: dict[str, Any] = {
        "arquivo": str(arquivo),
        "existe": arquivo.is_file(),
        "linhas": 0,
        "bytes": 0,
        "sha256": None,
        "sintaxe_ok": False,
        "funcoes_encontradas": [],
    }

    if not arquivo.is_file():
        itens.append(
            ItemCheckup(
                codigo="CHK-01",
                nome="Integridade do próprio script",
                peso=20,
                pontos=0,
                status="FALHA",
                detalhe="Arquivo auditar_padrao_organizacao.py não encontrado.",
            )
        )
        return itens, info_proprio

    codigo_fonte = arquivo.read_text(encoding="utf-8")
    linhas = codigo_fonte.splitlines()
    sha = _hash_sha256_arquivo(arquivo)
    info_proprio["linhas"] = len(linhas)
    info_proprio["bytes"] = arquivo.stat().st_size
    info_proprio["sha256"] = sha

    try:
        arvore = ast.parse(codigo_fonte, filename=str(arquivo))
        funcoes = [
            no.name for no in ast.walk(arvore) if isinstance(no, ast.FunctionDef)
        ]
        info_proprio["sintaxe_ok"] = True
        info_proprio["funcoes_encontradas"] = funcoes
        itens.append(
            ItemCheckup(
                codigo="CHK-01",
                nome="Auto-checkup de sintaxe e estrutura",
                peso=20,
                pontos=20,
                status="OK",
                detalhe=(
                    f"{len(linhas)} linhas | AST válido | {len(funcoes)} função(ões) | "
                    f"SHA-256: {sha[:12]}..."
                ),
            )
        )
    except SyntaxError as exc:
        itens.append(
            ItemCheckup(
                codigo="CHK-01",
                nome="Auto-checkup de sintaxe e estrutura",
                peso=20,
                pontos=0,
                status="FALHA",
                detalhe=f"Erro de sintaxe na linha {exc.lineno}: {exc.msg}",
            )
        )

    return itens, info_proprio


def _checkup_pastas_e_pdfs(raiz: Path) -> tuple[list[ItemCheckup], dict[str, Any]]:
    itens: list[ItemCheckup] = []

    pasta_pdfs_finais = raiz / "pdfs_finais"
    pasta_legado = pasta_pdfs_finais / "legado"

    pdfs_todos = sorted(raiz.rglob("*.pdf"))
    pdfs_oficiais: list[str] = []
    pdfs_legado: list[str] = []
    pdfs_soltos: list[str] = []

    for pdf in pdfs_todos:
        rel = pdf.relative_to(raiz).as_posix()
        partes = pdf.relative_to(raiz).parts
        if len(partes) >= 2 and partes[0] == "pdfs_finais":
            if "legado" in partes[1:]:
                pdfs_legado.append(rel)
            else:
                pdfs_oficiais.append(rel)
        else:
            pdfs_soltos.append(rel)

    estrutura_ok = pasta_pdfs_finais.is_dir() and pasta_legado.is_dir()
    itens.append(
        ItemCheckup(
            codigo="CHK-02",
            nome="Pastas pdfs_finais e legado",
            peso=20,
            pontos=20 if estrutura_ok else 0,
            status="OK" if estrutura_ok else "PENDENTE",
            detalhe=(
                "pdfs_finais/ e pdfs_finais/legado/ presentes."
                if estrutura_ok
                else "Falta criar pdfs_finais/ ou pdfs_finais/legado/."
            ),
        )
    )

    sem_soltos = len(pdfs_soltos) == 0
    itens.append(
        ItemCheckup(
            codigo="CHK-03",
            nome="PDFs soltos fora de pdfs_finais",
            peso=25,
            pontos=25 if sem_soltos else 0,
            status="OK" if sem_soltos else "PENDENTE",
            detalhe=(
                "Zero PDFs soltos fora de pdfs_finais/."
                if sem_soltos
                else f"{len(pdfs_soltos)} PDF(s) solto(s): {', '.join(pdfs_soltos[:5])}"
            ),
        )
    )

    ha_oficiais = len(pdfs_oficiais) > 0
    itens.append(
        ItemCheckup(
            codigo="CHK-04",
            nome="PDFs oficiais em pdfs_finais",
            peso=15,
            pontos=15 if ha_oficiais else 8 if len(pdfs_legado) > 0 else 0,
            status="OK" if ha_oficiais else "PARCIAL",
            detalhe=(
                f"{len(pdfs_oficiais)} oficial(is) em pdfs_finais/; {len(pdfs_legado)} em legado/."
                if ha_oficiais
                else f"0 oficial(is) na raiz de pdfs_finais/; {len(pdfs_legado)} em legado/."
            ),
        )
    )

    resumo = {
        "pdfs_oficiais": pdfs_oficiais,
        "pdfs_legado": pdfs_legado,
        "pdfs_soltos": pdfs_soltos,
        "total_pdfs": len(pdfs_todos),
    }
    return itens, resumo


def _checkup_core_e_100x(raiz: Path, lang: str = "PT") -> tuple[list[ItemCheckup], dict[str, Any]]:
    itens: list[ItemCheckup] = []
    info_100x: dict[str, Any] = {
        "localizado": False,
        "caminho_master": None,
        "icr_base": None,
        "gatekeeper_estado": None,
        "bio_gemeos_qtd": 0,
        "erro": None,
    }

    pasta_master = _localizar_master(raiz)
    if pasta_master is None:
        itens.append(
            ItemCheckup(
                codigo="CHK-05",
                nome="Módulo gerador_dossies_master.py (Core)",
                peso=10,
                pontos=0,
                status="FALHA",
                detalhe="Não encontrado na raiz nem em Core/.",
            )
        )
        itens.append(
            ItemCheckup(
                codigo="CHK-06",
                nome=f"Expansão 100x [{lang}]",
                peso=10,
                pontos=0,
                status="BLOQUEADO",
                detalhe="Sem acesso ao módulo master.",
            )
        )
        return itens, info_100x

    info_100x["localizado"] = True
    info_100x["caminho_master"] = str(pasta_master / "gerador_dossies_master.py")

    if str(pasta_master) not in sys.path:
        sys.path.insert(0, str(pasta_master))

    itens.append(
        ItemCheckup(
            codigo="CHK-05",
            nome="Módulo gerador_dossies_master.py (Core)",
            peso=10,
            pontos=10,
            status="OK",
            detalhe=f"Localizado em: {info_100x['caminho_master']}",
        )
    )

    try:
        import gerador_dossies_master as master  # type: ignore

        contexto = master._montar_contexto_memoria_e_llm(destino="motor_1")
        pacotes = master._montar_pacotes_por_motor(contexto, lang=lang)
        enriquecido = master._enriquecer_pacote_motor_3_100x(pacotes["motor_3"], lang=lang)
        exp = enriquecido.get("expansao_100x", {})

        bgs = exp.get("bio_gemeos_10", [])
        gk = exp.get("gatekeeper", {})
        icr_base = exp.get("icr_base")

        info_100x["icr_base"] = icr_base
        info_100x["gatekeeper_estado"] = gk.get("estado")
        info_100x["bio_gemeos_qtd"] = len(bgs)

        ok_100x = len(bgs) == 10 and gk.get("estado") is not None
        itens.append(
            ItemCheckup(
                codigo="CHK-06",
                nome=f"Expansão 100x [{lang}]",
                peso=10,
                pontos=10 if ok_100x else 5,
                status="OK" if ok_100x else "PARCIAL",
                detalhe=(
                    f"{len(bgs)} Bio-Gêmeos | ICR={icr_base} | Gatekeeper={gk.get('estado')}"
                    if ok_100x
                    else f"Bio-Gêmeos={len(bgs)} | Gatekeeper={gk.get('estado')}"
                ),
            )
        )
    except Exception as exc:
        info_100x["erro"] = str(exc)
        itens.append(
            ItemCheckup(
                codigo="CHK-06",
                nome=f"Expansão 100x [{lang}]",
                peso=10,
                pontos=0,
                status="FALHA",
                detalhe=f"Erro ao ler expansão 100x: {exc}",
            )
        )

    return itens, info_100x


def executar_checkup(raiz: Path = RAIZ_PROJETO, lang: str = "PT") -> dict[str, Any]:
    idioma = lang.upper() if lang.upper() in ("PT", "EN") else "PT"

    c_proprio, info_proprio = _checkup_proprio_script(ARQUIVO_PROPRIO)
    c_pastas, resumo_pdfs = _checkup_pastas_e_pdfs(raiz)
    c_core, info_100x = _checkup_core_e_100x(raiz, lang=idioma)

    todos = c_proprio + c_pastas + c_core
    nota = sum(i.pontos for i in todos)
    maximo = sum(i.peso for i in todos)

    if nota == 100:
        nivel = "EXCELENCIA_100"
        diagnostico = "Tudo alinhado e pronto para o próximo passo."
    elif nota >= 75:
        nivel = "ESTAVEL_COM_PENDENCIAS"
        diagnostico = "Base firme; veja os itens com pontos abaixo do máximo."
    else:
        nivel = "REVISAO_NECESSARIA"
        diagnostico = "Há pendências críticas que merecem atenção antes de avançar."

    return {
        "script": "auditar_padrao_organizacao.py",
        "idioma": idioma,
        "executado_em": datetime.now().isoformat(timespec="seconds"),
        "nota_final": nota,
        "nota_maxima": maximo,
        "nivel": nivel,
        "diagnostico": diagnostico,
        "itens": [asdict(i) for i in todos],
        "auto_checkup": info_proprio,
        "pdfs": resumo_pdfs,
        "motor_100x": info_100x,
    }


def imprimir_checkup(rel: dict[str, Any]) -> None:
    print("=" * 72)
    print(f"CHECK-UP DO SISTEMA — {rel['script']} [{rel['idioma']}]")
    print("=" * 72)

    for item in rel["itens"]:
        print(
            f"[{item['status']:9s}] {item['codigo']} | {item['nome']}: "
            f"{item['pontos']}/{item['peso']} pts — {item['detalhe']}"
        )

    pdfs = rel["pdfs"]
    print("-" * 72)
    print(
        f"PDFs — Oficiais: {len(pdfs['pdfs_oficiais'])} | "
        f"Legado: {len(pdfs['pdfs_legado'])} | "
        f"Soltos: {len(pdfs['pdfs_soltos'])}"
    )
    print(
        f"MÉTRICA FINAL: {rel['nota_final']} / {rel['nota_maxima']} ({rel['nivel']})"
    )
    print(f"DIAGNÓSTICO: {rel['diagnostico']}")
    print("=" * 72)


if __name__ == "__main__":
    arg_lang = sys.argv[1] if len(sys.argv) > 1 else "PT"
    json_mode = "--json" in sys.argv[1:]
    resultado = executar_checkup(RAIZ_PROJETO, lang=arg_lang)
    if json_mode:
        print(json.dumps(resultado, indent=2, ensure_ascii=False))
    else:
        imprimir_checkup(resultado)