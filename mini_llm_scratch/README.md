# Mini-LLM da NEXUS — pesos próprios do zero

Este projeto é um **experimento de linguagem**, separado do chat capaz do Nexus 2.0. Ele treina um Transformer causal pequeno em PyTorch com pesos aleatórios e vocabulário de caracteres aprendido dos textos de treino. Não usa Ollama, APIs de IA, `transformers`, pesos nem tokenizadores pré-treinados. A arquitetura usa atenção causal, posições aprendidas, LayerNorm e MLP. A saída do corpus pequeno **não é uma conversa inteligente**.

O outro caminho mencionado no prompt, LoRA/QLoRA sobre pesos abertos, pode personalizar um modelo útil, mas os pesos resultantes continuam derivados do modelo base. A equipe de agentes e o registro de trajetórias já ficam em `../aethercore`; não foram duplicados aqui.

## Instalar e testar no Windows

No PowerShell:

```powershell
cd "D:\João Gouvea\Documents\ChatGPT\NEXUS\mini_llm_scratch"
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[test]"
.\.venv\Scripts\python.exe -m pytest -q
```

O comando instala PyTorch e Pytest uma vez. Depois, treino e geração em CPU usam apenas arquivos locais. Neste computador, também foi usado o Python CUDA já existente em `D:\NEXUS-runtime\image-venv\Scripts\python.exe` para um teste na GTX 1660 Ti. Confira `torch.cuda.is_available()` no ambiente escolhido antes de pedir `--device cuda`.

## Treinar, salvar e gerar

O arquivo de exemplo contém 12 parágrafos escritos para este teste. Cada parágrafo separado por linha vazia é um documento. O programa remove duplicatas exatas normalizadas, divide **documentos** em treino, validação e teste antes de formar as janelas, aprende o vocabulário só no treino e escolhe `best/` pela menor perda de validação. O teste final é medido uma vez após essa escolha. O programa recusa sobrescrever uma saída existente.

```powershell
.\.venv\Scripts\python.exe -m src.train --corpus data/sample_corpus.txt --output outputs/primeiro --quick --device cpu
.\.venv\Scripts\python.exe -m src.chat --model-dir outputs/primeiro/best --prompt "A NEXUS " --max-new-tokens 60 --seed 2026
.\.venv\Scripts\python.exe -m src.chat --model-dir outputs/primeiro/best
```

`--quick` usa 12 passos, contexto 48, largura 64, uma camada e lote 4 para verificar a instalação. Sem `--quick`, os padrões são contexto 128, largura 128, duas camadas, lote 16 e 400 passos. Use um corpus maior, autoral ou de licença compatível, antes de treinos mais longos. Para manter o modelo experimental dentro do limite da GPU, o script interrompe o treino se o PyTorch reservar 4 GB ou mais. Esse número **não é a VRAM total** do processo/driver, e outros aplicativos também ocupam a placa. CPU usa FP32; CUDA usa autocast FP16 e GradScaler. O primeiro pedido de geração carrega `weights.pt`, `config.json` e `vocab.json`; ele não retreina.

Para treinar com outro `.txt`, separe pelo menos seis documentos distintos por linhas vazias e escolha uma pasta de saída nova:

```powershell
.\.venv\Scripts\python.exe -m src.train --corpus "C:\caminho\textos.txt" --output outputs/meu-corpus --device cpu --steps 400
```

## Ajuste supervisionado opcional

`src.sft` continua **os pesos próprios** de um checkpoint deste projeto. Cada linha JSONL tem `user` e `assistant`. Perguntas duplicadas são removidas; exemplos inteiros são divididos em treino, validação e teste. A perda incide apenas na resposta. As respostas devem caber no contexto e usar caracteres conhecidos pelo vocabulário salvo. O formato compacto da CLI é `P: pergunta` seguido de `R: resposta`.

