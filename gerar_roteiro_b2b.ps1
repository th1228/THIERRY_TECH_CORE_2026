$ErrorActionPreference = "Stop"
$p = Get-Location
$py = Get-ChildItem -Path $p -Filter "*.py" -File -ErrorAction SilentlyContinue
$html = Get-ChildItem -Path $p -Filter "*.html" -File -ErrorAction SilentlyContinue
$rotas = New-Object System.Collections.Generic.List[string]
$modulos = New-Object System.Collections.Generic.List[string]
foreach ($f in $py) {
    $modulos.Add($f.BaseName)
    $c = Get-Content -LiteralPath $f.FullName -Raw -Encoding UTF8 -ErrorAction SilentlyContinue
    if ($c) {
        foreach ($m in [regex]::Matches($c, '@(?:app|router)\.(?:get|post|put|delete)\(\s*["'']([^"'']+)["'']')) {
            if (-not $rotas.Contains($m.Groups[1].Value)) { $rotas.Add($m.Groups[1].Value) }
        }
    }
}
$cards = New-Object System.Collections.Generic.List[string]
$titulo = "THIERRY TECHNOLOGY CORE 2026"
foreach ($h in $html) {
    $ch = Get-Content -LiteralPath $h.FullName -Raw -Encoding UTF8 -ErrorAction SilentlyContinue
    if ($ch) {
        $mt = [regex]::Match($ch, '<title>(.*?)</title>', 'IgnoreCase')
        if ($mt.Success -and $mt.Groups[1].Value.Trim()) { $titulo = $mt.Groups[1].Value.Trim() }
        foreach ($mc in [regex]::Matches($ch, '(0[1-9]|10)\.\s*[A-ZÀ-Ú0-9_\-\s]{3,35}')) {
            if (-not $cards.Contains($mc.Value.Trim())) { $cards.Add($mc.Value.Trim()) }
        }
    }
}
$listaCards = if ($cards.Count -gt 0) { ($cards -join " | ") } else { "01. FOTOTIPO ate 10. AUTONOMO (10 Camadas Biometricas)" }
$listaModulos = if ($modulos.Count -gt 0) { (($modulos | Select-Object -First 12) -join ", ") } else { "Core Engine Python" }
$out = @(
"# ROTEIRO EXECUTIVO B2B (ENTERPRISE DEMO) — $titulo",
"",
"## 1. POSICIONAMENTO B2B EXTRAIDO DO SISTEMA",
"- **Plataforma:** $titulo",
"- **Arquitetura real detectada:** $($py.Count) modulos Python ($listaModulos) + $($rotas.Count) endpoints ativos.",
"- **Motor de Analise:** Processamento paralelo em 10 camadas ($listaCards).",
"- **Duracao ideal B2B:** **1m45s a 2m00s** (ritmo executivo: Dor Corporativa -> Prova Tecnica ao Vivo -> Entregavel Auditavel -> Call to Action).",
"- **Proposta de Valor B2B:** Reduzir analises manuais lentas e subjetivas para uma varredura automatizada em segundos, com rastreabilidade e laudo tecnico pronto para decisao.",
"",
"## 2. SCRIPT DE GRAVACAO B2B (CENA + TELA + FALA EXATA)",
"",
"### CENA 1 [0:00 - 0:20] — GANCHO EXECUTIVO E DOR DE NEGOCIO",
"- **Tela:** Painel $titulo aberto em tela cheia (1080p, sem abas extras, status operacional ativo).",
"- **Fala B2B:** 'Operacoes corporativas perdem tempo e precisao quando dependem de triagens manuais e sistemas fragmentados. O $titulo centraliza captura em tempo real, processamento inteligente em dez camadas e entrega tecnica auditavel em uma unica infraestrutura.'",
"",
"### CENA 2 [0:20 - 0:45] — INGESTAO DE DADOS E CAPTURA AO VIVO",
"- **Tela:** Acionar a camera/feed ativo e clicar uma vez em **EXECUTAR VARREDURA & CAPTURA**.",
"- **Fala B2B:** 'Aqui iniciamos uma varredura real. Em segundos, o motor de ingestao captura o fluxo visual, valida a integridade do sinal e distribui os frames diretamente para o nucleo de processamento.'",
"",
"### CENA 3 [0:45 - 1:20] — INTELIGENCIA EM 10 CAMADAS (BIOGEMEOS)",
"- **Tela:** Mostrar os 10 cards dos Biogemeos ($listaCards) preenchendo simultaneamente.",
"- **Fala B2B:** 'Diferente de ferramentas comuns que entregam apenas um dado isolado, nossa arquitetura decompoe a analise em dez camadas simultaneas — de fototipo a autonomia operacional — garantindo consistencia, padronizacao e escala para ambientes B2B.'",
"",
"### CENA 4 [1:20 - 1:45] — ENTREGAVEL CORPORATIVO E AUDITORIA",
"- **Tela:** Exibir o consolidado final / geracao de relatorio tecnico ou resposta da API.",
"- **Fala B2B:** 'Ao final do ciclo, o sistema consolida os indicadores em um entregavel estruturado e auditavel, pronto para integracao via API ou tomada de decisao imediata pela equipe.'",
"",
"### CENA 5 [1:45 - 2:00] — FECHAMENTO E PROXIMO PASSO B2B",
"- **Tela:** Visao limpa do painel estabilizado com todos os indicadores verdes.",
"- **Fala B2B:** 'Velocidade operacional, arquitetura modular e precisao em escala. Esse e o $titulo. Entre em contato para agendar uma prova de conceito dedicada para a sua operacao.'",
"",
"## 3. CHECKLIST DE PRODUCAO NIVEL ENTERPRISE",
"- **Resolucao:** Gravar em 1920x1080 (60fps se possivel) com navegador em modo tela cheia (F11).",
"- **Identidade limpa:** Fechar notificacoes do Windows, WhatsApp e barras de favoritos.",
"- **Cursor firme:** Movimentos lentos e intencionais do mouse; aguardar cada acao concluir antes do proximo clique.",
"- **Audio B2B:** Tom seguro, ritmo pausado (~130 palavras/min), zero ruido de fundo.",
"",
"## 4. ENDPOINTS REAIS DO BACKEND MAPEADOS ($($rotas.Count))"
) + ($rotas | ForEach-Object { "- $_" })
$arq = Join-Path $p "ROTEIRO_B2B_ENTERPRISE.md"
Set-Content -LiteralPath $arq -Value $out -Encoding UTF8
Write-Host ""
Get-Content -LiteralPath $arq -Encoding UTF8
