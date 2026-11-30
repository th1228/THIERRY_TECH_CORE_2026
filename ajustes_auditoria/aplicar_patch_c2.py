# -*- coding: utf-8 -*-
"""
Script patcher para atualizar core/c2_sovereign_intelligence.py com segurança.
Cria backup automático (.bak) antes de aplicar as alterações.
"""

import os
import re
import shutil
from pathlib import Path


def localizar_alvo() -> Path:
    candidatos = [
        Path("core/c2_sovereign_intelligence.py"),
        Path("c2_sovereign_intelligence.py"),
    ]
    for c in candidatos:
        if c.exists():
            return c.resolve()
    raise FileNotFoundError("Não encontrei c2_sovereign_intelligence.py em core/ nem na pasta atual.")


NOVO_METODO_EROSAO = '''    def _gerar_grafico_erosao(self, projecoes: dict, caminho_grafico: str = "chart_temp.png"):
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        from scipy.interpolate import make_interp_spline

        anos_raw = np.array([0] + list(projecoes.keys()), dtype=float)
        v_degradado_raw = np.array([self.aum] + [info["metricas"]["valuation_degradado"] for info in projecoes.values()], dtype=float)
        v_otimizado_raw = np.array([self.aum] + [info["recuperacao"]["valuation_otimizado"] for info in projecoes.values()], dtype=float)

        if len(anos_raw) > 2:
            anos_smooth = np.linspace(anos_raw.min(), anos_raw.max(), 400)
            spl_deg = make_interp_spline(anos_raw, v_degradado_raw, k=2)
            spl_opt = make_interp_spline(anos_raw, v_otimizado_raw, k=2)
            v_degradado = spl_deg(anos_smooth)
            v_otimizado = spl_opt(anos_smooth)
            anos_plot = anos_smooth
        else:
            anos_plot = anos_raw
            v_degradado = v_degradado_raw
            v_otimizado = v_otimizado_raw

        oscilacao = np.sin(anos_plot * 1.2) * (self.aum * 0.012)
        v_pulso_dinamico = v_degradado + (v_otimizado - v_degradado) * 0.72 + oscilacao

        fig, ax = plt.subplots(figsize=(5.03, 1.85), dpi=300)
        fig.patch.set_facecolor('#FFFFFF')
        ax.set_facecolor('#F8FAFC')

        ax.fill_between(anos_plot, v_degradado, v_otimizado, color='#15803D', alpha=0.08)
        ax.plot(anos_plot, v_otimizado, color='#15803D', linewidth=1.6, label='Curva Blindada (IEP & Oximetria)')
        ax.plot(anos_plot, v_pulso_dinamico, color='#B8860B', linewidth=1.25, linestyle='--', label='Pulso 528Hz / Trajetória Dinâmica')
        ax.plot(anos_plot, v_degradado, color='#B91C1C', linewidth=1.35, linestyle=':', label='Erosão Sem Blindagem')

        ax.scatter(anos_raw, v_otimizado_raw, color='#15803D', s=14, zorder=4)
        ax.scatter(anos_raw, v_degradado_raw, color='#B91C1C', s=14, zorder=4)

        ax.set_xlim(0, 15)
        ax.set_xticks([0, 5, 10, 15])

        titulo_g = (
            "TRAJETÓRIA DE VALUATION & BLINDAGEM (0–15 ANOS)"
            if self.lang != "EN"
            else "VALUATION & SHIELDING TRAJECTORY (0–15 YEARS)"
        )
        eixo_x = "Horizonte (Anos)" if self.lang != "EN" else "Horizon (Years)"
        eixo_y = "Valuation (€ M)" if self.lang != "EN" else "Valuation (€M)"

        ax.set_title(titulo_g, fontsize=6.5, fontname='sans-serif', weight='bold', color='#0A1128', loc='left', pad=5)
        ax.set_xlabel(eixo_x, fontsize=5.2, color='#334155', weight='bold')
        ax.set_ylabel(eixo_y, fontsize=5.2, color='#334155', weight='bold')
        ax.tick_params(axis='both', which='major', labelsize=4.8, colors='#334155')

        ax.grid(True, linestyle='--', linewidth=0.5, alpha=0.45, color='#CBD5E1')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_color('#94A3B8')
        ax.spines['bottom'].set_color('#94A3B8')

        ax.legend(
            loc='lower left',
            fontsize=4.2,
            frameon=True,
            facecolor='#FFFFFF',
            edgecolor='#CBD5E1',
            labelcolor='#0F172A'
        )

        plt.tight_layout(pad=0.35)
        plt.savefig(caminho_grafico, dpi=300, facecolor=fig.get_facecolor(), edgecolor='none', bbox_inches='tight')
        plt.close()'''