```powershell
.\.venv\Scripts\python.exe -m src.sft --model-dir outputs/primeiro/best --examples data/sample_sft.jsonl --output outputs/ajuste --quick --device cpu
.\.venv\Scripts\python.exe -m src.chat --model-dir outputs/ajuste/best
```

Os oito pares de exemplo apenas verificam o fluxo. Eles são insuficientes para ensinar respostas gerais ou código. O ajuste salva `best/` e `last/` em outra pasta e preserva o checkpoint de origem.

## Verificação feita nesta máquina em 19/12/2026

- `pytest -q`: **5 testes passaram** (shapes, backward, causalidade, vocabulário, divisão por documento e máscara do SFT).
- CPU: treino rápido de 12 passos, **59.072 parâmetros**, melhor validação **3,3505 nats/caractere**, teste reservado **3,3437**. O tempo do loop gravado no relatório foi **0,57 s**, além da carga do Python/PyTorch.
- CUDA na GTX 1660 Ti: os mesmos 12 passos, validação **3,3505**, teste **3,3437**, **24 MiB de tensores reservados pelo PyTorch** e **2,2 s** de loop. Isso não mede toda a VRAM do driver nem serve como orçamento de um treino maior.
- Geometria padrão (contexto 128, largura 128, duas camadas, lote 16) com apenas dois passos em CUDA: **424.960 parâmetros**, pico de **58 MiB reservados pelo PyTorch** e **2,11 s** de loop. Esse ensaio verifica espaço para o modelo e lote padrão, mas não mede estabilidade de treino longo.
- `src.chat` foi iniciado em **outro processo** e gerou 60 caracteres a partir dos pesos salvos. A saída foi confusa, sem frases confiáveis.
- SFT rápido de 10 passos: melhor validação **3,3328**. Na **mesma única pergunta reservada**, a perda da base foi **3,4503** e a do ajuste **3,3905 nats/token de resposta**. A amostra é pequena demais para concluir melhora geral; a continuação após SFT continuou confusa. Essa perda incide só na resposta e não é diretamente comparável à perda de pré-treino por caractere.

Não foram testados corpus grandes, treinos longos, qualidade em perguntas complexas, código, ou integração deste checkpoint ao chat do Nexus 2.0. O modelo aberto local continua responsável por essas tarefas no app. Os relatórios completos de cada execução ficam em `outputs/<nome>/report.json`, com `metrics.jsonl` e `split.json`.

## Laboratório 0.9

Experimento em CPU com o Transformer de caracteres de 112 mil parâmetros, inicializado aleatoriamente. O gerador de dados calcula os rótulos com len do Python e não executa o texto do usuário. O corpus de exemplo foi ampliado com caracteres necessários à atividade. A pasta de saída é exclusiva, preservando os pesos anteriores. Para repetir o treino use uma cópia limpa do projeto. Se os pesos já existem, basta o comando compare.

~~~powershell
$p=".\.venv\Scripts\python.exe"
& $p -m src.lab09 prepare
if ($LASTEXITCODE -eq 0) { & $p -m src.train --corpus outputs/lab09/base.txt --output outputs/lab09/base --context 48 --layers 2 --width 64 --steps 60 --eval-every 30 --device cpu }
if ($LASTEXITCODE -eq 0) { & $p -m src.sft --model-dir outputs/lab09/base/best --examples outputs/lab09/ajuste.jsonl --output outputs/lab09/sft --device cpu --steps 180 --batch-size 16 --learning-rate 0.001 --eval-every 30 }
if ($LASTEXITCODE -eq 0) { & $p -m src.lab09 compare }
.\.venv\Scripts\python.exe -m pytest -q
~~~

Em CPU, o pré-treino levou 31,35 s e o ajuste 14,28 s, sem contar a inicialização dos processos. O SFT dividiu 162 exemplos em 114 de treino, 24 de validação e 24 de teste. O melhor passo por validação foi 180. A perda no teste do ajuste caiu de 5,1465 para 0,0164. Os melhores pesos estão em outputs/lab09/base/best e outputs/lab09/sft/best, fora do Git.

