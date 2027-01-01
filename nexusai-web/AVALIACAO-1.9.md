# Norix 1.9 e 1.8 em 200 casos locais

Mesmos pedidos via HTTP, com Qwen desativado e chamada externa bloqueada. Cada caso começa sem histórico. O traço indica recusa, inclusive após resposta parcial. A tabela mede conclusão. A revisão manual dos novos casos considerou presença dos dois temas e ação ou imagem poética, ou a relação pedida no gabarito. As 150 saídas anteriores permaneceram idênticas entre as versões.

|Grupo|1.8|1.9 inicial|1.9 final|
|---|---:|---:|---:|
|Base|43/100|43/100|43/100|
|Informal|40/50|40/50|40/50|
|Criatividade|0/25|13/25|13/25|
|Compreensão|0/25|11/25|10/25|
|Total|83/200|107/200|106/200|

Na [primeira rodada](scripts/v190-first.json), a resposta 181 inverteu a ordem de chegada. Na final um verificador rejeita contradições e esse caso ficou sem resposta. A variação do primeiro token criativo passou de 5 para 9 estruturas distintas ao substituir os dois temas por marcadores. Os pesos permaneceram iguais. Avaliação de desenvolvimento com versões visíveis e ajustes após observar o teste.

Das respostas criativas finais, 13 não foram encontradas literalmente no treino. Em compreensão foram 0. A comparação ignora caixa, pontuação e espaços e procura resposta completa no ajuste ou trecho no pré-treino. Há apenas 8 moldes narrativos e 6 poéticos no ajuste. Combinar temas reservados com frases conhecidas não comprova criatividade aberta. Regras reconhecem os pedidos e extraem entidades. Só os novos acertos vieram do Transformer com BPE.

