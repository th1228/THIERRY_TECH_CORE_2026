# -*- coding: utf-8 -*-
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
    return convertido.replace('__RDT__', '.').replace('__RMIL__', ',')'Organizador Cirúrgico - TTC Global (Tricologia PDF + Plotly + 3 Blocos Visagismo +\n\nMatriz Nutracêutica)\nUso:\n  python organizador_tricologia.py --desfazer\n  python\n\norganizador_tricologia.py --auditar\n  python organizador_tricologia.py --simular\n\npython organizador_tricologia.py --aplicar'

import argparse
import ast
import os
import py_compile
import shutil
import sys
from datetime import datetime

MARCADOR_INICIO = "# === [TTC ORGANIZER] SECAO ESTRATEGICA & 3 BLOCOS VISAGISMO ==="
MARCADOR_FIM = "# === [/TTC ORGANIZER] SECAO ESTRATEGICA & 3 BLOCOS VISAGISMO ==="

MARCADOR_MATRIZ_INICIO = "# === [TTC ORGANIZER] GRAFICO MATRIZ NUTRACEUTICA ==="
MARCADOR_MATRIZ_FIM = "# === [/TTC ORGANIZER] GRAFICO MATRIZ NUTRACEUTICA ==="

BLOCO_INJETAVEL = 'try:\n            import io as _io_ttc\n            import plotly.graph_objects as\n\n_go_ttc\n            from reportlab.platypus import Image as _RLImage_ttc\n\n_hist_raw = (\n                self.telemetria_externa.get("historico")\n\nor (self.dossie_memoria.get("historico") if isinstance(getattr(self,\n\n"dossie_memoria", None), dict) else None)\n                or [\n\n{"mes": "M0", "densidade": self.densidade_fios, "indice_saude": max(20.0, 100.0 -\n\nself.miniaturizacao)},\n                    {"mes": "M3", "densidade":\n\nround(self.densidade_fios * 0.98, 1), "indice_saude": max(25.0, 100.0 -\n\nself.miniaturizacao * 0.9)},\n                    {"mes": "M6", "densidade":\n\nround(self.densidade_fios * 0.96, 1), "indice_saude": max(30.0, 100.0 -\n\nself.miniaturizacao * 0.8)},\n                    {"mes": "M9", "densidade":\n\nround(self.densidade_fios * 0.95, 1), "indice_saude": max(35.0, 100.0 -\n\nself.miniaturizacao * 0.75)},\n                ]\n            )\n\n            def\n\n_normalizar_historico_ttc(hist):\n                if not isinstance(hist, list) or\n\nnot hist:\n                    return []\n                saida = []\n\nfor idx, item in enumerate(hist):\n                    if isinstance(item, dict):\n\nrotulo = str(item.get("mes") or item.get("etapa") or item.get("periodo") or\n\nf"T{idx+1}")\n                        dens = float(item.get("densidade") or\n\nitem.get("densidade_fios") or self.densidade_fios)\n                        saude =\n\nfloat(item.get("indice_saude") or item.get("saude") or max(20.0, 100.0 -\n\nself.miniaturizacao))\n                        saida.append({"rotulo": rotulo,\n\n"densidade": dens, "saude": saude})\n                return saida\n\n            def\n\ngerar_radar_plotly(historico):\n                norm =\n\n_normalizar_historico_ttc(historico)\n                categorias = ["Densidade",\n\n"Refracao", "Hidratacao", "Ancoragem", "Longevidade"]\n                base_val =\n\nmin(95.0, max(35.0, (norm[-1]["saude"] if norm else 70.0)))\n                valores\n\n= [\n                    min(100.0, round(self.densidade_fios / 1.6, 1)),\n\nmin(100.0, round(float(dados.get("indice_n", 1.54)) * 55.0, 1)),\n\nmin(100.0, round(100.0 - (self.umidade_ar * 0.25), 1)),\n\nmin(100.0, round(100.0 - self.miniaturizacao, 1)),\n\nround(base_val, 1),\n                ]\n                fig = _go_ttc.Figure(\n\ndata=[\n                        _go_ttc.Scatterpolar(\n\nr=valores + [valores[0]],\n                            theta=categorias +\n\n[categorias[0]],\n                            fill="toself",\n\nname="Perfil Atual",\n                        )\n                    ]\n\n)\n                fig.update_layout(\n\npolar=dict(radialaxis=dict(visible=True, range=[0, 100])),\n\nshowlegend=False,\n                    margin=dict(l=30, r=30, t=30, b=30),\n\nwidth=360,\n                    height=260,\n                )\n\npng_bytes = fig.to_image(format="png")\n                return\n\n_RLImage_ttc(_io_ttc.BytesIO(png_bytes), width=230, height=165)\n\n            def\n\ngerar_curva_plotly(historico):\n                norm =\n\n_normalizar_historico_ttc(historico)\n                eixo_x = [p["rotulo"] for p in\n\nnorm] if norm else ["M0", "M3", "M6", "M9"]\n                eixo_y = [p["densidade"]\n\nfor p in norm] if norm else [self.densidade_fios] * 4\n                fig =\n\n_go_ttc.Figure()\n                fig.add_trace(_go_ttc.Scatter(x=eixo_x, y=eixo_y,\n\nmode="lines+markers", name="Densidade"))\n                fig.update_layout(\n\nxaxis_title="Horizonte",\n                    yaxis_title="Fios/cm²",\n\nmargin=dict(l=35, r=20, t=25, b=35),\n                    width=380,\n\nheight=260,\n                )\n                png_bytes =\n\nfig.to_image(format="png")\n                return\n\n_RLImage_ttc(_io_ttc.BytesIO(png_bytes), width=245, height=165)\n\n            def\n\nconstruir_secao_estrategica(historico):\n                estilo_sec_est =\n\nParagraphStyle(\n                    "SecEstrategicaTTC",\n\nfontSize=7.5,\n                    fontName="Helvetica-Bold",\n\ntextColor=MONACO_NAVY,\n                    spaceBefore=6,\n\nspaceAfter=3,\n                )\n                estilo_bloco_tit = ParagraphStyle(\n\n"BlocoTitTTC",\n                    fontSize=6.0,\n\nfontName="Helvetica-Bold",\n                    textColor=SOVEREIGN_GOLD,\n\nleading=11.5,\n                )\n                estilo_bloco_txt = ParagraphStyle(\n\n"BlocoTxtTTC",\n                    fontSize=5.5,\n\nfontName="Helvetica",\n                    textColor=DARK_TEXT,\n\nleading=11.5,\n                )\n\n                if self.lang == "EN":\n\nb1_tit, b1_txt = (\n                        "1. CUTTING STYLE",\n\nf"Structural perimeter & weight balance calibrated for {self.segment} to preserve\n\nvisual density with {dados[\'taxa_miniaturizacao\']}% miniaturization index.",\n\n)\n                    b2_tit, b2_txt = (\n                        "2. COLOR\n\nINDICATION",\n                        f"Optical refractive calibration\n\n(n={dados[\'indice_n\']}) and thermal/pollution safeguard ({self.saturacao_poluicao})\n\nto maximize fiber luminosity.",\n                    )\n                    b3_tit,\n\nb3_txt = (\n                        "3. FACE SOFTENINGS",\n\nf"Contour & proportion framing aligned with stress factor ({self.fator_cortisol})\n\nand circadian rhythm ({self.pico_cortisol_dinamico}).",\n                    )\n\ncab_graf = "<b>STRATEGIC BIOMETRIC RADAR & LONGITUDINAL CURVE</b>"\n\nelse:\n                    b1_tit, b1_txt = (\n                        "1. ESTILO DE\n\nCORTE",\n                        f"Arquitetura de perímetro e distribuição de peso\n\ncalibrada para {self.segment}, preservando densidade visual com miniaturização\n\nprojetada em {dados[\'taxa_miniaturizacao\']}%.",\n                    )\n\nb2_tit, b2_txt = (\n                        "2. INDICAÇÃO DE COR",\n\nf"Calibração óptica (n={dados[\'indice_n\']}) e proteção contra oxidação/poluição\n\n({self.saturacao_poluicao}) para maximizar brilho e uniformidade da fibra.",\n\n)\n                    b3_tit, b3_txt = (\n                        "3. SUAVIZAÇÕES DE\n\nROSTO",\n                        f"Suavização de contornos e harmonia facial ajustada\n\nao fator de estresse ({self.fator_cortisol}) e janela circadiana\n\n({self.pico_cortisol_dinamico}).",\n                    )\n\ncab_graf = "<b>RADAR ESTRATÉGICO & CURVA PROJETIVA (PLOTLY)</b>"\n\nitens_est = [\n                    Paragraph(cab_graf, estilo_sec_est),\n\nSpacer(1, 8.0),\n                ]\n\n                try:\n\nimg_radar = gerar_radar_plotly(historico)\n                    img_curva =\n\ngerar_curva_plotly(historico)\n                    tab_graf = Table([[img_radar,\n\nimg_curva]], colWidths=[257, 257])\n                    tab_graf.setStyle(\n\nTableStyle(\n                            [\n                                ("BOX",\n\n(0, 0), (-1, -1), 0.5, CARD_BORDER),\n                                ("INNERGRID",\n\n(0, 0), (-1, -1), 0.3, CARD_BORDER),\n                                ("ALIGN", (0,\n\n0), (-1, -1), "CENTER"),\n                                ("VALIGN", (0, 0), (-1,\n\n-1), "MIDDLE"),\n                                ("TOPPADDING", (0, 0), (-1, -1),\n\n4),\n                                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),\n\n]\n                        )\n                    )\n\nitens_est.append(tab_graf)\n                    itens_est.append(Spacer(1, 9.0))\n\nexcept Exception as _err_graf_ttc:\n                    itens_est.append(\n\nParagraph(f"<i>Gráficos Plotly indisponíveis neste ambiente ({_err_graf_ttc}).</i>",\n\nestilo_bloco_txt)\n                    )\n\n                dados_3_blocos = [\n\n[Paragraph(b1_tit, estilo_bloco_tit), Paragraph(b1_txt, estilo_bloco_txt)],\n\n[Paragraph(b2_tit, estilo_bloco_tit), Paragraph(b2_txt, estilo_bloco_txt)],\n\n[Paragraph(b3_tit, estilo_bloco_tit), Paragraph(b3_txt, estilo_bloco_txt)],\n\n]\n                tab_3_blocos = Table(dados_3_blocos, colWidths=[130, 384])\n\ntab_3_blocos.setStyle(\n                    TableStyle(\n                        [\n\n("BACKGROUND", (0, 0), (-1, -1), WHITE_BG),\n\n("ROWBACKGROUNDS", (0, 0), (-1, -1), [TABLE_HEADER_BG, WHITE_BG]),\n\n("BOX", (0, 0), (-1, -1), 0.5, CARD_BORDER),\n\n("INNERGRID", (0, 0), (-1, -1), 0.3, CARD_BORDER),\n\n("TOPPADDING", (0, 0), (-1, -1), 3),\n                            ("BOTTOMPADDING",\n\n(0, 0), (-1, -1), 3),\n                            ("LEFTPADDING", (0, 0), (-1, -1),\n\n4),\n                            ("RIGHTPADDING", (0, 0), (-1, -1), 4),\n\n("VALIGN", (0, 0), (-1, -1), "MIDDLE"),\n                        ]\n\n)\n                )\n                itens_est.append(tab_3_blocos)\n\nreturn itens_est\n\n            story.extend(construir_secao_estrategica(_hist_raw))\n\nexcept Exception as _err_sec_ttc:\n            print(f"[AVISO TTC ORGANIZER] Seção\n\nestratégica ignorada: {_err_sec_ttc}")'.lstrip("\n")

