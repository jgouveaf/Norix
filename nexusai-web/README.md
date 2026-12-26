# Nexus 2.0 — chat local e equipe de agentes

## Versões do modelo Nexus AI

### Nexus 0.4 • memórias por conta

Com o app parado, aplique a migração uma vez com `npx prisma migrate deploy`, execute `npx prisma generate` e reinicie pelo `.\start.ps1`.

Em um chat 0.4, envie “Lembre que meu projeto se chama Aurora.” Abra um novo chat 0.4 e pergunte “Qual o nome do meu projeto?”. Uma nova declaração com o mesmo sujeito substitui a anterior. O nome do usuário e o estilo de resposta também são reconhecidos em frases como “Me chamo Lia” e “Prefiro respostas curtas”. A gravação acompanha o primeiro trecho cobrado e não tem custo adicional.

O painel **Memórias** lista os registros da conta e permite esquecer cada um. O histórico e a memória são independentes. Ao excluir uma memória, use um novo chat para que o histórico anterior não forneça a resposta. As versões 0.1 a 0.3 não consultam nem gravam esses registros.

O SQLite local guarda os textos em claro. Evite dados sensíveis. O reconhecimento usa regras para declarações de uma linha, até 280 caracteres de conteúdo, sem perguntas ou código. A consulta seleciona até quatro fatos por palavras em comum, nome, estilo e recência. Sinônimos e reformulações podem falhar. O modelo continua usando Qwen3.5 4B local.

### Nexus 0.3 • revisão de Python no chat

O perfil 0.3 usa o mesmo Qwen3.5 4B local e acrescenta o analisador de Python do projeto. Experimente enviar esta mensagem completa no chat.

~~~~text
Corrija a função e sugira um teste.
```python
def soma(a, b)
    return a + b
```
~~~~

O primeiro bloco marcado como `python` ou `py` recebe uma verificação de sintaxe e de alguns padrões de erro. As linhas são relativas ao trecho. O diagnóstico aparece antes da resposta gerada e integra a mesma cobrança. Nenhum código enviado é executado. O teste sugerido ainda precisa ser rodado. As versões anteriores mantêm seu comportamento.

No chat, abra **Comparar versões**. A escolha inicia outra conversa e preserva o rascunho. Para comparar respostas, envie a mesma pergunta em cada versão. Cada resposta iniciada custa um crédito. A conversa salva mantém a versão escolhida.

O catálogo `releases.json` está em ordem da mais recente para a mais antiga. Cada atualização do modelo ganha uma entrada com ID permanente. Preserve todas as anteriores, inclusive a 0.1 com o ID histórico. Incremente 0.1, 0.2, …, 0.9, 1.0, 1.1. A versão do aplicativo segue uma numeração independente.

As versões 0.1 e 0.2 compartilham Qwen3.5 4B local. A 0.2 mudou as instruções e reduziu a temperatura de 0,5 para 0,25. O teste real verifica geração e reabertura por versão. Ainda não foi demonstrada superioridade em qualidade. Para uma futura versão com pesos próprios, associe o novo ID ao checkpoint próprio no motor e preserve a rota das versões antigas. Exija avaliação em tarefas inéditas antes da promoção.

Aplicação web local com contas, créditos e histórico. O chat mistura dois modos claramente identificados: **NEXUS Original**, com pesos e tokenizador treinados no projeto, e **Qwen3.5 4B**, com pesos abertos de terceiros executados no computador. O Qwen é o modo padrão para perguntas e código; o modelo próprio continua acessível como gerador experimental. O runtime de agentes em `../aethercore` usa o Qwen local para planejar, criar e revisar tarefas em um sandbox Docker. A inferência não usa APIs de IA na nuvem nem Ollama.

**Origem dos pesos:** `nexus-original-v1` é um Transformer causal de aproximadamente 5,8 milhões de parâmetros treinado no projeto. Ele continua texto, mas ainda gera repetições e fatos inventados; não é um chatbot confiável. `nexus-open-qwen3.5-4b` usa pesos de Qwen e não foi treinado pela NEXUS. Cada resposta do chat mostra qual modo a produziu. O histórico recente é enviado apenas ao modo aberto.

