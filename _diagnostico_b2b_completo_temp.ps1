$ErrorActionPreference = "Continue"
$root = (Get-Location).Path
$pyAtivos = Get-ChildItem -LiteralPath $root -Recurse -Include "*.py" -File -ErrorAction SilentlyContinue |
    Where-Object { $_.FullName -notmatch "\\(\.venv|venv|__pycache__|\.git|_snapshot_antes_reparo|security)\\" }
$pdfs = Get-ChildItem -LiteralPath $root -Recurse -Include "*.pdf" -File -ErrorAction SilentlyContinue |
    Where-Object { $_.FullName -notmatch "\\(\.venv|venv|__pycache__|\.git|_snapshot_antes_reparo)\\" }
$pyCount = @($pyAtivos).Count
$pdfCount = @($pdfs).Count
$geradoresPdf = 0
$comTricologia = 0
$comBiogemeos = 0
$comVisagismo = 0
$comRppg = 0
foreach ($f in $pyAtivos) {
    try {
        $txt = [System.IO.File]::ReadAllText($f.FullName)
        if ($txt -match "(?i)(reportlab|fpdf|weasyprint|pdfkit|SimpleDocTemplate|canvas\.)") { $geradoresPdf++ }
        if ($txt -match "(?i)(tricologia|capilar|couro cabeludo)") { $comTricologia++ }
        if ($txt -match "(?i)(biogen|biogemeo|fototipo|soberano)") { $comBiogemeos++ }
        if ($txt -match "(?i)(visagismo|phi|1\.618|osteometr|landmark)") { $comVisagismo++ }
        if ($txt -match "(?i)(rppg|oximetr|pulso|frequencia|frequência)") { $comRppg++ }
    } catch {}
}
$indexPath = Join-Path $root "index.html"
$temIndex = [System.IO.File]::Exists($indexPath)
$temFallbackMobile = $false
$temDezBiogemeos = $false
if ($temIndex) {
    try {
        $html = [System.IO.File]::ReadAllText($indexPath)
        $temFallbackMobile = ($html -match "TTC_MOBILE_CAMERA_FALLBACK")
        $temDezBiogemeos = ($html -match "biogen-cv-10") -and ($html -match "01\.\s*FOTOTIPO")
    } catch {}
}
$pontos = 0
if ($temIndex) { $pontos += 15 }
if ($temDezBiogemeos) { $pontos += 15 }
if ($temFallbackMobile) { $pontos += 15 }
if ($pyCount -gt 0) { $pontos += 10 }
if ($geradoresPdf -gt 0) { $pontos += 15 }
if ($pdfCount -gt 0) { $pontos += 10 }
if ($comTricologia -gt 0) { $pontos += 5 }
if ($comBiogemeos -gt 0) { $pontos += 5 }
if ($comVisagismo -gt 0) { $pontos += 5 }
if ($comRppg -gt 0) { $pontos += 5 }
if ($pontos -gt 100) { $pontos = 100 }
if ($pontos -lt 1) { $pontos = 1 }
# Faixa estimada de dias ate o primeiro contato/procura apos publicar
$diasMin = 7
$diasMax = 21
if ($pontos -ge 80) {
    $diasMin = 5
    $diasMax = 15
} elseif ($pontos -ge 50) {
    $diasMin = 10
    $diasMax = 25
} else {
    $diasMin = 15
    $diasMax = 40
}
Write-Host ""
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "DIAGNOSTICO COMPLETO B2B - THIERRY TECH CORE (1 A 100)" -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "Scripts .py lidos       : $pyCount"
Write-Host "Geradores de PDF         : $geradoresPdf"
Write-Host "Arquivos .pdf            : $pdfCount"
Write-Host "Index / 10 Bio / Mobile  : $temIndex / $temDezBiogemeos / $temFallbackMobile"
Write-Host "Modulos em .py           : Tricologia=$comTricologia | Biogemeos=$comBiogemeos | Visagismo=$comVisagismo | rPPG=$comRppg"
Write-Host ""
Write-Host "NIVEL TECNICO ATUAL      : $pontos / 100" -ForegroundColor Green
Write-Host ""
Write-Host "--- LEITURA ESTRATEGICA (CENARIO, PRODUTOS, MARGEM E DOR) ---" -ForegroundColor Yellow
Write-Host "1. O QUE ELE E: Plataforma B2B de analise visual/biométrica, visagismo computacional, leitura de biogemeos, tricologia capilar e geracao de relatorios/dossies em PDF."
Write-Host "2. PUBLICO ATENDIDO: Clinicas de estetica, centros de tricologia/terapia capilar, saloes de alto padrao, profissionais de visagismo e redes/marcas que atendem clientes com diagnostico visual."
Write-Host "3. DOR QUE SANA: Reduz diagnosticos puramente subjetivos ('no olho'), padroniza a leitura visual e a entrega de dossies em PDF para o cliente, e ajuda a justificar protocolos e tratamentos com base em leitura estruturada."
Write-Host "4. CENARIO NACIONAL E INTERNACIONAL: No Brasil, ha espaco forte para diferenciacao em estetica, visagismo e saude capilar com solucoes digitais mais acessiveis e em portugues; no mercado internacional, a concorrencia em visao computacional estetica e alta, exigindo diferencial claro de nicho (ex.: tricologia capilar + fluxo mobile rapido + dossies)."
Write-Host "5. PRECISA DE PRODUTOS E MARGEM: Como software B2B, o nucleo e licenca/assinatura ou plataforma, mas na pratica o cliente final costuma precisar de protocolos, insumos ou servicos complementares da propria clinica/salao. A margem bruta de software tende a ser alta quando o custo por usuario e baixo, mas depende do seu modelo de cobranca, suporte e eventuais custos de infraestrutura/IA."
Write-Host "6. PREVISAO APOS PUBLICAR NA PLATAFORMA: Estimativa aproximada de $diasMin a $diasMax dias para surgir a primeira procura de compra/interesse apos a publicacao, assumindo divulgacao ativa para o publico B2B certo (pode ser menor com alcance direto ou maior se ficar apenas parada na plataforma)."
Write-Host "==========================================================" -ForegroundColor Cyan
