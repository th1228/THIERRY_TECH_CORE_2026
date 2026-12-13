# -*- coding: utf-8 -*-
import argparse
import ast
from datetime import datetime
import os
import py_compile
import re as _re_raiz_tric_en
import re as _re_trico_ultra
import shutil
import sys
from typing import List as _List_trico_ultra


def _normalizar_decimal_raiz_en(texto: str, idioma: str = "EN") -> str:
    if not isinstance(texto, str) or not texto:
        return texto
    if not (idioma or "").strip().upper().startswith("EN"):
        return texto
    protegido = _re_raiz_tric_en.sub(r"\b(\d{1,3}),(\d{3})(?!,\d{3})\b", r"\1__RMIL__\2", texto)
    sem_data = _re_raiz_tric_en.sub(r"\b(\d{1,2})\.(\d{1,2})\.(\d{2,4})\b", r"\1__RDT__\2__RDT__\3", protegido)
    convertido = _re_raiz_tric_en.sub(r"(?<![A-Za-z0-9_.])(\d+),(\d+)(?![A-Za-z0-9_])", r"\1.\2", sem_data)
    return convertido.replace("__RDT__", ".").replace("__RMIL__", ",")


"""Organizador Cirúrgico - TTC Global (Tricologia PDF + Plotly + 3 Blocos Visagismo +
Matriz Nutracêutica)
Uso:
  python organizador_tricologia.py --desfazer
  python organizador_tricologia.py --auditar
  python organizador_tricologia.py --simular
  python organizador_tricologia.py --aplicar"""

MARCADOR_INICIO = "# === [TTC ORGANIZER] SECAO ESTRATEGICA & 3 BLOCOS VISAGISMO ==="
MARCADOR_FIM = "# === [/TTC ORGANIZER] SECAO ESTRATEGICA & 3 BLOCOS VISAGISMO ==="

MARCADOR_MATRIZ_INICIO = "# === [TTC ORGANIZER] GRAFICO MATRIZ NUTRACEUTICA ==="
MARCADOR_MATRIZ_FIM = "# === [/TTC ORGANIZER] GRAFICO MATRIZ NUTRACEUTICA ==="

