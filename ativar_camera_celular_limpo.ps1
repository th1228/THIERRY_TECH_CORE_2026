$ErrorActionPreference = "Stop"

$projetoPasta = "C:\projetos python\THIERRY_TECHNOLOGY_CORE\THIERRY_TECH_CORE_2026"
if (Test-Path -LiteralPath $projetoPasta) {
    Set-Location -LiteralPath $projetoPasta
}

$arquivoIndex = Join-Path (Get-Location) "index.html"
if (-not (Test-Path -LiteralPath $arquivoIndex)) {
    throw "Arquivo index.html nao encontrado em: $(Get-Location)"
}

$backupMaisRecente = $null

try {
    $backupMaisRecente = Get-ChildItem -Path (Get-Location) -Filter "index.html.bak_*" -File -ErrorAction SilentlyContinue |
        Sort-Object LastWriteTime -Descending |
        Select-Object -First 1

    if ($backupMaisRecente) {
        Copy-Item -LiteralPath $backupMaisRecente.FullName -Destination $arquivoIndex -Force
        Write-Host "[OK] Base restaurada a partir de: $($backupMaisRecente.Name)" -ForegroundColor Cyan
    }

    $carimbo = Get-Date -Format "yyyyMMdd_HHmmss"
    $backupSeguranca = "$arquivoIndex.bak_cam_limpo_$carimbo"
    Copy-Item -LiteralPath $arquivoIndex -Destination $backupSeguranca -Force
    Write-Host "[OK] Backup criado em: $backupSeguranca" -ForegroundColor Green

    $html = Get-Content -LiteralPath $arquivoIndex -Raw -Encoding UTF8

    $html = [regex]::Replace(
        $html,
        "(?s)/\*\s*TTC_MOBILE_CAMERA_FALLBACK\s*-\s*Inicio\s*\*/.*?/\*\s*TTC_MOBILE_CAMERA_FALLBACK\s*-\s*Fim\s*\*/\s*",
        ""
    )

    $blocoScript = @'
<script>
/* TTC_MOBILE_CAMERA_FALLBACK - Inicio */
(function () {
    let previewImg = null;
    let cameraInput = null;
    let fotoCapturadaImg = null;

    function garantirControlesMobile() {
        const videoEl = document.querySelector('video');
        const containerPai = (videoEl && videoEl.parentElement)
            ? videoEl.parentElement
            : (document.getElementById('viewportCentralMasterBox') || document.body);

        if (!previewImg) {
            previewImg = document.getElementById('ttc-mobile-video-feed') || document.createElement('img');
            previewImg.id = 'ttc-mobile-video-feed';
            previewImg.alt = 'Captura da Camera do Celular';
            previewImg.style.display = 'none';
            previewImg.style.width = '100%';
            previewImg.style.height = '100%';
            previewImg.style.objectFit = 'cover';
            if (!previewImg.parentElement && containerPai) {
                containerPai.appendChild(previewImg);
            }
        }

        if (!cameraInput) {
            cameraInput = document.getElementById('ttc-mobile-camera-input') || document.createElement('input');
            cameraInput.type = 'file';
            cameraInput.id = 'ttc-mobile-camera-input';
            cameraInput.accept = 'image/*';
            cameraInput.setAttribute('capture', 'user');
            cameraInput.style.display = 'none';

            cameraInput.addEventListener('change', function (evento) {
                const arquivo = evento && evento.target && evento.target.files && evento.target.files[0];
                if (!arquivo) return;

                const urlTemporaria = URL.createObjectURL(arquivo);
                const imagemCarregada = new Image();

                imagemCarregada.onload = function () {
                    fotoCapturadaImg = imagemCarregada;

                    if (previewImg) {
                        previewImg.src = urlTemporaria;
                        previewImg.style.display = 'block';
                    }
                    if (videoEl) {
                        videoEl.style.display = 'none';
                    }

                    if (typeof cameraActive !== 'undefined') {
                        cameraActive = true;
                    }
                    const estadoCam = document.getElementById('txt-cam-state');
                    if (estadoCam) estadoCam.innerText = 'CAM: LIGADA';
                    const botaoCam = document.getElementById('btn-toggle-camera');
                    if (botaoCam) botaoCam.innerText = 'CAM: LIGADA';

                    try {
                        const dadosEnvio = new FormData();
                        dadosEnvio.append('file', arquivo, arquivo.name || 'foto_celular.jpg');
                        fetch('/api/v1/camera/receber-frame?lang=PT', {
                            method: 'POST',
                            body: dadosEnvio
                        }).catch(function () {});
                    } catch (e) {}

                    preencherBiogemeosComFoto(imagemCarregada);
                };

                imagemCarregada.src = urlTemporaria;
                evento.target.value = '';
            });

            if (!cameraInput.parentElement) {
                document.body.appendChild(cameraInput);
            }
        }

        return { videoEl: videoEl, previewImg: previewImg, cameraInput: cameraInput };
    }

    function preencherBiogemeosComFoto(imagemOrigem) {
        if (!imagemOrigem) return;

        try {
            const canvasBase = document.createElement('canvas');
            canvasBase.width = imagemOrigem.videoWidth || imagemOrigem.naturalWidth || 640;
            canvasBase.height = imagemOrigem.videoHeight || imagemOrigem.naturalHeight || 480;
            const ctxBase = canvasBase.getContext('2d');
            if (!ctxBase) return;

            ctxBase.drawImage(imagemOrigem, 0, 0, canvasBase.width, canvasBase.height);

            if (typeof masterCapturedCanvases !== 'undefined') {
                masterCapturedCanvases = [];
                for (let idx = 1; idx <= 10; idx++) {
                    const cardCanvas = document.createElement('canvas');
                    cardCanvas.width = 210;
                    cardCanvas.height = 140;
                    const ctxCard = cardCanvas.getContext('2d');
                    if (ctxCard) {
                        ctxCard.drawImage(canvasBase, 0, 0, cardCanvas.width, cardCanvas.height);
                    }
                    masterCapturedCanvases.push(cardCanvas);
                }
            }

            if (typeof setupTickerCanvasItems === 'function') {
                setupTickerCanvasItems();
            }
        } catch (e) {}
    }

    window.ativarFallbackCameraMobile = function (abrirSeletorCamera) {
        const controles = garantirControlesMobile();
        if (controles.videoEl) {
            controles.videoEl.style.display = 'none';
        }
        if (typeof cameraActive !== 'undefined') {
            cameraActive = true;
        }
        const estadoCam = document.getElementById('txt-cam-state');
        if (estadoCam) estadoCam.innerText = 'CAM: LIGADA';
        const botaoCam = document.getElementById('btn-toggle-camera');
        if (botaoCam) botaoCam.innerText = 'CAM: LIGADA';

        const deveAbrir = (abrirSeletorCamera === undefined) ? true : Boolean(abrirSeletorCamera);
        if (deveAbrir && controles.cameraInput) {
            controles.cameraInput.click();
        }
    };

    const initOriginal = window.inicializarWebcamSoberana;
    window.inicializarWebcamSoberana = function () {
        const temGetUserMedia = !!(navigator.mediaDevices && navigator.mediaDevices.getUserMedia);
        if (temGetUserMedia && typeof initOriginal === 'function') {
            try {
                const retorno = initOriginal.apply(this, arguments);
                if (retorno && typeof retorno.catch === 'function') {
                    retorno.catch(function () {
                        window.ativarFallbackCameraMobile(true);
                    });
                }
                return retorno;
            } catch (e) {
                window.ativarFallbackCameraMobile(true);
                return;
            }
        }
        window.ativarFallbackCameraMobile(true);
    };

    const capturaOriginal = window.captureBiogensFromWebcam;
    window.captureBiogensFromWebcam = function () {
        const videoEl = document.querySelector('video');
        const temVideoPronto = videoEl && videoEl.readyState >= 2 && videoEl.videoWidth > 0;

        if (temVideoPronto && typeof capturaOriginal === 'function') {
            return capturaOriginal.apply(this, arguments);
        }

        if (fotoCapturadaImg) {
            preencherBiogemeosComFoto(fotoCapturadaImg);
            return;
        }

        const controles = garantirControlesMobile();
        if (controles.cameraInput) {
            controles.cameraInput.click();
        }
    };

    document.addEventListener('click', function (ev) {
        const videoEl = document.querySelector('video');
        const temVideoPronto = videoEl && videoEl.readyState >= 2 && videoEl.videoWidth > 0;
        if (temVideoPronto) return;

        const botaoAlvo = ev.target && ev.target.closest
            ? ev.target.closest('button, [role="button"], .btn, [onclick]')
            : null;
        if (!botaoAlvo) return;

        const textoBotao = (botaoAlvo.innerText || botaoAlvo.textContent || '').toUpperCase();
        const acionouCamOuCaptura =
            textoBotao.indexOf('CAM') !== -1 ||
            textoBotao.indexOf('CAMERA') !== -1 ||
            textoBotao.indexOf('CÂMERA') !== -1 ||
            textoBotao.indexOf('CAPTURA') !== -1 ||
            textoBotao.indexOf('VARREDURA') !== -1;

        if (acionouCamOuCaptura && !fotoCapturadaImg) {
            const controles = garantirControlesMobile();
            if (controles.cameraInput) {
                setTimeout(function () {
                    if (!fotoCapturadaImg && controles.cameraInput) {
                        controles.cameraInput.click();
                    }
                }, 80);
            }
        }
    }, true);
})();
/* TTC_MOBILE_CAMERA_FALLBACK - Fim */
</script>
'@

    $novaLinha = [Environment]::NewLine
    if ($html -match "(?i)</body>") {
        $html = [regex]::Replace($html, "(?i)</body>", ($blocoScript + $novaLinha + "</body>"), 1)
    }
    else {
        $html = $html + $novaLinha + $blocoScript
    }

    Set-Content -LiteralPath $arquivoIndex -Value $html -Encoding UTF8
    Write-Host "[OK] index.html atualizado com sucesso!" -ForegroundColor Green
}
catch {
    if ($backupMaisRecente -and (Test-Path -LiteralPath $backupMaisRecente.FullName)) {
        Copy-Item -LiteralPath $backupMaisRecente.FullName -Destination $arquivoIndex -Force
        Write-Host "[AVISO] Erro detectado; backup restaurado automaticamente." -ForegroundColor Yellow
    }
    throw $_
}