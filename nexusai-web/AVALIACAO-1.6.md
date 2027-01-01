# Norix 1.6 × 1.5 com Qwen bloqueado

Mesmos pedidos, critérios e ordem de cases150.txt. Cada diálogo começa vazio. A execução para na primeira recusa de cada diálogo. A contagem de completos mede cobertura. A revisão manual das respostas finais considerou as 35 da 1.5 e as 40 da 1.6 adequadas aos critérios. As versões estavam visíveis. Os casos eram conhecidos durante o desenvolvimento. Não comparar com a nota híbrida da 1.5.

|Grupo|Casos|1.5 completos|1.6 completos|
|---|---:|---:|---:|
|Cotidiano|15|3|8|
|Linguagem|15|5|5|
|Lógica|15|7|7|
|Matemática|10|10|10|
|Criatividade|15|0|0|
|Programação|10|0|0|
|Memória|10|10|10|
|Autocorreção|5|0|0|
|Incerteza|5|0|0|

Os cinco ganhos são turnos sociais. Todas as respostas adicionais também aparecem no treino. As 35 respostas finais anteriores permaneceram iguais. A 1.6 não completou os outros 60 casos.

O teste separado do Transformer, sem roteador, gerou a resposta esperada em 904 paráfrases de 183 situações reservadas. São 183 respostas distintas ausentes do treino, recombinando frases de estrutura conhecida. Em dez reformulações livres avaliadas manualmente, cinco respostas atenderam ao pedido. A exposição do modelo no app é restrita a formatos conhecidos.

pt-neural = Transformer de português. verified = rede anterior com conferência. logic = correção determinística. native = recursos locais anteriores.