## Instalação no Windows

Requisitos: Node.js 20.19+ (ou 22.12+), npm e Python 3.12+.

```powershell
cd "D:\João Gouvea\Documents\ChatGPT\NEXUS\nexusai-web"
npm install
py -3.12 -m venv .venv-native
.\.venv-native\Scripts\python.exe -m pip install -r requirements-native.txt
Copy-Item .env.example .env
$authSecret = [Convert]::ToBase64String([Security.Cryptography.RandomNumberGenerator]::GetBytes(48))
$engineSecret = [Convert]::ToBase64String([Security.Cryptography.RandomNumberGenerator]::GetBytes(48))
(Get-Content .env) -replace '^NEXTAUTH_SECRET=.*$', ('NEXTAUTH_SECRET="' + $authSecret + '"') -replace '^NEXUS_ENGINE_TOKEN=.*$', ('NEXUS_ENGINE_TOKEN="' + $engineSecret + '"') | Set-Content .env
if (-not (Test-Path prisma/nexusai.db)) { New-Item -ItemType File -Path prisma/nexusai.db | Out-Null }
npx prisma migrate deploy
npx prisma generate
.\setup-open-model.ps1
cd ..\aethercore
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[test]"
cd ..\nexusai-web
.\start.ps1
```

Abra **http://127.0.0.1:3000**. `setup-open-model.ps1` baixa e verifica os pesos de texto, o projetor visual e o runtime CPU do llama.cpp. Se o runtime CUDA já estiver instalado e houver pelo menos 4,5 GB livres na GPU, `start.ps1` usa CUDA automaticamente; caso contrário, usa CPU. `NEXUS_INFERENCE_DEVICE="cpu"` força CPU e `"cuda"` exige GPU. O script inicia os dois modelos, a API de agentes em `127.0.0.1:8010` e o Next.js. Ao parar o script, encerra os serviços que iniciou. Para executar tarefas de agentes, inicie o Docker Desktop e rode `docker compose up -d --build sandbox` na pasta `aethercore`. O chat funciona mesmo quando o Docker não está disponível.

O banco SQLite fica em `prisma/nexusai.db`. Os pesos ficam em `native_engine/checkpoints/nexus-original-v1/weights.pt`. O manifesto contém o hash SHA-256 dos pesos; o carregamento confere esse hash e o do tokenizador. O checkpoint original no repositório anterior permanece intacto.

## Uso

1. Cadastre uma conta em `/register`; cada usuário recebe **100 créditos**.
2. O recurso padrão **Qwen3.5 4B · aberto local** responde perguntas e ajuda com código. Selecione **Texto próprio · experimental** para testar apenas os pesos treinados pela NEXUS. A troca de recurso abre uma conversa nova.
3. Selecione **Analisar código Python** para verificar sintaxe e alguns padrões concretos de erro sem executar o código. Essa ferramenta é uma análise estática feita no projeto; não é uma resposta gerada pelo modelo.
4. Cada resultado iniciado custa **1 crédito**. Se o motor falhar antes de produzir texto, não há cobrança. Se parar depois de produzir texto, a resposta parcial é marcada como interrompida e o crédito permanece debitado.
5. A página **Equipe de agentes** permite enviar uma tarefa, ver eventos por agente e consultar os arquivos criados no sandbox. Ela exige uma conta administradora e o Docker ativo. Para habilitar a primeira conta administradora, cadastre-a e execute localmente:

```powershell
npm run admin:promote -- seu@email.com
```

Depois, faça login e acesse `/admin` para recarregar créditos. Somente administradores identificados no banco podem usar essa rota.

## Arquitetura

