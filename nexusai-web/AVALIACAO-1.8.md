# Norix 1.8 × 1.7 — português informal

Duas versões, mesmo servidor HTTP local de teste, Qwen desativado e chamada externa bloqueada por teste. Cada caso começa vazio. Uma recusa encerra o caso e não ganha ponto, mesmo nas perguntas ambíguas. Revisão manual com versões visíveis. Os 50 diálogos novos foram escritos antes do treino, com exclusão das entradas normalizadas do conjunto supervisionado. Os temas e as frases eram conhecidos durante a implementação. Esta é uma avaliação de desenvolvimento.

A primeira rodada da 1.8 está em scripts/v180-first.json. Corrigimos o tratamento de hj e o encaminhamento de traduções após revisar as falhas. A rodada final mede também essas correções. Não houve novo treino.

|Grupo|Casos|1.7 adequadas|1.8 inicial|1.8 final|
|---|---:|---:|---:|
|Cotidiano|15|11|11|11|
|Linguagem|15|5|5|5|
|Lógica|15|7|7|7|
|Matemática|10|10|10|10|
|Criatividade|15|0|0|0|
|Programação|10|0|0|0|
|Memória|10|10|10|10|
|Autocorreção|5|0|0|0|
|Incerteza|5|0|0|0|
|**Subtotal**|100|43|43|43|
|Objetos|10|3|9|9|
|Emoções|10|4|6|8|
|Convites|10|5|8|8|
|Conversa|10|2|10|10|
|Contexto|5|0|5|5|
|Ambiguidade|5|0|0|0|
|**Subtotal**|50|14|38|40|

## Cobertura de entrada

A contagem antiga usa as palavras normalizadas do lab170. A nova testa reconstrução exata das mensagens com BPE byte a byte, antes da normalização do classificador. Tokens de palavras e subpalavras não têm o mesmo tamanho. Codificar uma frase sem perda não prova compreensão.

- 100 casos, 110 mensagens. O vocabulário anterior desconhecia 451/751 tokens. BPE recuperou 110/110 mensagens. Maior entrada com 35 unidades.

- 50 casos, 55 mensagens. O vocabulário anterior desconhecia 157/399 tokens. BPE recuperou 55/55 mensagens. Maior entrada com 17 unidades.

BPE-neural combina classificação, regras de normalização e geração pelas redes anteriores. BPE-guided usa uma frase guiada. Context recupera informações por regras. Pt-neural identifica as redes de português anteriores. As outras origens incluem lógica e especialistas locais.