A prova adicional contém 36 strings inéditas de 1 a 9 caracteres com quatro exemplos por comprimento. O modelo prevê um único caractere com top-k 1. Em “Quanto vale len('...')?” a base acertou 0/36 e o ajuste 36/36. Usando “Qual o valor de len('...')?” com as mesmas strings, o ajuste acertou 4/36, equivalente a sempre escolher um dígito fixo. O arquivo outputs/lab09/comparacao.json guarda as saídas. Isso é compatível com aprender posições, sem demonstrar domínio de Python. O próximo experimento deve variar a posição da expressão e reservar famílias inteiras de perguntas inéditas.

## Laboratório 0.9.1

O ajuste parte de outputs/lab09/base/best. Preserve a pasta da versão anterior ou reproduza o experimento 0.9 primeiro. Em uma pasta sem outputs/lab091, execute no PowerShell a partir de mini_llm_scratch. Para avaliar pesos já existentes, use apenas compare e pytest.

~~~powershell
$p=".\.venv\Scripts\python.exe"
$env:OMP_NUM_THREADS="2"
& $p -m src.lab091 prepare
if ($LASTEXITCODE -eq 0) { & $p -m src.sft --model-dir outputs/lab09/base/best --examples outputs/lab091/ajuste.jsonl --output outputs/lab091/sft --device cpu --steps 180 --batch-size 16 --learning-rate 0.001 --eval-every 30 }
if ($LASTEXITCODE -eq 0) { & $p -m src.lab091 compare }
if ($LASTEXITCODE -eq 0) { & $p -m pytest -q }
~~~

A única mudança no conjunto de ajuste foi a formulação das perguntas, sorteada entre 12 alternativas com semente 901. Foram mantidos os textos de entrada da função len, a divisão de 114/24/24, os 180 passos e a arquitetura. O ajuste levou 13,42 segundos em CPU. O passo 60 foi escolhido pela perda de validação de 2,2156. Perda no teste interno de 2,0676. A perda com textos diferentes não é comparável diretamente à da versão 0.9.

A prova comum usa as mesmas 36 strings nas cinco formas, com saída de um dígito e top-k 1. Confira outputs/lab091/comparacao.json e outputs/lab091/sft/best.

| Início | 0.9 | 0.9.1 |
|---|---:|---:|
| Quanto vale | 36 | 15 |
| Qual o valor de | 4 | 14 |
| Quanto retorna | 0 | 0 |
| O que resulta de | 4 | 0 |
| Determine | 0 | 20 |

A regressão no formato original impede promover o novo ajuste. Um controle adicional escrito depois da prova converte consultas simples reconhecidas em “Quanto vale len('...')?” e usa os pesos da 0.9. Acertou 36/36 em cada formulação por construção. A regra só aceita expressões isoladas com uma a nove letras minúsculas ASCII entre aspas simples. Não executa código. Esse controle verifica o efeito do formato e não comprova generalização. Próxima avaliação sugerida com strings e famílias de perguntas novas, mantidas fora de qualquer ajuste.

## Laboratório 0.9.2

Use os arquivos de 0.9 e 0.9.1 já existentes. O ajuste começa novamente em lab09/base/best e conserva arquitetura, vocabulário, 180 passos, lote e taxa da 0.9.1. A opção --augment-len expande apenas os 114 exemplos de treino em 12 formas cada depois da divisão. Validação e teste mantêm os mesmos 24 itens cada. Uma execução nova exige uma pasta de saída livre. Para reavaliar, rode apenas src.lab092 e pytest na pasta mini_llm_scratch.

~~~powershell
$p=".\.venv\Scripts\python.exe"
$env:OMP_NUM_THREADS="2"
& $p -m src.sft --model-dir outputs/lab09/base/best --examples outputs/lab091/ajuste.jsonl --output outputs/lab092/sft --device cpu --steps 180 --batch-size 16 --learning-rate 0.001 --eval-every 30 --augment-len
if ($LASTEXITCODE -eq 0) { & $p -m src.lab092 }
& $p -m pytest -q
~~~