BLOCO_INJETAVEL = """try:
            import io as _io_ttc
            import plotly.graph_objects as _go_ttc
            from reportlab.platypus import Image as _RLImage_ttc

            _hist_raw = (
                self.telemetria_externa.get("historico")
                or (self.dossie_memoria.get("historico") if isinstance(getattr(self, "dossie_memoria", None), dict) else None)
                or [
                    {"mes": "M0", "densidade": self.densidade_fios, "indice_saude": max(20.0, 100.0 - self.miniaturizacao)},
                    {"mes": "M3", "densidade": round(self.densidade_fios * 0.98, 1), "indice_saude": max(25.0, 100.0 - self.miniaturizacao * 0.9)},
                    {"mes": "M6", "densidade": round(self.densidade_fios * 0.96, 1), "indice_saude": max(30.0, 100.0 - self.miniaturizacao * 0.8)},
                    {"mes": "M9", "densidade": round(self.densidade_fios * 0.95, 1), "indice_saude": max(35.0, 100.0 - self.miniaturizacao * 0.75)},
                ]
            )

            def _normalizar_historico_ttc(hist):
                if not isinstance(hist, list) or not hist:
                    return []
                saida = []
                for idx, item in enumerate(hist):
                    if isinstance(item, dict):
                        rotulo = str(item.get("mes") or item.get("etapa") or item.get("periodo") or f"T{idx+1}")
                        dens = float(item.get("densidade") or item.get("densidade_fios") or self.densidade_fios)
                        saude = float(item.get("indice_saude") or item.get("saude") or max(20.0, 100.0 - self.miniaturizacao))
                        saida.append({"rotulo": rotulo, "densidade": dens, "saude": saude})
                return saida

            def gerar_radar_plotly(historico):
                norm = _normalizar_historico_ttc(historico)
                categorias = ["Densidade", "Refracao", "Hidratacao", "Ancoragem", "Longevidade"]
                base_val = min(95.0, max(35.0, (norm[-1]["saude"] if norm else 70.0)))
                valores = [
                    min(100.0, round(self.densidade_fios / 1.6, 1)),
                    min(100.0, round(float(dados.get("indice_n", 1.54)) * 55.0, 1)),
                    min(100.0, round(100.0 - (self.umidade_ar * 0.25), 1)),
                    min(100.0, round(100.0 - self.miniaturizacao, 1)),
                    round(base_val, 1),
                ]
                fig = _go_ttc.Figure(
                    data=[
                        _go_ttc.Scatterpolar(
                            r=valores + [valores[0]],
                            theta=categorias + [categorias[0]],
                            fill="toself",
                            name="Perfil Atual",
                        )
                    ]
                )
                fig.update_layout(
                    polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
                    showlegend=False,
                    margin=dict(l=30, r=30, t=30, b=30),
                    width=360,
                    height=260,
                )
                png_bytes = fig.to_image(format="png")
                return _RLImage_ttc(_io_ttc.BytesIO(png_bytes), width=230, height=165)

            def gerar_curva_plotly(historico):
                norm = _normalizar_historico_ttc(historico)
                eixo_x = [p["rotulo"] for p in norm] if norm else ["M0", "M3", "M6", "M9"]
                eixo_y = [p["densidade"] for p in norm] if norm else [self.densidade_fios] * 4
                fig = _go_ttc.Figure()
                fig.add_trace(_go_ttc.Scatter(x=eixo_x, y=eixo_y, mode="lines+markers", name="Densidade"))
                fig.update_layout(
                    xaxis_title="Horizonte",
                    yaxis_title="Fios/cm²",
                    margin=dict(l=35, r=20, t=25, b=35),
                    width=380,
                    height=260,
                )
                png_bytes = fig.to_image(format="png")
                return _RLImage_ttc(_io_ttc.BytesIO(png_bytes), width=245, height=165)

            def construir_secao_estrategica(historico):
                estilo_sec_est = ParagraphStyle(
                    "SecEstrategicaTTC",
                    fontSize=7.5,
                    fontName="Helvetica-Bold",
                    textColor=MONACO_NAVY,
                    spaceBefore=6,
                    spaceAfter=3,
                )
                estilo_bloco_tit = ParagraphStyle(
                    "BlocoTitTTC",
                    fontSize=6.0,
                    fontName="Helvetica-Bold",
                    textColor=SOVEREIGN_GOLD,
                    leading=11.5,
                )
                estilo_bloco_txt = ParagraphStyle(
                    "BlocoTxtTTC",
                    fontSize=5.5,
                    fontName="Helvetica",
                    textColor=DARK_TEXT,
                    leading=11.5,
                )

                if self.lang == "EN":
                    b1_tit, b1_txt = (
                        "1. CUTTING STYLE",
                        f"Structural perimeter & weight balance calibrated for {self.segment} to preserve visual density with {dados['taxa_miniaturizacao']}% miniaturization index.",
                    )
                    b2_tit, b2_txt = (
                        "2. COLOR INDICATION",
                        f"Optical refractive calibration (n={dados['indice_n']}) and thermal/pollution safeguard ({self.saturacao_poluicao}) to maximize fiber luminosity.",
                    )
                    b3_tit, b3_txt = (
                        "3. FACE SOFTENINGS",
                        f"Contour & proportion framing aligned with stress factor ({self.fator_cortisol}) and circadian rhythm ({self.pico_cortisol_dinamico}).",
                    )
                    cab_graf = "<b>STRATEGIC BIOMETRIC RADAR & LONGITUDINAL CURVE</b>"
                else:
                    b1_tit, b1_txt = (
                        "1. ESTILO DE CORTE",
                        f"Arquitetura de perímetro e distribuição de peso calibrada para {self.segment}, preservando densidade visual com miniaturização projetada em {dados['taxa_miniaturizacao']}%.",
                    )
                    b2_tit, b2_txt = (
                        "2. INDICAÇÃO DE COR",
                        f"Calibração óptica (n={dados['indice_n']}) e proteção contra oxidação/poluição ({self.saturacao_poluicao}) para maximizar brilho e uniformidade da fibra.",
                    )
                    b3_tit, b3_txt = (
                        "3. SUAVIZAÇÕES DE ROSTO",
                        f"Suavização de contornos e harmonia facial ajustada ao fator de estresse ({self.fator_cortisol}) e janela circadiana ({self.pico_cortisol_dinamico}).",
                    )
                    cab_graf = "<b>RADAR ESTRATÉGICO & CURVA PROJETIVA (PLOTLY)</b>"

                itens_est = [
                    Paragraph(cab_graf, estilo_sec_est),
                    Spacer(1, 8.0),
                ]

                try:
                    img_radar = gerar_radar_plotly(historico)
                    img_curva = gerar_curva_plotly(historico)
                    tab_graf = Table([[img_radar, img_curva]], colWidths=[257, 257])
                    tab_graf.setStyle(
                        TableStyle(
                            [
                                ("BOX", (0, 0), (-1, -1), 0.5, CARD_BORDER),
                                ("INNERGRID", (0, 0), (-1, -1), 0.3, CARD_BORDER),
                                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                                ("TOPPADDING", (0, 0), (-1, -1), 4),
                                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                            ]
                        )
                    )
                    itens_est.append(tab_graf)
                    itens_est.append(Spacer(1, 9.0))
                except Exception as _err_graf_ttc:
                    itens_est.append(
                        Paragraph(f"<i>Gráficos Plotly indisponíveis neste ambiente ({_err_graf_ttc}).</i>", estilo_bloco_txt)
                    )

                dados_3_blocos = [
                    [Paragraph(b1_tit, estilo_bloco_tit), Paragraph(b1_txt, estilo_bloco_txt)],
                    [Paragraph(b2_tit, estilo_bloco_tit), Paragraph(b2_txt, estilo_bloco_txt)],
                    [Paragraph(b3_tit, estilo_bloco_tit), Paragraph(b3_txt, estilo_bloco_txt)],
                ]
                tab_3_blocos = Table(dados_3_blocos, colWidths=[130, 384])
                tab_3_blocos.setStyle(
                    TableStyle(
                        [
                            ("BACKGROUND", (0, 0), (-1, -1), WHITE_BG),
                            ("ROWBACKGROUNDS", (0, 0), (-1, -1), [TABLE_HEADER_BG, WHITE_BG]),
                            ("BOX", (0, 0), (-1, -1), 0.5, CARD_BORDER),
                            ("INNERGRID", (0, 0), (-1, -1), 0.3, CARD_BORDER),
                            ("TOPPADDING", (0, 0), (-1, -1), 3),
                            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                            ("LEFTPADDING", (0, 0), (-1, -1), 4),
                            ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                        ]
                    )
                )
                itens_est.append(tab_3_blocos)

                return itens_est

            story.extend(construir_secao_estrategica(_hist_raw))
except Exception as _err_sec_ttc:
            print(f"[AVISO TTC ORGANIZER] Seção estratégica ignorada: {_err_sec_ttc}")"""