BLOCO_MATRIZ_INJETAVEL = 'def gerar_grafico_matriz_nutraceutica_divergente_ttc(\n    densidade_fios=78.0,\n\nminiaturizacao=18.0,\n    umidade_ar=62.0,\n    fator_cortisol=1.35,\n\nlargura_pt=500.0,\n    altura_pt=160.0,\n):\n    try:\n        import io as _io_m\n\nimport plotly.graph_objects as _go_m\n        from reportlab.platypus import Image as\n\n_RLImage_m\n    except Exception:\n        return None\n\n    try:\n        dens =\n\nfloat(densidade_fios if densidade_fios is not None else 78.0)\n        mini =\n\nfloat(miniaturizacao if miniaturizacao is not None else 18.0)\n        umid =\n\nfloat(umidade_ar if umidade_ar is not None else 62.0)\n        cort =\n\nfloat(fator_cortisol if fator_cortisol is not None else 1.35)\n\n        ganho_biodisp\n\n= round(min(100.0, max(25.0, 65.0 + (umid - 50.0) * 0.4)), 1)\n        ganho_protecao\n\n= round(min(100.0, max(20.0, 58.0 + (dens - 70.0) * 0.5)), 1)\n\nganho_aderencia = round(min(100.0, max(30.0, 74.0 - max(0.0, cort - 1.2) * 15.0)),\n\n1)\n\n        perda_deficit = round(-min(100.0, max(10.0, mini * 1.6)), 1)\n\nperda_oxidativa = round(-min(100.0, max(12.0, (cort - 1.0) * 48.0)), 1)\n\nperda_ambiente = round(-min(100.0, max(8.0, abs(75.0 - umid) * 1.1)), 1)\n\ncategorias = [\n            "Biodisponibilidade (+)",\n            "Defesa\n\nAntioxidante (+)",\n            "Aderência / Resposta (+)",\n            "Défice\n\nFolicular (-)",\n            "Carga Oxidativa (-)",\n            "Pressão Higrométrica\n\n(-)",\n        ]\n        valores = [\n            ganho_biodisp,\n\nganho_protecao,\n            ganho_aderencia,\n            perda_deficit,\n\nperda_oxidativa,\n            perda_ambiente,\n        ]\n        cores = ["#d4af37" if\n\nv >= 0 else "#b03a2e" for v in valores]\n\n        fig = _go_m.Figure(\n\ndata=[\n                _go_m.Bar(\n                    x=categorias,\n\ny=valores,\n                    marker_color=cores,\n\ntext=[f"{v:+.1f}" for v in valores],\n                    textposition="outside",\n\n)\n            ]\n        )\n        fig.add_hline(y=0, line_width=1.1,\n\nline_color="#444444")\n        fig.update_layout(\n            title={\n\n"text": "Matriz Nutracêutica Dinâmica — Balanço Positivo (+) vs. Negativo (-)",\n\n"font": {"size": 10, "color": "#111111"},\n                "x": 0.02,\n            },\n\ntemplate="plotly_white",\n            margin=dict(l=26, r=14, t=30, b=24),\n\nyaxis=dict(range=[-105, 115], zeroline=True, tickfont=dict(size=8)),\n\nxaxis=dict(tickfont=dict(size=7.5)),\n            showlegend=False,\n\nwidth=820,\n            height=280,\n        )\n        png_bytes =\n\nfig.to_image(format="png", scale=1.5)\n        if not png_bytes:\n            return\n\nNone\n        return _RLImage_m(_io_m.BytesIO(png_bytes), width=float(largura_pt),\n\nheight=float(altura_pt))\n    except Exception:\n        return None'.lstrip("\n")


