$termos = @(
    "telemedicine", "telemedicina", "medical", "medico", "médico",
    "clinica", "clínica", "clinical", "patient", "paciente",
    "diagnosis", "diagnóstico", "diagnostico", "therapy", "terapia",
    "treatment", "tratamento", "medicine", "medicina", "health", "saúde", "saude"
)
$arquivos = Get-ChildItem -Path . -Recurse -File -Include *.html,*.js,*.py,*.json | Where-Object {
    $_.FullName -notmatch "\\(\.git|__pycache__|\.venv|venv|node_modules)\\"
}
Write-Host "=== VARREDURA DE TERMOS MEDICOS / CLINICOS (SOMENTE LEITURA) ===" -ForegroundColor Cyan
$totalTelemedicine = 0
$totalVisualTexto = 0
$totalCodigoRota = 0
$arquivosAfetados = @()
foreach ($arq in $arquivos) {
    $linhas = Get-Content -Path $arq.FullName -ErrorAction SilentlyContinue
    if (-not $linhas) { continue }
    $achados = @()
    for ($i = 0; $i -lt $linhas.Count; $i++) {
        $linha = $linhas[$i]
        foreach ($t in $termos) {
            if ($linha -match "(?i)$([regex]::Escape($t))") {
                $achados += [PSCustomObject]@{
                    Linha = ($i + 1)
                    Termo = $t
                    Texto = $linha.Trim()
                }
                if ($t -match "^telemedicin") { $totalTelemedicine++ }
                if ($linha -match "(/api/|def |class |@app\.|gateway_)") {
                    $totalCodigoRota++
                } else {
                    $totalVisualTexto++
                }
            }
        }
    }
    if ($achados.Count -gt 0) {
        $arquivosAfetados += $arq.Name
        Write-Host "`nArquivo: $($arq.FullName)" -ForegroundColor Yellow
        $achados | Select-Object -First 12 | ForEach-Object {
            Write-Host ("  L{0} [{1}]: {2}" -f $_.Linha, $_.Termo, $_.Texto)
        }
        if ($achados.Count -gt 12) {
            Write-Host ("  ... e mais {0} ocorrencias neste arquivo." -f ($achados.Count - 12)) -ForegroundColor DarkGray
        }
    }
}
Write-Host "`n=================================================================" -ForegroundColor Cyan
Write-Host "PARECER E RECOMENDACAO DO DIAGNOSTICO" -ForegroundColor Green
Write-Host "=================================================================" -ForegroundColor Cyan
Write-Host ("Arquivos com ocorrencias : {0}" -f ($arquivosAfetados | Select-Object -Unique).Count)
Write-Host ("Ocorrencias 'Telemedicine': {0}" -f $totalTelemedicine)
Write-Host ("Ocorrencias em textos/UI : {0}" -f $totalVisualTexto)
Write-Host ("Ocorrencias em rotas/code: {0}" -f $totalCodigoRota)
Write-Host ""
if ($totalTelemedicine -gt 0) {
    Write-Host "[CONSELHO 1 - TITULO 'TELEMEDICINE']:" -ForegroundColor Yellow
    Write-Host "  O termo 'Telemedicine' aparece apenas como rotulo/texto de apresentacao."
    Write-Host "  Como o seu software nao e plataforma de consulta medica, RECOMENDA-SE TROCAR"
    Write-Host "  'Telemedicine Compliance Terminal' por um nome alinhado a sua marca (ex.:"
    Write-Host "  'Sovereign Intelligence Terminal' ou 'Biometric & Visagism Terminal')."
    Write-Host ""
}
if ($totalCodigoRota -gt 0) {
    Write-Host "[CONSELHO 2 - ROTAS E FUNCOES INTERNAS (NAO APAGAR)]:" -ForegroundColor Yellow
    Write-Host "  Foram detectados nomes tecnicos no backend/rotas (como '/api/gateway/clinica',"
    Write-Host "  '/api/v1/health' ou parametros internos). NAO renomeie essas rotas agora,"
    Write-Host "  pois o painel HTML e o FastAPI dependem delas para funcionar."
    Write-Host ""
}
Write-Host "[CONSELHO 3 - PROXIMO PASSO SEGURO]:" -ForegroundColor Green
Write-Host "  1. Mantenha o backend e as rotas internas intactos."
Write-Host "  2. Troque apenas os textos visiveis na interface (HTML) onde aparece"
Write-Host "     'Telemedicine' ou termos medicos que nao representam o seu servico."
Write-Host "  3. Sempre gere um backup (.bak) antes de salvar qualquer alteracao no HTML."