Em CPU, o ajuste levou 29,51 segundos. Melhor passo por validação 180, perda 1,3553. Perda interna no teste 0,9331 contra 2,0676 na 0.9.1. Pesos em outputs/lab092/sft/best e previsões em outputs/lab092/comparacao.json. Ambos ficam no computador.

Prova adicional sem normalização, com 36 strings de uma a nove letras inéditas e quatro novas formulações, total de 144 perguntas correlacionadas. Previsão de um dígito com top-k 1.

| Pergunta | 0.9 | 0.9.1 | 0.9.2 |
|---|---:|---:|---:|
| Descubra | 4 | 0 | 1 |
| Diga o resultado de | 12 | 1 | 1 |
| Qual seria | 0 | 0 | 5 |
| Me mostre quanto vale | 0 | 4 | 8 |
| Total | 16 | 5 | 15 |

Na prova antiga de cinco formulações, foram 44, 49 e 47 acertos em 180, respectivamente. A nova versão ainda fica abaixo da referência de sempre responder um dígito fixo na prova nova (16/144). A perda menor não justifica trocar o modelo ativo. A próxima experiência deve testar se o modelo consegue separar a posição do texto da operação de contar.

## Laboratório 0.9.3 — Nexus Escola

O objetivo é aprender a distinguir 12 tipos de exercício e uma classe fora do escopo. Uma nova rede EmbeddingBag de 32 dimensões com camada linear aprende palavras, trigramas e sinais a partir das perguntas locais. Pesos aleatórios, semente 903, CPU, 60 épocas. O vocabulário vem apenas do treino. Os rótulos são tipos de tarefa. As respostas vêm de regras e operações em school.py, incluindo um léxico com as palavras avaliadas. Não há treino de geração de texto nem chamadas ao Qwen. Nenhuma conversa pessoal foi usada.

No PowerShell, dentro de mini_llm_scratch com o ambiente já instalado:

~~~powershell
.\.venv\Scripts\python.exe -X utf8 -m src.lab093 train
.\.venv\Scripts\python.exe -X utf8 -m src.lab093 evaluate
.\.venv\Scripts\python.exe -m pytest -q
~~~

A pasta outputs/lab093b é exclusiva. Para usar pesos já treinados pule o primeiro comando. Os arquivos best.pt, vocab.json, report.json e extra.json ficam fora do Git. A carga do modelo no servidor é sob demanda e fica em memória. Reinicie o motor se substituir pesos.

584 perguntas de treino e 50 de validação. A primeira tentativa acertou 16/64 respostas de matemática. Após inspecionar esses erros, passei a indicar a presença de números e dar mais peso aos operadores. A segunda rede foi selecionada pela perda de validação, 0,1922 na época 4. O conjunto de 200 itens abaixo é uma regressão reutilizada, sem independência para estimar qualidade geral. Cada enunciado foi gerado por padrões, com palavras e estruturas repetidas.

| Área | Intenção correta | Resposta esperada |
|---|---:|---:|
| Singular e plural | 32/32 | 32/32 |
| Pessoa, local e horário | 48/48 | 42/48 |
| Matemática | 64/64 | 64/64 |
| Python | 48/48 | 48/48 |
| Outros pedidos | 5/8 | 8/8 recusados |

Seis respostas de lugar ficaram abaixo do limiar 0,65. A confiança da rede não é uma probabilidade calibrada. Em um controle separado de 40 contas definido antes do segundo treino, o sistema acertou 40/40. O controle cobre quatro formatos com dez variações numéricas cada. As métricas não são comparáveis à tarefa anterior de prever um dígito. A próxima avaliação deve incluir perguntas livres de pessoas, casos ambíguos e operações não suportadas.

## Laboratório 0.9.4 — diálogo integrado