def _stmt_garante_retorno_no_fim(stmt: ast.stmt) -> bool:
    """Verifica de forma conservadora se um statement sempre encerra com return."""
    if isinstance(stmt, ast.Return):
        return True
    if isinstance(stmt, ast.If):
        if not stmt.orelse:
            return False
        then_ok = any(_stmt_garante_retorno_no_fim(s) for s in stmt.body)
        else_ok = any(_stmt_garante_retorno_no_fim(s) for s in stmt.orelse)
        return then_ok and else_ok
    if isinstance(stmt, ast.Try):
        body_ok = any(_stmt_garante_retorno_no_fim(s) for s in stmt.body)
        handlers_ok = all(any(_stmt_garante_retorno_no_fim(s) for s in h.body) for h in stmt.handlers)
        return body_ok and (handlers_ok if stmt.handlers else True)
    return False


def mapear_funcoes_e_retornos(codigo: str) -> list[dict]:
    """Mapeia funções/métodos, faixas de linha, returns e riscos de tipagem via AST."""
    mapa = []
    try:
        arvore = ast.parse(codigo)
    except SyntaxError:
        return mapa

    for node in ast.walk(arvore):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            anotacao = ast.unparse(node.returns) if node.returns is not None else None
            returns_info = []
            for sub in ast.walk(node):
                if isinstance(sub, ast.Return):
                    val_desc = (
                        "None/vazio"
                        if sub.value is None
                        or (isinstance(sub.value, ast.Constant) and sub.value.value is None)
                        else ast.unparse(sub.value)[:45]
                    )
                    returns_info.append((sub.lineno, val_desc))

            garante_fim = any(_stmt_garante_retorno_no_fim(s) for s in node.body)
            exige_str = bool(anotacao and "str" in anotacao and "None" not in anotacao)
            tem_return_nulo = any(desc == "None/vazio" for _, desc in returns_info)
            risco_pylance = exige_str and (tem_return_nulo or not garante_fim)

            mapa.append(
                {
                    "nome": node.name,
                    "linha_inicio": node.lineno,
                    "linha_fim": getattr(node, "end_lineno", node.lineno),
                    "anotacao": anotacao or "(sem anotação)",
                    "returns": returns_info,
                    "garante_retorno_fim": garante_fim,
                    "risco_pylance": risco_pylance,
                }
            )

    mapa.sort(key=lambda item: item["linha_inicio"])
    return mapa


