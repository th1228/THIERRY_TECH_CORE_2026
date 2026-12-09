# 03 - Estrutura HTML e Interface

> Auditoria limpa da interface oficial (abertura_index.html e index.html), rotas, templates e componentes visuais.
> **Auditoria limpa gerada em:** 08/12/2026 21:55 | **Arquivos ativos escaneados:** 501 | **Ocorrências:** 4239

## Conduta Oficial — Interface e Referência Visual
- **Arquivos oficiais:** `abertura_index.html` (abertura) e `index.html` (painel principal) são as referências oficiais do frontend.
- **Isolamento:** Arquivos alternativos (`index_otimizado.html`) e pastas de teste/backup permanecem fora da linha oficial de operação.

## Resumo do que Foi Encontrado no Código Ativo
- **HTMLs oficiais do sistema:** `abertura_index.html` (abertura) e `index.html` (painel principal).
  - Oficial presente: `abertura_index.html`
  - Oficial presente: `index.html`
- **Arquivos ativos com referência direta:** 404
  - `index.html` — **169** ocorrência(s) | termos: `<!doctype, <html, canvas, radar, render, template, ui`
  - `guardiao_organizador.py` — **151** ocorrência(s) | termos: `frontend, route, template, ui`
  - `index_otimizado.html` — **151** ocorrência(s) | termos: `<!doctype, <html, canvas, frontend, radar, render, template, ui`
  - `ajustes_auditoria\auditor_global_mercado.py` — **151** ocorrência(s) | termos: `<html, template, ui`
  - `extrair_raio_x_sistema.py` — **72** ocorrência(s) | termos: `<!doctype, canvas, interface, plotly, radar, ui`
  - `ajustes_auditoria\auditoria_temp.py` — **71** ocorrência(s) | termos: `<html, canvas, interface, route, ui, websocket`
  - `auditoria_fechamento.py` — **54** ocorrência(s) | termos: `plotly, render, template, ui`
  - `core\biogemio_orquestrador.py` — **51** ocorrência(s) | termos: `render, template, ui`
  - `main.py` — **50** ocorrência(s) | termos: `render, route, ui`
  - `gerar_dossie_advogado.py` — **49** ocorrência(s) | termos: `template, ui`
  - `tools\verificar_status_final.py` — **49** ocorrência(s) | termos: `frontend, route, router, ui`
  - `Thierry_Global_RaioX_1.py` — **47** ocorrência(s) | termos: `<!doctype, canvas, interface, plotly, radar, ui`
  - `varredura_sistema_pdf.py` — **47** ocorrência(s) | termos: `template, ui`
  - `core\audit_tudo.py` — **45** ocorrência(s) | termos: `render, route, router, ui, websocket`
  - `core\c2_sovereign_intelligence.py` — **44** ocorrência(s) | termos: `canvas, template, ui`

## Evidências Pontuais no Código Ativo (Amostra)
- `index.html` (linha 1): `<!DOCTYPE html>`
- `index.html` (linha 2): `<html lang="pt-BR">`
- `index.html` (linha 120): `/* MODO CLARO - CONTAINERS GRANDES COM BORDAS SUAVES E FLUIDAS */`
- `guardiao_organizador.py` (linha 47): `PASTAS_ARQUIVO = {"_archive", "archive", "labs", "backup", "backups"}`
- `guardiao_organizador.py` (linha 48): `PASTAS_WEB = {"web", "frontend", "static", "templates", "public", "ui", "painel"}`
- `guardiao_organizador.py` (linha 76): `ARQUIVOS_CHAVE_INSCRICAO = [`
- `index_otimizado.html` (linha 1): `<!DOCTYPE html>`
- `index_otimizado.html` (linha 2): `<html lang="pt-BR">`
- `index_otimizado.html` (linha 120): `/* MODO CLARO - CONTAINERS GRANDES COM BORDAS SUAVES E FLUIDAS */`
- `ajustes_auditoria\auditor_global_mercado.py` (linha 159): `def _coletar_arquivos(self, extensoes: Tuple[str, ...], incluir_ocultos_mibo: bool = False) -> List[str]:`
- `ajustes_auditoria\auditor_global_mercado.py` (linha 161): `for pasta_atual, diretorios, arquivos in os.walk(self.raiz):`
- `ajustes_auditoria\auditor_global_mercado.py` (linha 163): `for arquivo in arquivos:`
- `extrair_raio_x_sistema.py` (linha 23): `Inclui:`
- `extrair_raio_x_sistema.py` (linha 96): `'ARQUIVO_SAIDA_MD = "ORATORIA_THIERRY_TECHNOLOGY_CONCEPT_GLOBAL.md"',`
- `extrair_raio_x_sistema.py` (linha 97): `'ARQUIVO_SAIDA_PDF = "ORATORIA_THIERRY_TECHNOLOGY_CONCEPT_GLOBAL.pdf"',`
- `ajustes_auditoria\auditoria_temp.py` (linha 12): `'env', '.idea', '.vscode', 'dist', 'build',`
- `ajustes_auditoria\auditoria_temp.py` (linha 15): `AUTO_ARQUIVOS = {'auditoria_temp.py', 'auditoria_real.py'}`
- `ajustes_auditoria\auditoria_temp.py` (linha 16): `ARQUIVO_ESTADO_PAINEIS = '.auditoria_painéis_estado.json'`
- `auditoria_fechamento.py` (linha 14): `ENTRY_POINT = None  # Defina como "main.py" se quiser executar o Smoke Test ao vivo`
- `auditoria_fechamento.py` (linha 19): `"node_modules", "dist", "build", ".idea", ".vscode",`