NOVO_METODO_EIXOS = '''    def _gerar_grafico_eixos_soberano(self, projecoes: dict, caminho_grafico: str = "chart_eixos_temp.png"):
        """Segundo gráfico analítico: divergência por eixos (Sustentação/ROI em verde vs. Risco/Erosão em vermelho)."""
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt

        r15 = projecoes.get(15, {}).get("recuperacao", {})
        m15 = projecoes.get(15, {}).get("metricas", {})

        integr = float(r15.get("integridade_tratada", min(99.5, self.oximetria)))
        ganho_pct = min(98.0, max(25.0, (self.iep * 0.65) + 25.0))
        estab_528 = min(99.0, max(35.0, 60.0 + float(self.coerencia_biogenica or 0.28) * 90.0))

        ive_risco = -min(95.0, max(12.0, float(m15.get("ive_score", 35.0))))
        wacc_pressao = -min(95.0, max(10.0, float(m15.get("wacc_atual", 11.5)) * 4.5))
        ameaca_vet = -min(95.0, max(10.0, self.ameaca * 110.0))

        if self.lang == "EN":
            labels = [
                "Integrity (+)",
                "IEP Shield (+)",
                "528Hz Stability (+)",
                "IVE Risk (-)",
                "WACC Load (-)",
                "Threat Vector (-)",
            ]
            titulo = "AXIS DIVERGENCE MATRIX: SHIELDING (+) vs. RISK EXPOSURE (-)"
            eixo_y = "Score / Impact"
        else:
            labels = [
                "Integridade (+)",
                "Blindagem IEP (+)",
                "Estab. 528Hz (+)",
                "Risco IVE (-)",
                "Pressão WACC (-)",
                "Vetor Ameaça (-)",
            ]
            titulo = "MATRIZ DE DIVERGÊNCIA POR EIXOS: BLINDAGEM (+) vs. RISCO (-)"
            eixo_y = "Índice / Impacto"

        valores = [
            round(integr, 1),
            round(ganho_pct, 1),
            round(estab_528, 1),
            round(ive_risco, 1),
            round(wacc_pressao, 1),
            round(ameaca_vet, 1),
        ]
        cores = ['#15803D' if v >= 0 else '#B91C1C' for v in valores]
        x_pos = np.arange(len(labels))

        fig, ax = plt.subplots(figsize=(5.11, 1.85), dpi=300)
        fig.patch.set_facecolor('#FFFFFF')
        ax.set_facecolor('#F8FAFC')

        ax.axhspan(0, 115, color='#15803D', alpha=0.04)
        ax.axhspan(-115, 0, color='#B91C1C', alpha=0.04)
        ax.axhline(0, color='#1E293B', linewidth=0.9)

        barras = ax.bar(x_pos, valores, width=0.46, color=cores, edgecolor='#0F172A', linewidth=0.4, zorder=3)
        ax.plot(x_pos, valores, color='#0F172A', linewidth=0.8, linestyle=':', marker='o', markersize=2.8, zorder=4)

        for barra, val in zip(barras, valores):
            y_txt = val + 4.0 if val >= 0 else val - 9.5
            ax.text(
                barra.get_x() + barra.get_width() / 2.0,
                y_txt,
                f"{val:+.1f}",
                ha='center',
                va='bottom' if val >= 0 else 'top',
                fontsize=4.6,
                fontweight='bold',
                color='#15803D' if val >= 0 else '#B91C1C',
            )

        ax.set_ylim(-115, 118)
        ax.set_xticks(x_pos)
        ax.set_xticklabels(labels, fontsize=4.5, fontweight='bold', color='#0F172A')
        ax.set_ylabel(eixo_y, fontsize=5.0, fontweight='bold', color='#334155')
        ax.set_title(titulo, fontsize=6.5, fontweight='bold', color='#0A1128', loc='left', pad=5)
        ax.tick_params(axis='y', labelsize=4.6, colors='#334155')
        ax.grid(True, axis='y', linestyle='--', linewidth=0.45, alpha=0.4, color='#CBD5E1')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_color('#94A3B8')
        ax.spines['bottom'].set_color('#94A3B8')

        plt.tight_layout(pad=0.35)
        plt.savefig(caminho_grafico, dpi=300, facecolor=fig.get_facecolor(), edgecolor='none', bbox_inches='tight')
        plt.close()'''