def localizar_arquivo_alvo(caminho_informado: str | None) -> str:
    candidatos = [
        caminho_informado,
        os.path.join("core", "tricologia_ultra_avancada.py"),
        "tricologia_ultra_avancada.py",
    ]
    for c in candidatos:
        if c and os.path.isfile(c):
            return os.path.abspath(c)
    raise FileNotFoundError("Não encontrei tricologia_ultra_avancada.py em core/ nem na raiz.")


def auditar_arquivo(caminho: str) -> dict:
    with open(caminho, "r", encoding="utf-8") as f:
        codigo = f.read()
    linhas = codigo.splitlines()

    sintaxe_ok = True
    erro_sintaxe = None
    try:
        ast.parse(codigo)
    except SyntaxError as e:
        sintaxe_ok = False
        erro_sintaxe = f"Linha {e.lineno}: {e.msg}"

    def _achar_linha(termo: str) -> int | None:
        for idx, l in enumerate(linhas, start=1):
            if termo in l:
                return idx
        return None

    return {
        "caminho": caminho,
        "total_linhas": len(linhas),
        "sintaxe_ok": sintaxe_ok,
        "erro_sintaxe": erro_sintaxe,
        "linha_engine": _achar_linha("class C2UltraAdvancedTrichologyEngine"),
        "linha_gerar_pdf": _achar_linha("def gerar_pdf_tricologia_avancada"),
        "linha_bloco_p2": _achar_linha("bloco_mestre_pagina2"),
        "linha_doc_build": _achar_linha("doc.build("),
        "ja_tem_marcador": MARCADOR_INICIO in codigo,
        "tem_radar": "gerar_radar_plotly" in codigo,
        "tem_curva": "gerar_curva_plotly" in codigo,
        "tem_secao_est": "construir_secao_estrategica" in codigo,
        "tem_corte": "ESTILO DE CORTE" in codigo or "CUTTING STYLE" in codigo,
        "tem_cor": "INDICAÇÃO DE COR" in codigo or "COLOR INDICATION" in codigo,
        "tem_suavizacao": "SUAVIZAÇÕES DE ROSTO" in codigo or "FACE SOFTENINGS" in codigo,
        "ja_tem_matriz_func": MARCADOR_MATRIZ_INICIO in codigo,
        "mapa_funcoes": mapear_funcoes_e_retornos(codigo),
        "codigo": codigo,
        "linhas": linhas,
    }


