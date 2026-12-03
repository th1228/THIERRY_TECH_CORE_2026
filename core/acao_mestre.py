# -*- coding: utf-8 -*-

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

"""
===========================================================================
THIERRY TECHNOLOGY CONCEPT GLOBAL © 2026 | ALL RIGHTS RESERVED
MIBO SOVEREIGN INTELLIGENCE FRAMEWORK - PROPRIETARY TECH DIRECTIVE
===========================================================================
NOTICE: This software source code and its mathematical algorithms are the 
intellectual property of Thierry Technology Concept Global.

Unauthorized 
distribution, reverse engineering, or usage without a signed NDA/License 
agreement is strictly prohibited under international copyright frameworks.
===========================================================================
"""

import os
from pathlib import Path


def executar_pipeline_mestre(diretorio_raiz):
  print("=" * 65)
  print("🚀 THIERRY TECH CONCEPT GLOBAL - AUDITORIA E CHECKOUT MESTRE")
  print("=" * 65)

  caminho_base = Path(diretorio_raiz)

  if not caminho_base.exists():
    print(f"❌ Erro: O diretorio {diretorio_raiz} nao foi encontrado.")
    return

  # 1. MAPEAMENTO E CONTAGEM TOTAL (Ignora pastas de sistema)
  todos_arquivos = [
      f
      for f in caminho_base.rglob("*")
      if f.is_file()
      and "__pycache__" not in str(f)
      and ".git" not in str(f)
      and f.name != "acao_mestre.py"  # Ignora o proprio script da contagem
  ]
  total_inicial = len(todos_arquivos)
  print(f"📁 Total de arquivos encontrados inicialmente: {total_inicial}")

  # 2. IDENTIFICACAO E LIMPEZA DE DUPLICADOS
  mapa_nomes = {}
  for arq in todos_arquivos:
    nome = arq.name
    if nome not in mapa_nomes:
      mapa_nomes[nome] = []
    mapa_nomes[nome].append(arq)

  duplicados = {
      nome: lista for nome, lista in mapa_nomes.items() if len(lista) > 1
  }
  removidos = 0

  if duplicados:
    print(
        f"🧹 {sum(len(l) - 1 for l in duplicados.values())} arquivos duplicados"
        " detectados. Removendo copias antigas..."
    )
    for nome, lista in duplicados.items():
      # Mantem o mais recente com base na data de modificacao
      lista_ordenada = sorted(
          lista, key=lambda x: x.stat().st_mtime, reverse=True
      )
      oficial = lista_ordenada[0]
      excedentes = lista_ordenada[1:]

      print(f"   [MANTEVE] {oficial}")
      for exc in excedentes:
        try:
          exc.unlink()
          removidos += 1
          print(f"   [DELETOU COPIA] {exc}")
        except OSError as e:
          print(f"   [ERRO AO DELETAR] {exc}: {e}")
  else:
    print("✨ Nenhum arquivo duplicado encontrado. Estrutura limpa.")

  total_final = total_inicial - removidos
  print("-" * 65)
  print(f"📊 Total de arquivos apos a limpeza: {total_final}")

  # 3. CHECKOUT DE INTEGRACAO (Verifica se os arquivos vitais existem)
  print("=" * 65)
  print("🔍 EXECUTANDO CHECKOUT DE INTEGRACAO DOS MODULOS...")

  essenciais = [
      "main.py",
      "licenca.py",
      "licenca_ativa.json",
  ]

  integracao_ok = True
  for essencial in essenciais:
    encontrado = list(caminho_base.rglob(essencial))
    if encontrado:
      print(f"   [OK] Modulo essencial presente: {essencial}")
    else:
      print(f"   [FALTA] Modulo essencial ausente: {essencial}")
      integracao_ok = False

  print("=" * 65)
  if integracao_ok:
    print("✅ STATUS DO SISTEMA: INTEGRACAO APROVADA E PRONTA PARA ZIPAR.")
  else:
    print("⚠️ STATUS DO SISTEMA: ALGUNS MODULOS ESSENCIAIS ESTAO FALTANDO.")
  print("=" * 65)


if __name__ == "__main__":
  # Pega automaticamente a pasta exata onde este script esta rodando (a raiz)
  diretorio_alvo = os.path.dirname(os.path.abspath(__file__))
  executar_pipeline_mestre(diretorio_alvo)
