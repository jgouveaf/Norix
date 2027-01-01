# Norix 2.0 experimental — memória da conversa

O perfil nexus-2.0-31 acrescenta memória de sessão à base estável 1.9. Não substitui o perfil padrão. O seletor Transformer local tem 84.610 parâmetros e aponta início e fim do valor no histórico recente. Um extrator explícito trata definições, preferências e apelidos de objetos. A resposta é composta com uma frase curta. O aprendizado durante o uso é contextual. Nenhum peso é atualizado com conversas. O chat continua salvo pelo aplicativo. A memória entre conversas do perfil fica desligada.

A janela admite até 16 mensagens recentes do usuário de até 280 caracteres e até 96 unidades no seletor. Correções, múltiplos nomes, referências ambíguas e perguntas fora dos formatos reconhecidos podem falhar. O seletor recebeu 17.999 exemplos sintéticos e 1.200 de validação, sementes 231 e 232, 1.800 passos AdamW, lote 48, taxa 0,0015. O melhor passo foi 1.500.

## Avaliação

A etapa 3 recebe o histórico e a pergunta concatenados por linhas no Transformer BPE. A 3.1 recebe os mesmos textos com turnos separados. Mede-se o módulo de memória completo, incluindo roteamento e regras, sem Qwen. A contagem aceita o valor exato sozinho ou com uma das frases curtas previstas, ignorando pontuação e caixa. Para ausências o gabarito exige a mensagem padrão. Não é avaliação de conversa livre. Perguntas fora do escopo contam como erro. O app pode encaminhá-las à 1.9.

|Conjunto|Etapa 3|3.1|
|---|---:|---:|
|Desenvolvimento, antes do extrator explícito|1/200|117/200|
|Desenvolvimento, depois do extrator|1/200|192/200|
|Segunda bateria, sem ajustes posteriores|0/60|36/60|

Segunda bateria com dez casos por grupo. Nomes 7, correções 5, definições 7, substituições 7, ausências 10, informais 0. A primeira bateria orientou mudanças e não deve ser usada como estimativa de desempenho geral. A segunda também usa poucos moldes repetidos. Os testes HTTP locais cobrem registro, recuperação, contexto vazio, reinício e definição.

## Reproduzir

A partir de mini_llm_scratch com Python e dependências do projeto, execute em um diretório sem outputs/lab200-stage31 para treinar. As comparações precisam também dos artefatos locais lab180, lab190 e lab200-stage3. Os pesos e os logs privados não são enviados ao Git. As tabelas em RESULTADOS-231.md usam somente diálogos sintéticos.

~~~powershell
python -m src.memory231
python -m src.eval231
python -m src.check231
~~~

Para usar o seletor isolado após o treino, sem outros checkpoints, execute na mesma pasta.

~~~powershell
python -c "from src.recall231 import respond; print(respond(['Meu cachorro se chama Zorvak.'],'Qual é o nome do meu cachorro?'))"
~~~

O app exige ainda a instalação dos motores locais anteriores e uma nova build do Next.js. No diretório nexusai-web rode o teste HTTP com python -m unittest native_engine.test_session231.

## Sugestão para colaboração com DeepSeek

Criar uma branch a partir desta revisão para trabalhar em nomes compostos, apelidos, correções ambíguas e perguntas informais em src/recall231.py. Reservar um novo conjunto de diálogos e avaliar sem ajustar pelo teste. Incluir casos de nomes parecidos, troca de assunto, negação e dois animais. Preservar a separação por conversa. Comparar o seletor puro com as regras. Não enviar conversas reais ou chaves de acesso. O próximo trabalho no motor pode seguir em paralelo no treino do seletor sem alterar a interface respond(history, prompt).