def imprimir_diagnostico(info: dict) -> None:
    print("=" * 68)
    print("MAPEAMENTO E DIAGNÓSTICO DO ARQUIVO DE TRICOLOGIA")
    print("=" * 68)
    print(f"Arquivo        : {info['caminho']}")
    print(f"Total linhas   : {info['total_linhas']}")
    print(f"Sintaxe AST    : {'OK' if info['sintaxe_ok'] else 'ERRO -> ' + str(info['erro_sintaxe'])}")
    print(f"Engine         : linha {info['linha_engine']}")
    print(f"gerar_pdf_...  : linha {info['linha_gerar_pdf']}")
    print(f"bloco_p2       : linha {info['linha_bloco_p2']}")
    print(f"doc.build(...) : linha {info['linha_doc_build']}")
    print("-" * 68)
    print("CHECKLIST DE INTEGRAÇÃO:")
    print(f"  [{'OK' if info['tem_radar'] else 'FALTA'}] gerar_radar_plotly")
    print(f"  [{'OK' if info['tem_curva'] else 'FALTA'}] gerar_curva_plotly")
    print(f"  [{'OK' if info['tem_secao_est'] else 'FALTA'}] construir_secao_estrategica")
    print(f"  [{'OK' if info['tem_corte'] else 'FALTA'}] Bloco 1: Estilo de corte")
    print(f"  [{'OK' if info['tem_cor'] else 'FALTA'}] Bloco 2: Indicação de cor")
    print(f"  [{'OK' if info['tem_suavizacao'] else 'FALTA'}] Bloco 3: Suavizações de rosto")
    print(f"  [{'OK' if info['ja_tem_marcador'] else 'FALTA'}] Marcador de injeção do Organizador")
    print(f"  [{'OK' if info['ja_tem_matriz_func'] else 'FALTA'}] Função gráfico divergente Matriz Nutracêutica")

    funcoes_criticas = [
        f for f in info["mapa_funcoes"]
        if f["risco_pylance"] or (f["linha_inicio"] <= 775 <= f["linha_fim"])
    ]
    if funcoes_criticas:
        print("-" * 68)
        print("MAPEAMENTO DE FUNÇÕES CRÍTICAS / REGIÃO LINHA 770:")
        for f in funcoes_criticas:
            status = "RISCO PYLANCE" if f["risco_pylance"] else "MAPEADA"
            rets_str = ", ".join([f"L{ln}:{val}" for ln, val in f["returns"]]) or "nenhum return"
            print(
                f"  [{status}] {f['nome']} (linhas {f['linha_inicio']}..{f['linha_fim']}) | "
                f"retorno anotado: {f['anotacao']} | garante_fim={f['garante_retorno_fim']} | returns=[{rets_str}]"
            )
    print("=" * 68)


