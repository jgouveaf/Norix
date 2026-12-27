# NexusAI 0.7

Escolha **Nexus 0.7** em uma nova conversa. Clique em **Imagem** ou cole uma captura com **Ctrl+V** no campo da pergunta. Confira a prévia antes de enviar. Para ler letras pequenas, recorte a região de interesse.

- Uma imagem PNG, JPEG ou WebP estática por envio, até 5 MB e 24 megapixels. Pergunta de até 1.200 caracteres. Um crédito ao começar a resposta. Pesquisa e documentos ficam separados.
- O servidor usa Sharp para recodificar em JPEG com até 1.280 pixels no lado maior, sem metadados EXIF. A inferência usa o Qwen3.5 4B local com o projetor visual. O modelo experimental de pesos próprios não interpreta imagens.
- Sem memória nem histórico anterior durante a análise visual. O banco salva a pergunta, um marcador e a resposta, que pode conter dados extraídos da imagem. Não salva a foto. Reenvie para outra inspeção. Confira transcrições e diagnósticos antes de usá-los.
- O seletor só mostra a 0.7 se o motor local informar visão ativa em /props. Requer NEXUS_ENABLE_OPEN_MODEL=1 e runtime/models/mmproj-Qwen3.5-4B-Q8_0.gguf compatível. Os pesos ficam fora do Git.
- Com o app parado, em nexusai-web execute `npm.cmd ci`, `npx.cmd prisma generate`, `npm.cmd run build` e `.\start.ps1`. Sem migração adicional.
- Teste visual com o motor ativo em outro terminal na mesma pasta, via `py -3.12 scripts/check_vision.py`. Requer Matplotlib com sua foto de exemplo, Playwright e Chromium. Usa porta 3017 e banco temporário. O teste simula a colagem de uma captura do navegador, envia um JPEG e verifica saldo, histórico e recusas.

### Verificação local

Com a visão habilitada e Matplotlib instalado, defina `$env:NEXUS_TEST_PHOTO='1'` antes de executar `npm.cmd run test:real` para incluir o envio de JPEG pela API. Rode as suítes uma de cada vez. Nos testes simultâneos o computador ficou com menos de 1 GB de RAM livre e a inicialização do servidor temporário excedeu o prazo. O teste com foto validou a descrição geral do uniforme e a ausência de base64 no histórico. Uma execução direta inventou texto na placa de identificação. As referências da busca não garantem atualidade dos fatos.

## NexusAI 0.6

Abra uma nova conversa com Nexus 0.6 e ative **Pesquisar na web** antes de enviar, por exemplo, “Quem foi Santos Dumont?”. A busca fica desligada por padrão e volta ao modo local após o primeiro trecho de resposta. Se o envio falhar antes disso, a opção continua selecionada para outra tentativa. Confira o botão antes de reenviar.

- Pesquisa limitada à Wikipédia em português, Wikinotícias em português e MDN em português. A pergunta de até 240 caracteres, com pequenas remoções de prefixos e pontuação, é enviada aos três serviços externos. Evite dados privados. A busca não envia o histórico, memórias ou anexos e não cria memórias. A síntese continua local no Qwen.
- O servidor abre páginas HTTPS dos três provedores, rejeita redirecionamentos e verifica se há texto relacionado. Usa até uma página por site. A lista final traz os links lidos e a data da consulta, mantidos no histórico. Coincidência de palavras não comprova uma afirmação. Confira os links, principalmente quando os sites divergem ou repetem a mesma fonte.
- Sem resultados utilizáveis, o app retorna um aviso sem iniciar a geração nem cobrar. Vale a cobrança usual de um crédito ao começar a resposta. A leitura de anexos e a pesquisa são modos separados.
- Atualização com o app parado em nexusai-web. Execute `npm.cmd ci`, `npx.cmd prisma generate`, `npm.cmd run build` e `.\start.ps1`. A 0.6 não requer migração adicional.
- Testes em nexusai-web com `node --import tsx --test scripts/test-research.ts`, `npm.cmd test` e `npm.cmd run test:real`. O último requer o motor ativo e internet para testar as fontes reais. Para a verificação opcional de interface rode `py -3.12 scripts/check_attachment.py` durante a execução da instância temporária de test:real.

## Nexus 0.5

A 0.5 acrescenta leitura de arquivos à 0.4.1. A conversa ainda usa o Qwen3.5 4B local. A meta de trocar o motor na 4.0 depende de avaliações de qualidade do modelo próprio.

No Windows, na pasta nexusai-web, rode `py -3.12 -m pip install -r requirements-docs.txt` para instalar o leitor no Python 3.12 do launcher. Refaça o build e reinicie o app. Com o motor aberto habilitado, escolha Nexus 0.5, clique em **Anexar arquivo**, confira a prévia, selecione uma parte e envie a pergunta.

- Até 2 MB por arquivo. PDF com camada de texto até 60 páginas, DOCX, XLSX, CSV, TXT, Markdown e código UTF-8. Sem OCR. Tabelas e layout podem perder formatação. XLSX usa valores armazenados, sem executar fórmulas. Não envie arquivos de origem duvidosa.
- A prévia usa até 100 mil caracteres em partes de até 3.600. O leitor processa os bytes localmente. Somente a parte escolhida e a pergunta de até 1.200 caracteres são salvas no histórico e nos backups. A primeira resposta iniciada custa um crédito. A prévia é gratuita.
- O envio com anexo não consulta memórias nem mensagens anteriores. Para analisar outro trecho, anexe novamente. Perguntas seguintes sem anexo usam o histórico limitado usual. Conteúdo muito denso pode ultrapassar os 4.096 tokens do motor. Confira os dados na fonte.
- Teste com `py -3.12 -m unittest native_engine.test_read_file` e `npm.cmd run test:real`. Durante o teste real, com o servidor temporário na porta 3002, `py -3.12 scripts/check_attachment.py` verifica a interface com Chromium, Playwright e ReportLab instalados.

## Base da versão 0.4.1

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
