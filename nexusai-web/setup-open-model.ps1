$ErrorActionPreference = 'Stop'
$project = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location -LiteralPath $project
$modelDir = Join-Path $project 'runtime\models'
$binaryDir = Join-Path $project 'runtime\llama'
$modelPath = Join-Path $modelDir 'Qwen3.5-4B-Q4_K_M.gguf'
$visionPath = Join-Path $modelDir 'mmproj-Qwen3.5-4B-Q8_0.gguf'
$archivePath = Join-Path $binaryDir 'llama-b13335-bin-win-cpu-x64.zip'
$exePath = Join-Path $binaryDir 'cpu\llama-server.exe'
New-Item -ItemType Directory -Path $modelDir, $binaryDir -Force | Out-Null

$modelUrl = 'https://huggingface.co/ggml-org/Qwen3.5-4B-GGUF/resolve/main/Qwen3.5-4B-Q4_K_M.gguf?download=true'
$modelHash = '217002fa8008ef4fc6d548353a3aebef055a96e6ff8e0e2c0953ef8254a89c14'
$modelSize = 3032091584
$visionUrl = 'https://huggingface.co/ggml-org/Qwen3.5-4B-GGUF/resolve/main/mmproj-Qwen3.5-4B-Q8_0.gguf?download=true'
$visionHash = '5a5ba634d46f9888599963bfc52194eadf099e1efdbee46d71957d911cf62654'
$visionSize = 366894560
$archiveUrl = 'https://github.com/ggml-org/llama.cpp/releases/download/b13335/llama-b13335-bin-win-cpu-x64.zip'
$archiveHash = 'aca0b3e0b4869932c8ff912c44b581c607361711c81a82dac134d93301b63c49'

if (-not (Test-Path -LiteralPath $archivePath)) {
    & curl.exe --fail --location --retry 5 --output $archivePath $archiveUrl
    if ($LASTEXITCODE -ne 0) { throw 'Falha ao baixar o runtime llama.cpp.' }
}
if ((Get-FileHash -LiteralPath $archivePath -Algorithm SHA256).Hash.ToLowerInvariant() -ne $archiveHash) {
    throw 'Hash do runtime llama.cpp não confere.'
}
if (-not (Test-Path -LiteralPath $exePath)) {
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $zip = [IO.Compression.ZipFile]::OpenRead($archivePath)
    try {
        if ($zip.Entries | Where-Object { $_.FullName -match '(^/|^\\|\.\.)' }) { throw 'ZIP com caminho inseguro.' }
    } finally { $zip.Dispose() }
    Expand-Archive -LiteralPath $archivePath -DestinationPath (Join-Path $binaryDir 'cpu')
}

if (-not (Test-Path -LiteralPath $modelPath) -or (Get-Item -LiteralPath $modelPath).Length -ne $modelSize) {
    & curl.exe --fail --location --retry 5 --continue-at - --output $modelPath $modelUrl
    if ($LASTEXITCODE -ne 0) { throw 'Falha ao baixar o modelo aberto.' }
}
if ((Get-Item -LiteralPath $modelPath).Length -ne $modelSize) { throw 'Tamanho do modelo aberto não confere.' }
if ((Get-FileHash -LiteralPath $modelPath -Algorithm SHA256).Hash.ToLowerInvariant() -ne $modelHash) {
    throw 'Hash do modelo aberto não confere.'
}
if (-not (Test-Path -LiteralPath $visionPath) -or (Get-Item -LiteralPath $visionPath).Length -ne $visionSize) {
    & curl.exe --fail --location --retry-all-errors --retry 8 --continue-at - --output $visionPath $visionUrl
    if ($LASTEXITCODE -ne 0) { throw 'Falha ao baixar o projetor visual.' }
}
if ((Get-Item -LiteralPath $visionPath).Length -ne $visionSize) { throw 'Tamanho do projetor visual não confere.' }
if ((Get-FileHash -LiteralPath $visionPath -Algorithm SHA256).Hash.ToLowerInvariant() -ne $visionHash) {
    throw 'Hash do projetor visual não confere.'
}
Write-Host 'Modelo aberto e runtime locais prontos. Execute .\start.ps1.'
