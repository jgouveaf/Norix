param([switch]$SomenteNorix)
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$project = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location -LiteralPath $project

if (-not (Test-Path -LiteralPath '.env')) {
    throw 'Arquivo .env ausente. Siga a instalação no README.'
}
$tokenLine = Get-Content -LiteralPath '.env' | Where-Object { $_ -like 'NEXUS_ENGINE_TOKEN=*' } | Select-Object -Last 1
if (-not $tokenLine) {
    throw 'Configure NEXUS_ENGINE_TOKEN no .env.'
}
$env:NEXUS_ENGINE_TOKEN = $tokenLine.Split('=', 2)[1].Trim('"')
$env:NEXUS_OPEN_MODEL_URL = 'http://127.0.0.1:8003'
$openLine = Get-Content -LiteralPath '.env' | Where-Object { $_ -like 'NEXUS_ENABLE_OPEN_MODEL=*' } | Select-Object -Last 1
$env:NEXUS_ENABLE_OPEN_MODEL = if ($openLine -and -not $SomenteNorix) { $openLine.Split('=', 2)[1].Trim('"') } else { '0' }
if ($env:NEXUS_ENGINE_TOKEN.Length -lt 32) {
    throw 'NEXUS_ENGINE_TOKEN precisa ter pelo menos 32 caracteres.'
}

$localPython = Join-Path $project '.venv-native\Scripts\python.exe'
$existingPython = 'D:\NEXUS-runtime\image-venv\Scripts\python.exe'
if (Test-Path -LiteralPath $localPython) {
    $python = $localPython
} elseif (Test-Path -LiteralPath $existingPython) {
    $python = $existingPython
} else {
    throw 'Python do motor não encontrado. Crie .venv-native conforme o README.'
}

