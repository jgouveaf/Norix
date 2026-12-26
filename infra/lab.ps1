$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..\mini_llm_scratch')
$python = '.\.venv\Scripts\python.exe'
$out = 'outputs/lab-' + [guid]::NewGuid().ToString('N')
& $python -m src.train --quick --corpus data/sample_corpus.txt --output $out --device cpu
if ($LASTEXITCODE -ne 0) { throw 'Treino falhou.' }
& $python -m src.chat --model-dir "$out/best" --prompt 'A casa ' --max-new-tokens 32 --seed 2026
if ($LASTEXITCODE -ne 0) { throw 'Falha ao recarregar.' }
