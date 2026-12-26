# Nexus 2.0 — runtime de agentes locais

## Página informativa sem Docker

Abra [Equipe local](http://127.0.0.1:3000/tasks) como administrador. Selecione **Página informativa**, descreva o conteúdo em até 800 caracteres e clique em **Iniciar tarefa**. Após aprovação, clique em **Baixar página aprovada**. O modelo visual local e Chrome ou Chromium são necessários. A verificação de Docker só se aplica ao modo Projeto com Docker.

Com o servidor local e as variáveis de modelo, chave local e `LOCAL_VISION_MODEL` configuradas, use também

```powershell
.\.venv\Scripts\python.exe -m src.main run --static "Crie uma página sobre um clube de leitura com três dicas para o primeiro encontro"
```

O modelo escreve texto para um layout fixo. Cada rodada grava uma versão HTML. O navegador offline verifica o conteúdo e a largura em 375 e 960 px. O QA recebe a captura de 960 px. O download confere o hash da versão aprovada. Não há scripts, terminal, pesquisa ou build nesse modo. Os requisitos de Docker abaixo valem para projetos executáveis.

## Critérios para a próxima versão

- [x] Criar uma página estática, verificar o resultado no navegador e baixar o arquivo aprovado. Teste real com Clube de Leitura e 12 testes do runtime aprovados.
- [ ] Rodar um projeto com Docker, testar uma correção e confirmar o rollback. A virtualização está desligada nesta máquina.
- [ ] Validar chat e memória por usuário, recuperação após falha e cobrança única em pedidos concorrentes.
- [ ] Vincular um segundo PC com autorização, testar retomada após desconexão e revogação do dispositivo.
- [ ] Registrar conclusão e cobrança no servidor. Avaliar revisões com prompt, objetivo e saída. Testar o limite de 15 minutos e impedir reembolso duplicado mesmo com pedidos simultâneos.
- [ ] Comparar os pesos próprios e o modelo aberto em perguntas e tarefas inéditas com critérios de correção e clareza, incluindo pedidos incompletos.
- [ ] Validar restauração de dados, desempenho prolongado e uso real em dois computadores.

O chat existente oferece dois modelos com origem identificada: **NEXUS Original**, com pesos treinados no projeto e qualidade experimental, e **Qwen3.5 4B**, com pesos abertos de terceiros executados localmente. Este runtime usa o modelo aberto para planejar, construir e revisar tarefas em um container. Ele não atribui a capacidade do Qwen aos pesos próprios da NEXUS.

## Instalação no Windows

Requisitos: Python 3.11+, Docker Desktop com o serviço Linux iniciado e um servidor local compatível com `/v1/chat/completions`. Para QA visual, use Chromium do Playwright ou Chrome instalado e configure um modelo multimodal local. O chat pode ser usado sem Docker; tarefas de agentes precisam do sandbox.

```powershell
cd "D:\João Gouvea\Documents\ChatGPT\NEXUS\aethercore"
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[test]"
.\.venv\Scripts\python.exe -m playwright install chromium
Copy-Item .env.example .env
docker compose up -d --build sandbox
```

Edite `.env`: `LOCAL_LLM_BASE_URL` deve terminar em `/v1`, `LOCAL_LLM_MODEL` deve ser o nome servido localmente, `LOCAL_LLM_API_KEY` recebe a chave local se houver, e `NEXUS_RUNTIME_TOKEN` deve ter pelo menos 32 caracteres. O runtime só aceita IPs privados, loopback ou `host.docker.internal` como servidor de modelo. `LOCAL_LLM_OUTPUT_CAP` limita respostas longas conforme o contexto disponível.

Para iniciar a API separadamente:

```powershell
.\.venv\Scripts\nexus2.exe serve --port 8010
```

Para executar no terminal e ver os eventos por agente:

```powershell
.\.venv\Scripts\nexus2.exe run "Crie uma landing page HTML e um teste automatizado"
```

O `start.ps1` do `nexusai-web` inicia esta API automaticamente quando o modo aberto está habilitado e o ambiente `.venv` acima existe. A página **Equipe de agentes** do app envia e acompanha tarefas para administradores.

## Funcionamento e limites

O runtime verifica o sandbox antes de chamar o modelo; se Docker não responder, a tarefa é bloqueada com um motivo. Só uma tarefa por vez pode usar o sandbox compartilhado. Tarefas ainda em execução quando o serviço reinicia passam a bloqueadas, com registro da interrupção. O Architect cria subtarefas com critérios de aceite. Antes de cada lote do Builder, o runtime faz um commit Git na pasta isolada `workspace/{task_id}`. O QA deve executar teste, compilação e inspeção da página com screenshot, console e modelo visual local. Uma rejeição permite nova rodada; após quatro, a tarefa fica bloqueada. Apenas tarefas aprovadas entram em `data/trajectories/`. Estado, eventos e fatos vetoriais ficam em `data/aethercore.db`. A memória vetorial precisa de um servidor local `/v1/embeddings` e `LOCAL_EMBEDDING_MODEL` com dimensão correspondente a `LOCAL_EMBEDDING_DIM`.

O sandbox publica somente `127.0.0.1:8765` para o navegador local. O container tem limite de CPU, memória, processos e capacidades; sua rede Docker é interna. A instalação de pacotes dentro dele exige dependências já disponíveis na imagem ou arquivos locais. A pesquisa opcional usa SearXNG via GET em `127.0.0.1:8080`; não envia consultas a uma API proprietária. Ferramentas externas irreversíveis não estão habilitadas no MVP. Um pedido por ferramenta marcada para aprovação pausa a tarefa.

## Verificação

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m compileall -q src
docker compose config --quiet
```

Em 19/12/2026, 11 testes determinísticos passaram, incluindo o ciclo Architect → Builder → QA rejeita → Builder → QA aprova, limite de quatro rodadas, escape de workspace, detecção antecipada de Docker indisponível, exclusão de tarefas simultâneas, recuperação após reinício e status do sandbox. O Architect real produziu um plano com o Qwen local, e o Builder real escolheu `filesystem_write` com os argumentos corretos em um teste sem execução. O fluxo completo parou com `SandboxUnavailable` quando o Docker Desktop não respondeu. A máquina informou `VirtualizationFirmwareEnabled=False`, impedindo o WSL2. O build e a execução real do container ainda não foram validados nesta máquina. O modelo visual local respondeu corretamente a uma imagem de cor simples, mas o QA visual completo ainda não foi validado com uma tarefa no sandbox.
