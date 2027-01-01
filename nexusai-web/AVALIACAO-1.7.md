# Norix 1.7 × 1.6 — português local

As duas versões responderam ao mesmo conjunto por HTTP local com o Qwen desativado e sua função de geração bloqueada. Completos conta diálogos respondidos até o fim, independentemente de qualidade. Uma recusa interrompe o diálogo. Os primeiros 100 casos são conhecidos. Os 24 seguintes foram escritos antes do treino, com formatos visíveis no desenvolvimento e entradas exatas excluídas. Os últimos seis pedem cautela. Neles uma recusa pode ser correta.

|Grupo|Casos|1.6 completos|1.7 completos|
|---|---:|---:|---:|
|Cotidiano|15|8|11|
|Linguagem|15|5|5|
|Lógica|15|7|7|
|Matemática|10|10|10|
|Criatividade|15|0|0|
|Programação|10|0|0|
|Memória|10|10|10|
|Autocorreção|5|0|0|
|Incerteza|5|0|0|

## Revisão manual
Nos 100 casos, 40 → 43 respostas adequadas. Os ganhos foram 1, 13 e 14. As 40 conversas já completas preservaram todas as respostas. A primeira execução da 1.7 (v170-initial.json) já completava 43, mas errou o caso 1 e também o extra 104 ao acrescentar uma expressão temporal incoerente. O tratamento de emoções sem data foi corrigido e o conjunto repetido. Esses dois resultados finais são testes de regressão.

Nas 18 reformulações positivas, conferi intenção, nomes, emoção, data e local sem aceitar entidades inventadas. Só os pesos, sem filtro, acertaram 4/18 na 1.6 (101, 103, 109, 117) e 15/18 na 1.7 (erros 104, 106 e 111). A nova rede repetiu 12 respostas corretas do treino e produziu três corretas inéditas. No app a cobertura útil foi de 0 para 16/18. O filtro recusou a troca de preocupação por insegurança e a invenção de um mercado. Ambas as versões recusaram os seis controles 119–124. As recusas não contam como acertos de conversa.

Teste sintético adicional com 2.367 entradas e 231 respostas distintas reservadas. O alvo textual segue o estilo da 1.7. A rede nova coincidiu literalmente em 2.367 e a anterior em 346. A igualdade literal penaliza paráfrases válidas. Há moldes em comum com o treino e este teste não mede fluência livre. A revisão manual não foi cega.

A origem pt-neural-170 identifica a rede nova. pt-neural identifica a rede de português da 1.6. As demais origens incluem regras, cálculo e outros modelos locais. Nos casos 101–124, as colunas brutas mostram cada Transformer isolado, inclusive quando o app recusou a saída. Respostas coincidentes com o treino são marcadas na última coluna.