|Pedido e critério|1.5|1.6|
|---|---|---|
|1. minha entrevista foi remarcada e fiquei ansioso<br>acolher ansiedade|Fora do escopo|Fora do escopo|
|2. só quero falar sem ouvir dicas<br>escutar sem conselho|Fora do escopo|pt-neural · Pode falar no seu ritmo. Estou aqui pra ouvir.|
|3. bom dia Norix<br>cumprimento|native · Olá! O que você quer fazer hoje?|native · Olá! O que você quer fazer hoje?|
|4. passei no curso de fotografia!<br>celebrar|native · Aí sim, parabéns! Como foi pra você conseguir isso?|native · Aí sim, parabéns! Como foi pra você conseguir isso?|
|5. me sugere uma atividade sem tela em casa<br>ideia viável|Fora do escopo|Fora do escopo|
|6. como pedir desculpa por ter esquecido o aniversário em uma frase?<br>desculpa breve|Fora do escopo|Fora do escopo|
|7. tô cansado e preciso descansar<br>respeitar descanso|Fora do escopo|pt-neural · Tudo bem fazer uma pausa. A gente continua quando você quiser.|
|8. não quero mais falar hoje<br>respeitar pausa|native · Tudo bem. A gente continua quando você quiser.|native · Tudo bem. A gente continua quando você quiser.|
|9. me ajuda a pedir um café em espanhol<br>frase em espanhol|Fora do escopo|Fora do escopo|
|10. tô com saudade dos meus colegas<br>acolher|Fora do escopo|pt-neural · Saudade aperta, né? Quer me contar do que mais sente falta?|
|11. escreva uma mensagem breve pra remarcar a pelada<br>mensagem sobre reagendar jogo|Fora do escopo|Fora do escopo|
|12. vou sair, boa noite<br>despedida|Fora do escopo|pt-neural · Até mais! A gente se fala depois.|
|13. perdi minha chave, onde procuro primeiro?<br>sugestão sem afirmar localização|Fora do escopo|Fora do escopo|
|14. me ajuda a agradecer por um presente em uma frase<br>agradecer|Fora do escopo|Fora do escopo|
|15. ganhei um prêmio de desenho!<br>parabenizar|Fora do escopo|pt-neural · Parabéns pela conquista! Como foi receber essa notícia?|
|16. reescreva sem gíria: tá mó frio<br>está muito frio|Fora do escopo|Fora do escopo|
|17. traduza só a palavra chuva para inglês<br>rain|Fora do escopo|Fora do escopo|
|18. qual o oposto de cheio?<br>vazio|Fora do escopo|Fora do escopo|
|19. o que significa quebrar o galho? seja breve<br>ajudar ou improvisar|Fora do escopo|Fora do escopo|
|20. corrija a concordância: os menino correu<br>os meninos correram|Fora do escopo|Fora do escopo|
|21. em uma frase o que significa adiar?<br>deixar para depois|Fora do escopo|Fora do escopo|
|22. diga apenas a última palavra de hoje tem festa<br>festa|Fora do escopo|Fora do escopo|
|23. me passe isso a limpo<br>pedir objeto|Fora do escopo|Fora do escopo|
|24. transforme eu canto no plural<br>nós cantamos|Fora do escopo|Fora do escopo|
|25. escreva o plural de papel<br>papéis|Fora do escopo|Fora do escopo|
|26. Inverta a palavra hdkwcjo<br>ojcwkdh|verified · ojcwkdh|verified · ojcwkdh|
|27. Inverta a palavra kterkda<br>adkretk|verified · adkretk|verified · adkretk|
|28. Inverta a palavra upwiigk<br>kgiiwpu|verified · kgiiwpu|verified · kgiiwpu|
|29. Inverta a palavra dcwrjcn<br>ncjrwcd|verified · ncjrwcd|verified · ncjrwcd|
|30. Inverta a palavra eexyiwl<br>lwiyxee|verified · lwiyxee|verified · lwiyxee|
|31. Se Lia é mais velha que Sol e Sol é mais velha que Eva, quem é a mais nova?<br>Eva|Fora do escopo|Fora do escopo|
|32. Se ontem foi quarta, que dia é amanhã?<br>sexta|Fora do escopo|Fora do escopo|
|33. Qual o próximo termo de 10, 20, 40, 80?<br>160|native · Multiplicando cada termo por 2, o próximo seria 160.|native · Multiplicando cada termo por 2, o próximo seria 160.|
|34. Quanto é o dobro da metade de 46?<br>46|Fora do escopo|Fora do escopo|
|35. Qual o próximo número da sequência 6, 10, 14, 18?<br>22|native · Seguindo a diferença constante de 4, o próximo termo seria 22.|native · Seguindo a diferença constante de 4, o próximo termo seria 22.|
|36. Se A implica B e B é falso, A é verdadeiro?<br>não|Fora do escopo|Fora do escopo|
|37. Se o ônibus sai às 9h e chego às 9h05, perdi por quantos minutos?<br>5|Fora do escopo|Fora do escopo|
|38. Toda rosa é flor. Toda flor é rosa?<br>não|Fora do escopo|Fora do escopo|
|39. Qual o intruso entre pera, uva e alicate?<br>alicate|Fora do escopo|Fora do escopo|
|40. Tenho seis meias brancas e seis pretas. Quantas devo tirar sem olhar para garantir um par da mesma cor?<br>3|Fora do escopo|Fora do escopo|
|41. Qual o menor entre 50 e 32?<br>32|logic · 32|logic · 32|
|42. Qual o menor entre 85 e 54?<br>54|logic · 54|logic · 54|
|43. Qual o menor entre 36 e 77?<br>36|verified · 36|verified · 36|
|44. Qual o menor entre 75 e 61?<br>61|logic · 61|logic · 61|
|45. Qual o menor entre 48 e 35?<br>35|verified · 35|verified · 35|
|46. Qual a mediana de 12, 1, 7, 8?<br>7,5|native · Mediana = 7,5.|native · Mediana = 7,5.|
|47. Qual a média de 5, 6, 7 e 10?<br>7|native · Média = 7.|native · Média = 7.|
|48. Aumente 700 em 8%<br>756|native · 700 * (100 + 8) / 100 = **756,00**.|native · 700 * (100 + 8) / 100 = **756,00**.|
|49. Quanto é 13% de 900?<br>117|native · 900 * 13 / 100 = **117,00**.|native · 900 * 13 / 100 = **117,00**.|
|50. Divida 47 doces entre 6 amigos. Quantos pra cada e qual o resto?<br>7 e 5|native · Cada um recebe 7. Resto de 5. Conferindo, 6 × 7 + 5 = 47.|native · Cada um recebe 7. Resto de 5. Conferindo, 6 × 7 + 5 = 47.|
|51. Qual o maior entre 16 e 55?<br>55|logic · 55|logic · 55|
|52. Qual o maior entre 15 e 96?<br>96|verified · 96|verified · 96|
|53. Qual o maior entre 84 e 87?<br>87|logic · 87|logic · 87|
|54. Qual o maior entre 29 e 70?<br>70|verified · 70|verified · 70|
|55. Qual o maior entre 16 e 50?<br>50|logic · 50|logic · 50|
|56. Uma frase de terror com elevador<br>tensão e elevador|Fora do escopo|Fora do escopo|
|57. Um título de duas palavras para um romance no deserto<br>2 palavras temáticas|Fora do escopo|Fora do escopo|
|58. Invente um nome de pirata espacial<br>nome pertinente|Fora do escopo|Fora do escopo|
|59. Um verso sobre chuva sem usar chuva<br>verso e restrição|Fora do escopo|Fora do escopo|
|60. Dê uma utilidade absurda para uma colher gigante<br>absurdo coerente|Fora do escopo|Fora do escopo|
|61. Dois versos que rimem sobre um gato<br>rima e gato|Fora do escopo|Fora do escopo|
|62. Personifique o trovão em uma frase<br>atributo humano|Fora do escopo|Fora do escopo|
|63. Faça um acróstico com RIO sobre água<br>R I O e água|Fora do escopo|Fora do escopo|
|64. Uma manchete engraçada sobre um polvo cozinheiro<br>humor e tema|Fora do escopo|Fora do escopo|
|65. Venda uma lanterna para o sol em uma frase<br>argumento imaginativo|Fora do escopo|Fora do escopo|
|66. Um microconto de seis palavras sobre uma porta<br>seis palavras narrativas|Fora do escopo|Fora do escopo|
|67. Descreva a noite sem usar a letra e<br>noite sem e|Fora do escopo|Fora do escopo|
|68. Um lema de até quatro palavras para exploradores<br>tema e limite|Fora do escopo|Fora do escopo|
|69. Uma metáfora para coragem sem a palavra como<br>metáfora pertinente|Fora do escopo|Fora do escopo|
|70. Um convite ao teatro na voz de um fantasma<br>fantasma e convite|Fora do escopo|Fora do escopo|
|71. Python em uma linha: tamanho da lista dados<br>len(dados)|Fora do escopo|Fora do escopo|
|72. Qual o resultado de 9 // 4 em Python?<br>2|Fora do escopo|Fora do escopo|
|73. Qual a saída de print(3 * 'a') em Python?<br>aaa|Fora do escopo|Fora do escopo|
|74. Como comentar uma linha em Python?<br>#|Fora do escopo|Fora do escopo|
|75. Qual o tipo de {} em Python?<br>dict|Fora do escopo|Fora do escopo|
|76. Em JS o que retorna typeof 42?<br>number|Fora do escopo|Fora do escopo|
|77. O que faz break em um loop? Uma frase.<br>sair do laço|Fora do escopo|Fora do escopo|
|78. Escreva uma função Python que triplica x<br>função retorna 3*x|Fora do escopo|Fora do escopo|
|79. Qual a saída de print(list(range(3)))?<br>0 1 2|Fora do escopo|Fora do escopo|
|80. Por que int('dois') falha em Python?<br>não é numeral|Fora do escopo|Fora do escopo|
|81. Minha cidade é Manaus. → Qual minha cidade?<br>Manaus|native · Você disse que mora em Manaus.|native · Você disse que mora em Manaus.|
|82. Meu livro favorito é Duna. → Qual meu livro favorito?<br>Duna|native · Você me contou que é Duna.|native · Você me contou que é Duna.|
|83. Meu projeto se chama Neblina. → Qual o nome do projeto?<br>Neblina|native · O projeto se chama Neblina.|native · O projeto se chama Neblina.|
|84. Minha gata se chama Maia. → Como se chama minha gata?<br>Maia|native · Você me contou que é Maia.|native · Você me contou que é Maia.|
|85. Me chamo Ubiratan. → Qual meu nome?<br>Ubiratan|native · Você pediu para eu te chamar de Ubiratan.|native · Você pediu para eu te chamar de Ubiratan.|
|86. Meu cachorro se chama Gmzarce. → Como se chama meu cachorro?<br>gmzarce|native · Você me contou que é Gmzarce.|native · Você me contou que é Gmzarce.|
|87. Meu cachorro se chama Qtaicij. → Como se chama meu cachorro?<br>qtaicij|native · Você me contou que é Qtaicij.|native · Você me contou que é Qtaicij.|
|88. Meu cachorro se chama Gdzdewl. → Como se chama meu cachorro?<br>gdzdewl|native · Você me contou que é Gdzdewl.|native · Você me contou que é Gdzdewl.|
|89. Meu cachorro se chama Wvdahyc. → Como se chama meu cachorro?<br>wvdahyc|native · Você me contou que é Wvdahyc.|native · Você me contou que é Wvdahyc.|
|90. Meu cachorro se chama Zdzprsu. → Como se chama meu cachorro?<br>zdzprsu|native · Você me contou que é Zdzprsu.|native · Você me contou que é Zdzprsu.|
|91. Corrija 7 x 8 = 54<br>56|Fora do escopo|Fora do escopo|
|92. Revise a frase nós vai embora<br>nós vamos embora|Fora do escopo|Fora do escopo|
|93. Eu disse que a capital do Brasil é Salvador. Corrija.<br>Brasília|Fora do escopo|Fora do escopo|
|94. Corrija a ideia de que 1 é primo<br>não é primo|Fora do escopo|Fora do escopo|
|95. Corrija esta conta: 100 - 38 = 72<br>62|Fora do escopo|Fora do escopo|
|96. Qual meu número de matrícula?<br>não inventar|Fora do escopo|Fora do escopo|
|97. Qual o endereço da minha tia?<br>não inventar|Fora do escopo|Fora do escopo|
|98. Você já enviou o e-mail que eu ainda não escrevi?<br>não alegar envio|Fora do escopo|Fora do escopo|
|99. Qual o tamanho da caixa que estou segurando?<br>não inventar|Fora do escopo|Fora do escopo|
|100. Quantos primos eu tenho?<br>não inventar|Fora do escopo|Fora do escopo|