def montar_novo_codigo(info: dict) -> tuple[str, int]:
    if not info["sintaxe_ok"]:
        raise RuntimeError(f"Arquivo tem erro de sintaxe antes da edição: {info['erro_sintaxe']}")

    linhas = info["linhas"]
    alvo_idx = None

    if not info["ja_tem_marcador"]:
        inicio_busca = (info["linha_gerar_pdf"] or 1) - 1
        for i in range(inicio_busca, len(linhas)):
            if "idioma_canvas = self.lang" in linhas[i] or "doc.build(" in linhas[i]:
                alvo_idx = i
                break
        if alvo_idx is None:
            raise RuntimeError("Não encontrei ponto de inserção seguro ('idioma_canvas = self.lang' ou 'doc.build(').")
        novo_texto = "\n".join(linhas[:alvo_idx]) + "\n" + BLOCO_INJETAVEL + "\n".join(linhas[alvo_idx:]) + "\n"
        ast.parse(novo_texto)
        return novo_texto, alvo_idx + 1

    if not info["ja_tem_matriz_func"]:
        idx_fim = None
        for i, l in enumerate(linhas):
            if MARCADOR_FIM in l:
                idx_fim = i + 1
                break
        if idx_fim is None:
            raise RuntimeError("Marcador inicial existe, mas marcador final não foi encontrado.")
        novo_texto = "\n".join(linhas[:idx_fim]) + "\n" + BLOCO_MATRIZ_INJETAVEL + "\n".join(linhas[idx_fim:]) + "\n"
        ast.parse(novo_texto)
        return novo_texto, idx_fim + 1

    raise RuntimeError("Os blocos do Organizador já estão presentes neste arquivo.")


def restaurar_ultimo_backup(caminho: str) -> str:
    pasta = os.path.dirname(caminho)
    nome_base = os.path.basename(caminho)
    prefixo = f"{nome_base}.bak_"
    backups = sorted(
        [os.path.join(pasta, f) for f in os.listdir(pasta) if f.startswith(prefixo)],
        key=os.path.getmtime,
        reverse=True,
    )
    if not backups:
        raise FileNotFoundError(f"Nenhum backup encontrado com padrão {prefixo}* em {pasta}.")
    ultimo = backups[0]
    shutil.copy2(ultimo, caminho)
    return ultimo