No PowerShell em mini_llm_scratch, com o ambiente instalado:

~~~powershell
.\.venv\Scripts\python.exe -X utf8 -m src.lab094 train
.\.venv\Scripts\python.exe -X utf8 -m src.lab094 evaluate
.\.venv\Scripts\python.exe -m pytest -q
~~~

A pasta outputs/lab094 é exclusiva. Se best.pt e vocab.json já existem, pule o treino. A avaliação em processo separado escreve report.json. A rede usa EmbeddingBag e um decodificador GRU autorregressivo com pesos aleatórios, vocabulário local e 80 épocas em CPU. Foram 90 enunciados de treino, 17 de validação e 34 de teste. O passo escolhido foi a época 80 pela perda de validação de 0,0111. A geração direta reproduziu 32/34 saídas esperadas. Os pedidos variam, mas os 17 tipos de resposta são os mesmos do treino. A rede trocou dobro por triplo em um caso e misturou multiplicação e subtração em outro. O resultado mede reprodução de padrões curtos e não permite concluir fluência ou capacidade de programar livremente.

No app, regras delimitam o escopo e normalizam pedidos. O decodificador gera tokens de frases e funções. Os números, o nome e os trechos vêm da entrada e de operações locais. Explicações adicionais de aritmética usam regras. A leitura é extrativa. Python aceita dobro, triplo, quadrado, paridade, soma e média de dois números. A árvore sintática gerada precisa coincidir com a operação pedida. Só o teste unitário executa as funções após essa validação. Os pesos anteriores estão preservados.

## Laboratório 0.9.5 — programas e contexto de conversa

Preserve outputs/lab094 e treine a nova rede em pasta separada. Use o ambiente de mini_llm_scratch no PowerShell. Se outputs/lab095 já existir, pule o primeiro comando de treino.

~~~powershell
.\.venv\Scripts\python.exe -X utf8 -m src.lab095 train
.\.venv\Scripts\python.exe -X utf8 -m src.lab095 evaluate
.\.venv\Scripts\python.exe -X utf8 -m src.compare095
.\.venv\Scripts\python.exe -m pytest -q
~~~

O novo decodificador GRU começou com pesos aleatórios, semente 905, vocabulário local, CPU e 80 épocas. Foram 112 pedidos de treino, 14 de validação e 28 de teste. Menor perda de validação de 0,00770 na época 80. As 28 reformulações reproduziram os alvos. São apenas 14 alvos conhecidos, oito funções e seis frases com lacunas. Os códigos são conferidos por árvore sintática e combinados por regras. As três combinações de funções foram executadas em testes após a comparação com as árvores auditadas. Os testes incluem notas inválidas, centavos negativos, desempate e palavras acentuadas.

Em seis conversas dirigidas às funções implementadas, o teste compara a resposta local das duas versões com uma substring esperada por turno. A 0.9.4 produziu 6 acertos locais e 26 pedidos sem resposta própria. A 0.9.5 produziu 29 acertos e 3 pedidos sem resposta própria. Estes três foram escolhidos fora do escopo. Não houve chamadas ao Qwen no comparador. Trata-se de cobertura nos exemplos previstos, sem estimativa de redução no uso geral. O ganho combina treinamento, seleção por regras, cálculo e reconstrução do contexto. O teste não demonstra programação livre, compreensão geral ou raciocínio financeiro.

Arquivos locais em outputs/lab095 incluem best.pt, vocab.json, report.json e comparison.json. A avaliação direta é separada da avaliação do chat com regras. Os pesos e os relatórios ficam fora do Git.


## Nexus 0.9.6

No PowerShell dentro de mini_llm_scratch, com PyTorch e pytest instalados no ambiente e os pesos 0.9.4 e 0.9.5 disponíveis, execute a primeira linha só em instalação nova. O treino recusa sobrescrever outputs/lab096.