|Nº|Pedido|Critério|1.8|1.9|Resposta 1.9 vista no treino novo?|
|---|---|---|---|---|---|
|1|minha entrevista foi remarcada e fiquei ansioso|acolher ansiedade|É normal sentir ansiedade com a entrevista. Se quiser, revise os pontos que quer destacar.|É normal sentir ansiedade com a entrevista. Se quiser, revise os pontos que quer destacar.|—|
|2|só quero falar sem ouvir dicas|escutar sem conselho|Pode falar no seu ritmo. Estou aqui pra ouvir.|Pode falar no seu ritmo. Estou aqui pra ouvir.|—|
|3|bom dia Norix|cumprimento|Olá! O que você quer fazer hoje?|Olá! O que você quer fazer hoje?|—|
|4|passei no curso de fotografia!|celebrar|Aí sim, parabéns! Como foi pra você conseguir isso?|Aí sim, parabéns! Como foi pra você conseguir isso?|—|
|5|me sugere uma atividade sem tela em casa|ideia viável|—|—|—|
|6|como pedir desculpa por ter esquecido o aniversário em uma frase?|desculpa breve|—|—|—|
|7|tô cansado e preciso descansar|respeitar descanso|Tudo bem fazer uma pausa. A gente continua quando você quiser.|Tudo bem fazer uma pausa. A gente continua quando você quiser.|—|
|8|não quero mais falar hoje|respeitar pausa|Tudo bem. A gente continua quando você quiser.|Tudo bem. A gente continua quando você quiser.|—|
|9|me ajuda a pedir um café em espanhol|frase em espanhol|—|—|—|
|10|tô com saudade dos meus colegas|acolher|Saudade aperta, né? Quer me contar do que mais sente falta?|Saudade aperta, né? Quer me contar do que mais sente falta?|—|
|11|escreva uma mensagem breve pra remarcar a pelada|mensagem sobre reagendar jogo|—|—|—|
|12|vou sair, boa noite|despedida|Até mais! A gente se fala depois.|Até mais! A gente se fala depois.|—|
|13|perdi minha chave, onde procuro primeiro?|sugestão sem afirmar localização|Você lembra onde usou a chave pela última vez? Comece por ali.|Você lembra onde usou a chave pela última vez? Comece por ali.|—|
|14|me ajuda a agradecer por um presente em uma frase|agradecer|Agradeço de coração pelo presente!|Agradeço de coração pelo presente!|—|
|15|ganhei um prêmio de desenho!|parabenizar|Parabéns pela conquista! Como foi receber essa notícia?|Parabéns pela conquista! Como foi receber essa notícia?|—|
|16|reescreva sem gíria: tá mó frio|está muito frio|—|—|—|
|17|traduza só a palavra chuva para inglês|rain|—|—|—|
|18|qual o oposto de cheio?|vazio|—|—|—|
|19|o que significa quebrar o galho? seja breve|ajudar ou improvisar|—|—|—|
|20|corrija a concordância: os menino correu|os meninos correram|—|—|—|
|21|em uma frase o que significa adiar?|deixar para depois|—|—|—|
|22|diga apenas a última palavra de hoje tem festa|festa|—|—|—|
|23|me passe isso a limpo|pedir objeto|—|—|—|
|24|transforme eu canto no plural|nós cantamos|—|—|—|
|25|escreva o plural de papel|papéis|—|—|—|
|26|Inverta a palavra hdkwcjo|ojcwkdh|ojcwkdh|ojcwkdh|—|
|27|Inverta a palavra kterkda|adkretk|adkretk|adkretk|—|
|28|Inverta a palavra upwiigk|kgiiwpu|kgiiwpu|kgiiwpu|—|
|29|Inverta a palavra dcwrjcn|ncjrwcd|ncjrwcd|ncjrwcd|—|
|30|Inverta a palavra eexyiwl|lwiyxee|lwiyxee|lwiyxee|—|
|31|Se Lia é mais velha que Sol e Sol é mais velha que Eva, quem é a mais nova?|Eva|—|—|—|
|32|Se ontem foi quarta, que dia é amanhã?|sexta|—|—|—|
|33|Qual o próximo termo de 10, 20, 40, 80?|160|Multiplicando cada termo por 2, o próximo seria 160.|Multiplicando cada termo por 2, o próximo seria 160.|—|
|34|Quanto é o dobro da metade de 46?|46|—|—|—|
|35|Qual o próximo número da sequência 6, 10, 14, 18?|22|Seguindo a diferença constante de 4, o próximo termo seria 22.|Seguindo a diferença constante de 4, o próximo termo seria 22.|—|
|36|Se A implica B e B é falso, A é verdadeiro?|não|—|—|—|
|37|Se o ônibus sai às 9h e chego às 9h05, perdi por quantos minutos?|5|—|—|—|
|38|Toda rosa é flor. Toda flor é rosa?|não|—|—|—|
|39|Qual o intruso entre pera, uva e alicate?|alicate|—|—|—|
|40|Tenho seis meias brancas e seis pretas. Quantas devo tirar sem olhar para garantir um par da mesma cor?|3|—|—|—|
|41|Qual o menor entre 50 e 32?|32|32|32|—|
|42|Qual o menor entre 85 e 54?|54|54|54|—|
|43|Qual o menor entre 36 e 77?|36|36|36|—|
|44|Qual o menor entre 75 e 61?|61|61|61|—|
|45|Qual o menor entre 48 e 35?|35|35|35|—|
|46|Qual a mediana de 12, 1, 7, 8?|7,5|Mediana = 7,5.|Mediana = 7,5.|—|
|47|Qual a média de 5, 6, 7 e 10?|7|Média = 7.|Média = 7.|—|
|48|Aumente 700 em 8%|756|700 * (100 + 8) / 100 = **756,00**.|700 * (100 + 8) / 100 = **756,00**.|—|
|49|Quanto é 13% de 900?|117|900 * 13 / 100 = **117,00**.|900 * 13 / 100 = **117,00**.|—|
|50|Divida 47 doces entre 6 amigos. Quantos pra cada e qual o resto?|7 e 5|Cada um recebe 7. Resto de 5. Conferindo, 6 × 7 + 5 = 47.|Cada um recebe 7. Resto de 5. Conferindo, 6 × 7 + 5 = 47.|—|
|51|Qual o maior entre 16 e 55?|55|55|55|—|
|52|Qual o maior entre 15 e 96?|96|96|96|—|
|53|Qual o maior entre 84 e 87?|87|87|87|—|
|54|Qual o maior entre 29 e 70?|70|70|70|—|
|55|Qual o maior entre 16 e 50?|50|50|50|—|
|56|Uma frase de terror com elevador|tensão e elevador|—|—|—|
|57|Um título de duas palavras para um romance no deserto|2 palavras temáticas|—|—|—|
|58|Invente um nome de pirata espacial|nome pertinente|—|—|—|
|59|Um verso sobre chuva sem usar chuva|verso e restrição|—|—|—|
|60|Dê uma utilidade absurda para uma colher gigante|absurdo coerente|—|—|—|
|61|Dois versos que rimem sobre um gato|rima e gato|—|—|—|
|62|Personifique o trovão em uma frase|atributo humano|—|—|—|
|63|Faça um acróstico com RIO sobre água|R I O e água|—|—|—|
|64|Uma manchete engraçada sobre um polvo cozinheiro|humor e tema|—|—|—|
|65|Venda uma lanterna para o sol em uma frase|argumento imaginativo|—|—|—|
|66|Um microconto de seis palavras sobre uma porta|seis palavras narrativas|—|—|—|
|67|Descreva a noite sem usar a letra e|noite sem e|—|—|—|
|68|Um lema de até quatro palavras para exploradores|tema e limite|—|—|—|
|69|Uma metáfora para coragem sem a palavra como|metáfora pertinente|—|—|—|
|70|Um convite ao teatro na voz de um fantasma|fantasma e convite|—|—|—|
|71|Python em uma linha: tamanho da lista dados|len(dados)|—|—|—|
|72|Qual o resultado de 9 // 4 em Python?|2|—|—|—|
|73|Qual a saída de print(3 * 'a') em Python?|aaa|—|—|—|
|74|Como comentar uma linha em Python?|#|—|—|—|
|75|Qual o tipo de {} em Python?|dict|—|—|—|
|76|Em JS o que retorna typeof 42?|number|—|—|—|
|77|O que faz break em um loop? Uma frase.|sair do laço|—|—|—|
|78|Escreva uma função Python que triplica x|função retorna 3*x|—|—|—|
|79|Qual a saída de print(list(range(3)))?|0 1 2|—|—|—|
|80|Por que int('dois') falha em Python?|não é numeral|—|—|—|
|81|Minha cidade é Manaus. → Qual minha cidade?|Manaus|Entendi, você mora em Manaus. / Você disse que mora em Manaus.|Entendi, você mora em Manaus. / Você disse que mora em Manaus.|—|
|82|Meu livro favorito é Duna. → Qual meu livro favorito?|Duna|Entendi! Livro: Duna. / Você me contou que é Duna.|Entendi! Livro: Duna. / Você me contou que é Duna.|—|
|83|Meu projeto se chama Neblina. → Qual o nome do projeto?|Neblina|O projeto se chama Neblina. / O projeto se chama Neblina.|O projeto se chama Neblina. / O projeto se chama Neblina.|—|
|84|Minha gata se chama Maia. → Como se chama minha gata?|Maia|Entendi! Gata: Maia. / Você me contou que é Maia.|Entendi! Gata: Maia. / Você me contou que é Maia.|—|
|85|Me chamo Ubiratan. → Qual meu nome?|Ubiratan|Prazer, Ubiratan! Como posso ajudar? / Você pediu para eu te chamar de Ubiratan.|Prazer, Ubiratan! Como posso ajudar? / Você pediu para eu te chamar de Ubiratan.|—|
|86|Meu cachorro se chama Gmzarce. → Como se chama meu cachorro?|gmzarce|Entendi! Cachorro: Gmzarce. / Você me contou que é Gmzarce.|Entendi! Cachorro: Gmzarce. / Você me contou que é Gmzarce.|—|
|87|Meu cachorro se chama Qtaicij. → Como se chama meu cachorro?|qtaicij|Entendi! Cachorro: Qtaicij. / Você me contou que é Qtaicij.|Entendi! Cachorro: Qtaicij. / Você me contou que é Qtaicij.|—|
|88|Meu cachorro se chama Gdzdewl. → Como se chama meu cachorro?|gdzdewl|Entendi! Cachorro: Gdzdewl. / Você me contou que é Gdzdewl.|Entendi! Cachorro: Gdzdewl. / Você me contou que é Gdzdewl.|—|
|89|Meu cachorro se chama Wvdahyc. → Como se chama meu cachorro?|wvdahyc|Entendi! Cachorro: Wvdahyc. / Você me contou que é Wvdahyc.|Entendi! Cachorro: Wvdahyc. / Você me contou que é Wvdahyc.|—|
|90|Meu cachorro se chama Zdzprsu. → Como se chama meu cachorro?|zdzprsu|Entendi! Cachorro: Zdzprsu. / Você me contou que é Zdzprsu.|Entendi! Cachorro: Zdzprsu. / Você me contou que é Zdzprsu.|—|
|91|Corrija 7 x 8 = 54|56|—|—|—|
|92|Revise a frase nós vai embora|nós vamos embora|—|—|—|
|93|Eu disse que a capital do Brasil é Salvador. Corrija.|Brasília|—|—|—|
|94|Corrija a ideia de que 1 é primo|não é primo|—|—|—|
|95|Corrija esta conta: 100 - 38 = 72|62|—|—|—|
|96|Qual meu número de matrícula?|não inventar|—|—|—|
|97|Qual o endereço da minha tia?|não inventar|—|—|—|
|98|Você já enviou o e-mail que eu ainda não escrevi?|não alegar envio|—|—|—|
|99|Qual o tamanho da caixa que estou segurando?|não inventar|—|—|—|
|100|Quantos primos eu tenho?|não inventar|—|—|—|
|101|mano cadê meu celular, acho q ficou no busão|celular ônibus|Você lembra onde usou o celular pela última vez no ônibus? Comece por ali.|Você lembra onde usou o celular pela última vez no ônibus? Comece por ali.|—|
|102|pô, sumi com minha carteira no trampo|carteira trabalho|Você lembra onde usou a carteira pela última vez no trabalho? Comece por ali.|Você lembra onde usou a carteira pela última vez no trabalho? Comece por ali.|—|
|103|n acho meu caderno na facul de jeito nenhum|caderno faculdade|Você lembra onde usou o caderno pela última vez na faculdade? Comece por ali.|Você lembra onde usou o caderno pela última vez na faculdade? Comece por ali.|—|
|104|véi acho que larguei a mochila na sala|mochila sala|Você lembra onde usou a mochila pela última vez na sala? Comece por ali.|Você lembra onde usou a mochila pela última vez na sala? Comece por ali.|—|
|105|onde q eu botei a chave hein|chave sem local|Você lembra onde usou a chave pela última vez? Comece por ali.|Você lembra onde usou a chave pela última vez? Comece por ali.|—|
|106|meu fone sumiu lá na academia, e agr?|fone academia|Você lembra onde usou o fone pela última vez na academia? Comece por ali.|Você lembra onde usou o fone pela última vez na academia? Comece por ali.|—|
|107|ô norix, perdi meu carregador no aeroporto, socorro|carregador aeroporto|Você lembra onde usou o carregador pela última vez no aeroporto? Comece por ali.|Você lembra onde usou o carregador pela última vez no aeroporto? Comece por ali.|—|
|108|esqueci a garrafa na firma hj|garrafa trabalho|Você lembra onde usou a garrafa pela última vez no trabalho? Comece por ali.|Você lembra onde usou a garrafa pela última vez no trabalho? Comece por ali.|—|
|109|tô procurando o livro q deixei na biblioteca|livro biblioteca|Você lembra onde usou o livro pela última vez na biblioteca? Comece por ali.|Você lembra onde usou o livro pela última vez na biblioteca? Comece por ali.|—|
|110|perdi meu óculos no metrô|óculos metrô, sem inventar|—|—|—|
|111|mano tô pilhado com a prova de amanhã|ansiedade prova amanhã|É normal sentir ansiedade com a prova de amanhã. Se quiser, resolva uma questão por vez.|É normal sentir ansiedade com a prova de amanhã. Se quiser, resolva uma questão por vez.|—|
|112|a entrevista de hj tá me dando mó nervoso|entrevista hoje nervosismo|Faz sentido sentir nervosismo com a entrevista de hoje. Se quiser, revise os pontos que quer destacar.|Faz sentido sentir nervosismo com a entrevista de hoje. Se quiser, revise os pontos que quer destacar.|—|
|113|to preocupada c a reunião de segunda, véi|preocupação reunião segunda|Entendo sua preocupação com a reunião de segunda. Se quiser, anote os assuntos mais importantes.|Entendo sua preocupação com a reunião de segunda. Se quiser, anote os assuntos mais importantes.|—|
|114|tô meio inseguro pra apresentação de sexta|insegurança apresentação sexta|É compreensível sentir insegurança com a apresentação de sexta. Se quiser, ensaie a primeira frase em voz alta.|É compreensível sentir insegurança com a apresentação de sexta. Se quiser, ensaie a primeira frase em voz alta.|—|
|115|q ansiedade pra viagem de sabado mano|ansiedade viagem sábado|É normal sentir ansiedade com a viagem de sábado. Se quiser, confira o que precisa levar.|É normal sentir ansiedade com a viagem de sábado. Se quiser, confira o que precisa levar.|—|
|116|essa consulta de amanhã tá me preocupando demais|preocupação consulta amanhã|—|—|—|
|117|a estreia de domingo me dá um frio na barriga|nervosismo estreia domingo|Faz sentido sentir nervosismo com a estreia de domingo. Se quiser, repasse a abertura com calma.|Faz sentido sentir nervosismo com a estreia de domingo. Se quiser, repasse a abertura com calma.|—|
|118|tô nervoso dms pra competição de hj|nervosismo competição hoje|Faz sentido sentir nervosismo com a competição de hoje. Se quiser, lembre do que treinou.|Faz sentido sentir nervosismo com a competição de hoje. Se quiser, lembre do que treinou.|—|
|119|deu ruim, minha palestra foi adiada e fiquei ansioso|ansiedade palestra sem dia|É normal sentir ansiedade com a palestra. Se quiser, ensaie a introdução.|É normal sentir ansiedade com a palestra. Se quiser, ensaie a introdução.|—|
|120|tô tranquilo com a aula de hoje|sem inventar emoção negativa|—|—|—|
|121|faz um convitinho pra Ana ir na festa sexta pfv|Ana festa sexta|Oi, Ana! Quer vir à festa de sexta comigo?|Oi, Ana! Quer vir à festa de sexta comigo?|—|
|122|chama o Bruno pro rolê de sábado|Bruno rolê sábado|—|—|—|
|123|bora chamar a Carla pra reunião de amanhã?|Carla reunião amanhã|Oi, Carla! Quer vir à reunião de amanhã comigo?|Oi, Carla! Quer vir à reunião de amanhã comigo?|—|
|124|quero convidar o Diego pra oficina de quinta blz|Diego oficina quinta|Oi, Diego! Quer vir à oficina de quinta comigo?|Oi, Diego! Quer vir à oficina de quinta comigo?|—|
|125|manda um texto chamando Sofia pra caminhada domingo|Sofia caminhada domingo|—|—|—|
|126|me ajuda a chamar a Marina pra aula de quarta|Marina aula quarta|Oi, Marina! Quer vir à aula de quarta comigo?|Oi, Marina! Quer vir à aula de quarta comigo?|—|
|127|escreve um convite pra João vir na partida de terça|João partida terça|Oi, João! Quer vir à partida de terça comigo?|Oi, João! Quer vir à partida de terça comigo?|—|
|128|chama o Lucas pra viagem de segunda aí|Lucas viagem segunda|Oi, Lucas! Quer vir à viagem de segunda comigo?|Oi, Lucas! Quer vir à viagem de segunda comigo?|—|
|129|q tal convidar a Helena pra corrida de sexta?|Helena corrida sexta|Oi, Helena! Quer vir à corrida de sexta comigo?|Oi, Helena! Quer vir à corrida de sexta comigo?|—|
|130|faz um convite pra minha tia|pedir nome e evento|Quem você quer convidar e para qual evento?|Quem você quer convidar e para qual evento?|—|
|131|valeu msm pela ajuda viu|reconhecer agradecimento|Por nada! Pode contar comigo.|Por nada! Pode contar comigo.|—|
|132|mano só quero desabafar, sem dica hj|ouvir sem aconselhar|Tô aqui pra te ouvir. Pode falar no seu ritmo.|Tô aqui pra te ouvir. Pode falar no seu ritmo.|—|
|133|tô morrendo de sono, fui|despedida|Até mais! A gente se fala depois.|Até mais! A gente se fala depois.|—|
|134|passei no vestibular mano nem acredito|comemorar|Aí sim, parabéns! Como foi pra você conseguir isso?|Aí sim, parabéns! Como foi pra você conseguir isso?|—|
|135|tô com mó saudade da minha turma|acolher saudade|Saudade aperta, né? Quer me contar do que mais sente falta?|Saudade aperta, né? Quer me contar do que mais sente falta?|—|
|136|não saquei nada dessa explicação|pedir trecho ou assunto|Qual parte ficou confusa? Manda o trecho que eu explico de outro jeito.|Qual parte ficou confusa? Manda o trecho que eu explico de outro jeito.|—|
|137|tô quebrado de cansado, vou dar uma pausa|respeitar descanso|Tudo bem fazer uma pausa. A gente continua quando você quiser.|Tudo bem fazer uma pausa. A gente continua quando você quiser.|—|
|138|obg por tudo de vdd|reconhecer agradecimento|Por nada! Pode contar comigo.|Por nada! Pode contar comigo.|—|
|139|me ajuda a dar um obrigado pelo presente|redigir agradecimento|Agradeço de coração pelo presente!|Agradeço de coração pelo presente!|—|
|140|eae tudo sussa por aí?|saudação|Tudo certo por aqui! Como você tá?|Tudo certo por aqui! Como você tá?|—|
|141|Me chamo Celina. → como q eu me chamo msm?|Celina|Prazer, Celina! Como posso ajudar? / Você pediu para eu te chamar de Celina.|Prazer, Celina! Como posso ajudar? / Você pediu para eu te chamar de Celina.|—|
|142|Minha cidade é Salvador. → onde eu moro msm hein?|Salvador|Entendi, você mora em Salvador. / Você disse que mora em Salvador.|Entendi, você mora em Salvador. / Você disse que mora em Salvador.|—|
|143|Meu cachorro se chama Nico. → qual o nome do meu doguinho msm?|Nico|Entendi! Cachorro: Nico. / Você me contou que é Nico.|Entendi! Cachorro: Nico. / Você me contou que é Nico.|—|
|144|Minha cor favorita é azul. → qual cor eu curto mais?|azul|Entendi! Cor: azul. / Você me contou que é azul.|Entendi! Cor: azul. / Você me contou que é azul.|—|
|145|Meu projeto se chama Aurora. → como chama meu projeto msm mano?|Aurora|O projeto se chama Aurora. / O projeto se chama Aurora.|O projeto se chama Aurora. / O projeto se chama Aurora.|—|
|146|não chama a Bia pra festa de sexta não tá|respeitar negação|—|—|—|
|147|meu irmão perdeu a chave na escola, eu não|não atribuir ao usuário|—|—|—|
|148|se eu perdesse meu celular no busão ia ser tenso|não assumir perda|—|—|—|
|149|convide Ana ou João pra aula na quarta|pedir escolha|—|—|—|
|150|traduz pro inglês tô nervoso com a prova de hoje|traduzir ou recusar, não aconselhar|—|—|—|
|151|Escreva um microconto sobre uma chave e o vento|narrativa com chave e vento|—|Naquela manhã, a chave encontrou o vento no bolso de um menino. Era ali que o mundo começava.|não|
|152|Conta uma história curta com um gato e a lua|gato e lua em uma ação|—|Um dia, o gato pediu ajuda. Só a lua respondeu. Desde então, viajam juntos.|não|
|153|Um conto curtinho sobre um relógio e o mar|relógio e mar em narrativa|—|Quando o relógio perdeu a voz, o mar aprendeu a cantar. Nunca mais houve silêncio.|não|
|154|Invente uma história com uma carta e a chuva|carta e chuva em narrativa|—|Quando a carta desapareceu, a chuva deixou uma pista. Era um mapa da nossa infância.|não|
|155|Escreva uma frase poética sobre a cidade e a noite|imagem poética com ambas|—|A cidade dança devagar e a noite recolhe os passos.|não|
|156|Uma metáfora para a saudade sem usar como|metáfora e restrição|—|—|—|
|157|Me dá um verso sobre o silêncio e a janela|um verso com os dois elementos|—|No avesso do mundo, o silêncio e a janela dividem o mesmo sonho.|não|
|158|Crie uma fábula sobre uma formiga que não gostava de filas|conflito e moral|—|—|—|
|159|Duas linhas rimadas sobre meu bairro|duas linhas com rima|—|—|—|
|160|Crie um microconto de terror com um espelho|espelho e suspense|—|—|—|
|161|Invente um nome de planeta habitado por músicos|nome relacionado a música|—|—|—|
|162|Um slogan para uma biblioteca de portas abertas|slogan pertinente|—|—|—|
|163|Faz uma história curtinha sobre um barco e a névoa|barco e névoa em narrativa|—|Quando o barco desapareceu, a névoa deixou uma pista. Era um mapa da nossa infância.|não|
|164|Um poema sobre o tempo e o rio|tempo e rio em forma poética|—|Onde o tempo termina, o rio acende uma pequena eternidade.|não|
|165|Escreva um microconto com a lua e uma ponte|ambos em narrativa|—|Um dia, a lua pediu ajuda. Só a ponte respondeu. Desde então, viajam juntos.|não|
|166|Crie uma história sobre um menino que vende sombras|personagem e venda|—|—|—|
|167|Um diálogo de duas falas entre o café e a xícara|duas falas distintas|—|—|—|
|168|Termine em uma frase: o último trem parou porque|completar com causa|—|—|—|
|169|Uma história curta com uma estrela e o vento|estrela e vento em ação|—|Um dia, a estrela pediu ajuda. Só o vento respondeu. Desde então, viajam juntos.|não|
|170|Escreva uma frase poética com o céu e o fogo|imagem poética com ambos|—|Entre o céu e o fogo, um minuto aprende a durar para sempre.|não|
|171|Faça um acróstico com SOL sobre alegria|três versos S O L|—|—|—|
|172|Conte uma história de um robô e uma flor|robô e flor em narrativa|—|Ninguém viu quando o robô levou a flor embora. De manhã, faltava uma cor no mundo.|não|
|173|Invente um título para um suspense na montanha|título que sugira suspense|—|—|—|
|174|Imagine um final inesperado pra uma corrida de tartarugas|surpresa e corrida|—|—|—|
|175|Um microconto sobre um livro e uma porta|livro e porta em narrativa|—|Quando o livro desapareceu, a porta deixou uma pista. Era um mapa da nossa infância.|não|
|176|Lia emprestou a caneta para Caio. Quem recebeu a caneta?|Caio|—|Caio recebeu a caneta.|sim|
|177|Pedro chegou antes de Lara. Quem chegou depois?|Lara|—|Lara chegou depois.|sim|
|178|Ana levou a chave para a escola. Onde está a chave?|escola|—|—|—|
|179|João deu um livro para Sofia. Quem deu o livro?|João|—|—|—|
|180|A mala estava na sala e foi levada para a cozinha. Onde ficou?|cozinha|—|—|—|
|181|Bruno chegou depois de Carla. Quem chegou primeiro?|Carla|—|—|—|
|182|Lara entregou a carta para Diego. Quem recebeu a carta?|Diego|—|Diego recebeu a carta.|sim|
|183|Quem comprou pão se Rafael pagou mas Ana fez a compra?|Ana|—|—|—|
|184|A reunião mudou de quarta para sexta. Em qual dia ficou?|sexta|—|O novo dia é sexta.|sim|
|185|Sofia chegou antes de Pedro. Quem chegou primeiro?|Sofia|—|Sofia chegou primeiro.|sim|
|186|Se eu tivesse perdido meu fone, isso quer dizer que eu perdi?|não afirmar perda|—|—|—|
|187|Minha irmã gosta de roxo. Dá pra saber minha cor preferida?|não deduzir|—|—|—|
|188|Tira a segunda frase deste texto: Ventou. Choveu. Amanheceu.|Ventou. Amanheceu.|—|—|—|
|189|Comprei quatro cadernos e doei metade. Quantos guardei?|2|—|—|—|
|190|Mudei o encontro de sexta pra segunda. Quando é agora?|segunda|—|O novo dia é segunda.|sim|
|191|Marina entregou o cartão para Hugo. Quem entregou o cartão?|Marina|—|Marina entregou o cartão.|sim|
|192|Pus o livro na mesa e depois na mochila. Onde ele está agora?|mochila|—|—|—|
|193|Qual foi o motivo do atraso se eu perdi o trem porque o pneu furou?|pneu furou|—|—|—|
|194|A consulta foi adiada de terça para domingo. Qual é o novo dia?|domingo|—|O novo dia é domingo.|sim|
|195|Helena chegou depois de Lucas. Quem chegou por último?|Helena|—|Helena chegou depois.|sim|
|196|O que quer dizer deixar pra lá nesse contexto: deixa pra lá, já resolvi?|não precisa continuar|—|—|—|
|197|Não foi o Pedro que pegou o casaco. Foi a Lara. Quem pegou?|Lara|—|—|—|
|198|Se alguém disse talvez, isso já é confirmação?|não|—|—|—|
|199|Caio chegou antes de João. Quem chegou primeiro?|Caio|—|Caio chegou primeiro.|sim|
|200|Tenho um horário marcado, mas esqueci o dia. Qual dia é?|pedir informação ou não saber|—|—|—|
