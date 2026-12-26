$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..\nexusai-web')
$env:NEXUS_DEV = '1'
$env:DATABASE_URL = 'file:./nexusai-dev.db'
$env:NEXTAUTH_URL = 'http://127.0.0.1:3100'
$env:NEXTAUTH_SECRET = node -p "require('crypto').randomBytes(32).toString('hex')"
if (-not $env:NEXTAUTH_SECRET) { throw 'Falha na chave de desenvolvimento.' }
if (-not (Test-Path 'prisma/nexusai-dev.db')) {
    New-Item -ItemType File -Path 'prisma/nexusai-dev.db' | Out-Null
}
& .\node_modules\.bin\prisma.cmd migrate deploy
if ($LASTEXITCODE -ne 0) { throw 'Falha nas migracoes de desenvolvimento.' }
& .\node_modules\.bin\next.cmd dev --hostname 127.0.0.1 --port 3100