$storage = Join-Path $project '..\.nexus-local'
$tempDir = Join-Path $storage 'tmp'
New-Item -ItemType Directory -Force -Path $tempDir | Out-Null
$env:TEMP = $tempDir
$env:TMP = $tempDir
# Evita recarregar o modelo geral depois de pausas longas na conversa.
$idleSeconds = -1
if ($env:NEXUS_IDLE_SECONDS) {
    $idleSeconds = [int]$env:NEXUS_IDLE_SECONDS
    if ($idleSeconds -ne -1 -and $idleSeconds -lt 30) { throw 'NEXUS_IDLE_SECONDS: use -1 ou pelo menos 30.' }
}
$openProcess = $null
$agentProcess = $null
$openModel = Join-Path $project 'runtime\models\Qwen3.5-4B-Q4_K_M.gguf'
$visionModel = Join-Path $project 'runtime\models\mmproj-Qwen3.5-4B-Q8_0.gguf'
$cpuServer = Join-Path $project 'runtime\llama\cpu\llama-server.exe'
$cudaServer = Join-Path $project 'runtime\llama\cuda\llama-server.exe'
$deviceLine = Get-Content -LiteralPath '.env' | Where-Object { $_ -like 'NEXUS_INFERENCE_DEVICE=*' } | Select-Object -Last 1
$device = if ($deviceLine) { $deviceLine.Split('=', 2)[1].Trim('"').ToLowerInvariant() } else { 'auto' }
if ($device -notin @('auto', 'cpu', 'cuda')) { throw 'NEXUS_INFERENCE_DEVICE deve ser auto, cpu ou cuda.' }
if ($env:NEXUS_ENABLE_OPEN_MODEL -eq '1' -and (Test-Path -LiteralPath $openModel) -and (Get-Item -LiteralPath $openModel).Length -eq 3032091584 -and (Test-Path -LiteralPath $cpuServer)) {
    $useCuda = $false
    if ($device -ne 'cpu' -and (Test-Path -LiteralPath $cudaServer)) {
        try {
            $freeMemory = & nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits 2>$null | Select-Object -First 1
            $useCuda = [int]$freeMemory -ge 4500
        } catch { $useCuda = $false }
    }
    if ($device -eq 'cuda' -and -not $useCuda) { throw 'CUDA solicitado, mas a GPU não tem pelo menos 4,5 GB livres ou o runtime CUDA está ausente.' }
    $llamaServer = if ($useCuda) { $cudaServer } else { $cpuServer }
    $gpuLayers = if ($useCuda) { '99' } else { '0' }
    $args = @('-m', ('"' + $openModel + '"'), '--alias', 'nexus-open-qwen3.5-4b', '--host', '127.0.0.1', '--port', '8003', '--api-key', $env:NEXUS_ENGINE_TOKEN, '--ctx-size', '4096', '--parallel', '1', '--threads', '8', '--n-gpu-layers', $gpuLayers, '--reasoning', 'off', '--jinja', '--sleep-idle-seconds', [string]$idleSeconds)
    if ((Test-Path -LiteralPath $visionModel) -and (Get-Item -LiteralPath $visionModel).Length -eq 366894560) {
        $args += @('--mmproj', ('"' + $visionModel + '"'), '--no-mmproj-offload')
        $env:LOCAL_VISION_MODEL = 'nexus-open-qwen3.5-4b'
    }
    $openProcess = Start-Process -FilePath $llamaServer -ArgumentList $args -WorkingDirectory $project -WindowStyle Hidden -PassThru
}
$backupScript = Join-Path $project '..\infra\backup.py'
$backupJob = $null
$dbLine = Get-Content -LiteralPath '.env' | Where-Object { $_ -like 'DATABASE_URL=*' } | Select-Object -Last 1
$db = if ($env:DATABASE_URL) { $env:DATABASE_URL } elseif ($dbLine) { $dbLine.Split('=',2)[1].Trim('"') }
$autoBackup = $db -eq 'file:./nexusai.db'
if ($autoBackup) {
    & $python $backupScript
    if ($LASTEXITCODE -ne 0) { Write-Warning 'Falha no backup local.' }
} else { Write-Warning 'Banco alternativo sem backup automatico.' }
if (-not (Test-Path '.next/BUILD_ID')) {
    npm.cmd run build
    if ($LASTEXITCODE -ne 0) { throw 'Build falhou.' }
}
$engine = Start-Process -FilePath $python -ArgumentList @('-m', 'native_engine.server') -WorkingDirectory $project -WindowStyle Hidden -PassThru
try {
    $ready = $false
    for ($i = 0; $i -lt 80; $i++) {
        if ($engine.HasExited) { break }
        try {
            $health = Invoke-RestMethod 'http://127.0.0.1:8002/api/health' -Headers @{ 'X-Nexus-Token' = $env:NEXUS_ENGINE_TOKEN } -TimeoutSec 1
            if ($health.status -eq 'ready') { $ready = $true; break }
        } catch { }
        Start-Sleep -Milliseconds 250
    }
    if (-not $ready) { throw 'O motor Norix não iniciou. Confira Python, checkpoint e porta 8002.' }
    if ($openProcess) {
        $modelReady = $false
        for ($i = 0; $i -lt 120; $i++) {
            if ($openProcess.HasExited) { break }
            try {
                $health = Invoke-RestMethod 'http://127.0.0.1:8003/health' -Headers @{ Authorization = 'Bearer ' + $env:NEXUS_ENGINE_TOKEN } -TimeoutSec 1
                if ($health.status -eq 'ok') { $modelReady = $true; break }
            } catch { }
            Start-Sleep -Seconds 1
        }
        if (-not $modelReady -and $useCuda -and $device -eq 'auto') {
            if (-not $openProcess.HasExited) { Stop-Process -Id $openProcess.Id -Force }
            $useCuda = $false
            $args[$args.IndexOf('--n-gpu-layers') + 1] = '0'
            Write-Host 'CUDA indisponível; tentando o modelo local na CPU.'
            $openProcess = Start-Process -FilePath $cpuServer -ArgumentList $args -WorkingDirectory $project -WindowStyle Hidden -PassThru
            for ($i = 0; $i -lt 120; $i++) {
                if ($openProcess.HasExited) { break }
                try {
                    $health = Invoke-RestMethod 'http://127.0.0.1:8003/health' -Headers @{ Authorization = 'Bearer ' + $env:NEXUS_ENGINE_TOKEN } -TimeoutSec 1
                    if ($health.status -eq 'ok') { $modelReady = $true; break }
                } catch { }
                Start-Sleep -Seconds 1
            }
        }
        if (-not $modelReady) { throw 'O modelo aberto não iniciou. Confira o runtime e o arquivo GGUF.' }
        Write-Host ('Modelo aberto local pronto em ' + $(if ($useCuda) { 'CUDA' } else { 'CPU' }) + '.')
        $agentDir = Join-Path $project '..\aethercore'
        $agentPython = Join-Path $agentDir '.venv\Scripts\python.exe'
        if (Test-Path -LiteralPath $agentPython) {
            $env:LOCAL_LLM_BASE_URL = 'http://127.0.0.1:8003/v1'
            $env:LOCAL_LLM_MODEL = 'nexus-open-qwen3.5-4b'
            $env:NEXUS_RUNTIME_TOKEN = $env:NEXUS_ENGINE_TOKEN
            $agentProcess = Start-Process -FilePath $agentPython -ArgumentList @('-m', 'src.main', 'serve', '--port', '8010') -WorkingDirectory $agentDir -WindowStyle Hidden -PassThru
            $agentReady = $false
            for ($i = 0; $i -lt 60; $i++) {
                if ($agentProcess.HasExited) { break }
                try {
                    $health = Invoke-RestMethod 'http://127.0.0.1:8010/health' -Headers @{ 'X-Nexus-Token' = $env:NEXUS_RUNTIME_TOKEN } -TimeoutSec 1
                    if ($health.status -eq 'ready') { $agentReady = $true; break }
                } catch { }
                Start-Sleep -Milliseconds 500
            }
            if (-not $agentReady) { throw 'Runtime de agentes Norix não iniciou. Confira aethercore/.venv e a porta 8010.' }
            Write-Host 'Equipe Norix pronta em 127.0.0.1:8010.'
        }
    }
    Write-Host 'Motor Norix pronto. Abrindo app em http://127.0.0.1:3000'
    if ($autoBackup) {
        $backupJob = Start-Job -ArgumentList $python,$backupScript -ScriptBlock {
            param($exe,$scriptPath)
            & $exe $scriptPath --daily
        }
    }
    npm.cmd run start
} finally {
    if ($backupJob) { Remove-Job -Job $backupJob -Force }
    if ($agentProcess -and -not $agentProcess.HasExited) { Stop-Process -Id $agentProcess.Id -Force }
    if (-not $engine.HasExited) { Stop-Process -Id $engine.Id -Force }
    if ($openProcess -and -not $openProcess.HasExited) { Stop-Process -Id $openProcess.Id -Force }
}