BLOCO_MATRIZ_INJETAVEL = """def gerar_grafico_matriz_nutraceutica_divergente_ttc(
    densidade_fios=78.0,
    miniaturizacao=18.0,
    umidade_ar=62.0,
    fator_cortisol=1.35,
    largura_pt=500.0,
    altura_pt=160.0,
):
    try:
        import io as _io_m
        import plotly.graph_objects as _go_m
        from reportlab.platypus import Image as _RLImage_m
    except Exception:
        return None

    try:
        dens = float(densidade_fios if densidade_fios is not None else 78.0)
        mini = float(miniaturizacao if miniaturizacao is not None else 18.0)
        umid = float(umidade_ar if umidade_ar is not None else 62.0)
        cort = float(fator_cortisol if fator_cortisol is not None else 1.35)

        ganho_biodisp = round(min(100.0, max(25.0, 65.0 + (umid - 50.0) * 0.4)), 1)
        ganho_protecao = round(min(100.0, max(20.0, 58.0 + (dens - 70.0) * 0.5)), 1)
        ganho_aderencia = round(min(100.0, max(30.0, 74.0 - max(0.0, cort - 1.2) * 15.0)), 1)

        perda_deficit = round(-min(100.0, max(10.0, mini * 1.6)), 1)
        perda_oxidativa = round(-min(100.0, max(12.0, (cort - 1.0) * 48.0)), 1)
        perda_ambiente = round(-min(100.0, max(8.0, abs(75.0 - umid) * 1.1)), 1)

        categorias = [
            "Biodisponibilidade (+)",
            "Defesa Antioxidante (+)",
            "Aderência / Resposta (+)",
            "Défice Folicular (-)",
            "Carga Oxidativa (-)",
            "Pressão Higrométrica (-)",
        ]
        valores = [
            ganho_biodisp,
            ganho_protecao,
            ganho_aderencia,
            perda_deficit,
            perda_oxidativa,
            perda_ambiente,
        ]
        cores = ["#d4af37" if v >= 0 else "#b03a2e" for v in valores]

        fig = _go_m.Figure(
            data=[
                _go_m.Bar(
                    x=categorias,
                    y=valores,
                    marker_color=cores,
                    text=[f"{v:+.1f}" for v in valores],
                    textposition="outside",
                )
            ]
        )
        fig.add_hline(y=0, line_width=1.1, line_color="#444444")
        fig.update_layout(
            title={
                "text": "Matriz Nutracêutica Dinâmica — Balanço Positivo (+) vs. Negativo (-)",
                "font": {"size": 10, "color": "#111111"},
                "x": 0.02,
            },
            template="plotly_white",
            margin=dict(l=26, r=14, t=30, b=24),
            yaxis=dict(range=[-105, 115], zeroline=True, tickfont=dict(size=8)),
            xaxis=dict(tickfont=dict(size=7.5)),
            showlegend=False,
            width=820,
            height=280,
        )
        png_bytes = fig.to_image(format="png", scale=1.5)
        if not png_bytes:
            return None
        return _RLImage_m(_io_m.BytesIO(png_bytes), width=float(largura_pt), height=float(altura_pt))
    except Exception:
        return None"""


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