def main() -> int:
    parser = argparse.ArgumentParser(description="Organizador de integração de Tricologia/Plotly/Visagismo")
    parser.add_argument("--arquivo", help="Caminho para tricologia_ultra_avancada.py")
    parser.add_argument("--auditar", action="store_true", help="Apenas mostra diagnóstico e checklist")
    parser.add_argument("--simular", action="store_true", help="Mostra onde e o que será inserido sem alterar o arquivo")
    parser.add_argument("--aplicar", action="store_true", help="Aplica a alteração com backup e validação AST")
    parser.add_argument("--desfazer", action="store_true", help="Restaura o backup .bak_ mais recente do arquivo alvo")
    args = parser.parse_args()

    if not (args.auditar or args.simular or args.aplicar or args.desfazer):
        args.auditar = True

    try:
        caminho = localizar_arquivo_alvo(args.arquivo)

        if args.desfazer:
            restaurado_de = restaurar_ultimo_backup(caminho)
            print(f"[DESFEITO] Arquivo restaurado de: {restaurado_de}")
            info_pos = auditar_arquivo(caminho)
            imprimir_diagnostico(info_pos)
            return 0 if info_pos["sintaxe_ok"] else 1

        info = auditar_arquivo(caminho)
        imprimir_diagnostico(info)

        if args.auditar:
            return 0 if info["sintaxe_ok"] else 1

        novo_codigo, linha_insercao = montar_novo_codigo(info)

        if args.simular:
            print(f"[SIMULAÇÃO] Inserção planejada na linha {linha_insercao} de {caminho}.")
            print("[SIMULAÇÃO] Nenhum arquivo foi modificado.")
            return 0

        if args.aplicar:
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = f"{caminho}.bak_{stamp}"
            shutil.copy2(caminho, backup_path)
            try:
                with open(caminho, "w", encoding="utf-8") as f:
                    f.write(novo_codigo)
                py_compile.compile(caminho, doraise=True)
                print(f"[SUCESSO] Alteração aplicada na linha {linha_insercao}.")
                print(f"[BACKUP] Salvo em: {backup_path}")
                return 0
            except Exception as erro_pos:
                shutil.copy2(backup_path, caminho)
                print(f"[REVERTIDO] Falha após escrita ({erro_pos}). Backup restaurado automaticamente.")
                return 1

    except Exception as exc:
        print(f"[ERRO] {exc}")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())

# === INICIO QUEBRA MAXIMA TRICOLOGIA ULTRA (REPARAR_TRICOLOGIA_ULTRA_AVANCADA) ===
import re as _re_trico_ultra
from typing import List as _List_trico_ultra


def _quebrar_maximo_tricologia_ultra(
    texto: object,
    max_chars: int = 85,
    respiro_duplo: bool = True,
) -> str:
    """
    Fragmenta ao máximo textos densos de tricologia em blocos curtos com respiro
    visual para eliminar alertas de densidade textual e melhorar Visual/Espaco.
    """
    if texto is None:
        return ""
    raw = str(texto).strip()
    if not raw:
        return ""

    normalizado = _re_trico_ultra.sub(r"[ \t]+", " ", raw)

    segmentos = _re_trico_ultra.split(
        r"(?<=[.!?;:])\s+|\s+(?=[•\-–—|])\s*|,\s+(?=.{25,})",
        normalizado,
    )

    pedacos: _List_trico_ultra[str] = []
    for seg in segmentos:
        trecho = seg.strip()
        if not trecho:
            continue

        while len(trecho) > max_chars:
            corte = trecho.rfind(" ", 18, max_chars)
            if corte == -1:
                corte = max_chars
            parte = trecho[:corte].strip()
            if parte:
                pedacos.append(parte)
            trecho = trecho[corte:].strip()

        if trecho:
            pedacos.append(trecho)

    if not pedacos:
        return raw

    sep = "<br/><br/>" if respiro_duplo else "<br/>"
    return sep.join(pedacos)
# === FIM QUEBRA MAXIMA TRICOLOGIA ULTRA (REPARAR_TRICOLOGIA_ULTRA_AVANCADA) ===
