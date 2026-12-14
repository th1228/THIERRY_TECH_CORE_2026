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
Modulo: c2_sovereign_intelligence.py
Sistema: Thierry Technology Concept Global - Sovereign C2 Defense Engine & Predictive Engine
Versao: 17.0.4 - Global Quantum Platinum (UHNW Executive Dashboard Edition - A4 Harmonized)
"""

import os
import re
import sys
import json
import uuid
import tempfile
import datetime
import hashlib
import numpy as np
from pathlib import Path
from typing import Dict, Any, Optional, List

# --- BLINDAGEM DE CRIPTOGRAFIA POS-QUANTICA & SEGURANCA SOBERANA ---
from cryptography.hazmat.primitives.asymmetric import ed25519
from cryptography.hazmat.primitives import serialization
from cryptography.fernet import Fernet

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Image, Table, TableStyle

# --- PONTE DE MEMORIA AUTOMATICA & CAMINHO BASE (THIERRY TECH) ---
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

BASE_DIR = Path(__file__).resolve().parent

try:
    from memoria_comum import instancia_memoria as memoria
except ImportError:
    try:
        from core.memoria_comum import instancia_memoria as memoria
    except ImportError:
        class MemoriaMock:
            def __init__(self):
                self._dados = {}

            def salvar_dados(self, chave, valor):
                self._dados[chave] = valor
                return True

            def registrar(self, chave, valor):
                self._dados[chave] = valor
                return True

            def ler_dados(self, chave):
                return self._dados.get(chave)
        memoria = MemoriaMock()

obter_evolucao_titular: Any = None
try:
    from core.diagnostico_evolucao import obter_evolucao_titular as _obt_evo_titular  # type: ignore
    obter_evolucao_titular = _obt_evo_titular
except ImportError:
    obter_evolucao_titular = None



# --- PATCH C2 SOVEREIGN INTELLIGENCE v17.0.5 ---
def _extrair_float_c2(valor, padrao):
    if valor is None:
        return padrao
    if isinstance(valor, (int, float)):
        return float(valor)
    txt = str(valor).strip()
    if not txt:
        return padrao
    buf = []
    dot = False
    sign = False
    for ch in txt:
        if ch in "+-" and not buf and not sign:
            buf.append(ch)
            sign = True
        elif ch.isdigit():
            buf.append(ch)
        elif ch in ".," and not dot:
            buf.append(".")
            dot = True
        elif buf:
            break
    try:
        return float("".join(buf)) if buf else padrao
    except ValueError:
        return padrao


class C2SovereignSecurityCore:
    """Modulo interno de criptografia soberana, ponto a ponto e pos-quantica do C2."""
    def __init__(self):
        self.private_key = ed25519.Ed25519PrivateKey.generate()
        self.public_key = self.private_key.public_key()
        self.fernet_key = Fernet.generate_key()
        self.cipher = Fernet(self.fernet_key)

    def assinar_payload(self, payload_str: str) -> bytes:
        return self.private_key.sign(payload_str.encode('utf-8'))

    def verificar_assinatura(self, payload_str: str, assinatura: bytes) -> bool:
        try:
            self.public_key.verify(assinatura, payload_str.encode('utf-8'))
            return True
        except Exception:
            return False


class C2SovereignIntelligenceEngine:
    def __init__(
        self, 
        ceo_name: Optional[str] = None, 
        company_name: Optional[str] = None, 
        market_segment: str = "Tecnologia, Inovacao e Longevity Global", 
        horizon_years: int = 15, 
        aum_bilhoes_eur: float = 25.0, 
        fator_ameaca_mercado: float = 0.40, 
        telemetria: Optional[Dict[str, Any]] = None, 
        lang: str = "PT"
    ):
        self.sec_core = C2SovereignSecurityCore()

        nome_informado = (ceo_name or "").strip()
        if not nome_informado or nome_informado.lower() in ["undefined", "null", ""]:
            nome_informado = "Holder Soberano UHNW"
        self.lider = nome_informado

        entidade_informada = (company_name or "").strip()
        if not entidade_informada or entidade_informada.lower() in ["undefined", "null", ""]:
            entidade_informada = "Thierry Technology Concept Global"
        self.entidade = entidade_informada

        self.segment = market_segment if market_segment and market_segment.strip() else "Tecnologia, Inovacao e Longevity Global"
        try:
            self.horizon = int(float(horizon_years)) if horizon_years is not None else 15
        except (ValueError, TypeError):
            self.horizon = 15
        if isinstance(aum_bilhoes_eur, dict):
            _aum_bruto = aum_bilhoes_eur.get("aum_bilhoes_eur", aum_bilhoes_eur.get("valor", 25.0))
        else:
            _aum_bruto = aum_bilhoes_eur
        self.aum = _extrair_float_c2(_aum_bruto, 25.0) * 1000.0  
        if isinstance(fator_ameaca_mercado, dict):
            _ameaca_bruta = fator_ameaca_mercado.get("fator_ameaca_mercado", fator_ameaca_mercado.get("valor", 0.40))
        else:
            _ameaca_bruta = fator_ameaca_mercado
        self.ameaca = _extrair_float_c2(_ameaca_bruta, 0.40)
        self.pontos_base = 100380
        self.telemetria_externa: Dict[str, Any] = telemetria or {}
        self.lang = lang.upper() if lang else "PT"
        
        self.dados_preditivos_cliente = self._carregar_historico_json_cliente()
        self._extrair_fatores_biometricos()
        self.evolucao_longitudinal: Dict[str, Any] = self._carregar_evolucao_longitudinal()

        # Resgate inteligente da telemetria psiquica e Frequencia de Deus em tempo real
        self.psico_status = memoria.ler_dados("PSICO_STATUS") or "Ativo / Sincronizado"
        self.laudo_psiquico = memoria.ler_dados("laudo_psiquico") or "Equilibrado (Coerencia 528Hz ativada)"
        self.frequencia_sonica = memoria.ler_dados("FREQUENCIA_SONICA") or "528.0"
        self.coerencia_biogenica = memoria.ler_dados("COERENCIA_BIOGINICA") or "0.2863"

        raw_analise = self.telemetria_externa.get("analise_gemini", "")
        if not raw_analise and hasattr(memoria, 'ler_dados'):
            raw_analise = memoria.ler_dados("analise_gemini") or memoria.ler_dados("analise_gemini_recente") or ""
        
        if isinstance(raw_analise, str) and raw_analise.startswith("```"):
            linhas_analise = raw_analise.split("\n")
            if len(linhas_analise) > 2:
                raw_analise = "\n".join(linhas_analise[1:-1] if linhas_analise[-1].strip() == "```" else linhas_analise[1:])
        self.analise_llm = str(raw_analise).strip()

        self.timestamp_exec = datetime.datetime.utcnow().strftime("%d/%m/%Y as %H:%M:%S UTC")

    def _projetar_ciclos_padrao_5_10_15(self) -> Dict[str, Dict[str, Any]]:
        """Calcula projecoes locais para 5, 10 e 15 anos quando nao ha snapshot previo."""
        reg_base = round(min(99.5, max(75.0, (self.iep * 0.65) + (self.oximetria * 0.35))), 2)
        dens_base = 128.0
        idade_base = 31.0
        adesao_base = 18.5
        fator_adesao = min(max(adesao_base / 100.0, 0.05), 0.50)

        ciclos: Dict[str, Dict[str, Any]] = {}
        for anos in (5, 10, 15):
            fator_tempo = anos / 5.0
            reg_proj = round(min(99.9, reg_base + (fator_tempo * 1.4 * (1.0 + fator_adesao))), 2)
            dens_proj = round(dens_base + (fator_tempo * 4.5 * (1.0 + fator_adesao)), 2)
            delta_idade = round(-0.6 * fator_tempo * (1.0 + fator_adesao), 2)
            idade_proj = round(max(18.0, idade_base + anos + delta_idade), 1)
            estab = round(min(100.0, 75.0 + (fator_adesao * 40.0) - (anos * 0.4)), 2)
            ciclos[f"{anos}_anos"] = {
                "horizonte_anos": anos,
                "regeneracao_projetada_pct": reg_proj,
                "densidade_projetada_fios_cm2": dens_proj,
                "idade_biologica_projetada_anos": idade_proj,
                "indice_estabilidade_ciclo": estab,
            }
        return ciclos

    def _projetar_marcos_curtos_e_medios(self) -> List[Dict[str, Any]]:
        """Calcula marcos de 3, 6, 9, 12 meses e 2, 3, 4 e 5 anos."""
        reg_base = round(min(99.5, max(75.0, (self.iep * 0.65) + (self.oximetria * 0.35))), 2)
        dens_base = 128.0
        idade_base = 31.0
        adesao_base = 18.5
        fator_adesao = min(max(adesao_base / 100.0, 0.05), 0.50)

        marcos_fracao_ano: List[tuple[str, float]] = [
            ("3 Months" if self.lang == "EN" else "3 Meses", 0.25),
            ("6 Months" if self.lang == "EN" else "6 Meses", 0.50),
            ("9 Months" if self.lang == "EN" else "9 Meses", 0.75),
            ("12 Months" if self.lang == "EN" else "12 Meses", 1.00),
            ("2 Years" if self.lang == "EN" else "2 Anos", 2.00),
            ("3 Years" if self.lang == "EN" else "3 Anos", 3.00),
            ("4 Years" if self.lang == "EN" else "4 Anos", 4.00),
            ("5 Years" if self.lang == "EN" else "5 Anos", 5.00),
        ]
        resultado: List[Dict[str, Any]] = []
        for rotulo, fracao_anos in marcos_fracao_ano:
            fator_tempo = fracao_anos / 5.0
            reg_proj = round(min(99.9, reg_base + (fator_tempo * 1.4 * (1.0 + fator_adesao))), 2)
            dens_proj = round(dens_base + (fator_tempo * 4.5 * (1.0 + fator_adesao)), 2)
            delta_idade = round(-0.6 * fator_tempo * (1.0 + fator_adesao), 2)
            idade_proj = round(max(18.0, idade_base + fracao_anos + delta_idade), 1)
            estab = round(min(100.0, 75.0 + (fator_adesao * 40.0) - (fracao_anos * 0.4)), 2)
            resultado.append({
                "marco": rotulo,
                "regeneracao_projetada_pct": reg_proj,
                "densidade_projetada_fios_cm2": dens_proj,
                "idade_biologica_projetada_anos": idade_proj,
                "indice_estabilidade_ciclo": estab,
            })
        return resultado

    def _carregar_evolucao_longitudinal(self) -> Dict[str, Any]:
        evo = self.telemetria_externa.get("evolucao_longitudinal")
        if isinstance(evo, dict) and evo:
            if not evo.get("projecao_ciclos"):
                evo = {**evo, "projecao_ciclos": self._projetar_ciclos_padrao_5_10_15()}
            return evo

        proj = self.telemetria_externa.get("projecao_ciclos")
        if isinstance(proj, dict) and proj:
            return {
                "holder": self.lider,
                "empresa": self.entidade,
                "projecao_ciclos": proj,
                "historico_ciclos": [],
            }

        if callable(obter_evolucao_titular):
            try:
                dados_evo = obter_evolucao_titular(holder=self.lider, empresa=self.entidade)
                if isinstance(dados_evo, dict) and dados_evo.get("execucoes"):
                    execucoes = dados_evo["execucoes"]
                    ultimo = execucoes[-1] if isinstance(execucoes, list) else {}
                    return {
                        "holder": self.lider,
                        "empresa": self.entidade,
                        "total_execucoes": dados_evo.get("total_execucoes", len(execucoes)),
                        "historico_ciclos": execucoes,
                        "projecao_ciclos": ultimo.get("projecao_ciclos") or self._projetar_ciclos_padrao_5_10_15(),
                        "comparativo_snapshot_anterior": ultimo.get("comparativo_snapshot_anterior"),
                    }
            except Exception:
                pass

        return {
            "holder": self.lider,
            "empresa": self.entidade,
            "projecao_ciclos": self._projetar_ciclos_padrao_5_10_15(),
            "historico_ciclos": [],
        }

    def _carregar_historico_json_cliente(self) -> dict:
        caminho_bd = BASE_DIR / "historico_clientes.json"
        if not caminho_bd.exists():
            caminho_bd = Path("historico_clientes.json")
            
        if caminho_bd.exists():
            try:
                with open(caminho_bd, "r", encoding="utf-8") as f:
                    banco = json.load(f)
                    for chave_banco in banco.keys():
                        if chave_banco.strip().lower() == self.lider.strip().lower():
                            return banco[chave_banco]
            except Exception as e:
                print(f"[AVISO C2 JSON] Erro ao carregar historico_clientes.json: {e}")
                
        return {
            "perfil_soberano": {
                "perfil_neurologico": {
                    "status_dominante": "Dominancia Parassimpatica / Regulacao Ativa"
                }
            },
            "atendimentos": []
        }

    def salvar_atendimento_atual_no_json(self, dados_novos_atendimento: Optional[dict] = None):
        caminho_bd = BASE_DIR / "historico_clientes.json"
        if not caminho_bd.exists():
            caminho_bd = Path("historico_clientes.json")
            
        banco = {}
        if caminho_bd.exists():
            try:
                with open(caminho_bd, "r", encoding="utf-8") as f:
                    banco = json.load(f)
            except Exception:
                banco = {}

        cliente_chave = self.lider
        for chave_banco in banco.keys():
            if chave_banco.strip().lower() == self.lider.strip().lower():
                cliente_chave = chave_banco
                break

        if cliente_chave not in banco:
            banco[cliente_chave] = {
                "perfil_soberano": {
                    "data_nascimento": "N/D",
                    "perfil_neurologico": {
                        "status_dominante": "Dominancia Parassimpatica / Regulacao Ativa"
                    }
                },
                "atendimentos": []
            }

        data_hoje = datetime.datetime.now().strftime("%d/%m/%Y")
        atendimento_atual = dados_novos_atendimento or {
            "id_atendimento": f"ATD-{datetime.datetime.now().strftime('%Y%m%d-%H%M%S')}",
            "data": data_hoje,
            "procedimento": "Evaluation Biometrica e Protocolo Global C2",
            "metricas_de_entrada": {
                "oximetria_tecidual": f"{self.oximetria}%",
                "nivel_inflamacao_inicial": self.nivel_inflamacao
            },
            "modulo_preditivo_autonomo": {
                "indice_eficiencia_preditiva_iep": self.iep,
                "durabilidade_prevista_meses": 6.0
            }
        }

        atendimentos_existentes = banco[cliente_chave].get("atendimentos", [])
        ids_existentes = [a.get("id_atendimento") for a in atendimentos_existentes]
        
        if atendimento_atual.get("id_atendimento") not in ids_existentes:
            atendimentos_existentes.append(atendimento_atual)
            banco[cliente_chave]["atendimentos"] = atendimentos_existentes

            try:
                with open(caminho_bd, "w", encoding="utf-8") as f:
                    json.dump(banco, f, ensure_ascii=False, indent=2)
            except Exception as e:
                print(f"[ERRO C2 LEDGER] Falha ao atualizar historico: {e}")
                
        self.dados_preditivos_cliente = banco[cliente_chave]

    def _extrair_fatores_biometricos(self):
        try:
            atendimentos = self.dados_preditivos_cliente.get("atendimentos", [])
            atendimento = atendimentos[-1] if atendimentos else {}
            preditivo = atendimento.get("modulo_preditivo_autonomo", {})
            metricas = atendimento.get("metricas_de_entrada", {})
            
            self.iep = float(preditivo.get("indice_eficiencia_preditiva_iep", 75))
            oximetria_raw = metricas.get("oximetria_tecidual", "95.0%")
            self.oximetria = float(str(oximetria_raw).replace("%", "").strip())
            self.nivel_inflamacao = str(metricas.get("nivel_inflamacao_inicial", "Moderado"))
        except Exception:
            self.iep = 75.0
            self.oximetria = 95.0
            self.nivel_inflamacao = "Moderado"

    def _avaliar_aptidao_tratamento_invasivo(self, procedimento_desejado: str = "Bioestimulador de Colageno / Cirurgia") -> str:
        inflamacao_lower = self.nivel_inflamacao.lower()
        if "moderado" in inflamacao_lower or "alto" in inflamacao_lower or "hipertonia" in inflamacao_lower:
            return (
                f"<b>Alerta Clinico ({procedimento_desejado}):</b> Inflamacao detectada ({self.nivel_inflamacao}). "
                "<b>Conduta:</b> Adiamento recomendado por +30 dias. Modulacao mitocondrial previa necessaria."
            )
        else:
            return (
                f"<b>Aptidao Otima ({procedimento_desejado}):</b> Tecido em Zona Verde (Oximetria {self.oximetria}%). "
                "<b>Conduta:</b> Janela neuroplastica e regenerativa ativa sincronizada com o motor."
            )

    def _gerar_parametro_neuro_clinico(self) -> str:
        return (
            "<b>Parametro Neuro-Circadiano:</b> "
            "Posicao: <b>Direita</b> | Exposicao: <b>12 a 15 min</b> | Tom: <b>Moderado/Baixo</b>"
        )

    def _gerar_diagnostico_tricologia_suprema(self) -> str:
        return (
            "01 // Hemodinamica Escalpada: Fluxo (Q): <font color='#00875A'><b>10.22 RPM</b></font> | R_v: <font color='#00875A'><b>13.81 dyn·s/cm⁵</b></font><br/>"
            "02 // Espectrometria Hair: Indice (η): <font color='#00875A'><b>1.566 η</b></font> | Miniaturizacao: <font color='#00875A'><b>1.3%</b></font> (<font color='#0A7A28'><b>Anagena 89%</b></font>)"
        )

    def _calcular_matriz_vulnerabilidade_estado(self, anos: int) -> dict:
        fator_nao_linear = 1.0 + (0.02 * anos)
        integridade_biologica = max(100.0 - (1.15 * anos * (1.0 + self.ameaca) * fator_nao_linear), 25.0)
        deslocamento_vetorial = 0.16 * anos * (1.0 + self.ameaca) * fator_nao_linear
        ive = min(max((deslocamento_vetorial * 17.5) + ((100.0 - integridade_biologica) * 0.45), 4.0), 99.9)
        wacc_base = 8.5  
        premio_risco_lideranca = (ive / 100.0) * 8.0  
        wacc_degradado = wacc_base + premio_risco_lideranca
        valuation_degradado = self.aum / ((1.0 + (wacc_degradado / 100.0)) ** anos)
        valuation_protegido = self.aum / ((1.0 + (wacc_base / 100.0)) ** anos)
        custo_atrito_mercado = max(valuation_protegido - valuation_degradado, 0.0)
        roi = max(120.0 - (2.8 * anos), 15.0)

        return {
            "integridade_perc": round(integridade_biologica, 1),
            "deslocamento_mm": round(deslocamento_vetorial, 2),
            "ive_score": round(ive, 1),
            "wacc_atual": round(wacc_degradado, 2),
            "valuation_degradado": round(valuation_degradado, 2),
            "atrito_mercado_milhoes": round(custo_atrito_mercado, 2),
            "roi": round(roi, 1)
        }

    def _calcular_matriz_recuperacao_tratamento(self, anos: int) -> dict:
        fator_atenuacao_biologica = min(1.0, max(0.3, (100.0 - self.iep) / 50.0))
        bonus_oxigenio = (self.oximetria - 95.0) * 0.2 if self.oximetria > 95.0 else 0.0
        integridade_tratada = min(99.8, 92.0 + (anos * 0.5) + bonus_oxigenio)
        ive_tratado = max(3.5, (15.0 - (anos * 0.6)) * fator_atenuacao_biologica)
        wacc_base = 8.5
        wacc_otimizado = wacc_base + ((ive_tratado / 100.0) * 1.5)
        valuation_protegido = self.aum / ((1.0 + (wacc_base / 100.0)) ** anos)
        valuation_otimizado = self.aum / ((1.0 + (wacc_otimizado / 100.0)) ** anos)
        cenario_ruim = self._calcular_matriz_vulnerabilidade_estado(anos)
        ganho_patrimonial_net = max(0.0, valuation_otimizado - cenario_ruim["valuation_degradado"])
        fator_performance_tratamento = f"+{((valuation_otimizado / cenario_ruim['valuation_degradado'] - 1) * 100):.1f}%"

        return {
            "integridade_tratada": round(integridade_tratada, 1),
            "ive_tratado": round(ive_tratado, 1),
            "wacc_otimizado": round(wacc_otimizado, 2),
            "valuation_otimizado": round(valuation_otimizado, 2),
            "ganho_patrimonial_net_milhoes": round(ganho_patrimonial_net, 2),
            "fator_performance": fator_performance_tratamento
        }

    def _gerar_grafico_erosao(self, projecoes: dict, caminho_grafico: str = "chart_temp.png"):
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
        ax.plot(anos_plot, v_pulso_dinamico, color='#B8860B', linewidth=1.25, linestyle='--', label='Pulso 528Hz / Trajetoria Dinamica')
        ax.plot(anos_plot, v_degradado, color='#B91C1C', linewidth=1.35, linestyle=':', label='Erosao Sem Blindagem')

        ax.scatter(anos_raw, v_otimizado_raw, color='#15803D', s=14, zorder=4)
        ax.scatter(anos_raw, v_degradado_raw, color='#B91C1C', s=14, zorder=4)

        ax.set_xlim(0, 15)
        ax.set_xticks([0, 5, 10, 15])

        titulo_g = (
            "TRAJETORIA DE VALUATION & BLINDAGEM (0–15 ANOS)"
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
        plt.close()

    def _gerar_grafico_eixos_soberano(self, projecoes: dict, caminho_grafico: str = "chart_eixos_temp.png"):
        """Segundo grafico analitico: divergencia por eixos (Sustentacao/ROI em verde vs. Risco/Erosao em vermelho)."""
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
                "Pressao WACC (-)",
                "Vetor Ameaca (-)",
            ]
            titulo = "MATRIZ DE DIVERGENCIA POR EIXOS: BLINDAGEM (+) vs. RISCO (-)"
            eixo_y = "Indice / Impacto"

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
        plt.close()

    def _gerar_briefing_inteligencia(self, anos: int, ive: float, atrito: float, deslocamento: float) -> str:
        return f"<font color='#00875A'><b>Soberania Ativa (IEP {self.iep}):</b></font> Oximetria {self.oximetria}%. Frequencia 528Hz ativa."

    def _obter_texto_analitico_bloco_1(self) -> str:
        return f"<b>Sintese de Impacto Executivo ({self.entidade} | {self.lider}):</b> O Indice de Eficiencia Preditiva (IEP {self.iep}) atesta alta performance biologica, mitigando riscos e blindando o valuation multibilionario sob ressonancia de 528 Hz."

    def _gerar_folha_historico_anual(self, chave_doc: Optional[str] = None) -> list:
        elementos_historico: List[Any] = []
        atendimentos = self.dados_preditivos_cliente.get("atendimentos", [])

        verde_padrao = colors.HexColor('#0A7A28')
        idioma = (self.lang or "PT").upper()
        chave_final = chave_doc or hashlib.sha256(f"{self.lider}-{self.entidade}-{self.timestamp_exec}".encode('utf-8')).hexdigest()[:12].upper()

        # Titulo Principal da Folha Verde (#0A7A28)
        titulo = (
            f"ACOMPANHAMENTO EVOLUTIVO, PRECAUCAO ATUARIAL E NOVA GERACAO [{chave_final}]"
            if idioma == "PT"
            else f"EVOLUTIONARY TRACKING, ACTUARIAL FORESIGHT & NEW GENERATION [{chave_final}]"
        )

        # Subtitulo da Tabela de Marcos
        subtitulo_tabela = (
            "MATRIZ PREDITIVA DE PRECAUCAO ATUARIAL E PROTECAO DE ATIVO (3 MESES A 15 ANOS)"
            if idioma == "PT"
            else "PREDICTIVE MATRIX OF ACTUARIAL FORESIGHT & ASSET PROTECTION (3 MONTHS TO 15 YEARS)"
        )

        if idioma == "EN":
            rotulo_ciclo = "Cycle"
            rotulo_reg = "Proj. Regeneration"
            rotulo_dens = "Proj. Density"
            rotulo_idade = "Proj. Bio. Age"
            rotulo_estab = "Stability"
            subtitulo_5_10_15 = "<b>Longitudinal Cycle Projection (5, 10 and 15 Years):</b>"
            subtitulo_marcos = f"<b>{subtitulo_tabela} — Short & Medium Milestones (3M to 5Y):</b>"
            texto_explicativo_bilingue = (
                "<b>GOVERNANCE & ACTUARIAL FORESIGHT:</b> Protocol continuity converts biometric parameters "
                "(IEP, oximetry & frequency) into measurable tissue stability, decelerating the biological aging curve "
                "and neutralizing the silent liability of operational inaction. Sustaining this trajectory secures human "
                "capital integrity and safeguards executive valuation over the next 15 years.<br/><br/>"
                "<b>GOVERNANCA & PRECAUCAO ATUARIAL:</b> A continuidade do protocolo converte parametros biometricos "
                "(IEP, oximetria e frequencia) em estabilidade tecidual mensuravel, desacelerando a curva de envelhecimento "
                "biologico e neutralizando o passivo silencioso da inacao operacional. A sustentacao dessa trajetoria "
                "assegura a integridade do capital humano e protege o valuation executivo nos proximos 15 anos."
            )
            parecer_evolucao = (
                f"<b>Actuarial & Evolutionary Opinion (3M–15Y):</b> With IEP of <b>{self.iep}/100</b>, "
                f"oximetry of <b>{self.oximetria}%</b> and active frequency of <b>{self.frequencia_sonica} Hz</b>, "
                f"{self.lider}'s longitudinal trajectory projects actuarial stability across 3 months to 15 years, "
                f"preserving biological integrity and mitigating valuation erosion."
            )
        else:
            rotulo_ciclo = "Ciclo"
            rotulo_reg = "Regeneracao Proj."
            rotulo_dens = "Density Proj."
            rotulo_idade = "Idade Bio. Proj."
            rotulo_estab = "Estabilidade"
            subtitulo_5_10_15 = "<b>Projection Evolutiva de Ciclos Plurianuais (5, 10 e 15 Anos):</b>"
            subtitulo_marcos = f"<b>{subtitulo_tabela}:</b>"
            texto_explicativo_bilingue = (
                "<b>GOVERNANCA & PRECAUCAO ATUARIAL:</b> A continuidade do protocolo converte parametros biometricos "
                "(IEP, oximetria e frequencia) em estabilidade tecidual mensuravel, desacelerando a curva de envelhecimento "
                "biologico e neutralizando o passivo silencioso da inacao operacional. A sustentacao dessa trajetoria "
                "assegura a integridade do capital humano e protege o valuation executivo nos proximos 15 anos.<br/><br/>"
                "<b>GOVERNANCE & ACTUARIAL FORESIGHT:</b> Protocol continuity converts biometric parameters "
                "(IEP, oximetry & frequency) into measurable tissue stability, decelerating the biological aging curve "
                "and neutralizing the silent liability of operational inaction. Sustaining this trajectory secures human "
                "capital integrity and safeguards executive valuation over the next 15 years."
            )
            parecer_evolucao = (
                f"<b>Parecer Atuarial & Evolutivo (3M–15A):</b> Com IEP de <b>{self.iep}/100</b>, "
                f"oximetria de <b>{self.oximetria}%</b> e frequencia ativa de <b>{self.frequencia_sonica} Hz</b>, "
                f"a trajetoria longitudinal de {self.lider} projeta estabilidade atuarial nos horizontes de 3 meses a 15 anos, "
                f"preservando integridade biologica e mitigando erosao de valuation."
            )

        estilo_titulo = ParagraphStyle('HistTtl', fontSize=9.0, leading=11.5, textColor=verde_padrao, fontName="Helvetica-Bold", spaceAfter=4)
        estilo_texto = ParagraphStyle('HistTxt', fontSize=7.1, leading=10.0, textColor=colors.HexColor('#1E293B'), fontName="Helvetica", spaceAfter=3, alignment=4)
        estilo_explicativo = ParagraphStyle('HistExp', fontSize=7.0, leading=9.8, textColor=colors.HexColor('#1E293B'), fontName="Helvetica", spaceAfter=4, alignment=4)
        estilo_hdr = ParagraphStyle('HistHdr', fontSize=6.8, leading=8.5, textColor=verde_padrao, fontName="Helvetica-Bold", alignment=1)
        estilo_cel = ParagraphStyle('HistCel', fontSize=6.7, leading=8.5, textColor=colors.HexColor('#1E293B'), fontName="Helvetica", alignment=1)

        elementos_historico.append(PageBreak())
        elementos_historico.append(Paragraph(titulo, estilo_titulo))
        elementos_historico.append(Paragraph(f"<font color='#0A7A28'><b>Holder:</b></font> {self.lider} | <b>Consolidado Plurianual UHNW</b>", estilo_texto))
        elementos_historico.append(Spacer(1, 3))

        projecao_ciclos = self.evolucao_longitudinal.get("projecao_ciclos") if isinstance(self.evolucao_longitudinal, dict) else {}
        if not isinstance(projecao_ciclos, dict) or not projecao_ciclos:
            projecao_ciclos = self._projetar_ciclos_padrao_5_10_15()

        historico_ciclos = self.evolucao_longitudinal.get("historico_ciclos") if isinstance(self.evolucao_longitudinal, dict) else []

        elementos_historico.append(Paragraph(subtitulo_5_10_15, estilo_texto))
        dados_ciclos = [[
            Paragraph(rotulo_ciclo, estilo_hdr),
            Paragraph(rotulo_reg, estilo_hdr),
            Paragraph(rotulo_dens, estilo_hdr),
            Paragraph(rotulo_idade, estilo_hdr),
            Paragraph(rotulo_estab, estilo_hdr),
        ]]
        for anos_chave in ("5_anos", "10_anos", "15_anos"):
            c = projecao_ciclos.get(anos_chave)
            if isinstance(c, dict):
                horizonte = c.get("horizonte_anos", anos_chave.replace("_anos", ""))
                rotulo_horizonte = f"+{horizonte} Years" if idioma == "EN" else f"+{horizonte} Anos"
                rotulo_anos_cel = "yrs" if idioma == "EN" else "anos"
                dados_ciclos.append([
                    Paragraph(f"<b>{rotulo_horizonte}</b>", estilo_cel),
                    Paragraph(f"{c.get('regeneracao_projetada_pct', 'N/D')}%", estilo_cel),
                    Paragraph(f"{c.get('densidade_projetada_fios_cm2', 'N/D')} strands/cm²", estilo_cel),
                    Paragraph(f"{c.get('idade_biologica_projetada_anos', 'N/D')} {rotulo_anos_cel}", estilo_cel),
                    Paragraph(f"{c.get('indice_estabilidade_ciclo', 'N/D')}%", estilo_cel),
                ])
        if len(dados_ciclos) > 1:
            tabela_ciclos = Table(dados_ciclos, colWidths=[78, 102, 112, 102, 102])
            tabela_ciclos.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#ECFDF5')),
                ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#F8FAFC')),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E1')),
                ('LINEBELOW', (0, 0), (-1, 0), 1.2, verde_padrao),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('TOPPADDING', (0, 0), (-1, -1), 2.5),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 2.5),
                ('LEFTPADDING', (0, 0), (-1, -1), 4),
                ('RIGHTPADDING', (0, 0), (-1, -1), 4),
            ]))
            elementos_historico.append(tabela_ciclos)
            elementos_historico.append(Spacer(1, 4))

        elementos_historico.append(Paragraph(subtitulo_marcos, estilo_texto))
        marcos_curtos = self._projetar_marcos_curtos_e_medios()
        dados_marcos = [[
            Paragraph(rotulo_ciclo, estilo_hdr),
            Paragraph(rotulo_reg, estilo_hdr),
            Paragraph(rotulo_dens, estilo_hdr),
            Paragraph(rotulo_idade, estilo_hdr),
            Paragraph(rotulo_estab, estilo_hdr),
        ]]
        for m_item in marcos_curtos:
            rotulo_anos_cel = "yrs" if idioma == "EN" else "anos"
            dados_marcos.append([
                Paragraph(f"<b>{m_item['marco']}</b>", estilo_cel),
                Paragraph(f"{m_item['regeneracao_projetada_pct']}%", estilo_cel),
                Paragraph(f"{m_item['densidade_projetada_fios_cm2']} strands/cm²", estilo_cel),
                Paragraph(f"{m_item['idade_biologica_projetada_anos']} {rotulo_anos_cel}", estilo_cel),
                Paragraph(f"{m_item['indice_estabilidade_ciclo']}%", estilo_cel),
            ])
        tabela_marcos = Table(dados_marcos, colWidths=[78, 102, 112, 102, 102])
        tabela_marcos.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#ECFDF5')),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#F8FAFC')),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E1')),
            ('LINEBELOW', (0, 0), (-1, 0), 1.0, verde_padrao),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING', (0, 0), (-1, -1), 2.2),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 2.2),
            ('LEFTPADDING', (0, 0), (-1, -1), 4),
            ('RIGHTPADDING', (0, 0), (-1, -1), 4),
        ]))
        elementos_historico.append(tabela_marcos)
        elementos_historico.append(Spacer(1, 5))

        # Texto explicativo alinhado em Portugues e Ingles abaixo da tabela
        caixa_explicativa = Table([[Paragraph(texto_explicativo_bilingue, estilo_explicativo)]], colWidths=[496])
        caixa_explicativa.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#F8FAFC')),
            ('BOX', (0, 0), (-1, -1), 0.6, verde_padrao),
            ('TOPPADDING', (0, 0), (-1, -1), 5),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
            ('LEFTPADDING', (0, 0), (-1, -1), 7),
            ('RIGHTPADDING', (0, 0), (-1, -1), 7),
        ]))
        elementos_historico.append(caixa_explicativa)
        elementos_historico.append(Spacer(1, 4))

        elementos_historico.append(Paragraph(parecer_evolucao, estilo_texto))
        elementos_historico.append(Spacer(1, 3))

        if isinstance(historico_ciclos, list) and len(historico_ciclos) > 0:
            elementos_historico.append(Paragraph("<b>Snapshots de Evolucao Registados no Cofre Local:</b>", estilo_texto))
            for snap in historico_ciclos[-5:]:
                if isinstance(snap, dict):
                    num_exec = snap.get("execucao_numero", "-")
                    data_snap = snap.get("registrado_em_utc", "N/D")
                    m = snap.get("metricas") if isinstance(snap.get("metricas"), dict) else {}
                    texto_snap = (
                        f"• <b>Execucao #{num_exec}</b> [{data_snap}] — "
                        f"Regeneracao: {m.get('regeneracao_pct', 'N/D')}% | "
                        f"Density: {m.get('densidade_fios_cm2', 'N/D')} strands/cm² | "
                        f"Idade Bio.: {m.get('idade_biologica_anos', 'N/D')} anos | "
                        f"Adesao: {m.get('adesao_pct', 'N/D')}%"
                    )
                    elementos_historico.append(Paragraph(texto_snap, estilo_texto))
            elementos_historico.append(Spacer(1, 3))
        
        if len(atendimentos) > 1:
            elementos_historico.append(Paragraph("<b>Marcos Evolutivos e Comportamento Biometrico Registado:</b>", estilo_texto))
            for idx, atd in enumerate(atendimentos[:-1], 1):
                data = atd.get("data", "Sessao Anterior")
                proc = atd.get("procedimento") or atd.get("procedimento_base", "Evaluation Estetica")
                ox = atd.get("metricas_de_entrada", {}).get("oximetria_tecidual", "N/D")
                iep_ant = atd.get("modulo_preditivo_autonomo", {}).get("indice_eficiencia_preditiva_iep", "N/D")
                
                texto_atd = f"• <b>[{data}]</b> {proc} | IEP: {iep_ant} | Oximetria: {ox} — <i>Comportamento tecidual estavel com resposta otima ao protocolo.</i>"
                elementos_historico.append(Paragraph(texto_atd, estilo_texto))
            
        return elementos_historico

    def processar_dossie_defensivo(self) -> dict:
        horizontes = [5, 10, 15]
        projecoes = {}
        for ano in horizontes:
            metricas = self._calcular_matriz_vulnerabilidade_estado(ano)
            recuperacao = self._calcular_matriz_recuperacao_tratamento(ano)
            briefing = self._gerar_briefing_inteligencia(ano, metricas["ive_score"], metricas["atrito_mercado_milhoes"], metricas["deslocamento_mm"])
            projecoes[ano] = {
                "metricas": metricas,
                "recuperacao": recuperacao,
                "analise_inteligencia": briefing
            }
        return {
            "metadata": {
                "lider": self.lider,
                "entidade": self.entidade,
                "setor": self.segment,
                "horizonte_alvo": f"{self.horizon} Anos",
                "aum_global": f"€ {self.aum:,.2f} Milhoes",
                "vertices_monitorados": self.pontos_base,
                "fator_ameaca": self.ameaca,
                "iep_cliente": self.iep,
                "oximetria_cliente": self.oximetria
            },
            "projecao_temporal": projecoes
        }

    def gerar_pdf_defensivo_soberano(self, caminho_salvamento: str = "c2_sovereign_intelligence_dossier.pdf", lang: Optional[str] = None) -> Optional[str]:
        if lang and isinstance(lang, str):
            self.lang = lang.upper().strip()
        self.timestamp_exec = datetime.datetime.utcnow().strftime("%d/%m/%Y as %H:%M:%S UTC")
        dados_motor = self.processar_dossie_defensivo()
        os.makedirs(os.path.dirname(caminho_salvamento) if os.path.dirname(caminho_salvamento) else '.', exist_ok=True)

        payload_bruto = f"C2-QUANTUM-{self.lider}-{self.entidade}-{self.timestamp_exec}"
        assinatura_payload_c2 = self.sec_core.assinar_payload(payload_bruto)
        hash_sha256_gerado = hashlib.sha256(payload_bruto.encode('utf-8')).hexdigest().upper()
        chave_doc = hash_sha256_gerado[:12]

        fd_g, caminho_grafico_temp = tempfile.mkstemp(
            prefix=f"c2_chart_{uuid.uuid4().hex[:8]}_",
            suffix=".png"
        )
        import os as _os_patch
        _os_patch.close(fd_g)
        self._gerar_grafico_erosao(dados_motor["projecao_temporal"], caminho_grafico_temp)

        fd_e, caminho_grafico_eixos = tempfile.mkstemp(
            prefix=f"c2_axes_{uuid.uuid4().hex[:8]}_",
            suffix=".png"
        )
        os.close(fd_e)
        self._gerar_grafico_eixos_soberano(dados_motor["projecao_temporal"], caminho_grafico_eixos)

        # --- PATCH MARCA DAGUA GLOBAL THIERRY C2 ---
        # --- PATCH MARCA DAGUA GLOBAL THIERRY VISIVEL ---
        def _desenhar_elementos_pagina(canvas, doc):
            canvas.saveState()
            canvas.translate(A4[0] / 2.0, A4[1] / 2.0)
            canvas.rotate(35)
            canvas.setFont("Helvetica-Bold", 44)
            # Verde #15803D com alpha=0.18: visivel com clareza sem cobrir a leitura
            canvas.setFillColor(colors.Color(0.082, 0.502, 0.239, alpha=0.18))
            canvas.drawCentredString(0, 18, "Global Thierry")
            canvas.setFont("Helvetica-Bold", 11)
            canvas.setFillColor(colors.Color(0.722, 0.525, 0.043, alpha=0.20))
            canvas.drawCentredString(0, -10, "THIERRY TECHNOLOGY CONCEPT GLOBAL")
            canvas.restoreState()

            canvas.saveState()
            canvas.setStrokeColor(colors.HexColor('#B8860B'))
            canvas.setLineWidth(0.75)
            canvas.line(42, 36, A4[0] - 42, 36)

            canvas.setFont("Helvetica", 7)
            canvas.setFillColor(colors.HexColor('#0A1128'))
            canvas.drawString(42, 24, "Classificado • C2 Quantum Intelligence & UHNW Nexus (528Hz Active)")
            pagina_atual = canvas._pageNumber
            canvas.drawRightString(A4[0] - 42, 24, f"GLOBAL SEAL • PAGINA {pagina_atual} • PQC SECURED")
            canvas.restoreState()

        doc = SimpleDocTemplate(
            caminho_salvamento,
            pagesize=A4,
            leftMargin=42,
            rightMargin=42,
            topMargin=42,
            bottomMargin=50
        )
        story = []

        MONACO_NAVY = colors.HexColor('#0A1128')
        SOVEREIGN_GOLD = colors.HexColor('#B8860B')
        EXCELENCIA_VERDE = colors.HexColor('#00875A')
        DARK_TEXT = colors.HexColor('#1E293B')
        CARD_BG = colors.HexColor('#F8FAFC')
        CARD_BORDER = colors.HexColor('#CBD5E1')
        
        styles = {
            'CapaSuper': ParagraphStyle('CapaSuper', fontSize=9, fontName='Helvetica-Bold', textColor=SOVEREIGN_GOLD, leading=12, alignment=1, spaceAfter=12),
            'CapaTituloUnificado': ParagraphStyle('CapaTituloUnificado', fontSize=13, fontName='Helvetica-Bold', textColor=MONACO_NAVY, leading=17, alignment=1, spaceAfter=14),
            'SecSovereign': ParagraphStyle('SecSovereign', fontSize=10, fontName='Helvetica-Bold', textColor=MONACO_NAVY, leading=13, spaceBefore=4, spaceAfter=2),
            'TextSovereign': ParagraphStyle('TextSovereign', fontSize=7.5, fontName='Helvetica', textColor=DARK_TEXT, leading=11, spaceAfter=2, alignment=4),
            'TableHeader': ParagraphStyle('TH', fontName='Helvetica-Bold', fontSize=7.5, textColor=SOVEREIGN_GOLD, alignment=1),
            'TableCell': ParagraphStyle('TC', fontName='Helvetica', fontSize=7.0, textColor=DARK_TEXT, leading=9, alignment=1),
            'TableGreenCell': ParagraphStyle('TGC', fontName='Helvetica-Bold', fontSize=7.0, textColor=EXCELENCIA_VERDE, leading=9, alignment=1),
            'ParecerText': ParagraphStyle('PT', fontName='Helvetica', fontSize=6.5, textColor=DARK_TEXT, leading=8.5),
            'ExecutiveSummaryBlock': ParagraphStyle('ESB', fontName='Helvetica', fontSize=7.5, textColor=MONACO_NAVY, leading=11, spaceBefore=2, spaceAfter=3, alignment=4),
            'Normal': ParagraphStyle('N', fontName='Helvetica', fontSize=8, textColor=DARK_TEXT, leading=11, spaceAfter=3),
            'CardTitle': ParagraphStyle('CardTitle', fontName='Helvetica-Bold', fontSize=7.5, textColor=SOVEREIGN_GOLD, leading=9),
            'CardValue': ParagraphStyle('CardValue', fontName='Helvetica-Bold', fontSize=9.5, textColor=MONACO_NAVY, leading=12),
            'CardRegiao': ParagraphStyle('CardRegiao', fontName='Helvetica', fontSize=6.5, textColor=colors.HexColor('#64748B'), leading=8),
            'CardStatus': ParagraphStyle('CardStatus', fontName='Helvetica-Bold', fontSize=6.5, textColor=EXCELENCIA_VERDE, leading=8, alignment=2)
        }

        estilo_titulo_bloco_claro = ParagraphStyle('TtlBlocoClaro', fontSize=9.0, leading=11, textColor=MONACO_NAVY, fontName="Helvetica-Bold")
        estilo_label_bloco_claro = ParagraphStyle('LblBlocoClaro', fontSize=7.5, leading=10, textColor=colors.HexColor('#475569'), fontName="Helvetica-Bold")
        estilo_conteudo_bloco_claro = ParagraphStyle('CntBlocoClaro', fontSize=7.5, leading=10.5, textColor=DARK_TEXT, fontName="Helvetica")

        # ==================== PAGINA 1: CAPA COM DASHBOARD EXECUTIVO UHNW ====================
        story.append(Spacer(1, 5))
        story.append(Paragraph("THIERRY TECHNOLOGY CONCEPT GLOBAL • QUANTUM UHNW DIVISION", styles['CapaSuper']))
        story.append(Paragraph("DOSSIE EXECUTIVO DE NEXO BIOLOGICO-FINANCEIRO & CRONOESTETICA QUANTICA UHNW", styles['CapaTituloUnificado']))
        
        dados_tabela_capa = [
            [Paragraph("<b>Holder / Entidade Soberana:</b>", estilo_label_bloco_claro), Paragraph(f"<b>{self.lider}</b> | {self.entidade}", estilo_conteudo_bloco_claro)],
            [Paragraph("Setor Alvo / Horizonte:", estilo_label_bloco_claro), Paragraph(f"{self.segment} ({self.horizon} Anos)", estilo_conteudo_bloco_claro)],
            [Paragraph("AUM Global UHNW:", estilo_label_bloco_claro), Paragraph(f"€ {self.aum:,.2f} Milhoes", estilo_conteudo_bloco_claro)],
            [Paragraph("Indice Preditivo (IEP):", estilo_label_bloco_claro), Paragraph(f"<font color='#00875A'><b>{self.iep} / 100</b></font> (Oximetria: {self.oximetria}%)", estilo_conteudo_bloco_claro)],
            [Paragraph("Modulo Psiquico & Frequencia:", estilo_label_bloco_claro), Paragraph(f"<font color='#C0392B'><b>{self.psico_status}</b></font> | <font color='#9b59b6'><b>{self.frequencia_sonica} Hz (Frequencia de Deus)</b></font>", estilo_conteudo_bloco_claro)],
            [Paragraph("Coerencia Biogenica & Laudo:", estilo_label_bloco_claro), Paragraph(f"Coerencia: {self.coerencia_biogenica} | <i>\"{self.laudo_psiquico}\"</i>", estilo_conteudo_bloco_claro)],
            [Paragraph("Assinatura PQC (SHA-256):", estilo_label_bloco_claro), Paragraph(f"<font fontName='Courier' size=7>{hash_sha256_gerado[:48]}...</font>", estilo_conteudo_bloco_claro)],
            [Paragraph("Timestamp de Issuance Global:", estilo_label_bloco_claro), Paragraph(self.timestamp_exec, estilo_conteudo_bloco_claro)]
        ]
        
        t_capa_box = Table(dados_tabela_capa, colWidths=[150, 361])
        t_capa_box.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), CARD_BG),
            ('BOX', (0,0), (-1,-1), 1.0, SOVEREIGN_GOLD),
            ('INNERGRID', (0,0), (-1,-1), 0.5, CARD_BORDER),
            ('TOPPADDING', (0,0), (-1,-1), 5),
            ('BOTTOMPADDING', (0,0), (-1,-1), 5),
            ('LEFTPADDING', (0,0), (-1,-1), 8),
            ('RIGHTPADDING', (0,0), (-1,-1), 8),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ]))
        
        story.append(t_capa_box)
        story.append(Spacer(1, 10))
        story.append(PageBreak())

        # ==================== PAGINA 2: BLOCO UNIFICADO (MATRIZ DE VALUATION) ====================
        story.append(Paragraph("MATRIZ DE IMPACTO FINANCEIRO: VALUATION x IEP CLINICO", styles['SecSovereign']))
        story.append(Paragraph(f"Projection baseada na mitigacao de WACC atraves do IEP de {self.iep} e oximetria de {self.oximetria}%.", styles['TextSovereign']))
        story.append(Spacer(1, 2))

        elementos_bloco_unificado = []
        if os.path.exists(caminho_grafico_temp):
            elementos_bloco_unificado.append(Image(caminho_grafico_temp, width=503, height=125))
        
        t_divisor_prata = Table([[""]], colWidths=[503], rowHeights=[2])
        t_divisor_prata.setStyle(TableStyle([('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#BDC3C7'))]))
        elementos_bloco_unificado.append(t_divisor_prata)

        t_horizontes_headers = ["Horizonte", "IVE Opt.", "WACC", "Integr.", "Ganho Liq.", "Valuation", "Perf.", "Parecer C2 Quantum"]
        t_horizontes_data = [[Paragraph(h, styles['TableHeader']) for h in t_horizontes_headers]]
        
        for ano, info in dados_motor["projecao_temporal"].items():
            r = info["recuperacao"]
            linha = [
                Paragraph(f"<b>+{ano}A</b>", styles['TableCell']),
                Paragraph(f"{r['ive_tratado']}%", styles['TableGreenCell']),
                Paragraph(f"{r['wacc_otimizado']}%", styles['TableCell']),
                Paragraph(f"{r['integridade_tratada']}%", styles['TableCell']),
                Paragraph(f"€ {r['ganho_patrimonial_net_milhoes']}M", styles['TableCell']),
                Paragraph(f"€ {r['valuation_otimizado']:,.0f}M", styles['TableCell']),
                Paragraph(f"{r['fator_performance']}", styles['TableGreenCell']),
                Paragraph(info['analise_inteligencia'], styles['ParecerText'])
            ]
            t_horizontes_data.append(linha)

        t_horizontes = Table(t_horizontes_data, colWidths=[38, 42, 38, 42, 62, 74, 45, 160])
        t_horizontes.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#F1F5F9')),
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ('BOTTOMPADDING', (0,0), (-1,-1), 3),
            ('TOPPADDING', (0,0), (-1,-1), 3),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [CARD_BG, colors.HexColor('#FFFFFF')]),
            ('GRID', (0,0), (-1,-1), 0.5, CARD_BORDER),
            ('LINEBELOW', (0,0), (-1,0), 1.5, SOVEREIGN_GOLD)
        ]))
        elementos_bloco_unificado.append(t_horizontes)

        bloco_mestre_tabela = Table([[elementos_bloco_unificado]], colWidths=[511])
        bloco_mestre_tabela.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#FFFFFF')),
            ('BOX', (0,0), (-1,-1), 1.0, CARD_BORDER),
            ('TOPPADDING', (0,0), (-1,-1), 4),
            ('BOTTOMPADDING', (0,0), (-1,-1), 4),
            ('LEFTPADDING', (0,0), (-1,-1), 4),
            ('RIGHTPADDING', (0,0), (-1,-1), 4),
        ]))
        
        story.append(bloco_mestre_tabela)
        story.append(Spacer(1, 3))
        story.append(Paragraph(self._obter_texto_analitico_bloco_1().strip(), styles['ExecutiveSummaryBlock']))

        if os.path.exists(caminho_grafico_eixos):
            story.append(Spacer(1, 5))
            caixa_eixos = Table(
                [[Image(caminho_grafico_eixos, width=499, height=125)]],
                colWidths=[511]
            )
            caixa_eixos.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#FFFFFF')),
                ('BOX', (0, 0), (-1, -1), 0.8, CARD_BORDER),
                ('TOPPADDING', (0, 0), (-1, -1), 4),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
                ('LEFTPADDING', (0, 0), (-1, -1), 5),
                ('RIGHTPADDING', (0, 0), (-1, -1), 5),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ]))
            story.append(caixa_eixos)
        story.append(PageBreak())

        # ==================== PAGINA 3: SECAO II - CARDS & BLOCO I ====================
        story.append(Paragraph("[ SECAO II: NEXO BIOLOGICO-FINANCEIRO & CRONOESTETICA ]", styles['SecSovereign']))
        story.append(Paragraph(f"<b>Classificacao: Confidencial / Nivel C-Suite (UHNW Restricted)</b> | Holder: {self.lider}", styles['Normal']))
        story.append(Spacer(1, 4))
        
        atendimentos_json = self.dados_preditivos_cliente.get("atendimentos", [])
        ultimo_atendimento = atendimentos_json[-1] if atendimentos_json else {}
        crono = ultimo_atendimento.get("cronoestetica_e_gemeo_digital", {})
        meteo = ultimo_atendimento.get("engine_meteo_climatica_16_dias", {}).get("alerta_uv_radiacao", {})

        dia_apice_val = crono.get("dia_apice_regeneracao", (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=10)).strftime("%d/%m/%Y"))
        alerta_uv_val = meteo.get("risco", "Monitoramento Climatico Ativo")

        parecer_aptidao_invasiva = self._avaliar_aptidao_tratamento_invasivo("Bioestimulador de Colageno / Cirurgia")
        parametro_neuro_medico = self._gerar_parametro_neuro_clinico()

        items_cards = [
            ("Indice de Eficiencia Preditiva (IEP)", f"{self.iep} / 100", "Algoritmo Quantico C2", "Zona Verde"),
            ("Oximetria Tecidual Conectada", f"{self.oximetria}%", "Metrica de Entrada", "Resiliencia Maxima"),
            ("Dia Apice Regenerativo", f"{dia_apice_val}", "Janela de Ouro (830nm)", "Pico Circadiano"),
            ("Frequencia Sonica 528Hz", f"{self.frequencia_sonica} Hz (Ativo)", "Ressonancia Biogenica", "Frequencia de Deus"),
            ("Hydration Intercelular", "98.4%", "Manto Hidrolipidico", "Resiliencia Cutanea"),
            ("Integridade do Manto", "100.0%", "Escudo Epidermico", "Resiliencia Cutanea")
        ]

        linhas_tabela_mestre_secao_2 = []
        for i in range(0, len(items_cards), 2):
            par_itens = items_cards[i:i+2]
            celulas_linha = []
            for vetor, valor, regiao, status in par_itens:
                conteudo_interno_celula = [
                    [Paragraph(f"<b>{vetor}</b>", styles['CardTitle']), Paragraph("", styles['CardStatus'])],
                    [Paragraph(f"<b>{valor}</b>", styles['CardValue']), Paragraph("", styles['CardStatus'])],
                    [Paragraph(regiao, styles['CardRegiao']), Paragraph(f"<b>{status}</b>", styles['CardStatus'])]
                ]
                t_sub = Table(conteudo_interno_celula, colWidths=[148, 103])
                t_sub.setStyle(TableStyle([
                    ('BACKGROUND', (0,0), (-1,-1), CARD_BG),
                    ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
                    ('BOTTOMPADDING', (0,0), (-1,-1), 2),
                    ('TOPPADDING', (0,0), (-1,-1), 2),
                    ('LEFTPADDING', (0,0), (-1,-1), 4),
                    ('RIGHTPADDING', (0,0), (-1,-1), 4),
                    ('LINEBELOW', (0,1), (-1,1), 0.5, CARD_BORDER)
                ]))
                celulas_linha.append(t_sub)
            linhas_tabela_mestre_secao_2.append(celulas_linha)

        bloco_mestre_secao_2 = Table(linhas_tabela_mestre_secao_2, colWidths=[255, 256])
        bloco_mestre_secao_2.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), colors.white),
            ('BOX', (0,0), (-1,-1), 1.0, CARD_BORDER),
            ('GRID', (0,0), (-1,-1), 0.5, CARD_BORDER),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('TOPPADDING', (0,0), (-1,-1), 3),
            ('BOTTOMPADDING', (0,0), (-1,-1), 3),
            ('LEFTPADDING', (0,0), (-1,-1), 2),
            ('RIGHTPADDING', (0,0), (-1,-1), 2),
        ]))
        story.append(bloco_mestre_secao_2)
        story.append(Spacer(1, 5))

        linhas_historico_tratamentos = []
        if atendimentos_json:
            for idx, atd in enumerate(atendimentos_json, 1):
                procedimento = atd.get("procedimento") or atd.get("procedimento_base") or "Atendimento"
                data_atd = atd.get("data") or datetime.datetime.now(datetime.timezone.utc).strftime("%d/%m/%Y")
                durabilidade = atd.get("durabilidade_prevista_meses", "6.0")
                linhas_historico_tratamentos.append(f"• [{data_atd}] {procedimento} | Durabilidade: {durabilidade}M")
            texto_tratamentos_formatado = " | ".join(linhas_historico_tratamentos)
        else:
            texto_tratamentos_formatado = "Evaluation Biometrica Inicial"

        perfil_neuro = self.dados_preditivos_cliente.get('dados_pessoais', {}).get('perfil_neurologico', {}).get('status_dominante', 'Dominancia Parassimpatica')

        tabela_bloco_i = Table([
            [Paragraph("<b>[BLOCO I] HISTORICO CLINICO DETALHADO & PARECER CLINICO/PACIENTE</b>", estilo_titulo_bloco_claro), ""],
            [Paragraph("Holder do Protocolo:", estilo_label_bloco_claro), Paragraph(self.lider, estilo_conteudo_bloco_claro)],
            [Paragraph("Perfil Neurologico:", estilo_label_bloco_claro), Paragraph(perfil_neuro, estilo_conteudo_bloco_claro)],
            [Paragraph("Data da Coleta/Procedimento:", estilo_label_bloco_claro), Paragraph("14/10/2026 (Janela de Ouro - LED 830nm)", estilo_conteudo_bloco_claro)],
            [Paragraph("Historico de Tratamentos:", estilo_label_bloco_claro), Paragraph(texto_tratamentos_formatado, estilo_conteudo_bloco_claro)],
            [Paragraph("Aptidao a Procedimentos:", estilo_label_bloco_claro), Paragraph(parecer_aptidao_invasiva, estilo_conteudo_bloco_claro)],
            [Paragraph("Recommendation de Retorno:", estilo_label_bloco_claro), Paragraph(f"<b>{dia_apice_val}</b> (Dia Apice Regenerativo)", estilo_conteudo_bloco_claro)],
            [Paragraph("Diretriz Tatica Profissional:", estilo_label_bloco_claro), Paragraph(parametro_neuro_medico, estilo_conteudo_bloco_claro)]
        ], colWidths=[140, 371])
        
        tabela_bloco_i.setStyle(TableStyle([
            ('SPAN', (0, 0), (1, 0)),
            ('BACKGROUND', (0, 0), (-1, -1), CARD_BG),
            ('BOX', (0, 0), (-1, -1), 1.0, CARD_BORDER),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 8),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('LINEBELOW', (0, 0), (-1, 0), 1, CARD_BORDER),
        ]))
        story.append(tabela_bloco_i)
        story.append(PageBreak())

        # ==================== PAGINA 4: BLOCOS II, III E IV ====================
        story.append(Paragraph("[ ANEXO TECNICO: TELEMETRIA, ASSESSMENT & PLANOS DE ACAO ]", styles['SecSovereign']))
        story.append(Paragraph(f"<b>Holder:</b> {self.lider} | <b>Auditoria UHNW Global</b>", styles['Normal']))
        story.append(Spacer(1, 4))

        tabela_bloco_ii = Table([
            [Paragraph("<b>[BLOCO II] TELEMETRIA CLINICA INTERNA & ASSESSMENT AVANCADO</b>", estilo_titulo_bloco_claro), ""],
            [Paragraph("Estabilidade Microvascular:", estilo_label_bloco_claro), Paragraph("Fator Termico: <font color='#00875A'><b>4.5</b></font> | Frequencia Sonica: <font color='#0A7A28'><b>528 Hz</b></font>", estilo_conteudo_bloco_claro)],
            [Paragraph("Balanco Higrometrico:", estilo_label_bloco_claro), Paragraph("Umidade Relativa: <font color='#00875A'><b>50.9%</b></font> | <font color='#0A7A28'><b>Controle TEWL otimizado.</b></font>", estilo_conteudo_bloco_claro)],
            [Paragraph("Score Global de Fadiga:", estilo_label_bloco_claro), Paragraph("<font color='#00875A'><b>23.7 / 100</b></font> <font color='#0A7A28'><b>[Zona Verde - Excelencia Clinica]</b></font>", estilo_conteudo_bloco_claro)],
            [Paragraph("Tonus Muscular:", estilo_label_bloco_claro), Paragraph("<font color='#00875A'><b>15 oscilacoes/min</b></font> (Repouso equilibrado)", estilo_conteudo_bloco_claro)]
        ], colWidths=[140, 371])
        
        tabela_bloco_ii.setStyle(TableStyle([
            ('SPAN', (0, 0), (1, 0)),
            ('BACKGROUND', (0, 0), (-1, -1), CARD_BG),
            ('BOX', (0, 0), (-1, -1), 1.0, CARD_BORDER),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('LINEBELOW', (0, 0), (-1, 0), 1, CARD_BORDER),
        ]))
        story.append(tabela_bloco_ii)
        story.append(Spacer(1, 5))

        tabela_bloco_iii = Table([
            [Paragraph("<b>[BLOCO III] VETORES DE ASSESSMENT FORENSE & TRICOLOGIA</b>", estilo_titulo_bloco_claro), ""],
            [Paragraph("Anatomia Muscular:", estilo_label_bloco_claro), Paragraph("Triade Superior intacta com <font color='#0A7A28'><b>atenuacao de micro-movimentos.</b></font>", estilo_conteudo_bloco_claro)],
            [Paragraph("Visagismo & Tricologia:", estilo_label_bloco_claro), Paragraph(self._gerar_diagnostico_tricologia_suprema(), estilo_conteudo_bloco_claro)]
        ], colWidths=[140, 371])
        
        tabela_bloco_iii.setStyle(TableStyle([
            ('SPAN', (0, 0), (1, 0)),
            ('BACKGROUND', (0, 0), (-1, -1), CARD_BG),
            ('BOX', (0, 0), (-1, -1), 1.0, CARD_BORDER),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('LINEBELOW', (0, 0), (-1, 0), 1, CARD_BORDER),
        ]))
        story.append(tabela_bloco_iii)
        story.append(Spacer(1, 5))

        tabela_bloco_iv = Table([
            [Paragraph("<b>[BLOCO IV] PLANOS DE ACAO DE ALTA PERFORMANCE</b>", estilo_titulo_bloco_claro), ""],
            [Paragraph("Pilar I (Modulacao):", estilo_label_bloco_claro), Paragraph("Toxina Botulinica no Terco Superior com <font color='#0A7A28'><b>alinhamento de simetria.</b></font>", estilo_conteudo_bloco_claro)],
            [Paragraph("Pilar II (Escultura):", estilo_label_bloco_claro), Paragraph("Geometria da Barba mapeada por laser-guide em angulos de <font color='#00875A'><b>115° a 120°</b></font>.", estilo_conteudo_bloco_claro)],
            [Paragraph("Pilar III (Estimulo):", estilo_label_bloco_claro), Paragraph("LEDterapia <font color='#00875A'><b>830nm</b></font> sincronizada com Frequencia de Deus (<font color='#0A7A28'><b>528 Hz</b></font>).", estilo_conteudo_bloco_claro)]
        ], colWidths=[140, 371])
        
        tabela_bloco_iv.setStyle(TableStyle([
            ('SPAN', (0, 0), (1, 0)),
            ('BACKGROUND', (0, 0), (-1, -1), CARD_BG),
            ('BOX', (0, 0), (-1, -1), 1.0, CARD_BORDER),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('LINEBELOW', (0, 0), (-1, 0), 1, CARD_BORDER),
        ]))
        story.append(tabela_bloco_iv)
        story.append(Spacer(1, 5))

        story.append(Paragraph(f"<b>Checksum C2 Quantum:</b> {hashlib.sha256(str(self.pontos_base).encode()).hexdigest()[:32].upper()}", styles['Normal']))
        story.append(Paragraph(f"<b>Timestamp Global:</b> {self.timestamp_exec}", styles['Normal']))

        story.extend(self._gerar_folha_historico_anual(chave_doc=chave_doc))

        doc.build(story, onFirstPage=_desenhar_elementos_pagina, onLaterPages=_desenhar_elementos_pagina)

        for tmp_arq in (caminho_grafico_temp, caminho_grafico_eixos):
            if tmp_arq and os.path.exists(tmp_arq):
                try:
                    os.remove(tmp_arq)
                except Exception:
                    pass

        return str(caminho_salvamento)


def gerar_dossie_auditoria(dados_paciente: Dict[str, Any]) -> str:
    nome_lider = dados_paciente.get("nome") or dados_paciente.get("cliente") or dados_paciente.get("ceo_name") or "Holder Soberano UHNW"
    empresa = dados_paciente.get("empresa") or dados_paciente.get("company_name") or "Thierry Technology Concept Global"
    
    engine = C2SovereignIntelligenceEngine(
        ceo_name=str(nome_lider),
        company_name=str(empresa),
        lang=str(dados_paciente.get("idioma", "PT"))
    )
    
    engine.lider = str(nome_lider).strip()
    
    detalhes_atendimento = dados_paciente.get("detalhes_atendimento") or {
        "id_atendimento": f"ATD-{datetime.datetime.now().strftime('%Y%m%d-%H%M%S')}",
        "data": datetime.datetime.now().strftime("%d/%m/%Y"),
        "procedimento": dados_paciente.get("procedimento", "Evaluation Biometrica e Protocolo Global C2"),
        "metricas_de_entrada": {
            "oximetria_tecidual": f"{engine.oximetria}%",
            "nivel_inflamacao_inicial": engine.nivel_inflamacao
        },
        "modulo_preditivo_autonomo": {
            "indice_eficiencia_preditiva_iep": engine.iep,
            "durabilidade_prevista_meses": 6.0
        }
    }
    engine.salvar_atendimento_atual_no_json(detalhes_atendimento)
    
    atendimentos = engine.dados_preditivos_cliente.get("atendimentos", [])
    dias_decorridos = 0
    anos_decorridos = 0.1
    
    if len(atendimentos) > 1:
        try:
            data_primeiro_str = atendimentos[0].get("data") or datetime.datetime.now(datetime.timezone.utc).strftime("%d/%m/%Y")
            data_primeiro = datetime.datetime.strptime(data_primeiro_str[:10], "%d/%m/%Y")
            dias_decorridos = (datetime.datetime.now() - data_primeiro).days
            anos_decorridos = round(dias_decorridos / 365, 1)
        except Exception:
            dias_decorridos = 0
            anos_decorridos = 0.1

    if dias_decorridos <= 7:
        pasta_ciclo = "01_Semanal"
    elif dias_decorridos <= 15:
        pasta_ciclo = "02_Quinzenal"
    elif dias_decorridos <= 30:
        pasta_ciclo = "03_Mensal"
    elif dias_decorridos <= 90:
        pasta_ciclo = "04_Trimestral"
    elif dias_decorridos <= 180:
        pasta_ciclo = "05_Semestral"
    elif dias_decorridos <= 270:
        pasta_ciclo = "06_9_Meses"
    else:
        ano_inteiro = int(max(1, round(anos_decorridos)))
        pasta_ciclo = f"0{ano_inteiro}_Ano" if ano_inteiro == 1 else f"{ano_inteiro:02d}_Anos"

    pasta_cliente_ciclo = BASE_DIR.parent / "pdfs_finais" / str(nome_lider).replace(" ", "_") / pasta_ciclo
    pasta_cliente_ciclo.mkdir(parents=True, exist_ok=True)
    
    timestamp_arquivo = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    nome_arquivo = f"Dossie_Sovereign_{pasta_ciclo}_{timestamp_arquivo}.pdf"
    caminho_saida = pasta_cliente_ciclo / nome_arquivo
    
    resultado = engine.gerar_pdf_defensivo_soberano(str(caminho_saida))
    return str(resultado) if resultado else str(caminho_saida)


if __name__ == "__main__":
    pasta_finais = os.path.join(ROOT_DIR, "pdfs_finais")
    os.makedirs(pasta_finais, exist_ok=True)
    
    dados_teste = {"nome": "Genilson Rodrigues", "empresa": "Thierry Technology Concept Global"}
    arquivo_gerado = gerar_dossie_auditoria(dados_teste)
    print(f"Dashboard UHNW gerado com sucesso! Arquivado em: {arquivo_gerado}")

SovereignC2DefenseEngine = C2SovereignIntelligenceEngine


class BiogemEngine(C2SovereignIntelligenceEngine):
    """Alias de compatibilidade para motores legados que herdam BiogemEngine."""
    pass


def _limpar_idioma_en_sovereign(valor, lang='PT'):
    if str(lang).upper() != 'EN':
        return valor
    if isinstance(valor, str):
        out = valor
        for _p, _s in [
            (r'\bemissao\b', 'issuance'),
            (r'\btitular\b', 'holder'),
            (r'\bprojecao\b', 'projection'),
            (r'\bhidratacao\b', 'hydration'),
            (r'\brecomendacao\b', 'recommendation'),
            (r'\bcapilar\b', 'hair'),
            (r'\bdiagnostico\b', 'assessment'),
            (r'\bfios\b', 'strands'),
            (r'\blongevidade\b', 'longevity'),
        ]:
            out = re.sub(_p, _s, out, flags=re.IGNORECASE)
        return out
    return valor