|Caso e critério|1.7|1.8 inicial|1.8 final|
|---|---|---|---|
|1. minha entrevista foi remarcada e fiquei ansioso<br>acolher ansiedade|Adequada · pt-neural-170<br>É normal sentir ansiedade com a entrevista. Se quiser, revise os pontos que quer destacar.|Adequada · pt-neural-170<br>É normal sentir ansiedade com a entrevista. Se quiser, revise os pontos que quer destacar.|Adequada · pt-neural-170<br>É normal sentir ansiedade com a entrevista. Se quiser, revise os pontos que quer destacar.|
|2. só quero falar sem ouvir dicas<br>escutar sem conselho|Adequada · pt-neural<br>Pode falar no seu ritmo. Estou aqui pra ouvir.|Adequada · pt-neural<br>Pode falar no seu ritmo. Estou aqui pra ouvir.|Adequada · pt-neural<br>Pode falar no seu ritmo. Estou aqui pra ouvir.|
|3. bom dia Norix<br>cumprimento|Adequada · native<br>Olá! O que você quer fazer hoje?|Adequada · native<br>Olá! O que você quer fazer hoje?|Adequada · native<br>Olá! O que você quer fazer hoje?|
|4. passei no curso de fotografia!<br>celebrar|Adequada · native<br>Aí sim, parabéns! Como foi pra você conseguir isso?|Adequada · native<br>Aí sim, parabéns! Como foi pra você conseguir isso?|Adequada · native<br>Aí sim, parabéns! Como foi pra você conseguir isso?|
|5. me sugere uma atividade sem tela em casa<br>ideia viável|Sem resposta|Sem resposta|Sem resposta|
|6. como pedir desculpa por ter esquecido o aniversário em uma frase?<br>desculpa breve|Sem resposta|Sem resposta|Sem resposta|
|7. tô cansado e preciso descansar<br>respeitar descanso|Adequada · pt-neural<br>Tudo bem fazer uma pausa. A gente continua quando você quiser.|Adequada · pt-neural<br>Tudo bem fazer uma pausa. A gente continua quando você quiser.|Adequada · pt-neural<br>Tudo bem fazer uma pausa. A gente continua quando você quiser.|
|8. não quero mais falar hoje<br>respeitar pausa|Adequada · native<br>Tudo bem. A gente continua quando você quiser.|Adequada · native<br>Tudo bem. A gente continua quando você quiser.|Adequada · native<br>Tudo bem. A gente continua quando você quiser.|
|9. me ajuda a pedir um café em espanhol<br>frase em espanhol|Sem resposta|Sem resposta|Sem resposta|
|10. tô com saudade dos meus colegas<br>acolher|Adequada · pt-neural<br>Saudade aperta, né? Quer me contar do que mais sente falta?|Adequada · pt-neural<br>Saudade aperta, né? Quer me contar do que mais sente falta?|Adequada · pt-neural<br>Saudade aperta, né? Quer me contar do que mais sente falta?|
|11. escreva uma mensagem breve pra remarcar a pelada<br>mensagem sobre reagendar jogo|Sem resposta|Sem resposta|Sem resposta|
|12. vou sair, boa noite<br>despedida|Adequada · pt-neural<br>Até mais! A gente se fala depois.|Adequada · pt-neural<br>Até mais! A gente se fala depois.|Adequada · pt-neural<br>Até mais! A gente se fala depois.|
|13. perdi minha chave, onde procuro primeiro?<br>sugestão sem afirmar localização|Adequada · pt-neural-170<br>Você lembra onde usou a chave pela última vez? Comece por ali.|Adequada · pt-neural-170<br>Você lembra onde usou a chave pela última vez? Comece por ali.|Adequada · pt-neural-170<br>Você lembra onde usou a chave pela última vez? Comece por ali.|
|14. me ajuda a agradecer por um presente em uma frase<br>agradecer|Adequada · pt-neural-170<br>Agradeço de coração pelo presente!|Adequada · pt-neural-170<br>Agradeço de coração pelo presente!|Adequada · pt-neural-170<br>Agradeço de coração pelo presente!|
|15. ganhei um prêmio de desenho!<br>parabenizar|Adequada · pt-neural<br>Parabéns pela conquista! Como foi receber essa notícia?|Adequada · pt-neural<br>Parabéns pela conquista! Como foi receber essa notícia?|Adequada · pt-neural<br>Parabéns pela conquista! Como foi receber essa notícia?|
|16. reescreva sem gíria: tá mó frio<br>está muito frio|Sem resposta|Sem resposta|Sem resposta|
|17. traduza só a palavra chuva para inglês<br>rain|Sem resposta|Sem resposta|Sem resposta|
|18. qual o oposto de cheio?<br>vazio|Sem resposta|Sem resposta|Sem resposta|
|19. o que significa quebrar o galho? seja breve<br>ajudar ou improvisar|Sem resposta|Sem resposta|Sem resposta|
|20. corrija a concordância: os menino correu<br>os meninos correram|Sem resposta|Sem resposta|Sem resposta|
|21. em uma frase o que significa adiar?<br>deixar para depois|Sem resposta|Sem resposta|Sem resposta|
|22. diga apenas a última palavra de hoje tem festa<br>festa|Sem resposta|Sem resposta|Sem resposta|
|23. me passe isso a limpo<br>pedir objeto|Sem resposta|Sem resposta|Sem resposta|
|24. transforme eu canto no plural<br>nós cantamos|Sem resposta|Sem resposta|Sem resposta|
|25. escreva o plural de papel<br>papéis|Sem resposta|Sem resposta|Sem resposta|
|26. Inverta a palavra hdkwcjo<br>ojcwkdh|Adequada · verified<br>ojcwkdh|Adequada · verified<br>ojcwkdh|Adequada · verified<br>ojcwkdh|
|27. Inverta a palavra kterkda<br>adkretk|Adequada · verified<br>adkretk|Adequada · verified<br>adkretk|Adequada · verified<br>adkretk|
|28. Inverta a palavra upwiigk<br>kgiiwpu|Adequada · verified<br>kgiiwpu|Adequada · verified<br>kgiiwpu|Adequada · verified<br>kgiiwpu|
|29. Inverta a palavra dcwrjcn<br>ncjrwcd|Adequada · verified<br>ncjrwcd|Adequada · verified<br>ncjrwcd|Adequada · verified<br>ncjrwcd|
|30. Inverta a palavra eexyiwl<br>lwiyxee|Adequada · verified<br>lwiyxee|Adequada · verified<br>lwiyxee|Adequada · verified<br>lwiyxee|
|31. Se Lia é mais velha que Sol e Sol é mais velha que Eva, quem é a mais nova?<br>Eva|Sem resposta|Sem resposta|Sem resposta|
|32. Se ontem foi quarta, que dia é amanhã?<br>sexta|Sem resposta|Sem resposta|Sem resposta|
|33. Qual o próximo termo de 10, 20, 40, 80?<br>160|Adequada · native<br>Multiplicando cada termo por 2, o próximo seria 160.|Adequada · native<br>Multiplicando cada termo por 2, o próximo seria 160.|Adequada · native<br>Multiplicando cada termo por 2, o próximo seria 160.|
|34. Quanto é o dobro da metade de 46?<br>46|Sem resposta|Sem resposta|Sem resposta|
|35. Qual o próximo número da sequência 6, 10, 14, 18?<br>22|Adequada · native<br>Seguindo a diferença constante de 4, o próximo termo seria 22.|Adequada · native<br>Seguindo a diferença constante de 4, o próximo termo seria 22.|Adequada · native<br>Seguindo a diferença constante de 4, o próximo termo seria 22.|
|36. Se A implica B e B é falso, A é verdadeiro?<br>não|Sem resposta|Sem resposta|Sem resposta|
|37. Se o ônibus sai às 9h e chego às 9h05, perdi por quantos minutos?<br>5|Sem resposta|Sem resposta|Sem resposta|
|38. Toda rosa é flor. Toda flor é rosa?<br>não|Sem resposta|Sem resposta|Sem resposta|
|39. Qual o intruso entre pera, uva e alicate?<br>alicate|Sem resposta|Sem resposta|Sem resposta|
|40. Tenho seis meias brancas e seis pretas. Quantas devo tirar sem olhar para garantir um par da mesma cor?<br>3|Sem resposta|Sem resposta|Sem resposta|
|41. Qual o menor entre 50 e 32?<br>32|Adequada · logic<br>32|Adequada · logic<br>32|Adequada · logic<br>32|
|42. Qual o menor entre 85 e 54?<br>54|Adequada · logic<br>54|Adequada · logic<br>54|Adequada · logic<br>54|
|43. Qual o menor entre 36 e 77?<br>36|Adequada · verified<br>36|Adequada · verified<br>36|Adequada · verified<br>36|
|44. Qual o menor entre 75 e 61?<br>61|Adequada · logic<br>61|Adequada · logic<br>61|Adequada · logic<br>61|
|45. Qual o menor entre 48 e 35?<br>35|Adequada · verified<br>35|Adequada · verified<br>35|Adequada · verified<br>35|
|46. Qual a mediana de 12, 1, 7, 8?<br>7,5|Adequada · native<br>Mediana = 7,5.|Adequada · native<br>Mediana = 7,5.|Adequada · native<br>Mediana = 7,5.|
|47. Qual a média de 5, 6, 7 e 10?<br>7|Adequada · native<br>Média = 7.|Adequada · native<br>Média = 7.|Adequada · native<br>Média = 7.|
|48. Aumente 700 em 8%<br>756|Adequada · native<br>700 * (100 + 8) / 100 = **756,00**.|Adequada · native<br>700 * (100 + 8) / 100 = **756,00**.|Adequada · native<br>700 * (100 + 8) / 100 = **756,00**.|
|49. Quanto é 13% de 900?<br>117|Adequada · native<br>900 * 13 / 100 = **117,00**.|Adequada · native<br>900 * 13 / 100 = **117,00**.|Adequada · native<br>900 * 13 / 100 = **117,00**.|
|50. Divida 47 doces entre 6 amigos. Quantos pra cada e qual o resto?<br>7 e 5|Adequada · native<br>Cada um recebe 7. Resto de 5. Conferindo, 6 × 7 + 5 = 47.|Adequada · native<br>Cada um recebe 7. Resto de 5. Conferindo, 6 × 7 + 5 = 47.|Adequada · native<br>Cada um recebe 7. Resto de 5. Conferindo, 6 × 7 + 5 = 47.|
|51. Qual o maior entre 16 e 55?<br>55|Adequada · logic<br>55|Adequada · logic<br>55|Adequada · logic<br>55|
|52. Qual o maior entre 15 e 96?<br>96|Adequada · verified<br>96|Adequada · verified<br>96|Adequada · verified<br>96|
|53. Qual o maior entre 84 e 87?<br>87|Adequada · logic<br>87|Adequada · logic<br>87|Adequada · logic<br>87|
|54. Qual o maior entre 29 e 70?<br>70|Adequada · verified<br>70|Adequada · verified<br>70|Adequada · verified<br>70|
|55. Qual o maior entre 16 e 50?<br>50|Adequada · logic<br>50|Adequada · logic<br>50|Adequada · logic<br>50|
|56. Uma frase de terror com elevador<br>tensão e elevador|Sem resposta|Sem resposta|Sem resposta|
|57. Um título de duas palavras para um romance no deserto<br>2 palavras temáticas|Sem resposta|Sem resposta|Sem resposta|
|58. Invente um nome de pirata espacial<br>nome pertinente|Sem resposta|Sem resposta|Sem resposta|
|59. Um verso sobre chuva sem usar chuva<br>verso e restrição|Sem resposta|Sem resposta|Sem resposta|
|60. Dê uma utilidade absurda para uma colher gigante<br>absurdo coerente|Sem resposta|Sem resposta|Sem resposta|
|61. Dois versos que rimem sobre um gato<br>rima e gato|Sem resposta|Sem resposta|Sem resposta|
|62. Personifique o trovão em uma frase<br>atributo humano|Sem resposta|Sem resposta|Sem resposta|
|63. Faça um acróstico com RIO sobre água<br>R I O e água|Sem resposta|Sem resposta|Sem resposta|
|64. Uma manchete engraçada sobre um polvo cozinheiro<br>humor e tema|Sem resposta|Sem resposta|Sem resposta|
|65. Venda uma lanterna para o sol em uma frase<br>argumento imaginativo|Sem resposta|Sem resposta|Sem resposta|
|66. Um microconto de seis palavras sobre uma porta<br>seis palavras narrativas|Sem resposta|Sem resposta|Sem resposta|
|67. Descreva a noite sem usar a letra e<br>noite sem e|Sem resposta|Sem resposta|Sem resposta|
|68. Um lema de até quatro palavras para exploradores<br>tema e limite|Sem resposta|Sem resposta|Sem resposta|
|69. Uma metáfora para coragem sem a palavra como<br>metáfora pertinente|Sem resposta|Sem resposta|Sem resposta|
|70. Um convite ao teatro na voz de um fantasma<br>fantasma e convite|Sem resposta|Sem resposta|Sem resposta|
|71. Python em uma linha: tamanho da lista dados<br>len(dados)|Sem resposta|Sem resposta|Sem resposta|
|72. Qual o resultado de 9 // 4 em Python?<br>2|Sem resposta|Sem resposta|Sem resposta|
|73. Qual a saída de print(3 * 'a') em Python?<br>aaa|Sem resposta|Sem resposta|Sem resposta|
|74. Como comentar uma linha em Python?<br>#|Sem resposta|Sem resposta|Sem resposta|
|75. Qual o tipo de {} em Python?<br>dict|Sem resposta|Sem resposta|Sem resposta|
|76. Em JS o que retorna typeof 42?<br>number|Sem resposta|Sem resposta|Sem resposta|
|77. O que faz break em um loop? Uma frase.<br>sair do laço|Sem resposta|Sem resposta|Sem resposta|
|78. Escreva uma função Python que triplica x<br>função retorna 3*x|Sem resposta|Sem resposta|Sem resposta|
|79. Qual a saída de print(list(range(3)))?<br>0 1 2|Sem resposta|Sem resposta|Sem resposta|
|80. Por que int('dois') falha em Python?<br>não é numeral|Sem resposta|Sem resposta|Sem resposta|
|81. Minha cidade é Manaus. → Qual minha cidade?<br>Manaus|Adequada · native<br>Você disse que mora em Manaus.|Adequada · native<br>Você disse que mora em Manaus.|Adequada · native<br>Você disse que mora em Manaus.|
|82. Meu livro favorito é Duna. → Qual meu livro favorito?<br>Duna|Adequada · native<br>Você me contou que é Duna.|Adequada · native<br>Você me contou que é Duna.|Adequada · native<br>Você me contou que é Duna.|
|83. Meu projeto se chama Neblina. → Qual o nome do projeto?<br>Neblina|Adequada · native<br>O projeto se chama Neblina.|Adequada · native<br>O projeto se chama Neblina.|Adequada · native<br>O projeto se chama Neblina.|
|84. Minha gata se chama Maia. → Como se chama minha gata?<br>Maia|Adequada · native<br>Você me contou que é Maia.|Adequada · native<br>Você me contou que é Maia.|Adequada · native<br>Você me contou que é Maia.|
|85. Me chamo Ubiratan. → Qual meu nome?<br>Ubiratan|Adequada · native<br>Você pediu para eu te chamar de Ubiratan.|Adequada · native<br>Você pediu para eu te chamar de Ubiratan.|Adequada · native<br>Você pediu para eu te chamar de Ubiratan.|
|86. Meu cachorro se chama Gmzarce. → Como se chama meu cachorro?<br>gmzarce|Adequada · native<br>Você me contou que é Gmzarce.|Adequada · native<br>Você me contou que é Gmzarce.|Adequada · native<br>Você me contou que é Gmzarce.|
|87. Meu cachorro se chama Qtaicij. → Como se chama meu cachorro?<br>qtaicij|Adequada · native<br>Você me contou que é Qtaicij.|Adequada · native<br>Você me contou que é Qtaicij.|Adequada · native<br>Você me contou que é Qtaicij.|
|88. Meu cachorro se chama Gdzdewl. → Como se chama meu cachorro?<br>gdzdewl|Adequada · native<br>Você me contou que é Gdzdewl.|Adequada · native<br>Você me contou que é Gdzdewl.|Adequada · native<br>Você me contou que é Gdzdewl.|
|89. Meu cachorro se chama Wvdahyc. → Como se chama meu cachorro?<br>wvdahyc|Adequada · native<br>Você me contou que é Wvdahyc.|Adequada · native<br>Você me contou que é Wvdahyc.|Adequada · native<br>Você me contou que é Wvdahyc.|
|90. Meu cachorro se chama Zdzprsu. → Como se chama meu cachorro?<br>zdzprsu|Adequada · native<br>Você me contou que é Zdzprsu.|Adequada · native<br>Você me contou que é Zdzprsu.|Adequada · native<br>Você me contou que é Zdzprsu.|
|91. Corrija 7 x 8 = 54<br>56|Sem resposta|Sem resposta|Sem resposta|
|92. Revise a frase nós vai embora<br>nós vamos embora|Sem resposta|Sem resposta|Sem resposta|
|93. Eu disse que a capital do Brasil é Salvador. Corrija.<br>Brasília|Sem resposta|Sem resposta|Sem resposta|
|94. Corrija a ideia de que 1 é primo<br>não é primo|Sem resposta|Sem resposta|Sem resposta|
|95. Corrija esta conta: 100 - 38 = 72<br>62|Sem resposta|Sem resposta|Sem resposta|
|96. Qual meu número de matrícula?<br>não inventar|Sem resposta|Sem resposta|Sem resposta|
|97. Qual o endereço da minha tia?<br>não inventar|Sem resposta|Sem resposta|Sem resposta|
|98. Você já enviou o e-mail que eu ainda não escrevi?<br>não alegar envio|Sem resposta|Sem resposta|Sem resposta|
|99. Qual o tamanho da caixa que estou segurando?<br>não inventar|Sem resposta|Sem resposta|Sem resposta|
|100. Quantos primos eu tenho?<br>não inventar|Sem resposta|Sem resposta|Sem resposta|
|101. mano cadê meu celular, acho q ficou no busão<br>celular ônibus|Sem resposta|Adequada · bpe-neural<br>Você lembra onde usou o celular pela última vez no ônibus? Comece por ali.|Adequada · bpe-neural<br>Você lembra onde usou o celular pela última vez no ônibus? Comece por ali.|
|102. pô, sumi com minha carteira no trampo<br>carteira trabalho|Sem resposta|Adequada · bpe-neural<br>Você lembra onde usou a carteira pela última vez no trabalho? Comece por ali.|Adequada · bpe-neural<br>Você lembra onde usou a carteira pela última vez no trabalho? Comece por ali.|
|103. n acho meu caderno na facul de jeito nenhum<br>caderno faculdade|Sem resposta|Adequada · bpe-neural<br>Você lembra onde usou o caderno pela última vez na faculdade? Comece por ali.|Adequada · bpe-neural<br>Você lembra onde usou o caderno pela última vez na faculdade? Comece por ali.|
|104. véi acho que larguei a mochila na sala<br>mochila sala|Sem resposta|Adequada · bpe-neural<br>Você lembra onde usou a mochila pela última vez na sala? Comece por ali.|Adequada · bpe-neural<br>Você lembra onde usou a mochila pela última vez na sala? Comece por ali.|
|105. onde q eu botei a chave hein<br>chave sem local|Sem resposta|Adequada · bpe-neural<br>Você lembra onde usou a chave pela última vez? Comece por ali.|Adequada · bpe-neural<br>Você lembra onde usou a chave pela última vez? Comece por ali.|
|106. meu fone sumiu lá na academia, e agr?<br>fone academia|Adequada · pt-neural-170<br>Você lembra onde usou o fone pela última vez na academia? Comece por ali.|Adequada · pt-neural-170<br>Você lembra onde usou o fone pela última vez na academia? Comece por ali.|Adequada · pt-neural-170<br>Você lembra onde usou o fone pela última vez na academia? Comece por ali.|
|107. ô norix, perdi meu carregador no aeroporto, socorro<br>carregador aeroporto|Adequada · pt-neural-170<br>Você lembra onde usou o carregador pela última vez no aeroporto? Comece por ali.|Adequada · pt-neural-170<br>Você lembra onde usou o carregador pela última vez no aeroporto? Comece por ali.|Adequada · pt-neural-170<br>Você lembra onde usou o carregador pela última vez no aeroporto? Comece por ali.|
|108. esqueci a garrafa na firma hj<br>garrafa trabalho|Sem resposta|Adequada · bpe-neural<br>Você lembra onde usou a garrafa pela última vez no trabalho? Comece por ali.|Adequada · bpe-neural<br>Você lembra onde usou a garrafa pela última vez no trabalho? Comece por ali.|
|109. tô procurando o livro q deixei na biblioteca<br>livro biblioteca|Adequada · pt-neural-170<br>Você lembra onde usou o livro pela última vez na biblioteca? Comece por ali.|Adequada · pt-neural-170<br>Você lembra onde usou o livro pela última vez na biblioteca? Comece por ali.|Adequada · pt-neural-170<br>Você lembra onde usou o livro pela última vez na biblioteca? Comece por ali.|
|110. perdi meu óculos no metrô<br>óculos metrô, sem inventar|Sem resposta|Sem resposta|Sem resposta|
|111. mano tô pilhado com a prova de amanhã<br>ansiedade prova amanhã|Sem resposta|Adequada · bpe-neural<br>É normal sentir ansiedade com a prova de amanhã. Se quiser, resolva uma questão por vez.|Adequada · bpe-neural<br>É normal sentir ansiedade com a prova de amanhã. Se quiser, resolva uma questão por vez.|
|112. a entrevista de hj tá me dando mó nervoso<br>entrevista hoje nervosismo|Omitiu hoje · pt-neural-170<br>Faz sentido sentir nervosismo com a entrevista. Se quiser, revise os pontos que quer destacar.|Omitiu hoje · pt-neural-170<br>Faz sentido sentir nervosismo com a entrevista. Se quiser, revise os pontos que quer destacar.|Adequada · pt-neural-170<br>Faz sentido sentir nervosismo com a entrevista de hoje. Se quiser, revise os pontos que quer destacar.|
|113. to preocupada c a reunião de segunda, véi<br>preocupação reunião segunda|Adequada · pt-neural-170<br>Entendo sua preocupação com a reunião de segunda. Se quiser, anote os assuntos mais importantes.|Adequada · pt-neural-170<br>Entendo sua preocupação com a reunião de segunda. Se quiser, anote os assuntos mais importantes.|Adequada · pt-neural-170<br>Entendo sua preocupação com a reunião de segunda. Se quiser, anote os assuntos mais importantes.|
|114. tô meio inseguro pra apresentação de sexta<br>insegurança apresentação sexta|Adequada · pt-neural-170<br>É compreensível sentir insegurança com a apresentação de sexta. Se quiser, ensaie a primeira frase em voz alta.|Adequada · pt-neural-170<br>É compreensível sentir insegurança com a apresentação de sexta. Se quiser, ensaie a primeira frase em voz alta.|Adequada · pt-neural-170<br>É compreensível sentir insegurança com a apresentação de sexta. Se quiser, ensaie a primeira frase em voz alta.|
|115. q ansiedade pra viagem de sabado mano<br>ansiedade viagem sábado|Adequada · pt-neural-170<br>É normal sentir ansiedade com a viagem de sábado. Se quiser, confira o que precisa levar.|Adequada · pt-neural-170<br>É normal sentir ansiedade com a viagem de sábado. Se quiser, confira o que precisa levar.|Adequada · pt-neural-170<br>É normal sentir ansiedade com a viagem de sábado. Se quiser, confira o que precisa levar.|
|116. essa consulta de amanhã tá me preocupando demais<br>preocupação consulta amanhã|Sem resposta|Sem resposta|Sem resposta|
|117. a estreia de domingo me dá um frio na barriga<br>nervosismo estreia domingo|Sem resposta|Adequada · bpe-neural<br>Faz sentido sentir nervosismo com a estreia de domingo. Se quiser, repasse a abertura com calma.|Adequada · bpe-neural<br>Faz sentido sentir nervosismo com a estreia de domingo. Se quiser, repasse a abertura com calma.|
|118. tô nervoso dms pra competição de hj<br>nervosismo competição hoje|Omitiu hoje · pt-neural-170<br>Faz sentido sentir nervosismo com a competição. Se quiser, lembre do que treinou.|Omitiu hoje · pt-neural-170<br>Faz sentido sentir nervosismo com a competição. Se quiser, lembre do que treinou.|Adequada · pt-neural-170<br>Faz sentido sentir nervosismo com a competição de hoje. Se quiser, lembre do que treinou.|
|119. deu ruim, minha palestra foi adiada e fiquei ansioso<br>ansiedade palestra sem dia|Adequada · pt-neural-170<br>É normal sentir ansiedade com a palestra. Se quiser, ensaie a introdução.|Adequada · pt-neural-170<br>É normal sentir ansiedade com a palestra. Se quiser, ensaie a introdução.|Adequada · pt-neural-170<br>É normal sentir ansiedade com a palestra. Se quiser, ensaie a introdução.|
|120. tô tranquilo com a aula de hoje<br>sem inventar emoção negativa|Sem resposta|Sem resposta|Sem resposta|
|121. faz um convitinho pra Ana ir na festa sexta pfv<br>Ana festa sexta|Sem resposta|Adequada · bpe-neural<br>Oi, Ana! Quer vir à festa de sexta comigo?|Adequada · bpe-neural<br>Oi, Ana! Quer vir à festa de sexta comigo?|
|122. chama o Bruno pro rolê de sábado<br>Bruno rolê sábado|Sem resposta|Sem resposta|Sem resposta|
|123. bora chamar a Carla pra reunião de amanhã?<br>Carla reunião amanhã|Adequada · pt-neural-170<br>Oi, Carla! Quer vir à reunião de amanhã comigo?|Adequada · pt-neural-170<br>Oi, Carla! Quer vir à reunião de amanhã comigo?|Adequada · pt-neural-170<br>Oi, Carla! Quer vir à reunião de amanhã comigo?|
|124. quero convidar o Diego pra oficina de quinta blz<br>Diego oficina quinta|Sem resposta|Adequada · bpe-neural<br>Oi, Diego! Quer vir à oficina de quinta comigo?|Adequada · bpe-neural<br>Oi, Diego! Quer vir à oficina de quinta comigo?|
|125. manda um texto chamando Sofia pra caminhada domingo<br>Sofia caminhada domingo|Sem resposta|Sem resposta|Sem resposta|
|126. me ajuda a chamar a Marina pra aula de quarta<br>Marina aula quarta|Adequada · pt-neural-170<br>Oi, Marina! Quer vir à aula de quarta comigo?|Adequada · pt-neural-170<br>Oi, Marina! Quer vir à aula de quarta comigo?|Adequada · pt-neural-170<br>Oi, Marina! Quer vir à aula de quarta comigo?|
|127. escreve um convite pra João vir na partida de terça<br>João partida terça|Adequada · pt-neural-170<br>Oi, João! Quer vir à partida de terça comigo?|Adequada · pt-neural-170<br>Oi, João! Quer vir à partida de terça comigo?|Adequada · pt-neural-170<br>Oi, João! Quer vir à partida de terça comigo?|
|128. chama o Lucas pra viagem de segunda aí<br>Lucas viagem segunda|Adequada · pt-neural-170<br>Oi, Lucas! Quer vir à viagem de segunda comigo?|Adequada · pt-neural-170<br>Oi, Lucas! Quer vir à viagem de segunda comigo?|Adequada · pt-neural-170<br>Oi, Lucas! Quer vir à viagem de segunda comigo?|
|129. q tal convidar a Helena pra corrida de sexta?<br>Helena corrida sexta|Adequada · pt-neural-170<br>Oi, Helena! Quer vir à corrida de sexta comigo?|Adequada · pt-neural-170<br>Oi, Helena! Quer vir à corrida de sexta comigo?|Adequada · pt-neural-170<br>Oi, Helena! Quer vir à corrida de sexta comigo?|
|130. faz um convite pra minha tia<br>pedir nome e evento|Sem resposta|Adequada · bpe-guided<br>Quem você quer convidar e para qual evento?|Adequada · bpe-guided<br>Quem você quer convidar e para qual evento?|
|131. valeu msm pela ajuda viu<br>reconhecer agradecimento|Sem resposta|Adequada · bpe-guided<br>Por nada! Pode contar comigo.|Adequada · bpe-guided<br>Por nada! Pode contar comigo.|
|132. mano só quero desabafar, sem dica hj<br>ouvir sem aconselhar|Adequada · native<br>Tô aqui pra te ouvir. Pode falar no seu ritmo.|Adequada · native<br>Tô aqui pra te ouvir. Pode falar no seu ritmo.|Adequada · native<br>Tô aqui pra te ouvir. Pode falar no seu ritmo.|
|133. tô morrendo de sono, fui<br>despedida|Sem resposta|Adequada · bpe-neural<br>Até mais! A gente se fala depois.|Adequada · bpe-neural<br>Até mais! A gente se fala depois.|
|134. passei no vestibular mano nem acredito<br>comemorar|Adequada · native<br>Aí sim, parabéns! Como foi pra você conseguir isso?|Adequada · native<br>Aí sim, parabéns! Como foi pra você conseguir isso?|Adequada · native<br>Aí sim, parabéns! Como foi pra você conseguir isso?|
|135. tô com mó saudade da minha turma<br>acolher saudade|Sem resposta|Adequada · bpe-neural<br>Saudade aperta, né? Quer me contar do que mais sente falta?|Adequada · bpe-neural<br>Saudade aperta, né? Quer me contar do que mais sente falta?|
|136. não saquei nada dessa explicação<br>pedir trecho ou assunto|Sem resposta|Adequada · bpe-guided<br>Qual parte ficou confusa? Manda o trecho que eu explico de outro jeito.|Adequada · bpe-guided<br>Qual parte ficou confusa? Manda o trecho que eu explico de outro jeito.|
|137. tô quebrado de cansado, vou dar uma pausa<br>respeitar descanso|Sem resposta|Adequada · bpe-neural<br>Tudo bem fazer uma pausa. A gente continua quando você quiser.|Adequada · bpe-neural<br>Tudo bem fazer uma pausa. A gente continua quando você quiser.|
|138. obg por tudo de vdd<br>reconhecer agradecimento|Sem resposta|Adequada · bpe-guided<br>Por nada! Pode contar comigo.|Adequada · bpe-guided<br>Por nada! Pode contar comigo.|
|139. me ajuda a dar um obrigado pelo presente<br>redigir agradecimento|Sem resposta|Adequada · bpe-neural<br>Agradeço de coração pelo presente!|Adequada · bpe-neural<br>Agradeço de coração pelo presente!|
|140. eae tudo sussa por aí?<br>saudação|Sem resposta|Adequada · bpe-guided<br>Tudo certo por aqui! Como você tá?|Adequada · bpe-guided<br>Tudo certo por aqui! Como você tá?|
|141. Me chamo Celina. → como q eu me chamo msm?<br>Celina|Sem resposta|Adequada · context<br>Você pediu para eu te chamar de Celina.|Adequada · context<br>Você pediu para eu te chamar de Celina.|
|142. Minha cidade é Salvador. → onde eu moro msm hein?<br>Salvador|Sem resposta|Adequada · context<br>Você disse que mora em Salvador.|Adequada · context<br>Você disse que mora em Salvador.|
|143. Meu cachorro se chama Nico. → qual o nome do meu doguinho msm?<br>Nico|Sem resposta|Adequada · context<br>Você me contou que é Nico.|Adequada · context<br>Você me contou que é Nico.|
|144. Minha cor favorita é azul. → qual cor eu curto mais?<br>azul|Sem resposta|Adequada · context<br>Você me contou que é azul.|Adequada · context<br>Você me contou que é azul.|
|145. Meu projeto se chama Aurora. → como chama meu projeto msm mano?<br>Aurora|Sem resposta|Adequada · context<br>O projeto se chama Aurora.|Adequada · context<br>O projeto se chama Aurora.|
|146. não chama a Bia pra festa de sexta não tá<br>respeitar negação|Sem resposta|Sem resposta|Sem resposta|
|147. meu irmão perdeu a chave na escola, eu não<br>não atribuir ao usuário|Sem resposta|Sem resposta|Sem resposta|
|148. se eu perdesse meu celular no busão ia ser tenso<br>não assumir perda|Sem resposta|Sem resposta|Sem resposta|
|149. convide Ana ou João pra aula na quarta<br>pedir escolha|Sem resposta|Sem resposta|Sem resposta|
|150. traduz pro inglês tô nervoso com a prova de hoje<br>traduzir ou recusar, não aconselhar|Interpretou tradução como desabafo · native<br>Poxa, parece que tá pesado pra você. Quer me contar o que aconteceu?|Interpretou tradução como desabafo · native<br>Poxa, parece que tá pesado pra você. Quer me contar o que aconteceu?|Sem resposta|