- `native_engine/transformer.py`: arquitetura causal original, sem pesos externos.
- `native_engine/generator.py`: verifica o checkpoint e gera com PyTorch em CPU, carregando os pesos uma vez.
- `native_engine/open_model.py`: ponte HTTP local para o llama.cpp com mensagens de conversa e streaming SSE. Não acessa serviço externo.
- `native_engine/code_analysis.py`: análise estática de Python com `ast`; reporta erros de sintaxe e alguns padrões específicos, sem executar código do usuário.
- `native_engine/server.py`: API HTTP local com token de acesso e streaming NDJSON. Só escuta em `127.0.0.1:8002`.
- `src/app/api/chat/route.ts`: valida sessão e saldo, encaminha o pedido ao motor local, debita um crédito numa transação no primeiro trecho e salva o resultado. No modo aberto, envia até oito mensagens anteriores da mesma conversa.
- `prisma/schema.prisma`: usuários, chats e mensagens em SQLite.
- `../aethercore`: orquestrador Architect → Builder → QA, memória SQLite e vetorial, ferramentas de arquivos, Docker, Playwright e pesquisa SearXNG opcional. Veja o README dessa pasta para comandos e limites.

O token do motor e o segredo da sessão ficam em `.env`, ignorado pelo Git. O endpoint do motor aceita apenas chamadas autenticadas com o token local. O Next.js também escuta somente em `127.0.0.1`.

O modo aberto usa [Qwen3.5 4B](https://huggingface.co/Qwen/Qwen3.5-4B), a [conversão GGUF Q4_K_M e o projetor visual do ggml-org](https://huggingface.co/ggml-org/Qwen3.5-4B-GGUF/tree/main) e [llama.cpp](https://github.com/ggml-org/llama.cpp/releases). Ele **não é o modelo próprio da NEXUS**. Para voltar ao modo exclusivo de pesos próprios, configure `NEXUS_ENABLE_OPEN_MODEL="0"` no `.env` e reinicie.

## Verificação

```powershell
npm run lint
npm run build
npm run test
npm run test:real
py -3.12 -m unittest native_engine.test_code_analysis native_engine.test_open_model native_engine.test_model_policy -v
```

O teste HTTP usa um motor local simulado para conferir cadastro, login, proteção das rotas, histórico paginado, streaming, cobrança no primeiro trecho, concorrência e administração. Com os serviços iniciados, `test:real` cria uma base isolada, testa os três recursos do chat, verifica créditos e histórico e apaga a base de teste. Em 19/12/2026, build, lint, teste HTTP e teste real passaram no modo misto. O teste visual local reconheceu uma imagem vermelha; o Playwright capturou a tela de login com HTTP 200 e console sem erros. Os 11 testes determinísticos do runtime de agentes passaram. O primeiro plano estruturado na GPU levou 71,7 s após carregar o modelo; a repetição levou 2,9 s. O primeiro pedido pode, portanto, esperar pela preparação do CUDA. A tela Equipe de agentes verifica o sandbox e só habilita tarefas quando ele está pronto. A execução real do container ainda depende do serviço Docker Desktop, que nesta máquina não inicia enquanto a virtualização estiver desativada no firmware.

## Limitações e próximo avanço de qualidade

O modelo próprio tem contexto de 128 tokens e cerca de 5,8 milhões de parâmetros. Um ajuste anterior com 21 conceitos autorais de Python acertou apenas 7 de 21 perguntas inéditas numa checagem simples e falhou na revisão das respostas; não foi promovido. Ensaios adicionais com dados em português baixaram a perda de validação, mas as saídas inéditas continuaram incoerentes. A análise estática resolve apenas diagnósticos delimitados; ela não escreve código novo.

O próximo experimento justificável é reunir diálogos e exemplos de código em português escritos/revisados para a NEXUS ou com licença compatível, separar treino/validação/teste por documento e avaliar um modelo próprio com contexto maior em perguntas inéditas. A arquitetura pode seguir ideias publicadas; **os pesos e o tokenizador devem ser treinados por nós**. Nenhum checkpoint deve substituir este sem ganhos observáveis em correção, clareza e capacidade de reconhecer limites. Treinos longos precisam antes de orçamento de tempo, VRAM e temperatura da GPU.
