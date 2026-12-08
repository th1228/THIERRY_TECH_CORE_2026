(() => {
  "use strict";

  const BOUND_ATTR = "data-tcc-consent-guard";
  const BANNER_ID = "tcc-consent-inline-notice";
  const STORAGE_KEY = "tcc_consent_audit_log_v1";

  const TEXTO_TERMO_ALINHADO = [
    "THIERRY TECHNOLOGY CONCEPT GLOBAL — TERMO DE CONSENTIMENTO E ESCOPO",
    "",
    "1. Escopo: O núcleo da plataforma atua em análise estética, visagismo e tricologia.",
    "   Eventuais fluxos de telemedicina ou interoperabilidade (FHIR/HL7) só se aplicam",
    "   quando expressamente habilitados e operados por profissional/instituição habilitada.",
    "",
    "2. Consentimento e Dados: A captura de imagem, malha facial ou telemetria exige",
    "   consentimento prévio, livre, informado e expresso do titular (ou responsável legal).",
    "",
    "3. Retenção e Controle: Capturas brutas efêmeras seguem descarte imediato quando",
    "   configurado; registros ou dossiês seguem a política local e a base legal aplicável."
  ].join("\n");

  const LABEL_CHECKBOX_ALINHADO =
    "Declaro ciência do escopo e autorizo expressamente o processamento conforme os termos de privacidade e consentimento.";

  const MENSAGEM_BLOQUEIO =
    "Marque o aceite prévio de consentimento e escopo antes de iniciar captura, varredura, credenciais ou ação clínica.";

  function normalizarTexto(str) {
    return String(str || "")
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .toUpperCase()
      .trim();
  }

  function subirAteEscopoProximo(elemento) {
    if (!elemento || !(elemento instanceof Element)) return document;
    const seletorEscopo = [
      "[role='dialog']",
      "[aria-modal='true']",
      ".modal",
      ".modal-content",
      ".card",
      "section",
      "form"
    ].join(",");

    const ancestralDireto = elemento.closest(seletorEscopo);
    if (ancestralDireto) return ancestralDireto;

    let atual = elemento.parentElement;
    for (let i = 0; i < 5 && atual; i += 1) {
      const temCheckbox = atual.querySelector("input[type='checkbox']");
      const temTextarea = atual.querySelector("textarea");
      if (temCheckbox || temTextarea) return atual;
      atual = atual.parentElement;
    }
    return document;
  }

  function atualizarTextosNoEscopo(raiz) {
    const base = raiz && typeof raiz.querySelectorAll === "function" ? raiz : document;

    base.querySelectorAll("textarea").forEach((el) => {
      if (!(el instanceof HTMLTextAreaElement)) return;
      const atualNorm = normalizarTexto(el.value || el.textContent || "");
      if (
        atualNorm.includes("TERMO SOBERANO") ||
        atualNorm.includes("CONTRATO SOBERANO") ||
        atualNorm.includes("ZERO-RETENTION CLOUD") ||
        atualNorm.includes("VARREDURA BIOMETRICA")
      ) {
        if (el.value !== TEXTO_TERMO_ALINHADO) {
          el.value = TEXTO_TERMO_ALINHADO;
          el.textContent = TEXTO_TERMO_ALINHADO;
          el.dispatchEvent(new Event("change", { bubbles: true }));
        }
      }
    });

    base.querySelectorAll("label").forEach((lbl) => {
      if (!(lbl instanceof HTMLLabelElement)) return;
      const input = lbl.querySelector("input[type='checkbox']");
      if (!input) return;

      const txtNorm = normalizarTexto(lbl.textContent || "");
      const ehAceite =
        txtNorm.includes("ACEITO") ||
        txtNorm.includes("TERMOS") ||
        txtNorm.includes("CONFORMIDADE") ||
        txtNorm.includes("CONSENTIMENTO");

      if (!ehAceite) return;

      const textNodes = Array.from(lbl.childNodes).filter(
        (n) => n.nodeType === Node.TEXT_NODE && n.textContent && n.textContent.trim().length > 0
      );

      if (textNodes.length > 0) {
        const ultimoNo = textNodes[textNodes.length - 1];
        const alvo = " " + LABEL_CHECKBOX_ALINHADO;
        if (ultimoNo.textContent !== alvo) {
          ultimoNo.textContent = alvo;
        }
      }
    });
  }

  function localizarCheckboxAceite(escopo) {
    const procurarEm = (container) => {
      if (!container || typeof container.querySelectorAll !== "function") return null;
      const boxes = Array.from(container.querySelectorAll("input[type='checkbox']"));
      return (
        boxes.find((cb) => {
          if (!(cb instanceof HTMLInputElement)) return false;
          const contexto = normalizarTexto(
            (cb.closest("label, div, section, form")?.textContent) || ""
          );
          return (
            contexto.includes("ACEITO") ||
            contexto.includes("TERMOS") ||
            contexto.includes("CONFORMIDADE") ||
            contexto.includes("CONSENTIMENTO") ||
            contexto.includes("ESCOPO")
          );
        }) || null
      );
    };

    return procurarEm(escopo) || procurarEm(document);
  }

  function ehAcaoSensivel(elemento) {
    if (!elemento || !(elemento instanceof Element)) return null;
    const alvo = elemento.closest("button, [role='button'], a, input[type='submit']");
    if (!alvo) return null;

    const textoAlvo = normalizarTexto(
      (alvo.textContent || "") +
        " " +
        (alvo.getAttribute("aria-label") || "") +
        " " +
        (alvo.id || "")
    );

    const gatilhos = [
      "VARREDURA",
      "CAPTURA",
      "VOZ CLINICO",
      "COMANDO DE VOZ",
      "CREDENCIAIS",
      "PROSSEGUIR"
    ];

    const casou = gatilhos.some((termo) => textoAlvo.includes(termo));
    return casou ? alvo : null;
  }

  function registarAceiteLocal(acaoTexto) {
    try {
      const registo = {
        aceite: true,
        acao: String(acaoTexto || "").trim().slice(0, 120),
        timestampUtc: new Date().toISOString(),
        idiomaDocumento: document.documentElement.lang || "pt"
      };
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify(registo));
    } catch (_) {
      // Ignora caso o storage esteja bloqueado
    }
  }

  function exibirAvisoProximo(gatilho, escopo) {
    try {
      let aviso = document.getElementById(BANNER_ID);
      if (!aviso) {
        aviso = document.createElement("div");
        aviso.id = BANNER_ID;
        aviso.setAttribute("role", "alert");
        aviso.style.cssText = [
          "margin:8px 0",
          "padding:8px 10px",
          "border-radius:6px",
          "border:1px solid #d97706",
          "background:#fef3c7",
          "color:#78350f",
          "font-size:12px",
          "font-family:sans-serif",
          "line-height:1.35"
        ].join(";");
      }
      aviso.textContent = MENSAGEM_BLOQUEIO;

      if (gatilho && gatilho.parentElement) {
        gatilho.parentElement.insertBefore(aviso, gatilho);
      } else if (escopo && escopo !== document && escopo.appendChild) {
        escopo.appendChild(aviso);
      } else {
        alert(MENSAGEM_BLOQUEIO);
      }
    } catch (_) {
      try {
        alert(MENSAGEM_BLOQUEIO);
      } catch (__) {
        // Sem falha crítica
      }
    }
  }

  function limparAvisoSeOk() {
    try {
      const aviso = document.getElementById(BANNER_ID);
      if (aviso && aviso.parentElement) {
        aviso.parentElement.removeChild(aviso);
      }
    } catch (_) {
      // Ignora
    }
  }

  function instalarGuardas() {
    if (document.documentElement.getAttribute(BOUND_ATTR) === "1") return;
    document.documentElement.setAttribute(BOUND_ATTR, "1");

    document.addEventListener(
      "click",
      (ev) => {
        try {
          const gatilho = ehAcaoSensivel(ev.target);
          if (!gatilho) return;

          const escopo = subirAteEscopoProximo(gatilho);
          atualizarTextosNoEscopo(escopo);

          const checkbox = localizarCheckboxAceite(escopo);
          if (!checkbox) {
            return;
          }

          if (!checkbox.checked) {
            ev.preventDefault();
            ev.stopImmediatePropagation();
            exibirAvisoProximo(gatilho, escopo);
          } else {
            limparAvisoSeOk();
            registarAceiteLocal(gatilho.textContent || gatilho.id || "acao");
          }
        } catch (_) {
          // Nunca interrompe o painel por erro inesperado de DOM
        }
      },
      true
    );

    document.addEventListener("change", (ev) => {
      try {
        const alvo = ev.target;
        if (alvo instanceof HTMLInputElement && alvo.type === "checkbox" && alvo.checked) {
          limparAvisoSeOk();
          registarAceiteLocal("checkbox_marcado");
        }
      } catch (_) {
        // Ignora
      }
    });
  }

  function observarMudancasDOM() {
    if (typeof MutationObserver !== "function" || !document.body) return;

    let timerId = null;
    const observer = new MutationObserver(() => {
      if (timerId !== null) return;
      timerId = window.setTimeout(() => {
        timerId = null;
        try {
          atualizarTextosNoEscopo(document);
        } catch (_) {
          // Ignora
        }
      }, 120);
    });

    observer.observe(document.body, {
      childList: true,
      subtree: true
    });
  }

  function iniciar() {
    try {
      atualizarTextosNoEscopo(document);
      instalarGuardas();
      observarMudancasDOM();
    } catch (_) {
      // Falha silenciosa isolada
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", iniciar, { once: true });
  } else {
    iniciar();
  }
})();