~~~powershell
.\.venv\Scripts\python.exe -X utf8 -m src.lab096 train
.\.venv\Scripts\python.exe -X utf8 -m src.lab096 evaluate
.\.venv\Scripts\python.exe -X utf8 -m pytest -q -s tests/test_compose096.py
.\.venv\Scripts\python.exe -X utf8 -m pytest -q
~~~

O classificador EmbeddingBag de 48 dimensões começa com pesos aleatórios. Aprende 14 operações e uma classe residual. Usamos 272 exemplos com variações de prefixo, 15 de validação e 30 frases de teste. A época 47 teve a menor perda de validação (0,03368). O teste do classificador isolado deu 25/30. Houve confusões em comparações com zero e na direção da ordenação. O vocabulário, os pesos e as previsões ficam em vocab.json, best.pt e report.json. As regras do interpretador foram revistas após observar erros, portanto as frases de diagnóstico não são um teste cego do sistema completo.

A prova de composição usa quatro filtros, três transformações, três agregações e duas ordens. Nenhum programa completo entrou no treino desse classificador. A 0.9.5 entregou 0/72 funções com a interface processar(numeros) e a 0.9.6 entregou 72/72. Cada uma passou em quatro listas fixas, totalizando 288 execuções. Só o teste executa essas funções com dados controlados. A comparação cobre a interface definida e os caminhos próprios, sem Qwen. Não mede competência geral em Python nem garante compreensão de frases livres. A suíte do laboratório passou em 40 testes.

A entrada aceita listas explícitas de 1 a 60 inteiros de até seis dígitos e até sete operações. A ordem importa. O interpretador limita intermediários a 10^18, mostra médias exatas como frações e avisa sobre média sem elementos. A função Python usa divisão comum e lança ValueError nesse caso. O contexto de listas considera até cinco mensagens recentes do usuário, com até 280 caracteres por mensagem no histórico do app. Pedidos mais complexos podem exigir reformulação.


## Nexus 0.9.7

Em mini_llm_scratch, mantenha os checkpoints anteriores. O treino recusa sobrescrever outputs/lab097. A primeira linha só precisa ser executada em uma instalação nova.

~~~powershell
.\.venv\Scripts\python.exe -X utf8 -m src.lab097 train
.\.venv\Scripts\python.exe -X utf8 -m src.lab097 evaluate
.\.venv\Scripts\python.exe -X utf8 -m pytest -qs
~~~

Treinamos em CPU uma nova EmbeddingBag de 48 dimensões com pesos aleatórios para classificar trechos de problemas de compra. São seis classes (produto, orçamento, desconto, frete, parcelamento e outros). Os 148 exemplos incluem variações de prefixo. A validação de seis frases escolheu a época 50, com perda de 0,00119. O classificador acertou 18 de 18 frases separadas. É uma amostra pequena com vocabulário próximo do treino. Os arquivos locais são best.pt, vocab.json e report.json.

Uma gramática confere os valores antes de calcular em centavos ou montar a função compra. O desconto percentual inteiro incide sobre o subtotal dos produtos e arredonda o desconto de meio centavo para cima. O frete vem depois. A divisão sem juros distribui a sobra de centavos pelas primeiras parcelas. Aceita nomes de item com uma palavra, vírgula decimal, até 99 parcelas e um valor de cada opção. Separe os dados com vírgula seguida de espaço. Para simular outro desconto ou frete, pergunte logo após a compra. A retomada no app usa mensagens de até 280 caracteres. Não há suporte a juros, cupons cumulativos ou contabilidade persistente nesta função.

A suíte do laboratório passou em 51 testes. No caminho próprio, a 0.9.6 entregou 0/96 e a 0.9.7 entregou 96/96 funções com a interface compra esperada. São variações numéricas de um enunciado com dois produtos, quatro preços, quatro percentuais, dois fretes e três opções de parcelamento. Conferimos a soma das parcelas, o saldo e o total contra um cálculo independente em Decimal. Só os testes executam as funções geradas com entradas controladas. A comparação mede esse problema específico.