def aplicar_patch() -> None:
    alvo = localizar_alvo()
    backup = alvo.with_suffix(alvo.suffix + ".bak")
    shutil.copy2(alvo, backup)

    codigo = alvo.read_text(encoding="utf-8")

    # 1. Substitui _gerar_grafico_erosao até _gerar_briefing_inteligencia
    padrao_erosao = re.compile(
        r"    def _gerar_grafico_erosao\(.*?\n(?=    def _gerar_briefing_inteligencia\()",
        re.DOTALL,
    )
    if not padrao_erosao.search(codigo):
        raise RuntimeError("Não foi possível localizar o bloco de _gerar_grafico_erosao.")

    bloco_graficos = NOVO_METODO_EROSAO
    if "def _gerar_grafico_eixos_soberano" not in codigo:
        bloco_graficos = f"{NOVO_METODO_EROSAO}\n\n{NOVO_METODO_EIXOS}"

    codigo = padrao_erosao.sub(bloco_graficos + "\n\n", codigo, count=1)

    # 2. Gera o segundo gráfico na geração do PDF
    alvo_temp_grafico = "self._gerar_grafico_erosao(dados_motor[\"projecao_temporal\"], caminho_grafico_temp)"
    if alvo_temp_grafico in codigo and "_gerar_grafico_eixos_soberano" not in codigo.split(alvo_temp_grafico)[1][:400]:
        bloco_geracao_eixos = (
            f"{alvo_temp_grafico}\n\n"
            "        fd_e, caminho_grafico_eixos = tempfile.mkstemp(\n"
            "            prefix=f\"c2_axes_{uuid.uuid4().hex[:8]}_\",\n"
            "            suffix=\".png\"\n"
            "        )\n"
            "        os.close(fd_e)\n"
            "        self._gerar_grafico_eixos_soberano(dados_motor[\"projecao_temporal\"], caminho_grafico_eixos)"
        )
        codigo = codigo.replace(alvo_temp_grafico, bloco_geracao_eixos, 1)

    # 3. Ajusta altura do primeiro gráfico e insere o segundo bloco logo após o parecer do bloco 1
    codigo = codigo.replace(
        "elementos_bloco_unificado.append(Image(caminho_grafico_temp, width=503, height=90))",
        "elementos_bloco_unificado.append(Image(caminho_grafico_temp, width=503, height=125))",
        1,
    )

    alvo_bloco1 = "story.append(Paragraph(self._obter_texto_analitico_bloco_1().strip(), styles['ExecutiveSummaryBlock']))"
    if alvo_bloco1 in codigo and "caminho_grafico_eixos" not in codigo.split(alvo_bloco1)[1][:500]:
        insercao_eixos = (
            f"{alvo_bloco1}\n\n"
            "        if os.path.exists(caminho_grafico_eixos):\n"
            "            story.append(Spacer(1, 5))\n"
            "            caixa_eixos = Table(\n"
            "                [[Image(caminho_grafico_eixos, width=499, height=125)]],\n"
            "                colWidths=[511]\n"
            "            )\n"
            "            caixa_eixos.setStyle(TableStyle([\n"
            "                ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#FFFFFF')),\n"
            "                ('BOX', (0, 0), (-1, -1), 0.8, CARD_BORDER),\n"
            "                ('TOPPADDING', (0, 0), (-1, -1), 4),\n"
            "                ('BOTTOMPADDING', (0, 0), (-1, -1), 4),\n"
            "                ('LEFTPADDING', (0, 0), (-1, -1), 5),\n"
            "                ('RIGHTPADDING', (0, 0), (-1, -1), 5),\n"
            "                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),\n"
            "            ]))\n"
            "            story.append(caixa_eixos)"
        )
        codigo = codigo.replace(alvo_bloco1, insercao_eixos, 1)

    # 4. Limpeza segura dos dois arquivos temporários
    alvo_limpeza = (
        "        if os.path.exists(caminho_grafico_temp):\n"
        "            try:\n"
        "                os.remove(caminho_grafico_temp)\n"
        "            except:\n"
        "                pass"
    )
    nova_limpeza = (
        "        for tmp_arq in (caminho_grafico_temp, caminho_grafico_eixos):\n"
        "            if tmp_arq and os.path.exists(tmp_arq):\n"
        "                try:\n"
        "                    os.remove(tmp_arq)\n"
        "                except Exception:\n"
        "                    pass"
    )
    if alvo_limpeza in codigo:
        codigo = codigo.replace(alvo_limpeza, nova_limpeza, 1)

    alvo.write_text(codigo, encoding="utf-8")
    print(f"Patch aplicado com sucesso em: {alvo}")
    print(f"Backup salvo em: {backup}")


if __name__ == "__main__":
    aplicar_patch()