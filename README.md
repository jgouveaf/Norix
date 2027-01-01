[Norix 2.0 experimental — memória de conversa, testes e colaboração](mini_llm_scratch/ETAPA-3-1.md) · [260 diálogos sintéticos](mini_llm_scratch/RESULTADOS-231.md)

# Norix 1.9

[Abrir o app](http://127.0.0.1:3000/app) · [Comparação dos 200 casos](nexusai-web/AVALIACAO-1.9.md)

Escolha Norix 1.9 em uma conversa nova. Experimente “Um conto sobre a lua e a chave”. O motor preserva os recursos locais da 1.8. Quando eles não atendem, regras reconhecem alguns pedidos curtos, extraem temas, nomes ou dias e encaminham ao Transformer próprio. O gerador roda em CPU, com uma amostra inicial reproduzível nos textos criativos. O sistema pode recusar pedidos fora do escopo ou resultados inconsistentes. Não usa Qwen nessa versão.

### Treino local

MiniGPT iniciado do zero com 805.728 parâmetros, 3 camadas, 4 cabeças e contexto de 96 tokens. Reutiliza o BPE de 2.400 unidades da 1.8. O pré-treino usou 770 trechos de Machado de Assis e reservou 40 para validação. O BPE já conhecia o livro inteiro. O ajuste usa 11.602 pares sintéticos e 846 de validação, com perda apenas na resposta e no marcador de fim. Pares de temas, pessoas e dias dos testes foram reservados.

Em mini_llm_scratch/outputs/lab190 ficam natural.pt (passo 450, perda de validação 4,9285), best.pt (passo 1.350 de 1.500, 0,07483) e config.json com as medições e hashes. As perdas das duas fases medem tarefas diferentes. Os dois loops somaram cerca de 55 s em CUDA com pico de 103 MB de tensores alocados pelo PyTorch. Os artefatos ficam no disco local, fora do Git.

### Comandos no PowerShell a partir da raiz

Com os ambientes e artefatos da 1.8 presentes, execute os testes e inicie o app.

~~~powershell
Set-Location nexusai-web
$python = '..\mini_llm_scratch\.venv\Scripts\python.exe'
& $python -X utf8 -m unittest discover -s native_engine
& $python -X utf8 scripts/offline190.py
& $python -X utf8 scripts/report190.py
.\start.ps1 -SomenteNorix
~~~

Para reproduzir o treino em uma cópia com outputs/lab180 e outputs/pg54829.txt, sem outputs/lab190, use o ambiente CUDA desta máquina. O piloto não grava pesos. O treino completo recusa sobrescrever o diretório existente.

~~~powershell
Set-Location mini_llm_scratch
$gpu = 'D:\NEXUS-runtime\image-venv\Scripts\python.exe'
& $gpu -X utf8 -m src.lab190 pilot
& $gpu -X utf8 -m src.lab190
~~~

Passaram 62 testes do motor. A comparação HTTP registrou 83/200 conclusões na 1.8 e 106/200 na 1.9. Os 150 casos antigos ficaram iguais. Houve 13 textos criativos com combinações novas e 10 respostas curtas de compreensão já vistas no ajuste. Ainda há 94 casos incompletos. A avaliação orientou correções de geração e filtragem. A próxima medição precisa de conversas novas mantidas fora do desenvolvimento.

## Histórico da Norix 1.8

[Aplicativo local](http://127.0.0.1:3000/app) · [150 casos lado a lado](nexusai-web/AVALIACAO-1.8.md) · [50 conversas informais](nexusai-web/scripts/informal180.txt)

Abra uma conversa nova e selecione Norix 1.8. Experimente “Mano, cadê meu celular, acho q ficou no busão”. O servidor impede o uso do Qwen nessa versão. As versões anteriores permanecem disponíveis.

### Treinamento e origem dos dados

O vocabulário e as fusões BPE foram aprendidos localmente com a biblioteca tokenizers, sem importar um tokenizador pronto. A fonte natural foi [Memorias Posthumas de Braz Cubas, Machado de Assis, edição de 1881](https://www.gutenberg.org/ebooks/54829). Usamos 810 blocos distintos, 350.448 caracteres, entre os marcadores Gutenberg. SHA-256 do arquivo recebido 5dca51f1ad0917e39acfa42fb9c08184aa443f674d71d632d18d2ba854958bf9. A linguagem é histórica. Não há coleta de conversas de usuários.

A rede adicional de intenções tem 13 classes. A entrada usa BPE de 2.400 unidades, com alfabeto integral de bytes e limite de 48 unidades na classificação. A rede recebe texto normalizado. A reconstrução exata do BPE foi medida no texto original. O corpus literário alimenta o tokenizador. O classificador foi treinado em 8.952 exemplos sintéticos informais com 800 de validação, oito épocas em CPU. A validação teve 800 acertos em exemplos de moldes semelhantes e não mede generalização livre. A saída combina expansão de gírias, regras, recuperação de contexto e as redes geradoras anteriores. Os Transformers anteriores mantêm seus vocabulários. Não houve treino de escrita livre com o livro.

Os 100 casos anteriores mantiveram 43 respostas adequadas. Nos 50 adicionais, a revisão manual obteve 14 na 1.7 e 38 na primeira rodada da 1.8. Após corrigir abreviações de tempo e impedir que pedidos de tradução fossem interpretados como desabafos, foram 40. Os dez casos restantes ficaram sem resposta. O conjunto foi visto durante o desenvolvimento. Não generalizar o ganho para conversas irrestritas.

### Instalação sobre a 1.7 no Windows

Com o app parado, na raiz do repositório, preserve todos os checkpoints. O script recusa sobrescrever lab180. O livro é necessário apenas para refazer o treino. O app funciona offline com os arquivos gerados. A pasta outputs fica fora do Git.

~~~powershell
Set-Location mini_llm_scratch
.\.venv\Scripts\python.exe -m pip install tokenizers==0.22.2
if (!(Test-Path outputs/lab180)) {
    if (!(Test-Path outputs/pg54829.txt)) { curl.exe -fL https://www.gutenberg.org/cache/epub/54829/pg54829.txt -o outputs/pg54829.txt }
    .\.venv\Scripts\python.exe -X utf8 -m src.lab180 8
}
Set-Location ../nexusai-web
npm.cmd run build
.\start.ps1 -SomenteNorix
~~~

### Repetir testes em nexusai-web

O teste HTTP usa servidor isolado e bloqueia o gerador aberto. report180.py documenta as notas manuais desta rodada e compara com v180-first.json. Revise as notas se mudar as respostas. npm test usa banco isolado e motor simulado.

~~~powershell
..\mini_llm_scratch\.venv\Scripts\python.exe -X utf8 scripts/offline180.py
..\mini_llm_scratch\.venv\Scripts\python.exe -X utf8 scripts/report180.py
..\mini_llm_scratch\.venv\Scripts\python.exe -X utf8 -m unittest discover -s native_engine
npm.cmd test
npm.cmd run lint
~~~

## Histórico da Norix 1.7

[Aplicativo local](http://127.0.0.1:3000/app) · [Resultados lado a lado](nexusai-web/AVALIACAO-1.7.md) · [Respostas neurais brutas](nexusai-web/scripts/raw170.json)

Abra uma nova conversa. Experimente “Acho que deixei o telefone no parque” ou “Pode convidar Marina para a oficina de quinta?”. A 1.7 preserva os recursos da 1.6 e usa um MiniGPT adicional para reformulações sobre compromissos, objetos perdidos, convites e agradecimentos. Os convites são rascunhos. A rede gera o texto e uma verificação local pode rejeitá-lo. Em emoções sem data, o código pode reorganizar a entrada. Os perfis 1.6 e 1.7 bloqueiam Qwen no servidor.

Treino próprio em CPU, 141.952 parâmetros, 40 tokens de contexto e 303 entradas lexicais no novo vocabulário contra 267 na rede anterior, excluídos quatro IDs reservados. O número de tokens não mede compreensão. Foram 41.792 pares sintéticos de treino e 2.379 de validação, divididos por resposta. Melhor perda de validação 0,00054 no passo 1.200. Tempo do laço de treino de 189,5 s. As 2.367 entradas reservadas usam moldes conhecidos. O gabarito anterior e as 24 perguntas adicionais foram excluídos por texto normalizado. A bateria local passou de 40 para 43 respostas adequadas em 100 após uma correção de roteamento. Criatividade e programação continuam sem cobertura nessa bateria.

### Instalar sobre a 1.6

Com o servidor parado, na raiz do projeto, preserve as pastas de pesos anteriores. O treino só cria outputs/lab170 se ausente. O checkpoint e o vocabulário ficam fora do Git.

~~~powershell
Set-Location mini_llm_scratch
if (!(Test-Path outputs/lab170)) { .\.venv\Scripts\python.exe -X utf8 -m src.lab170 1200 }
Set-Location ../nexusai-web
npm.cmd run build
.\start.ps1 -SomenteNorix
~~~

### Verificação

Em outro terminal na pasta nexusai-web, execute os comandos abaixo. O relatório contém a revisão manual desta rodada. Revise as notas se mudar o modelo. O teste offline bloqueia inclusive chamadas ao gerador externo. O teste web usa banco separado e motor simulado.

~~~powershell
..\mini_llm_scratch\.venv\Scripts\python.exe -X utf8 scripts/offline170.py
..\mini_llm_scratch\.venv\Scripts\python.exe -X utf8 scripts/eval170.py
python -X utf8 scripts/report170.py
..\mini_llm_scratch\.venv\Scripts\python.exe -X utf8 -m unittest discover -s native_engine
npm.cmd test
npm.cmd run lint
~~~

## Histórico da Norix 1.6

[Aplicativo local](http://127.0.0.1:3000/app) · [Comparação dos 100 casos](nexusai-web/AVALIACAO-1.6.md) · [Saídas reservadas](nexusai-web/scripts/heldout160.json)

Em uma conversa nova selecione Norix 1.6. Experimente “Estou ansioso com a entrevista de amanhã”, “Perdi a mochila na escola” ou “Convide Ana para a reunião de sexta”. É um perfil experimental de texto com escopo restrito. O servidor bloqueia a chamada ao Qwen mesmo que o modelo esteja habilitado para versões anteriores. A 1.5 permanece disponível. Use o início normal e a versão anterior para recursos como anexos, pesquisa, imagens e escrita livre.

### Instalação sobre a 1.5 no Windows

Com o servidor parado, execute na raiz do projeto. O treino usa o ambiente existente, grava os pesos e o vocabulário fora do Git em mini_llm_scratch/outputs/lab160 e recusa sobrescrita. Preserve os checkpoints das versões anteriores. O parâmetro SomenteNorix desativa o modelo aberto e os agentes dependentes dele nesta execução, sem editar o .env. O comando sem o parâmetro continua respeitando a configuração anterior.

~~~powershell
Set-Location mini_llm_scratch
if (!(Test-Path outputs/lab160)) { .\.venv\Scripts\python.exe -X utf8 -m src.lab160 1200 }
Set-Location ../nexusai-web
npm.cmd run build
.\start.ps1 -SomenteNorix
~~~

### O que foi medido

O MiniGPT causal adicional de 136.832 parâmetros foi inicializado do zero, com vocabulário de palavras e pontuação, contexto de 32 tokens e perda apenas na saída. A CPU levou 100,22 segundos no laço de 1.200 passos. A perda de validação chegou a 0,00042 no passo 1.200. O roteador reconhece estruturas limitadas, filtra entidades e pontuação e pode recusar a resposta. A geração token a token usa os pesos locais. As respostas de convites são rascunhos e não enviam mensagens.

O corpus sintético foi dividido por situação antes de criar paráfrases. Foram 7.376 pares de treino, 904 de validação e 904 de teste. A rede acertou exatamente os 904 pares reservados de três famílias, equivalentes a 183 frases distintas ausentes do treino. Todas seguem estruturas conhecidas. Os exemplos sociais curtos só têm respostas conhecidas no treino. Em dez reformulações livres do script eval160.py, cinco saídas foram adequadas por revisão manual (1, 3, 5, 6 e 7). A rede trocou um telefone por uma caneta e confundiu preocupação com comemoração. Essa sondagem ignora o roteador e não mede a experiência do app.

Nos mesmos 100 casos da bateria anterior, as duas versões rodaram sem Qwen. A 1.5 completou 35 e a 1.6 completou 40. As cinco novas respostas eram frases vistas no treino. O objetivo de escrever livremente ainda está em aberto. A prioridade seguinte é validar paráfrases em dados independentes, incluindo mudanças de sentido, antes de ampliar o roteamento.

Para repetir na pasta nexusai-web, use os comandos abaixo. O relatório registra a revisão manual desta execução. Reavalie os textos antes de reaproveitar as notas se mudar os pesos ou o corpus.

~~~powershell
..\mini_llm_scratch\.venv\Scripts\python.exe -X utf8 scripts/eval160.py
..\mini_llm_scratch\.venv\Scripts\python.exe -X utf8 scripts/offline160.py
python -X utf8 scripts/report160.py
..\mini_llm_scratch\.venv\Scripts\python.exe -X utf8 -m unittest discover -s native_engine
npm.cmd test
npm.cmd run lint
~~~

Passaram 48 testes Python, build, lint e integração web com motor simulado. Conferidos separadamente o acesso HTTP ao app e a geração no motor real reiniciado sem Qwen. Sem teste manual autenticado no navegador.

## Histórico da Norix 1.5

Abra [o app](http://127.0.0.1:3000/app) e crie uma conversa na 1.5. A 1.4 continua no seletor. Experimente “Inverta a palavra exemplo” ou “Qual o maior entre 42 e 67?”. O chat simples usa um MiniGPT causal treinado do zero, 107.520 parâmetros, duas camadas, contexto de 36 caracteres. Um verificador independente compara cada saída com o resultado exato. A interface identifica quando a previsão passou ou quando a lógica precisou corrigir. As demais tarefas continuam na rota anterior. A escrita livre ainda depende do Qwen.

### Evidência e limites

[Comparação de 100 casos](nexusai-web/AVALIACAO-1.5.md) · [Saídas brutas dos pesos](nexusai-web/scripts/raw150.json). Com o Qwen bloqueado, 20 casos completos na 1.4 e 35 na 1.5. Dos quinze novos, nove respostas passaram na verificação e seis exigiram correção. A opção Original da 1.4, fora do chat híbrido, acertou 0/15 no formato de resposta exata. Ela é um completador BPE treinado com outro objetivo. O teste direto usa decodificação gulosa, pergunta seguida de sinal de igual e até dez tokens BPE ou nove caracteres novos. Os demais 85 registros são diagnósticos fora de domínio, com o contexto neural curto truncado. Não comparar perdas entre tokenizadores.

O treino usou 6.000 pares sintéticos em três moldes fixos, 300 de validação e 300 de teste com entradas distintas. Não contém conversas nem material do Qwen. O vocabulário vem do treino. As divisões excluem os enunciados da bateria. Melhor perda de validação 0,11211 no passo 600 de 1.000 em 133,25 s de treino CPU. Teste bruto em processo novo com 100/100 inversões, 54/100 máximos e 56/100 mínimos. Os exemplos têm sete letras ASCII minúsculas ou dois números inteiros positivos de dois dígitos. A habilidade de comparar ainda é fraca. Não há evidência de fluência ou de transferência para estruturas diferentes.

### Reprodução com os ambientes da 1.4 no Windows

Na raiz do projeto, com o app parado, use os comandos abaixo. Mantenha cases150.txt congelado. O treino cria uma nova pasta e recusa sobrescrita. Os pesos ficam em mini_llm_scratch/outputs/lab150 fora do Git.

~~~powershell
Set-Location mini_llm_scratch
if (!(Test-Path outputs/lab150)) { .\.venv\Scripts\python.exe -m src.lab150 1000 }
Set-Location ../nexusai-web
npm.cmd run build
.\start.ps1
~~~

Em outro PowerShell na pasta nexusai-web, execute a avaliação direta com o Python do motor que possui torch e tokenizers. A rodada offline usa um servidor temporário, bloqueia a chamada ao Qwen e para cada conversa na primeira recusa. score150.py registra somente as notas manuais da primeira rodada. Novas rodadas precisam de nova correção.

~~~powershell
& 'D:\NEXUS-runtime\image-venv\Scripts\python.exe' -X utf8 scripts/audit150.py
..\mini_llm_scratch\.venv\Scripts\python.exe -X utf8 scripts/offline150.py
..\mini_llm_scratch\.venv\Scripts\python.exe -X utf8 -m unittest discover -s native_engine
npm.cmd test
npm.cmd run lint
$env:EVAL_RUN = Get-Date -Format yyyyMMddHHmmss
node --env-file=.env scripts/run150.mjs nexus-1.4
node --env-file=.env scripts/run150.mjs nexus-1.5
~~~

## Histórico da Norix 1.4

Acesse [o app](http://127.0.0.1:3000/app) e abra um novo chat. O seletor mantém a 1.3 e os IDs internos nexus para preservar conversas. A 1.4 usa um classificador próprio para sinais sociais, com verificações de contexto e frases curtas. Preferências, animais, cidade e metas usam extração local no diálogo recente. Não há nova gravação automática em memória permanente. Há regras para pedidos incompletos e cálculos com inteiros. O Qwen local continua responsável pela escrita livre e criatividade. As versões antigas mantêm suas instruções originais.

[100 casos lado a lado](nexusai-web/AVALIACAO-1.4.md) · [Critérios](nexusai-web/scripts/norix100.txt). 76 para 83 aprovações, 1 para 34 casos inteiros sem Qwen e 8 para 61 turnos próprios de 129. Criatividade ficou em 8/20 com Qwen em ambos. São casos sintéticos conhecidos durante a implementação. O resultado inclui regras e respostas sociais pré-escritas. Não demonstra fluência dos pesos próprios. Próxima avaliação sugerida com pedidos inéditos e versões ocultas.

### Execução no Windows

Partindo da 1.3 instalada, use o ambiente de treino na pasta mini_llm_scratch. Execute o treino apenas se outputs/lab140 ainda não existir. O script preserva checkpoints existentes. Foram 244 amostras expandidas, cinco de validação, oito acertos em dez testes internos. O motor lê inference.json exportado do melhor checkpoint por perda de validação.

~~~powershell
Set-Location mini_llm_scratch
if (!(Test-Path outputs/lab140)) { .\.venv\Scripts\python.exe -m src.lab140 }
Set-Location ../nexusai-web
npm.cmd run build
.\start.ps1
~~~

Em outro terminal na pasta nexusai-web, com o app iniciado, use os comandos abaixo. Os JSONL da primeira execução são preservados. Para uma nova rodada, use outro prefixo conforme o exemplo. O script retoma arquivos parciais. Reavalie as respostas manualmente, pois score140.py documenta apenas as notas originais.

~~~powershell
..\mini_llm_scratch\.venv\Scripts\python.exe -X utf8 -m unittest discover -s native_engine
..\mini_llm_scratch\.venv\Scripts\python.exe -X utf8 scripts/verify_native140.py
npm.cmd run lint
npm.cmd run typecheck
npm.cmd test
$env:EVAL_RUN = Get-Date -Format yyyyMMddHHmmss
node --env-file=.env scripts/norix100.mjs nexus-1.3
node --env-file=.env scripts/norix100.mjs nexus-1.4
~~~

O teste de isolamento bloqueia o Qwen e compara as respostas próprias com os registros, normalizando apenas a grafia de Mediana. Em diálogos mistos ele fornece o contexto registrado. O teste web usa banco separado e motor simulado.

## Histórico da Noryzi 1.3

## Avaliações de trabalho

No [chat](http://127.0.0.1:3000/app), abra o menu e entre em [Avaliações](http://127.0.0.1:3000/avaliacoes). Selecione Funcionou, Em ajuste ou Errou abaixo de uma resposta de texto. No painel, filtre por status e registre o resultado esperado. O gabarito de 28 conversas sintéticas é uma referência histórica da versão 1.3 e não mede o desempenho sobre documentos da empresa. As avaliações são privadas por conta e saem do banco ativo junto com a conversa. Backups anteriores podem preservar os registros.

Para novas perguntas com anexo, a resposta exibe o nome e a parte do arquivo enviado. O sistema pede uma referência mais precisa quando disponível. A identificação da parte não comprova que a afirmação está correta. Verifique conteúdo, citação, formato e tom antes de aprovar. A aprovação de uma resposta nova com anexo sem a referência esperada passa para Em ajuste. Mensagens antigas podem não ter vínculo com a pergunta.

Para corrigir falhas, revise primeiro o documento de origem e envie o trecho atualizado. Depois refine a instrução com exemplos, separe fluxos quando necessário e repita as mesmas perguntas com o critério registrado. A comparação de casos de trabalho é manual. Este painel não indexa uma base corporativa, não compartilha dados entre usuários e não treina a IA com votos.

Para instalar em outra cópia, com o servidor parado, faça backup e rode na pasta nexusai-web.

~~~powershell
node node_modules/prisma/build/index.js migrate deploy
node node_modules/prisma/build/index.js generate
npm.cmd run build
.\start.ps1
~~~

Para testar o painel em outro terminal na mesma pasta, use um banco temporário criado pelo próprio teste.

~~~powershell
npm.cmd test
$env:NEXUS_HUD="1"
$env:NORYZI_EVAL="1"
py -3.12 -X utf8 scripts/check_dialogue.py
~~~

Abra [o chat](http://127.0.0.1:3000/app) e inicie uma conversa nova. Experimente “Meu projeto se chama Brisa”, “Agora ele se chama Horizonte” e “qual o nome do meu porjeto msm?”. Trocar de assunto limita o uso dos turnos anteriores no diálogo comum. O histórico e a memória persistente continuam salvos. O contexto próprio considera até 16 mensagens de usuário com até 280 caracteres cada.

[Comparação lado a lado](nexusai-web/AVALIACAO-1.3.md). Um classificador próprio identifica intenções em português. Regras conferem se a frase corresponde à ação, tratam abreviações e reconstroem nomes e correções por conversa. O texto original permanece intacto. A 1.3 ainda usa Qwen local para pedidos abertos. Nenhuma alteração de pesos do Qwen.

O checkpoint de intenção fica em mini_llm_scratch/outputs/lab130, fora do Git. Com as dependências e os laboratórios anteriores instalados, treine apenas em uma instalação sem essa pasta. O treino exporta inference.json. Para regenerar somente esse arquivo a partir dos pesos existentes, use export em vez de train.

~~~powershell
cd mini_llm_scratch
.\.venv\Scripts\python.exe -X utf8 -m src.lab130 train
.\.venv\Scripts\python.exe -X utf8 -m src.lab130 evaluate
cd ..\nexusai-web
npm.cmd run build
.\start.ps1
~~~

## Noryzi 1.2

Abra [o chat](http://127.0.0.1:3000/app), escolha **Noryzi 1.2** em uma conversa nova e experimente “Pesquise sobre Santos Dumont”, “Últimas notícias sobre tecnologia” ou “Quais são as notícias de hoje?”. A pesquisa também pode ser ativada com /web seguido do assunto ou pelo botão **Pesquisar na web**.

O aviso acima da caixa de mensagem mostra o assunto e os serviços antes do envio. Clique novamente no botão para cancelar. A pesquisa vale para aquele envio. Não inclua informações pessoais. Somente a consulta atual é usada na pesquisa externa. A detecção de pedidos locais é heurística e não garante que todo dado sensível será identificado. Anexos, revisão e imagens ficam fora da busca automática.

- A pesquisa geral consulta a Wikipédia, o Wikinotícias e a MDN em português. O Qwen local prepara a resposta a partir dos trechos lidos. Confira as afirmações nos links. A busca é limitada a essas fontes e não abre URLs arbitrárias.
- As notícias usam o RSS do Google Notícias Brasil e mostram até cinco manchetes dos últimos sete dias, ou do dia atual no horário de Brasília quando solicitado. A lista mostra veículo, data e link. Não há leitura da matéria completa nem geração pelo Qwen nessa etapa.
- A conexão é necessária para essas pesquisas. Se não houver fontes, a interface apresenta um erro e preserva o texto para nova tentativa.

Testes executados na pasta nexusai-web com o servidor iniciado e os modelos locais instalados. O Chromium usa uma conta e um banco temporários. A suíte confirmou o aviso, o cancelamento antes do envio, resultados com links nos dois modos e o retorno ao modo local.

~~~powershell
npm.cmd run build
npm.cmd run lint
npm.cmd test
node --import tsx scripts/check-web.ts
..\mini_llm_scratch\.venv\Scripts\python.exe -X utf8 -m unittest discover -s native_engine -p "test_*.py"
$env:NEXUS_HUD="1"
$env:NORYZI_WEB="1"
py -3.12 -X utf8 scripts/check_dialogue.py
~~~

## Noryzi 1.1

Para reduzir a espera após pausas, o Qwen habilitado permanece carregado enquanto o servidor estiver em execução. Neste computador isso reserva cerca de 3 GB de VRAM mesmo sem mensagens. Fechar a aba mantém o servidor ativo. Para voltar ao repouso após uma hora, execute `$env:NEXUS_IDLE_SECONDS=3600` no PowerShell antes de iniciar. Use `-1` para manter o modelo pronto. A primeira inicialização e a espera pela GPU durante uma imagem continuam possíveis.

Para reproduzir o teste, inicie o servidor com `$env:NEXUS_IDLE_SECONDS=30`. Em outro terminal na pasta nexusai-web execute `node --env-file=.env scripts/latency.mjs nexus-1.1 --idle`. O teste envia a mesma pergunta antes e depois de 40 segundos sem solicitações. Reinicie com `$env:NEXUS_IDLE_SECONDS=-1` e repita.

No [app local](http://127.0.0.1:3000/app), abra uma conversa nova em **Noryzi 1.1**. Conversas anteriores preservam o perfil. Experimente em sequência.

1. Saí às 23:40 e levei 35 minutos.
2. Na verdade, levei 50 minutos.
3. Como você chegou nisso?
4. E se sair às 00:10?

A resposta passa de 00:15 do dia seguinte para 00:30. A explicação refaz o cálculo com a duração corrigida. O último pedido muda a saída e conserva os 50 minutos, resultando em 01:00.

Um classificador local identifica a intenção em português. Regras verificam os dados, calculam os tempos em minutos e montam a explicação. Se a tarefa informa o início e o trabalho realizado, somamos a pausa ao tempo total. Com entrada e saída conhecidas, descontamos a pausa. Um horário final anterior ao inicial indica o dia seguinte. Horários iguais pedem esclarecimento. O contexto de correções usa até oito pedidos contíguos com até 280 caracteres cada. Sem fusos, datas, agenda ou alertas. Perguntas abertas e frases fora da cobertura ainda podem usar Qwen.

### Treino e execução

O treino local em CPU usou 180 exemplos expandidos, 5 de validação e 10 de teste. Melhor época 50, perda de validação 0,00253. Acertou as 10 intenções reservadas, amostra pequena. O arquivo de inferência combina a camada linear com os vetores de palavras antes da execução. As 195 entradas produziram a mesma classe que o PyTorch, com probabilidades conferidas a cinco casas decimais. Os cálculos de horário podem ser atendidos enquanto o PyTorch inicia.

Na raiz, com as dependências e os laboratórios da 1.0 instalados, treine somente se a pasta de saída lab110 ainda não existir. Para recriar apenas o arquivo de inferência a partir do checkpoint, substitua train por export. Os pesos permanecem locais e fora do Git.

~~~powershell
cd mini_llm_scratch
.\.venv\Scripts\python.exe -X utf8 -m src.lab110 train
.\.venv\Scripts\python.exe -X utf8 -m src.lab110 evaluate
cd ..\nexusai-web
npm.cmd run build
.\start.ps1
~~~

Em outro terminal na pasta nexusai-web, com o motor geral ativado, compare as versões.

~~~powershell
node --env-file=.env scripts/latency.mjs nexus-1.1 --clock
node --env-file=.env scripts/latency.mjs nexus-1.0 --clock
~~~

| Pedido | 1.0 até o fim | 1.1 até o fim |
| --- | ---: | ---: |
| Chegada após a meia-noite | 2309 ms | 73 ms |
| Duração noturna | 4664 ms | 9 ms |
| Cálculo da saída | 1305 ms | 9 ms |
| Trabalho e pausa | 2754 ms | 11 ms |
| Saudação | 8 ms | 19 ms |
| Porcentagem | 4 ms | 8 ms |
| Pergunta sobre neve | 983 ms | 1126 ms |

Uma rodada direta no motor local por versão, sem navegador nem banco. A 1.1 rodou primeiro após a pré-carga, o que pode favorecer seu prefixo no cache do Qwen. As respostas locais costumam ser mais curtas. As duas versões acertaram os quatro horários. A cobertura própria foi de 2/7 para 6/7 nesta seleção dirigida, sem evidência de ganho geral nas demais perguntas.

Build, lint, 33 testes Python, suíte web, 27 pedidos de roteamento e Chromium com diálogo, arquivo Python, porcentagens, horários e imagens passaram. Com a fila da GPU, o cálculo respondeu em 0,14 s, o chat geral aguardou e respondeu em 51,11 s e o segundo PNG levou 3,78 s. As medições variam com a carga. Os comandos de teste da seção 1.0 continuam válidos.

O teste com modelo real (npm.cmd run test:real) detectou uma falha no alerta sobre Copy-Item e -Force. Corrigida a detecção para a resposta completa, o teste de regressão (node --import tsx scripts/check-review098.ts) e a suíte real passaram. O aviso é preventivo, pode aparecer quando os termos são mencionados separadamente e não torna seguro executar código sugerido. O gerador experimental antigo ainda produziu informação histórica falsa.

## Noryzi 1.0

Noryzi é o novo nome da Nivulora. Conversas e identificadores antigos continuam válidos. O chat geral e a renderização compartilham uma trava por usuário do Windows no arquivo `~/.noryzi-gpu.lock`. O sistema operacional libera a trava ao encerrar o processo. A espera máxima pela trava é de 150 s no chat geral e 100 s no renderizador. O processamento próprio em CPU continua disponível.

Para repetir o teste simultâneo, na pasta `nexusai-web` com o motor ativo, execute `$env:NEXUS_TEST_QUEUE="1"` e depois `py -3.12 -X utf8 scripts/check_generation.py`. Em uma rodada, durante a geração de um PNG, a conta local terminou em 0,28 s e o chat geral respondeu com o nome correto em 46,84 s incluindo espera. A segunda imagem levou 10,28 s. O teste verificou o nome do download, conteúdo do PNG, histórico e isolamento.

Abra [o app](http://127.0.0.1:3000/app) e crie uma conversa com **Noryzi 1.0**. As conversas anteriores mantêm seu perfil. Experimente estas três mensagens em sequência.

1. Aplique 12,5% de desconto em 240
2. E se for 20%?
3. Agora em Python

A primeira resposta indica 210,00. A segunda usa a mesma base e chega a 192,00. O código deve chamar `calcular(240, 20)`. O contexto aceita correções consecutivas nos últimos oito pedidos contíguos. Um novo assunto interrompe essa sequência.

O novo classificador PyTorch foi treinado do zero em CPU com 152 exemplos expandidos, 6 de validação e 12 de teste. A época 3 teve a menor perda de validação (0,9425). Acertou 11/12 intenções reservadas. Confundiu “quero somar 2 e 7” com uma razão. O interpretador também exige um enunciado percentual completo, argumentos compatíveis e confiança mínima de 0,45. Cálculos e geração de funções usam regras locais, com Decimal e arredondamento para duas casas no texto. Use valores positivos ou zero e vírgula decimal, sem separador de milhar. A função Python gerada exemplifica a fórmula sem o arredondamento de exibição. O modelo geral continua necessário para perguntas abertas e formulações fora da cobertura.

## Reprodução no Windows

A partir da raiz, em ambiente já instalado, o treino é necessário apenas se faltar `mini_llm_scratch/outputs/lab100/best.pt`. Pesos de laboratório ficam locais, fora do Git. A pasta de saída deve estar ausente para treinar e o comando não sobrescreve checkpoints. Preserve também os laboratórios anteriores.

~~~powershell
cd mini_llm_scratch
.\.venv\Scripts\python.exe -X utf8 -m src.lab100 train
.\.venv\Scripts\python.exe -X utf8 -m src.lab100 evaluate
cd ..\nexusai-web
npm.cmd run build
.\start.ps1
~~~

Em outro terminal na pasta `nexusai-web`, com o motor geral habilitado para a comparação, use os comandos abaixo.

~~~powershell
node --env-file=.env scripts/latency.mjs nexus-0.9.9 --compare
node --env-file=.env scripts/latency.mjs nexus-1.0 --compare
..\mini_llm_scratch\.venv\Scripts\python.exe -X utf8 -m unittest discover -s native_engine -p "test_*.py"
npm.cmd run lint
npm.cmd test
node --import tsx scripts/check-image-request.ts
$env:NEXUS_HUD = "1"
py -3.12 -X utf8 scripts/check_dialogue.py
~~~

## Medição local da 1.0

O roteiro dirigido incluiu cinco porcentagens, uma saudação, uma soma e uma pergunta científica. O motor próprio respondeu 2/8 na 0.9.9 e 7/8 na 1.0. A amostra favorece a habilidade nova e não estima a proporção de uso geral. Nas cinco porcentagens, a mediana até o primeiro conteúdo passou de 408 ms para 10 ms e até o fim de 11.096 ms para 11 ms. As respostas locais são mais curtas. O tempo de uma resposta científica completa foi 5,53 s na 0.9.9 e 6,18 s na 1.0. Não há ganho geral demonstrado. Medições diretas do servidor, uma rodada por versão, limite de 512 tokens.

Quando habilitado, o motor geral recebe uma única saudação sintética de um token de saída em segundo plano na partida. Não grava conversa. O primeiro pedido geral após reiniciar começou em 3,57 s antes e em 0,63 s depois dessa mudança na 1.0. O trabalho foi antecipado e ainda pode haver espera se o usuário chegar antes da preparação. O chat em andamento dispensa a consulta ao catálogo a cada envio da 1.0. A autorização e a validação do perfil continuam no servidor.

## Verificações da 1.0

Passaram build, lint, 28 testes Python, suíte web, 26 casos de roteamento, conversa no Chromium com arquivo Python e correção de taxa seguida de código, e `npm.cmd run test:real` (inclui perfis antigos). O teste de política desativa o motor geral e verifica o resultado de 17% de 350 sem acesso ao Qwen.

Antes da trava de GPU, na execução simultânea com a suíte real a GPU chegou a 100% e o renderizador foi interrompido manualmente após a demora. Isoladamente, o primeiro PNG levou 56,89 s e o segundo 10,17 s. Download, histórico, isolamento e exclusão passaram. A concorrência pesada na mesma GPU continua sendo uma limitação.

## Histórico da Noryzi 0.9.9

Noryzi é o novo nome do aplicativo. Os identificadores `nexus-*`, variáveis `NEXUS_*`, diretórios, banco e checkpoints continuam compatíveis. Os registros históricos conservam o nome antigo.

O motor prepara o diálogo próprio em segundo plano. Na 0.9.9, o Qwen permanecia carregado por uma hora de inatividade, o que mantém cerca de 3 GB de VRAM em uso neste computador com CUDA. Depois do repouso ainda pode haver espera. Para restaurar os dez minutos anteriores, execute `$env:NEXUS_IDLE_SECONDS=600` antes de iniciar. Para medir, com o serviço ativo, execute `node --env-file=.env scripts/latency.mjs` em `nexusai-web`. As colunas mostram pergunta, motor, milissegundos até o primeiro conteúdo, milissegundos até o fim e início da resposta. A medição exclui navegador, autenticação e banco.

Abra [Noryzi HUD](http://127.0.0.1:3000/app) ou [o chat clássico](http://127.0.0.1:3000/). Selecione a 0.9.9 em uma conversa nova. O HUD ganhou núcleo animado, indicação da origem das respostas e três atalhos que preenchem a mensagem para você revisar antes de enviar.

1. Clique em **Resolver por etapas** e envie o exemplo. O total é 12.
2. Diga “Na verdade, calcule a média”. O resultado passa a 6. Para desfazer a última operação use “Volta um passo”.
3. Peça “Me manda isso em Python” para obter as funções transformar e resolver.

Para revisar, use **Revisar Python** e cole o código no bloco. Também pode usar **Anexar arquivo** com um módulo .py em UTF-8 de até 12 mil caracteres e escrever “Revise o código”. Use o chat comum sem pesquisa nem Planejar e revisar. O código enviado é salvo no histórico local. Cada um dos primeiros oito blocos Python de uma mensagem é analisado separadamente. Cada relatório tem limite de 3 mil caracteres. O verificador compara chamadas diretas com definições no mesmo módulo, aponta definições repetidas, instruções inalcançáveis e outros problemas estáticos. Não executa o programa. Pode perder chamadas dinâmicas, emitir alertas incorretos e não valida um projeto de vários arquivos.

A 0.9.9 usa pesos próprios e regras nos cálculos compatíveis. A revisão local usa a árvore sintática de Python. As perguntas gerais ainda podem usar Qwen local e as imagens usam SD-Turbo. Em uma instalação nova, prepare também lab099 seguindo o [guia do laboratório](mini_llm_scratch/README.md). Inicie o servidor e execute os testes da seção 0.9.8. Em nexusai-web use também npm.cmd run typecheck, npm.cmd run lint, npm.cmd test e npm.cmd run test:real. O último requer pesquisa web e o motor aberto.

O laboratório passou em 61 testes e o servidor em 25. No Chromium validamos 30 envios em uma conversa do painel, incluindo dois blocos e um anexo com erro na linha 512, além dos três atalhos, menu móvel e aviso simulado de falta de reconhecimento local. Áudio físico não foi testado. No chat clássico os PNGs do teste de regressão levaram 98,45 e 15,73 segundos. Download, reuso, isolamento e exclusão passaram. Não houve mudança de desempenho visual proposta nesta versão.

# NexusAI 0.9.8

Entre em [Nexus HUD](http://127.0.0.1:3000/app) ou use [o chat clássico](http://127.0.0.1:3000/). O painel verde e âmbar é a primeira versão web do app. As duas interfaces usam o mesmo login, histórico, versões e motor. Ao trocar de interface, reabra a conversa pelo menu. O manifesto web aponta para /app e o servidor local precisa estar rodando.

No HUD, Falar tenta ditar em português para o campo de texto. Revise antes de enviar. Ouvir lê até 2.500 caracteres da última resposta. Esses controles exigem reconhecimento local ou voz local pt-BR disponível no navegador. O Chromium de teste validou o aviso de indisponibilidade com a API desativada. Captura, reprodução física e instalação como aplicativo independente não foram validadas.

Teste “Na lista [12, 15, 18, 19], filtre múltiplos de 3 e ao menos 15”. Depois peça “Agora em Python”. O motor próprio confere os operadores nos limites, pode reconstruir uma condição e gera duas funções. A autocorreção se restringe a filtros numéricos. A Nexus ainda usa Qwen local para pedidos gerais e SD-Turbo para imagens. Consulte o [guia do laboratório](mini_llm_scratch/README.md) para treinar lab098 e os pesos anteriores em outra instalação.

Com as dependências e o banco da instalação existente, use PowerShell na raiz do projeto.

~~~powershell
cd nexusai-web
npm.cmd run build
.\start.ps1
~~~

Em outro terminal, na pasta nexusai-web, rode os comandos abaixo. Os testes de navegador usam bancos temporários e exigem Playwright e Chromium. O teste de imagem exige o ambiente local do SD-Turbo.

~~~powershell
..\mini_llm_scratch\.venv\Scripts\python.exe -X utf8 -m unittest discover -s native_engine -p "test_*.py"
$env:NEXUS_HUD="1"
py -3.12 -X utf8 scripts/check_dialogue.py
$env:NEXUS_TEST_SONIC="1"
$env:NEXUS_TEST_OUTPUT=Join-Path $env:TEMP "nexus098-final.png"
py -3.12 -X utf8 scripts/check_generation.py
node scripts/check-png098.mjs $env:NEXUS_TEST_OUTPUT
~~~

Passaram 19 testes do servidor, incluindo o caminho de lógica sem Qwen, e 25 interações no painel. Inspecionamos a interface em 1280 × 720 e 390 × 844. O teste de imagem no chat clássico levou 77,33 s e 8,25 s com reuso. Conferimos download, histórico, isolamento, exclusão e saldo zero. O renderizador usa compressão PNG nível 2. O servidor valida os pixels e guarda o PNG original. Na simulação isolada com Sharp e dez medições, a mediana caiu de 97 para 54 ms com pixels idênticos. Esse teste simula a codificação com Sharp em vez da biblioteca Pillow usada pelo renderizador e não mede a inferência na GPU.

Em Planejar e revisar, se a resposta mencionar Copy-Item seguido de -Force, a 0.9.8 acrescenta um alerta sobre sobrescrita. É uma checagem textual específica e pode alertar mesmo quando a resposta já faz a ressalva. Rode node --import tsx scripts/check-review098.ts e npm.cmd run test:real em nexusai-web para verificar a regra e a integração. O último teste usa o modelo aberto local e busca web.

# NexusAI 0.9.7

Abra http://127.0.0.1:3000 e selecione Nexus 0.9.7. Teste no mesmo chat.

1. “Tenho 300 reais, comprei 3 livros de 42,90 e 2 cadernos de 15, desconto de 10%, frete de 12, em 3 parcelas. Quanto sobra?”
2. “E se o frete for 8 reais?”
3. “Agora em Python”

O saldo passa de R$ 145,17 para R$ 149,17 na simulação. A função usa o frete simulado de 800 centavos. A Nexus combina pesos próprios, regras de interpretação, cálculo inteiro e montagem de Python. A prova em Chromium passou com 23 interações e o servidor respondeu à compra e ao pedido de código com Qwen desativado em teste separado. Pedidos gerais continuam podendo usar Qwen local. Veja [treino, avaliação e limitações](mini_llm_scratch/README.md). Em uma nova instalação, treine também lab097 antes de iniciar o app seguindo as instruções da 0.9.6.

### Imagens locais

O SD-Turbo continua instalado no disco D. A versão 0.9.7 ajusta o enquadramento de algumas descrições no estilo livre. Na GTX 1660 Ti com memória disponível, o renderizador compartilhado usa a atenção padrão do PyTorch. A configuração anterior continua disponível automaticamente com pouca memória ou em outras arquiteturas. Em nexusai-web, com o ambiente local já instalado, estes comandos reproduzem a medição e o teste do chat.

~~~powershell
& D:/NEXUS-runtime/image-venv/Scripts/python.exe -X utf8 -m native_engine.benchmark097
$env:NEXUS_TEST_SONIC = "1"
py -3.12 -X utf8 scripts/check_generation.py
Remove-Item Env:NEXUS_TEST_SONIC
~~~

Em duas rodadas com o farol, semente 9701, 512 × 512 e dois passos, o tempo de renderização após carregar os pesos foi de 7,83 / 7,58 / 7,17 / 6,75 s com atenção fatiada e 7,00 / 7,49 / 6,86 / 6,97 s com atenção padrão. A média caiu de 7,33 para 7,08 s. Houve uma medição mais lenta. O pico de alocação CUDA reportado pelo PyTorch foi de 778 MiB em ambos, excluindo RAM e outros processos. A amostra pequena não garante ganho em cada imagem. O primeiro carregamento pode levar minutos.

Para comparar visualmente os prompts do Sonic usando as sementes 9701 e 9702, acrescente --character ao comando de benchmark. Os PNGs ficam em %TEMP%. Inspecionamos versões com enquadramento forçado, descrição de roupas, estilo cartoon e nome curto. As três primeiras geraram erros de anatomia ou calçados nas amostras. A descrição curta preservou os dois braços e as duas pernas nas duas sementes testadas. Ela foi escolhida com base nessas imagens, portanto essa observação não mede generalização. O app continua usando sementes aleatórias. Quatro passos continuam opcionais quando o pedido inclui “alta qualidade”.

# NexusAI 0.9.6

Abra http://127.0.0.1:3000 e escolha Nexus 0.9.6 no chat. Experimente “Na lista [4, 2, 2, 7], pegue os pares, remova duplicados e some” e depois “Agora em Python”. Outro exemplo é “Qual é a média dos pares na lista [8, 2, 3]?”.

A Nexus classifica operações com pesos próprios e combina os resultados com regras de português e um gerador de funções Python. O chat calcula com um interpretador de operações permitidas e verifica a sintaxe da função sem executá-la. O servidor resolveu o exemplo em dois turnos com o Qwen desativado. Fora desse domínio ainda pode recorrer ao Qwen local, identificado na resposta. Para restringir o texto aos modelos próprios, configure NEXUS_ENABLE_OPEN_MODEL=0 antes de iniciar. A geração de imagens continua usando pesos de terceiros do SD-Turbo local.

Para imagens, escreva “Manda uma imagem horizontal em guache de um farol vermelho numa ilha rochosa ao pôr do sol”. Cenas com vocabulário simples têm tradução direta. Outras podem usar o modelo de texto local para a tradução. No Chromium, duas gerações de 640 × 384 levaram 137,72 s na partida e 14,44 s com o gerador carregado. A primeira imagem pode demorar. Conferimos o PNG, a persistência, o isolamento entre contas e a exclusão, inclusive com saldo zero.

Na instalação existente use os pesos em mini_llm_scratch/outputs. Em outra instalação siga o [guia do laboratório](mini_llm_scratch/README.md) para preparar lab094, lab095 e lab096. Os pesos ficam fora do Git. Com as dependências locais prontas, no PowerShell rode

~~~powershell
cd nexusai-web
npm.cmd run build
.\start.ps1
~~~

Em outro terminal, dentro de nexusai-web, estes comandos passaram na 0.9.6. Os testes de navegador precisam de Playwright com Chromium. O teste real completo também usa Qwen e pesquisa web.

~~~powershell
npm.cmd run lint
npm.cmd test
npm.cmd run test:real
node --import tsx scripts/check-worker.ts
node --import tsx scripts/check-image-request.ts
..\mini_llm_scratch\.venv\Scripts\python.exe -m unittest discover -s native_engine -p "test_*.py"
py -3.12 -X utf8 scripts/check_dialogue.py
py -3.12 -X utf8 scripts/check_generation.py
~~~

Foram 19 testes do motor, 20 interações no mesmo chat e 24 verificações de classificação entre texto e imagem. Os resultados de programação estão no guia do laboratório.

# NexusAI 0.9.5

A 0.9.5 usa a conversa normal. Na página http://127.0.0.1:3000 escolha Nexus 0.9.5 em Recurso NEXUS e experimente estas sequências.

- “Meu orçamento é de 300 reais” → “Gastei 80 com peças” → “Corrija peças para 95” → “E se eu gastar mais 50?” → “Qual o saldo?”. A simulação deixa o saldo real em R$ 205,00.
- “Meu projeto se chama Farol” → “O prazo é sexta” → “Renomeie o projeto para Aurora” → “Quando entrego?”.
- “Crie um programa em Python para notas” → “Agora para a turma inteira” → “Inclua testes”. Também há contagem de palavras e total de gastos por categoria, com ordenação e testes opcionais.

O contexto estruturado usa até 16 mensagens recentes do usuário de até 280 caracteres na mesma conversa, extraídas das últimas 32 mensagens. Não é um registro contábil. Uma nova declaração de orçamento reinicia os gastos. Use vírgula para centavos, sem separador de milhar. As regras podem não reconhecer uma alteração se você mudar a formulação. Confira os lançamentos com “Liste os gastos”. Para reiniciar o contexto estruturado, diga “Mudar de assunto”.

Os pesos próprios geram frases e blocos de código conhecidos. Regras identificam o pedido, recuperam dados e montam os blocos após conferir a estrutura Python. O app não executa o código. Pedidos não cobertos ainda podem usar Qwen local, indicado na resposta. Com NEXUS_ENABLE_OPEN_MODEL=0 as funções próprias continuam disponíveis com os dois checkpoints instalados.

Em outra instalação, reproduza os treinos 0.9.4 e 0.9.5 em mini_llm_scratch conforme o [guia do laboratório](mini_llm_scratch/README.md). Na pasta nexusai-web execute npm.cmd run build e depois .\start.ps1 no PowerShell. O teste scripts/check_dialogue.py usa Chromium, conta e banco temporários. Na rodada 0.9.5 foram 18 interações no mesmo chat, incluindo uma retomada de assunto, uma correção e um programa de três funções. A comparação entre versões está no guia do laboratório.

Passaram 24 testes do laboratório, 19 do motor, build, lint, npm test e a segunda execução de npm run test:real. Na primeira execução o Qwen omitiu o algoritmo solicitado na revisão de PowerShell. Após reforçar a instrução, o teste passou, embora a resposta ainda comentasse o rascunho. O teste não executa os comandos PowerShell propostos. A geração de imagens não foi reavaliada nesta versão.

## NexusAI 0.9.4

Abra http://127.0.0.1:3000 e use o chat normal. A 0.9.4 é a primeira opção quando disponível. A Escola antiga continua no catálogo para preservar conversas anteriores. O texto da resposta informa se veio da Nexus com processamento local ou do Qwen. Quando NEXUS_ENABLE_OPEN_MODEL=0, o chat 0.9.4 aparece se os arquivos próprios existirem e recusa pedidos fora do escopo. Pesquisa, revisão, imagem e anexos não passam pelo novo decodificador.

Experimente “Me chamo Rafa”, “18 + 7” seguido de “Não entendi”, “Preciso de uma função para calcular o dobro” seguido de “E o triplo?”. Para leitura, cole “Resuma:” e o texto ou termine um relato com uma pergunta. A Nexus seleciona até três frases por frequência de palavras ou uma frase com termos em comum com a pergunta. Usa até 12.000 caracteres na mensagem e pode consultar a última mensagem do usuário. Não há compreensão semântica geral. A conversa geral continua usando Qwen local quando necessário.

O chat tenta se reconectar ao perder o servidor. Se o envio falhar, preserva o rascunho na página aberta e consulta o histórico pelo identificador do pedido, sem repetir o envio automaticamente. Se a resposta estava em andamento, confira o histórico. O rascunho ainda não enviado não sobrevive a recarregar a página.

Em uma instalação nova treine o [laboratório 0.9.4](mini_llm_scratch/README.md) antes de iniciar. Em nexusai-web rode `npm.cmd run build`, depois `.\start.ps1`. Para testar com Chromium rode `py -3.12 -X utf8 scripts/check_dialogue.py` e `py -3.12 -X utf8 scripts/check_connection.py`. Use também os testes gerais da 0.9.2.

## NexusAI 0.9.3

Abra http://127.0.0.1:3000 e selecione **Recurso NEXUS → Nexus Escola 0.9.3 · própria**. Há também um atalho em uma conversa nova da 0.9.3. A Escola usa um classificador PyTorch treinado do zero em CPU, seguido por regras locais. Funciona sem Qwen e sem APIs. O chat geral permanece em Qwen3.5 4B. O Transformer experimental anterior permanece separado.

A Escola recebe uma pergunta por vez, com até 240 caracteres. Experimente “Qual o plural de livro?”, “Ana estudou na escola às 9h. Onde foi?”, “18 + 7” ou “len('casa')”. Aceita flexões de um vocabulário curto, extração de pessoa, local ou horário em uma frase, operações entre dois naturais com até seis dígitos e divisão exata, além de len, índice não negativo e upper em literais simples. Não executa programas. Pode errar ou recusar formulações fora desses padrões. O histórico é salvo, sem memória entre os exercícios.

Em outra instalação, siga o [treino do laboratório](mini_llm_scratch/README.md) antes de iniciar o app. Pesos e vocabulário ficam no computador e o seletor só oferece a Escola quando os arquivos estão presentes. Execute em nexusai-web os comandos da seção 0.9.2 e use `py -3.12 -X utf8 scripts/check_school.py` para o teste da Escola com Chromium.

## NexusAI 0.9.2

A primeira imagem abre o SD-Turbo. Cada geração concluída mantém o mesmo processo disponível por mais três minutos. Nesse intervalo ele ocupa memória e recebe apenas um pedido por vez. Ao ficar ocioso, o processo encerra e a próxima imagem volta a ter o custo de inicialização. A otimização do servidor vale para todas as versões com imagens. Não há nova porta ou mudança no banco. O modelo de texto do chat continua sendo Qwen3.5 4B local.

A comunicação usa pipes privados. O servidor rejeita outro pedido simultâneo, limita cada renderização a 300 segundos e descarta o processo em caso de falha ou cancelamento comunicado pelo cliente. O comando avulso de renderização continua disponível. O cabeçalho X-Nexus-Renderer indica cold ou warm.

No Chromium com a GTX 1660 Ti, a primeira cena levou 77,80 s e a segunda 10,61 s. Eram pedidos diferentes em português, ambos em guache, 640 × 384 e dois passos. A segunda resposta confirmou reutilização. É uma observação de dois pedidos, sem garantia de tempo. O teste conferiu PNGs distintos, download, reabertura do histórico, isolamento, saldo zero e exclusão. A expiração foi testada com um processo simulado e intervalo reduzido.

A partir de nexusai-web use `npm.cmd run build` e `.\start.ps1`. Para repetir os testes em outro PowerShell, com o servidor iniciado, execute na mesma pasta:

~~~powershell
npm.cmd run typecheck
npm.cmd run lint
node --import tsx scripts/check-worker.ts
node --import tsx scripts/check-image-request.ts
py -3.12 -m unittest discover -s native_engine -p "test_*.py"
py -3.12 -X utf8 scripts/check_generation.py
npm.cmd test
npm.cmd run test:real
~~~

No [laboratório próprio](mini_llm_scratch/README.md) a variante 0.9.2 acertou 15 de 144 perguntas novas de contagem. O ajuste segue experimental e não substituiu o chat.

## NexusAI 0.9.1

A 0.9.1 gera imagens diretamente na conversa com dois passos por padrão. Para pedir quatro passos, escreva “Crie uma imagem de um farol em alta qualidade”. A composição pode mudar e quatro passos não garantem maior qualidade. A 0.9 continua disponível com quatro passos por padrão.

Teste local na GTX 1660 Ti, com o servidor de texto desligado. O script mede o processo completo do SD-Turbo até o PNG, sem tradução ou navegador. Mesma cena em inglês, 640 × 384, semente 901. As quatro execuções em ordem alternada levaram 125,50 s (4), 98,07 s (2), 117,90 s (2) e 141,05 s (4). Médias de 133,28 e 107,99 s, redução de 19% nesta amostra pequena. A verificação de arquivo, dimensões e variação de tons não mede fidelidade à descrição.

Em nexusai-web, use `node --import tsx scripts/check-image-request.ts` para testar o reconhecimento e `D:/NEXUS-runtime/image-venv/Scripts/python.exe scripts/bench_image.py` para repetir a medição. O teste de navegador `py -3.12 -X utf8 scripts/check_generation.py` requer o servidor local ativo e mede também o tempo desde o envio até a resposta.

No Chromium, a 0.9.1 levou 135,05 s do envio à resposta para o pedido de farol em guache, com outros testes concorrentes no início. O PNG de 640 × 384 passou em download, reabertura, isolamento entre contas e exclusão. Não há comparação cronometrada entre versões no navegador. Passaram também build, lint, reconhecimento, 17 testes do motor, 7 do laboratório, npm test e npm run test:real.

O [laboratório 0.9.1](mini_llm_scratch/README.md) mantém os pesos próprios separados. Os resultados variaram conforme a frase e o chat continua usando o Qwen3.5 4B local.

## NexusAI 0.9

**Imagens no chat da 0.9** — Escreva “Crie uma imagem de um farol vermelho” ou “Desenhe um gato astronauta” e pressione Enter. O padrão é quadrado, com quatro passos e semente aleatória. Para orientar a composição, inclua termos como “horizontal”, “vertical”, “guache” ou “pixel art”. A imagem aparece no histórico com opção de baixar o PNG.

O reconhecimento usa regras locais para pedidos diretos em português de até 400 caracteres. Se a frase não for reconhecida, comece com “Crie uma imagem de”. Use o chat comum sem anexos, pesquisa ou revisão. A Nexus tenta traduzir a cena para inglês no computador antes de chamar o SD-Turbo. Se a tradução falhar, usa o texto original. A imagem não usa o contexto de mensagens anteriores. Para testar o reconhecimento, execute `node --import tsx scripts/check-image-request.ts` em nexusai-web.

Na versão 0.9, selecione **Planejar e revisar** para pedidos de texto de até 1.500 caracteres. O Qwen3.5 4B local produz um plano curto e recebe o rascunho e o pedido em uma segunda chamada. Só a resposta final é transmitida e salva com a pergunta original. A revisão é opcional, leva mais tempo e usa o mesmo modelo. Desative o botão para voltar a pesquisar, anexar ou gerar imagens. O catálogo mantém as versões anteriores.

A revisão pode repetir erros. Em um pedido genérico sobre backup, a resposta interpretou uma simulação de cópia como prova de igualdade de conteúdo. A verificação proposta pelo chat precisa ser conferida antes de usar comandos reais. O teste específico para PowerShell verifica os comandos sugeridos e não os executa.

No PowerShell, a partir de `nexusai-web`, rode `npm.cmd run build` e `.\start.ps1`. Abra http://127.0.0.1:3000. Em outro terminal na mesma pasta, use `npm.cmd run lint`, `npm.cmd test`, `py -3.12 -m unittest discover -s native_engine -p "test_*.py"`, `npm.cmd run test:real` e `py -3.12 -X utf8 scripts/check_review.py`. O último requer Playwright com Chromium. O teste real inclui pesquisa pública e exige internet nessa etapa.

O [laboratório próprio](mini_llm_scratch/README.md) tem pesos separados do chat. Na prova de contagem com Python, o ajuste acertou 36/36 no formato conhecido e 4/36 após reformulação. Ainda não há evidência de compreensão geral.

O uso está liberado sem créditos em todas as versões. Os saldos foram preservados no SQLite para compatibilidade. As recargas estão desativadas. O login continua protegendo o histórico individual.

Em **Nexus 0.8.1 → Criar imagem**, escolha quadrado (512 × 512), paisagem (640 × 384) ou retrato (384 × 640). As dimensões são geradas pelo SD-Turbo. As opções de estilo acrescentam termos à descrição em inglês. Livre mantém apenas o texto digitado.

A opção detalhada usa quatro passos e a rápida usa dois. Mais passos podem mudar a composição sem melhorar todos os resultados. Deixe a semente vazia para variar ou repita o número com o mesmo texto, formato, estilo e passos para tentar reproduzir uma cena. Hardware e versões das bibliotecas também podem afetar o resultado. Os ajustes usados aparecem com o PNG no histórico. A 0.8 mantém o formato quadrado e dois passos.

Para testar no Windows com o motor ligado, em nexusai-web defina `$env:NEXUS_TEST_PORTRAIT='1'` e rode `py -3.12 -X utf8 scripts/check_generation.py`. A conta temporária é zerada antes do teste. Use `npm.cmd test` para conferir também mensagens simultâneas sem saldo.

## NexusAI 0.8

Abra um chat da **Nexus 0.8**, ative **Criar imagem**, descreva a cena e envie. Uma descrição curta em inglês tende a funcionar melhor. Use **Baixar PNG** para salvar uma cópia. **Anexar imagem** continua servindo para interpretar fotos.

O chat usa Qwen3.5 4B e o gerador usa os pesos locais do SD-Turbo. O gerador recebe apenas a descrição, sem histórico ou memória. Na versão 0.8.1 o pedido e o PNG são salvos juntos no SQLite sem cobrança. Apagar o chat apaga a imagem do banco ativo. Backups anteriores podem conter a imagem. Não há moderação automática de conteúdo no checkpoint instalado.

### Instalação e teste no Windows

Com o aplicativo parado, na pasta nexusai-web, execute os comandos abaixo. Em instalação existente, faça backup antes da migração.

```powershell
py -3.12 ../infra/backup.py
npm.cmd ci
npx.cmd prisma migrate deploy
npx.cmd prisma generate
npm.cmd run build
.\start.ps1
```

Requer o motor de visão local ativo para a versão 0.8 e GPU CUDA. O processo Python abre sob demanda, usa os arquivos FP16 safetensors e encerra após cada pedido. Não baixa arquivos. Caminhos configuráveis no .env do app:

```dotenv
NEXUS_IMAGE_PYTHON=D:/NEXUS-runtime/image-venv/Scripts/python.exe
NEXUS_IMAGE_MODEL=D:/NEXUS-runtime/image-models/sd-turbo
```

O ambiente local usa torch 2.11.0+cu128, diffusers 0.36.0, transformers 4.57.6 e accelerate 1.15.0. O limite é 400 caracteres, sujeito ao contexto curto do codificador do SD-Turbo. O gerador processa um pedido por vez por servidor e interrompe após cinco minutos. Com menos de 1.450 MiB livres de VRAM, aguarde o repouso do modelo de conversa. Os pesos ficam fora do Git. Consulte a licença no diretório do modelo.

Com o motor iniciado, execute `py -3.12 -X utf8 scripts/check_generation.py` em outro terminal na pasta nexusai-web. Requer Playwright com Chromium e Pillow. Usa um banco temporário na porta 3018. Execute as outras suítes separadamente. Para testar a falha sem pesos em uma instância isolada, defina `$env:NEXUS_TEST_NO_MODEL='1'` antes de rodar o teste e remova a variável depois.

Em uma GTX 1660 Ti, o primeiro teste em FP16 resultou em valores inválidos e imagem preta. A 0.8 usa cálculo FP32 com transferência por camada em placas de capacidade CUDA 7.5. O teste no Chromium gerou um PNG válido, comparou o download com o arquivo servido, reabriu o chat e conferiu cobrança única, isolamento entre contas e exclusão. Sem pesos o saldo permaneceu intacto. A composição pode variar, inclusive na contagem dos objetos.

## NexusAI 0.7.1

A versão 0.7.1 mantém as funções da 0.7. O PyTorch e os pesos experimentais só são carregados no primeiro uso do NEXUS Original e ficam na memória até encerrar o motor. O Qwen entra em repouso após 600 segundos sem uso. A nova pergunta recarrega os arquivos locais. Para alterar o intervalo, defina `$env:NEXUS_IDLE_SECONDS=60` no PowerShell antes de iniciar. Use -1 para desativar ou pelo menos 30 segundos para ativar. Não há mudança no arquivo de paginação do Windows.

Backups e temporários dos serviços iniciados pelo start.ps1 usam .nexus-local na raiz do projeto, em D: nesta instalação. A tela /admin mostra a RAM livre e a VRAM total em uso no PC ao atualizar. Guarde backups também em outro dispositivo.

### Medição local no Windows

Comparação de uma execução por versão após reiniciar. Mesmo perfil Nexus 0.7 em CUDA, pergunta de aritmética idêntica, quatro servidores das portas 3000, 8002, 8003 e 8010 e seus filhos. Com psutil em Python 3.12, na raiz, execute `py -3.12 infra/measure.py --query`, espere 70 segundos, execute `py -3.12 infra/measure.py` e repita com `--query`. Para reproduzir o ensaio use intervalo de 60 segundos na 0.7.1. A saída mostra mediana de cinco leituras em MiB, primeiro o conjunto residente somado (RSS, pode contar páginas compartilhadas duas vezes), depois a memória privada comprometida. Exclui navegador, launcher e rotina de backup. A VRAM vem do nvidia-smi e inclui todo o PC.

| Medição | 0.7 | 0.7.1 |
|---|---:|---:|
| RAM logo após a primeira resposta | 2777,9 MiB | 3646,1 MiB |
| RAM após pausa | 2751,0 MiB | 433,4 MiB |
| Memória privada comprometida após pausa | 6214,5 MiB | 762,9 MiB |
| VRAM após pausa | 3227 MiB | 81 MiB |
| Tempo até o primeiro trecho depois da pausa | 0,48 s | 85,23 s |
| RAM após nova resposta | 2723,9 MiB | 3652,6 MiB |

A queda em repouso foi de 2317,6 MiB. Durante o uso, a RAM residente total aumentou nesse ensaio. O conjunto residente do servidor Python caiu de 529,3 para 28,1 MiB logo após a primeira resposta. Os resultados variam com a paginação, os demais programas e o cache do Windows. Não houve uso do modelo experimental durante a medição.

Testes da 0.7.1 com intervalo padrão de 600 segundos: compilação, lint, suíte web, teste real com NEXUS_TEST_PHOTO=1, 17 testes Python e restauração de backup. A foto foi reconhecida de forma geral, mas o modelo inventou o nome na placa. O ciclo completo de repouso e retorno foi medido com o intervalo reduzido de 60 segundos. O código de medição pode ser copiado para uma pasta infra da versão anterior para comparar.

## NexusAI 0.7

Escolha **Nexus 0.7** em uma nova conversa. Clique em **Imagem** ou cole uma captura com **Ctrl+V** no campo da pergunta. Confira a prévia antes de enviar. Para ler letras pequenas, recorte a região de interesse.

- Uma imagem PNG, JPEG ou WebP estática por envio, até 5 MB e 24 megapixels. Pergunta de até 1.200 caracteres. Pesquisa e documentos ficam separados.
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
- Sem resultados utilizáveis, o app retorna um aviso sem iniciar a geração nem cobrar. A leitura de anexos e a pesquisa são modos separados.
- Atualização com o app parado em nexusai-web. Execute `npm.cmd ci`, `npx.cmd prisma generate`, `npm.cmd run build` e `.\start.ps1`. A 0.6 não requer migração adicional.
- Testes em nexusai-web com `node --import tsx --test scripts/test-research.ts`, `npm.cmd test` e `npm.cmd run test:real`. O último requer o motor ativo e internet para testar as fontes reais. Para a verificação opcional de interface rode `py -3.12 scripts/check_attachment.py` durante a execução da instância temporária de test:real.

## Nexus 0.5

A 0.5 acrescenta leitura de arquivos à 0.4.1. A conversa ainda usa o Qwen3.5 4B local. A meta de trocar o motor na 4.0 depende de avaliações de qualidade do modelo próprio.

No Windows, na pasta nexusai-web, rode `py -3.12 -m pip install -r requirements-docs.txt` para instalar o leitor no Python 3.12 do launcher. Refaça o build e reinicie o app. Com o motor aberto habilitado, escolha Nexus 0.5, clique em **Anexar arquivo**, confira a prévia, selecione uma parte e envie a pergunta.

- Até 2 MB por arquivo. PDF com camada de texto até 60 páginas, DOCX, XLSX, CSV, TXT, Markdown e código UTF-8. Sem OCR. Tabelas e layout podem perder formatação. XLSX usa valores armazenados, sem executar fórmulas. Não envie arquivos de origem duvidosa.
- A prévia usa até 100 mil caracteres em partes de até 3.600. O leitor processa os bytes localmente. Somente a parte escolhida e a pergunta de até 1.200 caracteres são salvas no histórico e nos backups.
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

O start.ps1 com o banco padrão cria uma cópia na abertura e outra a cada 24 horas de execução contínua. As últimas 14 ficam em `.nexus-local\backups` na raiz do projeto. Cada SQLite é consistente individualmente. O ZIP inclui nexusai.db, aethercore.db se presente e o checkpoint próprio. O ZIP contém dados privados sem criptografia. Guarde também uma cópia protegida em outro dispositivo. Não publique o ZIP.

```powershell
py -3.12 infra/backup.py
$zip = Get-ChildItem ".\.nexus-local\backups\nexus-*.zip" | Sort-Object Name -Descending | Select-Object -First 1
py -3.12 infra/backup.py --restore $zip.FullName .\recuperado
py -3.12 -m unittest infra.test_backup
```

Restaure apenas arquivos confiáveis em uma pasta nova. Confira o conteúdo, pare os serviços e preserve os arquivos atuais antes de copiar os restaurados para os caminhos equivalentes. Uma tag recupera o código e não reverte o banco.

## Verificação da 0.4.1

Em nexusai-web, rode npm.cmd run lint, npm.cmd run typecheck, npm.cmd run build, npm.cmd test e, com o motor iniciado, npm.cmd run test:real. Testados cadastro, acesso administrativo, streaming, créditos, histórico e memória entre conversas com correção, isolamento e exclusão. Backup validado por restauração, integridade SQLite, recusa de sobrescrita e de conteúdo alterado. O ciclo de 24 horas não foi observado. O treino de 12 passos validou o fluxo técnico e gerou texto incoerente.