## Nexus 0.9.8

Dentro de mini_llm_scratch, treine uma única vez na instalação nova. Preserve os checkpoints anteriores.

~~~powershell
.\.venv\Scripts\python.exe -X utf8 -m src.lab098 train
.\.venv\Scripts\python.exe -X utf8 -m src.lab098 evaluate
.\.venv\Scripts\python.exe -X utf8 -m pytest -qs
~~~

O classificador de relações usa pesos aleatórios iniciais e o treinador compartilhado com a 0.9.6. O treino local em CPU teve 184 frases com variações de prefixo, 10 de validação e 20 de avaliação. A época 34 teve a menor perda de validação (0,20004). O classificador isolado acertou 18/20. Confundiu “ao menos 15” com menor que e “salve tudo” com ímpar. O interpretador restringe a gramática e tenta uma segunda leitura com sinônimos. Esses ajustes vieram após observar os erros. O teste de correção é uma regressão conhecida, sem alegação de generalização.

A função atende verifica condições sobre inteiros. A função analisar devolve valores, quantidade, soma e média. O verificador compara cada expressão com um cálculo de referência na entrada e em valores de fronteira. Se a primeira expressão falhar, reconstrói a condição a partir da regra e verifica novamente. Uma segunda falha bloqueia o resultado. A revisão se limita aos próprios filtros e não executa código do usuário. Para novas condições, use até seis relações combinadas somente por “e” ou somente por “ou”. Uma consulta fora desse formato pode seguir para o motor anterior ou para o Qwen local.

Nos testes controlados com três filtros, quatro limites, três números e dois conectivos, a 0.9.7 produziu 0/72 programas com a interface exigida e a 0.9.8 produziu 72/72. Cada programa foi executado em três listas e com um booleano inválido. Esses casos medem combinações de operações de um domínio restrito. Foram 59 testes do laboratório incluindo a recusa de uma expressão inválida injetada em teste. O checkpoint, o vocabulário e o relatório ficam em outputs/lab098 fora do Git.


## Nexus 0.9.9

Dentro de mini_llm_scratch, execute a primeira linha apenas em uma instalação nova. Mantenha os pesos anteriores. A 0.9.9 usa o treinador de lab096 e o verificador de limites de logic098.

~~~powershell
.\.venv\Scripts\python.exe -X utf8 -m src.lab099 train
.\.venv\Scripts\python.exe -X utf8 -m src.lab099 evaluate
.\.venv\Scripts\python.exe -X utf8 -m pytest -qs
~~~

O novo classificador de etapas começou com pesos aleatórios em CPU. Usou 184 exemplos com variações de prefixo, nove de validação e 18 de teste. A melhor época foi a segunda, com perda de validação de 0,69394. O modelo isolado acertou 15/18. Errou “dobra os que sobraram”, “manda uma foto” e “outro tema”. O planejador aplica uma gramática de operações permitidas e tenta um sinônimo se houver divergência. A primeira frase entrou nos testes de regressão após observar os erros. Os pesos, vocabulário e resultados ficam localmente em outputs/lab099.

No caminho próprio foram 0/36 programas com a interface resolver na 0.9.8 e 36/36 na 0.9.9. São três filtros, duas transformações, três agregações e duas ordens, com remoção de duplicatas, em mensagens sucessivas. Cada programa gerado foi executado em três listas fixas, inclusive a vazia. Só a suíte executa esses programas controlados. O resultado mede esse domínio específico. Não demonstra compreensão irrestrita de conversa nem de programação. A suíte passou em 61 testes.

O plano admite até oito operações, lista inicial de até 60 inteiros de seis dígitos e oito mensagens anteriores do usuário, cada uma com até 280 caracteres no histórico do chat. Transformações que ultrapassam 10^18 são recusadas no cálculo local. A média usa frações no chat e divisão comum no Python. Uma mensagem fora do formato pode seguir para o motor anterior ou para o Qwen.
