# NexusAI 0.4.1

A versão 0.4.1 mantém a memória da 0.4 e o mesmo Qwen3.5 4B local quando habilitado. O checkpoint próprio nexus-original-v1 continua experimental. O seletor mantém as versões anteriores. Consulte [instalação do motor e do app](nexusai-web/README.md).

## Windows

Na máquina já configurada, execute `.\nexusai-web\start.ps1` e abra http://127.0.0.1:3000. O painel /admin exige conta administradora. Atualize a página para consultar o catálogo e a latência dessa consulta. O total de interrupções conta apenas respostas salvas com o marcador de interrupção.

Em um clone novo, recrie o .env pelo exemplo, instale o ambiente Python conforme a documentação do app e restaure o checkpoint próprio antes de iniciar. O Git não guarda bancos, .env, pesos, binários locais ou ambientes virtuais. Reponha separadamente o runtime e os arquivos do modelo aberto se habilitado.

```powershell
cd nexusai-web
npm.cmd ci
if (-not (Test-Path prisma/nexusai.db)) { New-Item -ItemType File prisma/nexusai.db }
npx.cmd prisma migrate deploy
npx.cmd prisma generate
npm.cmd run build
.\start.ps1
```

Refaça o build com o app parado após mudar o código ou trocar de versão. A inicialização usa o build existente.

## Desenvolvimento e avaliação

Use main para a versão estável e codex/dev para trabalho em andamento. Para desenvolver em paralelo, mantenha uma segunda pasta com `git worktree add ../Nexus-dev codex/dev` após criar a branch local a partir da remota se necessário. Instale as dependências web nela e configure .env com o mesmo token do motor local. Em outro processo PowerShell na raiz do projeto de desenvolvimento, execute `powershell.exe -NoProfile -File .\infra\dev.ps1`. O site em http://127.0.0.1:3100 usa nexusai-dev.db, sessão separada e o motor da instância principal. Os agentes ficam bloqueados no proxy de desenvolvimento. A GPU é compartilhada.

Na raiz, com a .venv de [mini_llm_scratch](mini_llm_scratch/) instalada, rode `.\infra\lab.ps1`. Cada treino curto em CPU grava em outputs/lab-UUID e recarrega o melhor checkpoint em outro processo. Nenhum resultado é promovido para o app.

## Recuperação local

O start.ps1 com o banco padrão cria uma cópia na abertura e outra a cada 24 horas de execução contínua. As últimas 14 ficam em %LOCALAPPDATA%\NexusAI\backups. Cada SQLite é consistente individualmente. O ZIP inclui nexusai.db, aethercore.db se presente e o checkpoint próprio. O ZIP contém dados privados sem criptografia. Guarde também uma cópia protegida em outro dispositivo. Não publique o ZIP.

```powershell
py -3.12 infra/backup.py
$zip = Get-ChildItem "$env:LOCALAPPDATA\NexusAI\backups\nexus-*.zip" | Sort-Object Name -Descending | Select-Object -First 1
py -3.12 infra/backup.py --restore $zip.FullName .\recuperado
py -3.12 -m unittest infra.test_backup
```

Restaure apenas arquivos confiáveis em uma pasta nova. Confira o conteúdo, pare os serviços e preserve os arquivos atuais antes de copiar os restaurados para os caminhos equivalentes. Uma tag recupera o código e não reverte o banco.

## Verificação da 0.4.1

Em nexusai-web, rode npm.cmd run lint, npm.cmd run typecheck, npm.cmd run build, npm.cmd test e, com o motor iniciado, npm.cmd run test:real. Testados cadastro, acesso administrativo, streaming, créditos, histórico e memória entre conversas com correção, isolamento e exclusão. Backup validado por restauração, integridade SQLite, recusa de sobrescrita e de conteúdo alterado. O ciclo de 24 horas não foi observado. O treino de 12 passos validou o fluxo técnico e gerou texto incoerente.