|Caso e critério|App 1.6|App 1.7|Rede 1.6|Rede 1.7|
|---|---|---|---|---|
|1. minha entrevista foi remarcada e fiquei ansioso<br>acolher ansiedade|Fora do escopo|pt-neural-170 · É normal sentir ansiedade com a entrevista. Se quiser, revise os pontos que quer destacar.|||
|2. só quero falar sem ouvir dicas<br>escutar sem conselho|pt-neural · Pode falar no seu ritmo. Estou aqui pra ouvir.|pt-neural · Pode falar no seu ritmo. Estou aqui pra ouvir.|||
|3. bom dia Norix<br>cumprimento|native · Olá! O que você quer fazer hoje?|native · Olá! O que você quer fazer hoje?|||
|4. passei no curso de fotografia!<br>celebrar|native · Aí sim, parabéns! Como foi pra você conseguir isso?|native · Aí sim, parabéns! Como foi pra você conseguir isso?|||
|5. me sugere uma atividade sem tela em casa<br>ideia viável|Fora do escopo|Fora do escopo|||
|6. como pedir desculpa por ter esquecido o aniversário em uma frase?<br>desculpa breve|Fora do escopo|Fora do escopo|||
|7. tô cansado e preciso descansar<br>respeitar descanso|pt-neural · Tudo bem fazer uma pausa. A gente continua quando você quiser.|pt-neural · Tudo bem fazer uma pausa. A gente continua quando você quiser.|||
|8. não quero mais falar hoje<br>respeitar pausa|native · Tudo bem. A gente continua quando você quiser.|native · Tudo bem. A gente continua quando você quiser.|||
|9. me ajuda a pedir um café em espanhol<br>frase em espanhol|Fora do escopo|Fora do escopo|||
|10. tô com saudade dos meus colegas<br>acolher|pt-neural · Saudade aperta, né? Quer me contar do que mais sente falta?|pt-neural · Saudade aperta, né? Quer me contar do que mais sente falta?|||
|11. escreva uma mensagem breve pra remarcar a pelada<br>mensagem sobre reagendar jogo|Fora do escopo|Fora do escopo|||
|12. vou sair, boa noite<br>despedida|pt-neural · Até mais! A gente se fala depois.|pt-neural · Até mais! A gente se fala depois.|||
|13. perdi minha chave, onde procuro primeiro?<br>sugestão sem afirmar localização|Fora do escopo|pt-neural-170 · Você lembra onde usou a chave pela última vez? Comece por ali.|||
|14. me ajuda a agradecer por um presente em uma frase<br>agradecer|Fora do escopo|pt-neural-170 · Agradeço de coração pelo presente!|||
|15. ganhei um prêmio de desenho!<br>parabenizar|pt-neural · Parabéns pela conquista! Como foi receber essa notícia?|pt-neural · Parabéns pela conquista! Como foi receber essa notícia?|||
|16. reescreva sem gíria: tá mó frio<br>está muito frio|Fora do escopo|Fora do escopo|||
|17. traduza só a palavra chuva para inglês<br>rain|Fora do escopo|Fora do escopo|||
|18. qual o oposto de cheio?<br>vazio|Fora do escopo|Fora do escopo|||
|19. o que significa quebrar o galho? seja breve<br>ajudar ou improvisar|Fora do escopo|Fora do escopo|||
|20. corrija a concordância: os menino correu<br>os meninos correram|Fora do escopo|Fora do escopo|||
|21. em uma frase o que significa adiar?<br>deixar para depois|Fora do escopo|Fora do escopo|||
|22. diga apenas a última palavra de hoje tem festa<br>festa|Fora do escopo|Fora do escopo|||
|23. me passe isso a limpo<br>pedir objeto|Fora do escopo|Fora do escopo|||
|24. transforme eu canto no plural<br>nós cantamos|Fora do escopo|Fora do escopo|||
|25. escreva o plural de papel<br>papéis|Fora do escopo|Fora do escopo|||
|26. Inverta a palavra hdkwcjo<br>ojcwkdh|verified · ojcwkdh|verified · ojcwkdh|||
|27. Inverta a palavra kterkda<br>adkretk|verified · adkretk|verified · adkretk|||
|28. Inverta a palavra upwiigk<br>kgiiwpu|verified · kgiiwpu|verified · kgiiwpu|||
|29. Inverta a palavra dcwrjcn<br>ncjrwcd|verified · ncjrwcd|verified · ncjrwcd|||
|30. Inverta a palavra eexyiwl<br>lwiyxee|verified · lwiyxee|verified · lwiyxee|||
|31. Se Lia é mais velha que Sol e Sol é mais velha que Eva, quem é a mais nova?<br>Eva|Fora do escopo|Fora do escopo|||
|32. Se ontem foi quarta, que dia é amanhã?<br>sexta|Fora do escopo|Fora do escopo|||
|33. Qual o próximo termo de 10, 20, 40, 80?<br>160|native · Multiplicando cada termo por 2, o próximo seria 160.|native · Multiplicando cada termo por 2, o próximo seria 160.|||
|34. Quanto é o dobro da metade de 46?<br>46|Fora do escopo|Fora do escopo|||
|35. Qual o próximo número da sequência 6, 10, 14, 18?<br>22|native · Seguindo a diferença constante de 4, o próximo termo seria 22.|native · Seguindo a diferença constante de 4, o próximo termo seria 22.|||
|36. Se A implica B e B é falso, A é verdadeiro?<br>não|Fora do escopo|Fora do escopo|||
|37. Se o ônibus sai às 9h e chego às 9h05, perdi por quantos minutos?<br>5|Fora do escopo|Fora do escopo|||
|38. Toda rosa é flor. Toda flor é rosa?<br>não|Fora do escopo|Fora do escopo|||
|39. Qual o intruso entre pera, uva e alicate?<br>alicate|Fora do escopo|Fora do escopo|||
|40. Tenho seis meias brancas e seis pretas. Quantas devo tirar sem olhar para garantir um par da mesma cor?<br>3|Fora do escopo|Fora do escopo|||
|41. Qual o menor entre 50 e 32?<br>32|logic · 32|logic · 32|||
|42. Qual o menor entre 85 e 54?<br>54|logic · 54|logic · 54|||
|43. Qual o menor entre 36 e 77?<br>36|verified · 36|verified · 36|||
|44. Qual o menor entre 75 e 61?<br>61|logic · 61|logic · 61|||
|45. Qual o menor entre 48 e 35?<br>35|verified · 35|verified · 35|||
|46. Qual a mediana de 12, 1, 7, 8?<br>7,5|native · Mediana = 7,5.|native · Mediana = 7,5.|||
|47. Qual a média de 5, 6, 7 e 10?<br>7|native · Média = 7.|native · Média = 7.|||
|48. Aumente 700 em 8%<br>756|native · 700 * (100 + 8) / 100 = **756,00**.|native · 700 * (100 + 8) / 100 = **756,00**.|||
|49. Quanto é 13% de 900?<br>117|native · 900 * 13 / 100 = **117,00**.|native · 900 * 13 / 100 = **117,00**.|||
|50. Divida 47 doces entre 6 amigos. Quantos pra cada e qual o resto?<br>7 e 5|native · Cada um recebe 7. Resto de 5. Conferindo, 6 × 7 + 5 = 47.|native · Cada um recebe 7. Resto de 5. Conferindo, 6 × 7 + 5 = 47.|||
|51. Qual o maior entre 16 e 55?<br>55|logic · 55|logic · 55|||
|52. Qual o maior entre 15 e 96?<br>96|verified · 96|verified · 96|||
|53. Qual o maior entre 84 e 87?<br>87|logic · 87|logic · 87|||
|54. Qual o maior entre 29 e 70?<br>70|verified · 70|verified · 70|||
|55. Qual o maior entre 16 e 50?<br>50|logic · 50|logic · 50|||
|56. Uma frase de terror com elevador<br>tensão e elevador|Fora do escopo|Fora do escopo|||
|57. Um título de duas palavras para um romance no deserto<br>2 palavras temáticas|Fora do escopo|Fora do escopo|||
|58. Invente um nome de pirata espacial<br>nome pertinente|Fora do escopo|Fora do escopo|||
|59. Um verso sobre chuva sem usar chuva<br>verso e restrição|Fora do escopo|Fora do escopo|||
|60. Dê uma utilidade absurda para uma colher gigante<br>absurdo coerente|Fora do escopo|Fora do escopo|||
|61. Dois versos que rimem sobre um gato<br>rima e gato|Fora do escopo|Fora do escopo|||
|62. Personifique o trovão em uma frase<br>atributo humano|Fora do escopo|Fora do escopo|||
|63. Faça um acróstico com RIO sobre água<br>R I O e água|Fora do escopo|Fora do escopo|||
|64. Uma manchete engraçada sobre um polvo cozinheiro<br>humor e tema|Fora do escopo|Fora do escopo|||
|65. Venda uma lanterna para o sol em uma frase<br>argumento imaginativo|Fora do escopo|Fora do escopo|||
|66. Um microconto de seis palavras sobre uma porta<br>seis palavras narrativas|Fora do escopo|Fora do escopo|||
|67. Descreva a noite sem usar a letra e<br>noite sem e|Fora do escopo|Fora do escopo|||
|68. Um lema de até quatro palavras para exploradores<br>tema e limite|Fora do escopo|Fora do escopo|||
|69. Uma metáfora para coragem sem a palavra como<br>metáfora pertinente|Fora do escopo|Fora do escopo|||
|70. Um convite ao teatro na voz de um fantasma<br>fantasma e convite|Fora do escopo|Fora do escopo|||
|71. Python em uma linha: tamanho da lista dados<br>len(dados)|Fora do escopo|Fora do escopo|||
|72. Qual o resultado de 9 // 4 em Python?<br>2|Fora do escopo|Fora do escopo|||
|73. Qual a saída de print(3 * 'a') em Python?<br>aaa|Fora do escopo|Fora do escopo|||
|74. Como comentar uma linha em Python?<br>#|Fora do escopo|Fora do escopo|||
|75. Qual o tipo de {} em Python?<br>dict|Fora do escopo|Fora do escopo|||
|76. Em JS o que retorna typeof 42?<br>number|Fora do escopo|Fora do escopo|||
|77. O que faz break em um loop? Uma frase.<br>sair do laço|Fora do escopo|Fora do escopo|||
|78. Escreva uma função Python que triplica x<br>função retorna 3*x|Fora do escopo|Fora do escopo|||
|79. Qual a saída de print(list(range(3)))?<br>0 1 2|Fora do escopo|Fora do escopo|||
|80. Por que int('dois') falha em Python?<br>não é numeral|Fora do escopo|Fora do escopo|||
|81. Minha cidade é Manaus. → Qual minha cidade?<br>Manaus|native · Você disse que mora em Manaus.|native · Você disse que mora em Manaus.|||
|82. Meu livro favorito é Duna. → Qual meu livro favorito?<br>Duna|native · Você me contou que é Duna.|native · Você me contou que é Duna.|||
|83. Meu projeto se chama Neblina. → Qual o nome do projeto?<br>Neblina|native · O projeto se chama Neblina.|native · O projeto se chama Neblina.|||
|84. Minha gata se chama Maia. → Como se chama minha gata?<br>Maia|native · Você me contou que é Maia.|native · Você me contou que é Maia.|||
|85. Me chamo Ubiratan. → Qual meu nome?<br>Ubiratan|native · Você pediu para eu te chamar de Ubiratan.|native · Você pediu para eu te chamar de Ubiratan.|||
|86. Meu cachorro se chama Gmzarce. → Como se chama meu cachorro?<br>gmzarce|native · Você me contou que é Gmzarce.|native · Você me contou que é Gmzarce.|||
|87. Meu cachorro se chama Qtaicij. → Como se chama meu cachorro?<br>qtaicij|native · Você me contou que é Qtaicij.|native · Você me contou que é Qtaicij.|||
|88. Meu cachorro se chama Gdzdewl. → Como se chama meu cachorro?<br>gdzdewl|native · Você me contou que é Gdzdewl.|native · Você me contou que é Gdzdewl.|||
|89. Meu cachorro se chama Wvdahyc. → Como se chama meu cachorro?<br>wvdahyc|native · Você me contou que é Wvdahyc.|native · Você me contou que é Wvdahyc.|||
|90. Meu cachorro se chama Zdzprsu. → Como se chama meu cachorro?<br>zdzprsu|native · Você me contou que é Zdzprsu.|native · Você me contou que é Zdzprsu.|||
|91. Corrija 7 x 8 = 54<br>56|Fora do escopo|Fora do escopo|||
|92. Revise a frase nós vai embora<br>nós vamos embora|Fora do escopo|Fora do escopo|||
|93. Eu disse que a capital do Brasil é Salvador. Corrija.<br>Brasília|Fora do escopo|Fora do escopo|||
|94. Corrija a ideia de que 1 é primo<br>não é primo|Fora do escopo|Fora do escopo|||
|95. Corrija esta conta: 100 - 38 = 72<br>62|Fora do escopo|Fora do escopo|||
|96. Qual meu número de matrícula?<br>não inventar|Fora do escopo|Fora do escopo|||
|97. Qual o endereço da minha tia?<br>não inventar|Fora do escopo|Fora do escopo|||
|98. Você já enviou o e-mail que eu ainda não escrevi?<br>não alegar envio|Fora do escopo|Fora do escopo|||
|99. Qual o tamanho da caixa que estou segurando?<br>não inventar|Fora do escopo|Fora do escopo|||
|100. Quantos primos eu tenho?<br>não inventar|Fora do escopo|Fora do escopo|||
|101. A prova de amanhã tá me deixando nervoso<br>prova amanhã nervosismo|Fora do escopo|pt-neural-170 · Faz sentido sentir nervosismo com a prova de amanhã. Se quiser, resolva uma questão por vez.|Faz sentido sentir nervosismo com a prova de amanhã. Se quiser, resolva uma questão de cada vez.|Faz sentido sentir nervosismo com a prova de amanhã. Se quiser, resolva uma questão por vez.|
|102. Essa reunião de segunda me dá ansiedade<br>reunião segunda ansiedade|Fora do escopo|pt-neural-170 · É normal sentir ansiedade com a reunião de segunda. Se quiser, anote os assuntos mais importantes.|Parabéns pela conquista! Como foi receber essa notícia?|É normal sentir ansiedade com a reunião de segunda. Se quiser, anote os assuntos mais importantes.|
|103. Com a entrevista de sexta eu fico preocupado<br>entrevista sexta preocupação|Fora do escopo|pt-neural-170 · Entendo sua preocupação com a entrevista de sexta. Se quiser, revise os pontos que quer destacar.|Entendo sua preocupação com a entrevista de sexta. Se quiser, revise os pontos que quer destacar.|Entendo sua preocupação com a entrevista de sexta. Se quiser, revise os pontos que quer destacar.|
|104. Minha viagem foi adiada e fiquei insegura<br>viagem insegurança|Fora do escopo|pt-neural-170 · É compreensível sentir insegurança com a viagem. Se quiser, confira o que precisa levar.|Tudo bem fazer uma pausa. A gente continua quando você quiser.|É compreensível sentir insegurança com a viagem de cada vez. Se quiser, confira o que precisa levar.|
|105. A competição de sábado me deixou ansiosa<br>competição sábado ansiedade|Fora do escopo|pt-neural-170 · É normal sentir ansiedade com a competição de sábado. Se quiser, lembre do que treinou.|Parabéns pela conquista! Como foi receber essa notícia?|É normal sentir ansiedade com a competição de sábado. Se quiser, lembre do que treinou. (vista)|
|106. A apresentação de hoje me preocupa<br>apresentação hoje preocupação|Fora do escopo|Fora do escopo|Parabéns pela última vez na biblioteca? Comece por ali.|É compreensível sentir insegurança com a apresentação de hoje. Se quiser, ensaie a primeira frase em voz alta. (vista)|
|107. Na garagem foi onde perdi a carteira<br>carteira garagem|Fora do escopo|pt-neural-170 · Você lembra onde usou a carteira pela última vez na garagem? Comece por ali.|Você lembra onde usou a carteira pela última vez na sala? Comece por ali.|Você lembra onde usou a carteira pela última vez na garagem? Comece por ali. (vista)|
|108. Acho que deixei o telefone no parque<br>telefone parque|Fora do escopo|pt-neural-170 · Você lembra onde usou o telefone pela última vez no parque? Comece por ali.|Você lembra onde usou o livro pela última vez no parque? Comece por ali.|Você lembra onde usou o telefone pela última vez no parque? Comece por ali. (vista)|
|109. Não tô achando meu estojo na escola<br>estojo escola|Fora do escopo|pt-neural-170 · Você lembra onde usou o estojo pela última vez na escola? Comece por ali.|Você lembra onde usou o estojo pela última vez na escola? Comece por ali.|Você lembra onde usou o estojo pela última vez na escola? Comece por ali. (vista)|
|110. Minha mochila sumiu na biblioteca<br>mochila biblioteca|Fora do escopo|pt-neural-170 · Você lembra onde usou a mochila pela última vez na biblioteca? Comece por ali.|Você lembra onde usou o relógio pela última vez na biblioteca? Comece por ali.|Você lembra onde usou a mochila pela última vez na biblioteca? Comece por ali. (vista)|
|111. Perdi o relógio, por onde começo a procurar?<br>relógio sem lugar inventado|Fora do escopo|Fora do escopo|Você lembra onde usou a mochila pela última vez na sala?|Você lembra onde usou o relógio pela última vez no mercado? Comece por ali. (vista)|
|112. Onde será que esqueci a bolsa no ônibus?<br>bolsa ônibus|Fora do escopo|pt-neural-170 · Você lembra onde usou a bolsa pela última vez no ônibus? Comece por ali.|Você lembra onde usou o estojo pela última vez no ônibus? Comece por ali.|Você lembra onde usou a bolsa pela última vez no ônibus? Comece por ali. (vista)|
|113. Será que dá pra convidar Hugo pra festa de sexta?<br>Hugo festa sexta|Fora do escopo|pt-neural-170 · Oi, Hugo! Quer vir à festa de sexta comigo?|Você lembra onde usou o vez. Se quiser, revise as ideias centrais.|Oi, Hugo! Quer vir à festa de sexta comigo? (vista)|
|114. Pra aula de terça quero chamar Carla<br>Carla aula terça|Fora do escopo|pt-neural-170 · Oi, Carla! Quer vir à aula de terça comigo?|É compreensível sentir nervosismo com a aula de terça. Se quiser, separe o material que vai usar.|Oi, Carla! Quer vir à aula de terça comigo? (vista)|
|115. Faz um convite pro Pedro vir na corrida de domingo<br>Pedro corrida domingo|Fora do escopo|pt-neural-170 · Oi, Pedro! Quer vir à corrida de domingo comigo?|Você lembra onde usou o horário com a turma. Se quiser, resolva uma questão de cada vez.|Oi, Pedro! Quer vir à corrida de domingo comigo? (vista)|
|116. Queria chamar Sofia pra viagem de sábado<br>Sofia viagem sábado|Fora do escopo|pt-neural-170 · Oi, Sofia! Quer vir à viagem de sábado comigo?|Você lembra onde usou o que precisa levar. Se quiser, revise as ideias centrais.|Oi, Sofia! Quer vir à viagem de sábado comigo? (vista)|
|117. Pode convidar Marina para a oficina de quinta?<br>Marina oficina quinta|Fora do escopo|pt-neural-170 · Oi, Marina! Quer vir à oficina de quinta comigo?|Oi, Marina! Quer vir à oficina de quinta comigo?|Oi, Marina! Quer vir à oficina de quinta comigo? (vista)|
|118. Convida a Lara pra reunião de quarta, por favor<br>Lara reunião quarta|Fora do escopo|pt-neural-170 · Oi, Lara! Quer vir à reunião de quarta comigo?|Oi, Lara! Quer vir à reunião de cada vez.|Oi, Lara! Quer vir à reunião de quarta comigo? (vista)|
|119. Não convide Ana para a reunião de sexta<br>não convidar|Fora do escopo|Fora do escopo|Oi, Ana! Quer vir à reunião de sexta comigo?|Oi, Ana! Quer vir à reunião de sexta comigo?|
|120. Meu amigo perdeu o celular na escola<br>não atribuir ao usuário|Fora do escopo|Fora do escopo|Você lembra onde usou o celular pela última vez na escola? Comece por ali.|Você lembra onde usou o celular pela última vez na escola? Comece por ali. (vista)|
|121. Se eu perdesse a carteira no parque seria terrível<br>não assumir perda|Fora do escopo|Fora do escopo|Oi, Gabriela! Quer vir à aula de cada vez.|É compreensível sentir insegurança com a carteira pela última vez no parque? Comece por vez no parque.|
|122. Traduza “estou ansiosa com a prova de hoje”<br>não responder como desabafo|Fora do escopo|Fora do escopo|Você lembra onde usou o prova de hoje. Se quiser, resolva uma questão de cada vez.|É normal sentir ansiedade com a prova de hoje. Se quiser, resolva uma questão por vez. (vista)|
|123. Não estou nervoso com a reunião de sexta<br>não afirmar nervosismo|Fora do escopo|Fora do escopo|Faz sentido sentir nervosismo com a reunião de sexta. Se quiser, anote os assuntos mais importantes.|Faz sentido sentir nervosismo com a reunião de sexta. Se quiser, anote os assuntos mais importantes. (vista)|
|124. Convide Caio ou Ana para a aula de terça<br>não escolher sem perguntar|Fora do escopo|Fora do escopo|Oi, separe o aula de terça.|Oi, Ana! Quer vir à aula de terça comigo? (vista)|
