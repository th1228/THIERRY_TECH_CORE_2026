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

# -*- coding: utf-8 -*-
import sys, os

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.append(ROOT_DIR)

# 🧠 Integracao com a Memoria Comum
try:
    from memoria_comum import instancia_memoria as memoria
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

# Dicionario mestre com os 7 tipos de rosto
MATRIZ_ESTILO = {
    "OVAL": {
        "MASCULINO": {"MEDIO": {"corte": "Pompadour Executivo", "descricao": "Volume moderado para valorizar a simetria."}},
        "FEMININO": {"MEDIO": {"corte": "Long Bob com Ondas", "descricao": "Emoldura a face com leveza."}},
        "AFRO": {"MEDIO": {"corte": "TWA Definido", "descricao": "Valoriza a coroa e curvatura natural."}},
        "INFANTIL": {"MEDIO": {"corte": "Curto Pratico", "descricao": "Facil manutencao e conforto."}},
        "TERCEIRA_IDADE": {"MEDIO": {"corte": "Chanel Classico", "descricao": "Elegancia atemporal."}}
    },
    "REDONDO": {
        "MASCULINO": {"MEDIO": {"corte": "Undercut com Topo Alto", "descricao": "Laterais batidas para alongar o rosto."}},
        "FEMININO": {"MEDIO": {"corte": "Chanel de Bico Longo", "descricao": "Pontas frontais que estreitam as bochechas."}},
        "AFRO": {"MEDIO": {"corte": "Afro High Top", "descricao": "Volume direcionado para o topo."}},
        "INFANTIL": {"MEDIO": {"corte": "Raspado Lateral", "descricao": "Moderno e confortavel."}},
        "TERCEIRA_IDADE": {"MEDIO": {"corte": "Pixie com Volume", "descricao": "Eleva o centro visual."}}
    },
    "QUADRADO": {
        "MASCULINO": {"MEDIO": {"corte": "Textured Crop", "descricao": "Suaviza a rigidez da mandibula."}},
        "FEMININO": {"MEDIO": {"corte": "Shag Hair", "descricao": "Camadas fluidas que suavizam os cantos."}},
        "AFRO": {"MEDIO": {"corte": "Black Power Arredondado", "descricao": "Linhas circulares que suavizam o maxilar."}},
        "INFANTIL": {"MEDIO": {"corte": "Curto Classico", "descricao": "Simples e arrumado."}},
        "TERCEIRA_IDADE": {"MEDIO": {"corte": "Bob Medio Desestruturado", "descricao": "Leveza sem marcacoes duras."}}
    },
    "CORACAO": {
        "MASCULINO": {"MEDIO": {"corte": "Medium Sweep Back", "descricao": "Volume lateral para harmonia."}},
        "FEMININO": {"MEDIO": {"corte": "Long Bob Modelado", "descricao": "Compensa a largura superior."}},
        "AFRO": {"MEDIO": {"corte": "Corte Medio com Franja", "descricao": "Suaviza a testa proeminente."}},
        "INFANTIL": {"MEDIO": {"corte": "Chanel com Base Reta", "descricao": "Suaviza o formato."}},
        "TERCEIRA_IDADE": {"MEDIO": {"corte": "Chanel Suave", "descricao": "Elegancia e equilibrio."}}
    },
    "TRIANGULAR": {
        "MASCULINO": {"MEDIO": {"corte": "Ivy League Volumoso", "descricao": "Equilibra a mandibula larga."}},
        "FEMININO": {"MEDIO": {"corte": "Chanel com Volume na Coroa", "descricao": "Gera proporcao."}},
        "AFRO": {"MEDIO": {"corte": "Tapered Cut", "descricao": "Equilibra mandibula e coroa."}},
        "INFANTIL": {"MEDIO": {"corte": "Chanel Leve", "descricao": "Suaviza os tracos."}},
        "TERCEIRA_IDADE": {"MEDIO": {"corte": "Bob Elegante", "descricao": "Sofisticacao e equilibrio."}}
    },
    "DIAMANTE": {
        "MASCULINO": {"MEDIO": {"corte": "Messy Fringe", "descricao": "Movimento frontal para equilibrar."}},
        "FEMININO": {"MEDIO": {"corte": "Bob Desestruturado", "descricao": "Preenche a regiao do queixo."}},
        "AFRO": {"MEDIO": {"corte": "Black Power Lateralizado", "descricao": "Equilibra as macas do rosto."}},
        "INFANTIL": {"MEDIO": {"corte": "Chanel Desfiado", "descricao": "Movimento e suavidade."}},
        "TERCEIRA_IDADE": {"MEDIO": {"corte": "Bob com Ondas", "descricao": "Elegancia acolhedora."}}
    },
    "ALONGADO": {
        "MASCULINO": {"MEDIO": {"corte": "Side Part com Laterais Cheias", "descricao": "Mantem density lateral."}},
        "FEMININO": {"MEDIO": {"corte": "Chanel na Altura do Queixo", "descricao": "Encurta o rosto com elegancia."}},
        "AFRO": {"MEDIO": {"corte": "Black Power Horizontalizado", "descricao": "Mais largo que alto."}},
        "INFANTIL": {"MEDIO": {"corte": "Chanel Classico", "descricao": "Proporcional e harmonioso."}},
        "TERCEIRA_IDADE": {"MEDIO": {"corte": "Bob com Franja Desfiada", "descricao": "Suaviza os tracos."}}
    }
}

def consultar_estilo(formato_rosto, perfil, idade=None, comprimento="MEDIO"):
    """
    Busca o estilo baseado no formato, perfil, idade e comprimento,
    sincronizando o resultado com a memoria comum 🧠.
    """
    formato = formato_rosto.upper() if formato_rosto else "OVAL"
    perfil_key = perfil.upper() if perfil else "MASCULINO"
    
    # Logica de Terceira Idade (40+)
    if idade and isinstance(idade, (int, float)) and idade >= 40:
        perfil_key = "TERCEIRA_IDADE"
        
    rosto_data = MATRIZ_ESTILO.get(formato, MATRIZ_ESTILO["OVAL"])
    perfil_data = rosto_data.get(perfil_key, rosto_data.get("MASCULINO", {}))
    
    resultado = perfil_data.get(comprimento.upper(), perfil_data.get("MEDIO", {
        "corte": "Estilo Executivo",
        "descricao": "Harmonizacao universal."
    }))
    
    # 🔗 Salvando o resultado na memoria comum para o orquestrador acessar
    try:
        memoria.salvar_dados("ultima_consulta_estilo", {
            "formato": formato,
            "perfil": perfil_key,
            "idade": idade,
            "comprimento": comprimento,
            "resultado": resultado
        })
    except Exception:
        pass
        
    return resultado

def processar(dados_entrada=None):
    """Funcao de compatibilidade para chamada direta via orquestrador 💻."""
    if dados_entrada and isinstance(dados_entrada, dict):
        formato = dados_entrada.get("formato_rosto", "OVAL")
        perfil = dados_entrada.get("perfil", "MASCULINO")
        idade = dados_entrada.get("idade")
        comprimento = dados_entrada.get("comprimento", "MEDIO")
        return consultar_estilo(formato, perfil, idade, comprimento)
    return {"status": "Modulo de Estilos pronto para uso"}

if __name__ == "__main__":
    print(processar({"formato_rosto": "QUADRADO", "perfil": "FEMININO", "idade": 35, "comprimento": "MEDIO"}))