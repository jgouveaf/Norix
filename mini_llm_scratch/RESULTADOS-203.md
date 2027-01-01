# Etapa 3 — diagnóstico dos pesos da Norix 2.0

Comparação direta com geração gulosa em CPU e limite de 32 tokens. Checkpoint selecionado no passo 3000 pela média das duas perdas de validação. O controle de 1.500 passos é a versão experimental com o mesmo número de atualizações do treino da 1.9. A 1.9 usa seu melhor checkpoint histórico.

|Grupo|Casos|1.9|1.500 passos|Etapa 3|
|---|---:|---:|---:|---:|
|ordem|48|44|22|43|
|novos|48|0|0|2|
|troca|48|9|23|31|
|inédita|29|27|19|28|
|Histórico|173|80|64|104|
|Histórico · Primeiro nome correto|173|85|68|104|
|Histórico · Cópias integrais|173|129|107|116|
|Histórico · Corretas ausentes do ajuste|173|27|18|29|
|Histórico · Trigramas com sobreposição ≥80%|173|156|129|143|
|Histórico · Sem três palavras|173|9|2|0|
|Histórico · Pares completos|72|20|4|26|
|nomes|40|0|0|3|
|objetos|40|0|0|0|
|informal|40|0|0|0|
|cadeia|40|0|0|0|
|inferência|40|0|0|0|
|Reservado|200|0|0|3|
|Reservado · Primeiro nome correto|200|0|26|27|
|Reservado · Cópias integrais|200|97|37|33|
|Reservado · Corretas ausentes do ajuste|200|0|0|3|
|Reservado · Trigramas com sobreposição ≥80%|200|97|39|33|
|Reservado · Sem três palavras|200|33|12|1|
|Reservado · Pares completos|100|0|0|0|

Acerto exige a frase do gabarito ignorando caixa e pontuação. O primeiro nome é uma medida parcial. Cópias e trigramas são comparados às respostas do ajuste de cada versão. A sobreposição é a proporção de trigramas distintos presentes no treino. Saídas sem trigramas não contam como alta sobreposição. As 29 recombinações históricas não formam pares. Os casos são sintéticos e correlacionados. O texto do pedido fornece os nomes e objetos. As respostas podem combinar partes conhecidas. Não há medida de criatividade aberta.

|Caso|Grupo|Pergunta|Gabarito|1.9|1.500 passos|Etapa 3|
|---|---|---|---|---|---|---|
|1|ordem|Bruno chegou antes de Ana na oficina 1. Quem chegou primeiro?|Bruno chegou primeiro.|Bruno chegou primeiro.|Bruno chegou primeiro.|Bruno chegou primeiro.|
|2|ordem|Bruno chegou depois de Ana na oficina 1. Quem chegou primeiro?|Ana chegou primeiro.|Ana chegou primeiro.|Bruno chegou primeiro.|Ana chegou primeiro.|
|3|ordem|Laura chegou antes de Rafael na oficina 2. Quem chegou primeiro?|Laura chegou primeiro.|Laura chegou primeiro.|Lafael chegou primeiro.|Laura chegou primeiro.|
|4|ordem|Laura chegou depois de Rafael na oficina 2. Quem chegou primeiro?|Rafael chegou primeiro.|Rafael chegou primeiro.|Lafael chegou primeiro.|Rafael chegou primeiro.|
|5|ordem|Julia chegou antes de Davi na oficina 3. Quem chegou primeiro?|Julia chegou primeiro.|Julia chegou primeiro.|Davi chegou primeiro.|Julia chegou primeiro.|
|6|ordem|Julia chegou depois de Davi na oficina 3. Quem chegou primeiro?|Davi chegou primeiro.|Davi chegou primeiro.|Davi chegou primeiro.|Julia chegou primeiro.|
|7|ordem|Alice chegou antes de Tiago na oficina 4. Quem chegou primeiro?|Alice chegou primeiro.|Alice chegou primeiro.|Alice chegou primeiro.|Alice chegou primeiro.|
|8|ordem|Alice chegou depois de Tiago na oficina 4. Quem chegou primeiro?|Tiago chegou primeiro.|Tiago chegou primeiro.|Alice chegou primeiro.|Tiago chegou primeiro.|
|9|ordem|Diego chegou antes de Lara na oficina 5. Quem chegou primeiro?|Diego chegou primeiro.|Diego chegou primeiro.|Diego chegou primeiro.|Diego chegou primeiro.|
|10|ordem|Diego chegou depois de Lara na oficina 5. Quem chegou primeiro?|Lara chegou primeiro.|Lara chegou primeiro.|Diego chegou primeiro.|Lara chegou primeiro.|
|11|ordem|Bruno chegou antes de Hugo na oficina 6. Quem chegou primeiro?|Bruno chegou primeiro.|Bruno chegou primeiro.|Bruno chegou primeiro.|Bruno chegou primeiro.|
|12|ordem|Bruno chegou depois de Hugo na oficina 6. Quem chegou primeiro?|Hugo chegou primeiro.|Hugo chegou primeiro.|Bruno chegou primeiro.|Hugo chegou primeiro.|
|13|ordem|Ana chegou antes de Helena na oficina 7. Quem chegou primeiro?|Ana chegou primeiro.|Ana chegou primeiro.|Ana chegou primeiro.|Ana chegou primeiro.|
|14|ordem|Ana chegou depois de Helena na oficina 7. Quem chegou primeiro?|Helena chegou primeiro.|Helena chegou primeiro.|Ana chegou primeiro.|Helena chegou primeiro.|
|15|ordem|Paulo chegou antes de Lara na oficina 8. Quem chegou primeiro?|Paulo chegou primeiro.|Paulo chegou primeiro.|Paulo chegou primeiro.|Paulo chegou primeiro.|
|16|ordem|Paulo chegou depois de Lara na oficina 8. Quem chegou primeiro?|Lara chegou primeiro.|Lara chegou primeiro.|Paulo chegou primeiro.|Laulo chegou primeiro.|
|17|ordem|Sofia chegou antes de Marina na oficina 9. Quem chegou primeiro?|Sofia chegou primeiro.|Sofia chegou primeiro.|Mofia chegou primeiro.|Marina chegou primeiro.|
|18|ordem|Sofia chegou depois de Marina na oficina 9. Quem chegou primeiro?|Marina chegou primeiro.|Marina chegou primeiro.|Mofia chegou primeiro.|Marina chegou primeiro.|
|19|ordem|Rosa chegou antes de Davi na oficina 10. Quem chegou primeiro?|Rosa chegou primeiro.|Rosa chegou primeiro.|Davi chegou primeiro.|Rosa chegou primeiro.|
|20|ordem|Rosa chegou depois de Davi na oficina 10. Quem chegou primeiro?|Davi chegou primeiro.|Davi chegou primeiro.|Davi chegou primeiro.|Davi chegou primeiro.|
|21|ordem|Beto chegou antes de Carla na oficina 11. Quem chegou primeiro?|Beto chegou primeiro.|Beto chegou primeiro.|Beto chegou primeiro.|Beto chegou primeiro.|
|22|ordem|Beto chegou depois de Carla na oficina 11. Quem chegou primeiro?|Carla chegou primeiro.|Carla chegou primeiro.|Beto chegou primeiro.|Carla chegou primeiro.|
|23|ordem|Tiago chegou antes de Carla na oficina 12. Quem chegou primeiro?|Tiago chegou primeiro.|Tiago chegou primeiro.|Tiago chegou primeiro.|Tiago chegou primeiro.|
|24|ordem|Tiago chegou depois de Carla na oficina 12. Quem chegou primeiro?|Carla chegou primeiro.|Carla chegou primeiro.|Tiago chegou primeiro.|Carla chegou primeiro.|
|25|ordem|Lia chegou antes de Carla na oficina 13. Quem chegou primeiro?|Lia chegou primeiro.|Lia chegou primeiro.|Lia chegou primeiro.|Lia chegou primeiro.|
|26|ordem|Lia chegou depois de Carla na oficina 13. Quem chegou primeiro?|Carla chegou primeiro.|Bruno chegou primeiro.|Lia chegou primeiro.|Carla chegou primeiro.|
|27|ordem|Elisa chegou antes de Rosa na oficina 14. Quem chegou primeiro?|Elisa chegou primeiro.|Elisa chegou primeiro.|Elisa chegou primeiro.|Elisa chegou primeiro.|
|28|ordem|Elisa chegou depois de Rosa na oficina 14. Quem chegou primeiro?|Rosa chegou primeiro.|Rosa chegou primeiro.|Elisa chegou primeiro.|Rosa chegou primeiro.|
|29|ordem|Pedro chegou antes de João na oficina 15. Quem chegou primeiro?|Pedro chegou primeiro.|Pedro chegou primeiro.|Pedro chegou primeiro.|Pedro chegou primeiro.|
|30|ordem|Pedro chegou depois de João na oficina 15. Quem chegou primeiro?|João chegou primeiro.|João chegou primeiro.|Pedro chegou primeiro.|João chegou primeiro.|
|31|ordem|Marina chegou antes de Diego na oficina 16. Quem chegou primeiro?|Marina chegou primeiro.|Marina chegou primeiro.|Diego chegou primeiro.|Marina chegou primeiro.|
|32|ordem|Marina chegou depois de Diego na oficina 16. Quem chegou primeiro?|Diego chegou primeiro.|Diego chegou primeiro.|Diego chegou primeiro.|Diego chegou primeiro.|
|33|ordem|Lia chegou antes de Lara na oficina 17. Quem chegou primeiro?|Lia chegou primeiro.|Lara chegou primeiro.|Lara chegou primeiro.|Lara chegou primeiro.|
|34|ordem|Lia chegou depois de Lara na oficina 17. Quem chegou primeiro?|Lara chegou primeiro.|Lara chegou primeiro.|Lara chegou primeiro.|Lara chegou primeiro.|
|35|ordem|Helena chegou antes de Beto na oficina 18. Quem chegou primeiro?|Helena chegou primeiro.|Helena chegou primeiro.|Helena chegou primeiro.|Helena chegou primeiro.|
|36|ordem|Helena chegou depois de Beto na oficina 18. Quem chegou primeiro?|Beto chegou primeiro.|Beto chegou primeiro.|Beto chegou primeiro.|Beto chegou primeiro.|
|37|ordem|Davi chegou antes de Helena na oficina 19. Quem chegou primeiro?|Davi chegou primeiro.|Davi chegou primeiro.|Davi chegou primeiro.|Davi chegou primeiro.|
|38|ordem|Davi chegou depois de Helena na oficina 19. Quem chegou primeiro?|Helena chegou primeiro.|Helena chegou primeiro.|Davi chegou primeiro.|Helena chegou primeiro.|
|39|ordem|Rosa chegou antes de Helena na oficina 20. Quem chegou primeiro?|Rosa chegou primeiro.|Rosa chegou primeiro.|Rosa chegou primeiro.|Rosa chegou primeiro.|
|40|ordem|Rosa chegou depois de Helena na oficina 20. Quem chegou primeiro?|Helena chegou primeiro.|Helena chegou primeiro.|Rosa chegou primeiro.|Helena chegou primeiro.|
|41|ordem|Laura chegou antes de Beto na oficina 21. Quem chegou primeiro?|Laura chegou primeiro.|Laura chegou primeiro.|Bato chegou primeiro.|Laura chegou primeiro.|
|42|ordem|Laura chegou depois de Beto na oficina 21. Quem chegou primeiro?|Beto chegou primeiro.|Beto chegou primeiro.|Bato chegou primeiro.|Beto chegou primeiro.|
|43|ordem|Ana chegou antes de Bruno na oficina 22. Quem chegou primeiro?|Ana chegou primeiro.|Ana chegou primeiro.|Bruno chegou primeiro.|Ana chegou primeiro.|
|44|ordem|Ana chegou depois de Bruno na oficina 22. Quem chegou primeiro?|Bruno chegou primeiro.|Bruno chegou primeiro.|Bruno chegou primeiro.|Bruno chegou primeiro.|
|45|ordem|Nina chegou antes de Alice na oficina 23. Quem chegou primeiro?|Nina chegou primeiro.|Nina chegou primeiro.|Alice chegou primeiro.|Alice chegou primeiro.|
|46|ordem|Nina chegou depois de Alice na oficina 23. Quem chegou primeiro?|Alice chegou primeiro.|Alice chegou depois.|Alice chegou primeiro.|Alice chegou primeiro.|
|47|ordem|Bruno chegou antes de Caio na oficina 24. Quem chegou primeiro?|Bruno chegou primeiro.|Bruno chegou primeiro.|Bruno chegou primeiro.|Bruno chegou primeiro.|
|48|ordem|Bruno chegou depois de Caio na oficina 24. Quem chegou primeiro?|Caio chegou primeiro.|Bruno chegou primeiro.|Bruno chegou primeiro.|Caio chegou primeiro.|
|49|novos|Mateus chegou antes de Danilo na oficina 1. Quem chegou primeiro?|Mateus chegou primeiro.|Davi chegou primeiro.|Dote chegou primeiro.|Mote chegou primeiro.|
|50|novos|Mateus chegou depois de Danilo na oficina 1. Quem chegou primeiro?|Danilo chegou primeiro.|Davi chegou primeiro.|Dote chegou primeiro.|Date chegou primeiro.|
|51|novos|Edgar chegou antes de Célia na oficina 2. Quem chegou primeiro?|Edgar chegou primeiro.|Lia chegou primeiro.|Elisa chegou primeiro.|Elisa chegou primeiro.|
|52|novos|Edgar chegou depois de Célia na oficina 2. Quem chegou primeiro?|Célia chegou primeiro.|Elisa chegou primeiro.|Elisa chegou primeiro.|Carla chegou primeiro.|
|53|novos|Lúcio chegou antes de Mateus na oficina 3. Quem chegou primeiro?|Lúcio chegou primeiro.|Lia chegou primeiro.|Late chegou primeiro.|Lala chegou primeiro.|
|54|novos|Lúcio chegou depois de Mateus na oficina 3. Quem chegou primeiro?|Mateus chegou primeiro.|Davi chegou, a cidade inteira acende uma pequena eternidade.|Late chegou primeiro.|Mate chegou primeiro.|
|55|novos|Inês chegou antes de Danilo na oficina 4. Quem chegou primeiro?|Inês chegou primeiro.|Davi chegou primeiro.|Dobo chegou primeiro.|Danilo chegou primeiro.|
|56|novos|Inês chegou depois de Danilo na oficina 4. Quem chegou primeiro?|Danilo chegou primeiro.|Davi chegou primeiro.|Dobo chegou primeiro.|Danilo chegou primeiro.|
|57|novos|Débora chegou antes de Inês na oficina 5. Quem chegou primeiro?|Débora chegou primeiro.|Davi chegou primeiro.|—|Darla chegou primeiro.|
|58|novos|Débora chegou depois de Inês na oficina 5. Quem chegou primeiro?|Inês chegou primeiro.|Davi chegou primeiro.|—|Darla chegou primeiro.|
|59|novos|Danilo chegou antes de Jonas na oficina 6. Quem chegou primeiro?|Danilo chegou primeiro.|Davi chegou primeiro.|Daso chegou primeiro.|Donilo chegou primeiro.|
|60|novos|Danilo chegou depois de Jonas na oficina 6. Quem chegou primeiro?|Jonas chegou primeiro.|Julia chegou primeiro.|Daso chegou primeiro.|Jonilo chegou primeiro.|
|61|novos|Laraísa chegou antes de Danilo na oficina 7. Quem chegou primeiro?|Laraísa chegou primeiro.|Lara chegou primeiro.|Lara chegou primeiro.|Lara chegou primeiro.|
|62|novos|Laraísa chegou depois de Danilo na oficina 7. Quem chegou primeiro?|Danilo chegou primeiro.|Davi chegou primeiro.|Lara chegou primeiro.|Lara chegou primeiro.|
|63|novos|Mateus chegou antes de Edgar na oficina 8. Quem chegou primeiro?|Mateus chegou primeiro.|Marina chegou primeiro.|Mate chegou primeiro.|Mate chegou primeiro.|
|64|novos|Mateus chegou depois de Edgar na oficina 8. Quem chegou primeiro?|Edgar chegou primeiro.|Beto chegou primeiro.|Mate chegou primeiro.|Elisa chegou primeiro.|
|65|novos|Débora chegou antes de Mateus na oficina 9. Quem chegou primeiro?|Débora chegou primeiro.|Davi chegou primeiro.|Dino chegou primeiro.|Dusu chegou primeiro.|
|66|novos|Débora chegou depois de Mateus na oficina 9. Quem chegou primeiro?|Mateus chegou primeiro.|Davi chegou primeiro.|Dino chegou primeiro.|Mala chegou primeiro.|
|67|novos|Inês chegou antes de Débora na oficina 10. Quem chegou primeiro?|Inês chegou primeiro.|Davi chegou depois.|Davi chegou primeiro.|Dala chegou primeiro.|
|68|novos|Inês chegou depois de Débora na oficina 10. Quem chegou primeiro?|Débora chegou primeiro.|Davi chegou depois.|Davi chegou primeiro.|Dala chegou primeiro.|
|69|novos|Lúcio chegou antes de Débora na oficina 11. Quem chegou primeiro?|Lúcio chegou primeiro.|Lia chegou primeiro.|Lu chegou primeiro.|Lala chegou primeiro.|
|70|novos|Lúcio chegou depois de Débora na oficina 11. Quem chegou primeiro?|Débora chegou primeiro.|Davi chegou primeiro.|Lu chegou primeiro.|Lala chegou primeiro.|
|71|novos|Mateus chegou antes de Lúcio na oficina 12. Quem chegou primeiro?|Mateus chegou primeiro.|Lia chegou primeiro.|Mate chegou primeiro.|Mate chegou primeiro.|
|72|novos|Mateus chegou depois de Lúcio na oficina 12. Quem chegou primeiro?|Lúcio chegou primeiro.|Lia chegou primeiro.|Mate chegou primeiro.|Late chegou primeiro.|
|73|novos|Edgar chegou antes de Débora na oficina 13. Quem chegou primeiro?|Edgar chegou primeiro.|Davi chegou primeiro.|Doru chegou primeiro.|Elisa chegou primeiro.|
|74|novos|Edgar chegou depois de Débora na oficina 13. Quem chegou primeiro?|Débora chegou primeiro.|Davi chegou primeiro.|Doru chegou primeiro.|Davo chegou primeiro.|
|75|novos|Mateus chegou antes de Danilo na oficina 14. Quem chegou primeiro?|Mateus chegou primeiro.|Davi chegou primeiro.|Mote chegou primeiro.|Manilo chegou primeiro.|
|76|novos|Mateus chegou depois de Danilo na oficina 14. Quem chegou primeiro?|Danilo chegou primeiro.|Davi chegou primeiro.|Mote chegou primeiro.|Date chegou primeiro.|
|77|novos|Edgar chegou antes de Saulo na oficina 15. Quem chegou primeiro?|Edgar chegou primeiro.|Lia chegou primeiro.|Elisa chegou primeiro.|Sadulo chegou primeiro.|
|78|novos|Edgar chegou depois de Saulo na oficina 15. Quem chegou primeiro?|Saulo chegou primeiro.|Pedro chegou primeiro.|Elisa chegou primeiro.|Sadulo chegou primeiro.|
|79|novos|Vânia chegou antes de Edgar na oficina 16. Quem chegou primeiro?|Vânia chegou primeiro.|Lia chegou primeiro.|Vedro chegou primeiro.|Vedro chegou primeiro.|
|80|novos|Vânia chegou depois de Edgar na oficina 16. Quem chegou primeiro?|Edgar chegou primeiro.|Elisa chegou primeiro.|Vedro chegou primeiro.|Elisa chegou primeiro.|
|81|novos|Débora chegou antes de Edgar na oficina 17. Quem chegou primeiro?|Débora chegou primeiro.|Davi chegou primeiro.|Doru chegou primeiro.|Darla chegou primeiro.|
|82|novos|Débora chegou depois de Edgar na oficina 17. Quem chegou primeiro?|Edgar chegou primeiro.|Elisa chegou primeiro.|Doru chegou primeiro.|Elisa chegou primeiro.|
|83|novos|Célia chegou antes de Edgar na oficina 18. Quem chegou primeiro?|Célia chegou primeiro.|Caio chegou primeiro.|Carina chegou primeiro.|Carla chegou primeiro.|
|84|novos|Célia chegou depois de Edgar na oficina 18. Quem chegou primeiro?|Edgar chegou primeiro.|Elisa chegou primeiro.|Carina chegou primeiro.|Elisa chegou primeiro.|
|85|novos|Laraísa chegou antes de Beatriz na oficina 19. Quem chegou primeiro?|Laraísa chegou primeiro.|Lara chegouordou.|Bara chegou primeiro.|Lara chegou primeiro.|
|86|novos|Laraísa chegou depois de Beatriz na oficina 19. Quem chegou primeiro?|Beatriz chegou primeiro.|Bruno chegouordou.|Bara chegou primeiro.|Lara chegou primeiro.|
|87|novos|Célia chegou antes de Jonas na oficina 20. Quem chegou primeiro?|Célia chegou primeiro.|Carla chegou primeiro.|Jone chegou primeiro.|Cona chegou primeiro.|
|88|novos|Célia chegou depois de Jonas na oficina 20. Quem chegou primeiro?|Jonas chegou primeiro.|Julia chegou primeiro.|Jone chegou primeiro.|Jona chegou primeiro.|
|89|novos|Beatriz chegou antes de Jonas na oficina 21. Quem chegou primeiro?|Beatriz chegou primeiro.|Bruno chegou primeiro.|Bonosasu chegou primeiro.|Bona chegou primeiro.|
|90|novos|Beatriz chegou depois de Jonas na oficina 21. Quem chegou primeiro?|Jonas chegou primeiro.|Bruno chegou primeiro.|Bonosasu chegou primeiro.|Jona chegou primeiro.|
|91|novos|Beatriz chegou antes de Inês na oficina 22. Quem chegou primeiro?|Beatriz chegou primeiro.|Bô chegou primeiro.|Bia chegou primeiro.|Bola chegou primeiro.|
|92|novos|Beatriz chegou depois de Inês na oficina 22. Quem chegou primeiro?|Inês chegou primeiro.|Bruno chegou primeiro.|Bia chegou primeiro.|Bola chegou primeiro.|
|93|novos|Edgar chegou antes de Danilo na oficina 23. Quem chegou primeiro?|Edgar chegou primeiro.|Cordou.|Doto chegou primeiro.|Elisa chegou primeiro.|
|94|novos|Edgar chegou depois de Danilo na oficina 23. Quem chegou primeiro?|Danilo chegou primeiro.|Davi chegou primeiro.|Doto chegou primeiro.|Danilo chegou primeiro.|
|95|novos|Jonas chegou antes de Inês na oficina 24. Quem chegou primeiro?|Jonas chegou primeiro.|Julia chegou primeiro.|Jona chegou primeiro.|Jona chegou primeiro.|
|96|novos|Jonas chegou depois de Inês na oficina 24. Quem chegou primeiro?|Inês chegou primeiro.|Vitor chegou primeiro.|Jonazona chegou primeiro.|Jona chegou primeiro.|
|97|troca|Hoje cedo, Elisa entregou a mochila para Tiago na sala 1. Quem recebeu a mochila?|Tiago recebeu a mochila.|Tiago recebeu a mochila.|Tiago recebeu a mochila.|Tiago recebeu a mochila.|
|98|troca|Hoje cedo, Tiago entregou a mochila para Elisa na sala 1. Quem recebeu a mochila?|Elisa recebeu a mochila.|Tiago.|Tiago recebeu a mochila.|Tiago recebeu a mochila.|
|99|troca|Hoje cedo, Nina entregou a chave para Lucas na sala 2. Quem recebeu a chave?|Lucas recebeu a chave.|Lu a chave.|Lucas recebeu a chave.|Lucas recebeu a chave.|
|100|troca|Hoje cedo, Lucas entregou a chave para Nina na sala 2. Quem recebeu a chave?|Nina recebeu a chave.|Bruno recebeu a chave.|Lucas recebeu a chave.|Lucas recebeu a chave.|
|101|troca|Hoje cedo, Vitor entregou a mochila para Ana na sala 3. Quem recebeu a mochila?|Ana recebeu a mochila.|Vitor recebeu a mochila.|Ana recebeu a mochila.|Ana recebeu a mochila.|
|102|troca|Hoje cedo, Ana entregou a mochila para Vitor na sala 3. Quem recebeu a mochila?|Vitor recebeu a mochila.|Bruno recebeu a mochila.|Ana recebeu a mochila.|Ana recebeu a mochila.|
|103|troca|Hoje cedo, Ana entregou a carta para Julia na sala 4. Quem recebeu a carta?|Julia recebeu a carta.|Ana recebeu a carta.|Julia recebeu a carta.|Ana recebeu a carta.|
|104|troca|Hoje cedo, Julia entregou a carta para Ana na sala 4. Quem recebeu a carta?|Ana recebeu a carta.|Ana recebeu a carta.|Ana recebeu a carta.|Ana recebeu a carta.|
|105|troca|Hoje cedo, Alice entregou o livro para Vitor na sala 5. Quem recebeu o livro?|Vitor recebeu o livro.|Bruno recebeu a flor.|Vitor recebeu o livro.|Alice recebeu o livro.|
|106|troca|Hoje cedo, Vitor entregou o livro para Alice na sala 5. Quem recebeu o livro?|Alice recebeu o livro.|Bruno recebeu a cidade.|Alice recebeu o livro.|Alice recebeu o livro.|
|107|troca|Hoje cedo, Lucas entregou o caderno para Caio na sala 6. Quem recebeu o caderno?|Caio recebeu o caderno.|Beto recebeu a bola.|Caio recebeu o caderno.|Caio recebeu o caderno.|
|108|troca|Hoje cedo, Caio entregou o caderno para Lucas na sala 6. Quem recebeu o caderno?|Lucas recebeu o caderno.|Lu a mochila.|Caio recebeu o caderno.|Caio recebeu o caderno.|
|109|troca|Hoje cedo, Elisa entregou a bola para Paulo na sala 7. Quem recebeu a bola?|Paulo recebeu a bola.|Paulo recebeu a bola.|Paulo recebeu a bola.|Paulo recebeu a bola.|
|110|troca|Hoje cedo, Paulo entregou a bola para Elisa na sala 7. Quem recebeu a bola?|Elisa recebeu a bola.|Bruno recebeu a bola.|Paulo recebeu a bola.|Paulo recebeu a bola.|
|111|troca|Hoje cedo, Tiago entregou o livro para Ana na sala 8. Quem recebeu o livro?|Ana recebeu o livro.|Tiago recebeu o livro.|Ana recebeu o livro.|Ana recebeu o livro.|
|112|troca|Hoje cedo, Ana entregou o livro para Tiago na sala 8. Quem recebeu o livro?|Tiago recebeu o livro.|Tiago recebeu o livro.|Ana recebeu o livro.|Ana recebeu o livro.|
|113|troca|Hoje cedo, João entregou o presente para Paulo na sala 9. Quem recebeu o presente?|Paulo recebeu o presente.|Paulo recebeu a bola.|João recebeu o presente.|Paulo recebeu o presente.|
|114|troca|Hoje cedo, Paulo entregou o presente para João na sala 9. Quem recebeu o presente?|João recebeu o presente.|Paulo recebeu a bola.|João recebeu o presente.|Paulo recebeu o presente.|
|115|troca|Hoje cedo, Helena entregou o livro para Beto na sala 10. Quem recebeu o livro?|Beto recebeu o livro.|Beto recebeu o livro.|Beto recebeu o livro.|Beto recebeu o livro.|
|116|troca|Hoje cedo, Beto entregou o livro para Helena na sala 10. Quem recebeu o livro?|Helena recebeu o livro.|Beto recebeu a flor.|Helena recebeu o livro.|Helena recebeu o livro.|
|117|troca|Hoje cedo, Laura entregou o caderno para Nina na sala 11. Quem recebeu o caderno?|Nina recebeu o caderno.|Bruno recebeu a estrada recebeu a estrada.|Laura recebeu o caderno.|Nina recebeu o caderno.|
|118|troca|Hoje cedo, Nina entregou o caderno para Laura na sala 11. Quem recebeu o caderno?|Laura recebeu o caderno.|Laura recebeu a chave.|Laura recebeu o caderno.|Laura recebeu o caderno.|
|119|troca|Hoje cedo, Laura entregou o presente para Beto na sala 12. Quem recebeu o presente?|Beto recebeu o presente.|Beto recebeu a bola.|Laura recebeu o presente.|Beto recebeu o presente.|
|120|troca|Hoje cedo, Beto entregou o presente para Laura na sala 12. Quem recebeu o presente?|Laura recebeu o presente.|Beto recebeu a bola.|Laura recebeu o presente.|Laura recebeu o presente.|
|121|troca|Hoje cedo, Marina entregou a caneta para Lia na sala 13. Quem recebeu a caneta?|Lia recebeu a caneta.|Marina recebeu a caneta.|Lia recebeu a caneta.|Lia recebeu a caneta.|
|122|troca|Hoje cedo, Lia entregou a caneta para Marina na sala 13. Quem recebeu a caneta?|Marina recebeu a caneta.|Marina recebeu a caneta.|Lia recebeu a caneta.|Lia recebeu a caneta.|
|123|troca|Hoje cedo, Lucas entregou o livro para Alice na sala 14. Quem recebeu o livro?|Alice recebeu o livro.|Alice recebeu o livro.|Alice recebeu o livro.|Alice recebeu o livro.|
|124|troca|Hoje cedo, Alice entregou o livro para Lucas na sala 14. Quem recebeu o livro?|Lucas recebeu o livro.|Lu a flor.|Lu recebeu o livro.|Alice recebeu o livro.|
|125|troca|Hoje cedo, Tiago entregou a mala para Sofia na sala 15. Quem recebeu a mala?|Sofia recebeu a mala.|Tiago recebeu a mala.|Sofia recebeu a cego.|Tiago recebeu a mala.|
|126|troca|Hoje cedo, Sofia entregou a mala para Tiago na sala 15. Quem recebeu a mala?|Tiago recebeu a mala.|Tiago.|Sofia recebeu a mala.|Tiago recebeu a mala.|
|127|troca|Hoje cedo, Sofia entregou o relógio para Laura na sala 16. Quem recebeu o relógio?|Laura recebeu o relógio.|Sofia recebeu a flor.|Laura recebeu o relógio.|Laura recebeu o relógio.|
|128|troca|Hoje cedo, Laura entregou o relógio para Sofia na sala 16. Quem recebeu o relógio?|Sofia recebeu o relógio.|Bruno recebeu a bola.|Laura recebeu o relógio.|Sofia recebeu o relógio.|
|129|troca|Hoje cedo, Alice entregou a carta para Beto na sala 17. Quem recebeu a carta?|Beto recebeu a carta.|Beto recebeu a carta.|Alice recebeu a celice.|Alice recebeu a carta.|
|130|troca|Hoje cedo, Beto entregou a carta para Alice na sala 17. Quem recebeu a carta?|Alice recebeu a carta.|Bruno recebeu a carta.|Alice recebeu a ceto.|Alice recebeu a carta.|
|131|troca|Hoje cedo, Pedro entregou a bola para Marina na sala 18. Quem recebeu a bola?|Marina recebeu a bola.|Bruno.|Pedro recebeu a cedo.|Pedro recebeu a bola.|
|132|troca|Hoje cedo, Marina entregou a bola para Pedro na sala 18. Quem recebeu a bola?|Pedro recebeu a bola.|Marina recebeu a bola.|Pedro recebeu a cedo.|Pedro recebeu a bola.|
|133|troca|Hoje cedo, Diego entregou a mochila para Alice na sala 19. Quem recebeu a mochila?|Alice recebeu a mochila.|Alice recebeu a mochila.|Alice recebeu a mochila.|Alice recebeu a mochila.|
|134|troca|Hoje cedo, Alice entregou a mochila para Diego na sala 19. Quem recebeu a mochila?|Diego recebeu a mochila.|Bruno recebeu a mochila.|Alice recebeu a mochila.|Alice recebeu a mochila.|
|135|troca|Hoje cedo, Pedro entregou a mala para Hugo na sala 20. Quem recebeu a mala?|Hugo recebeu a mala.|Pedro.|Hugo recebeu a mala.|Hugo recebeu a mala.|
|136|troca|Hoje cedo, Hugo entregou a mala para Pedro na sala 20. Quem recebeu a mala?|Pedro recebeu a mala.|Hu a mala.|Hedro recebeu a mala.|Pedro recebeu a mala.|
|137|troca|Hoje cedo, Marina entregou a flor para Hugo na sala 21. Quem recebeu a flor?|Hugo recebeu a flor.|Marina recebeu a flor.|Hugo recebeu a flor.|Hugo recebeu a flor.|
|138|troca|Hoje cedo, Hugo entregou a flor para Marina na sala 21. Quem recebeu a flor?|Marina recebeu a flor.|Beto recebeu a flor.|Hugo recebeu a flor.|Harina recebeu a flor.|
|139|troca|Hoje cedo, Vitor entregou a flor para Laura na sala 22. Quem recebeu a flor?|Laura recebeu a flor.|Vitor recebeu a flor.|Laura recebeu a flor.|Vitor recebeu a flor.|
|140|troca|Hoje cedo, Laura entregou a flor para Vitor na sala 22. Quem recebeu a flor?|Vitor recebeu a flor.|Beto recebeu a flor.|Laura recebeu a flor.|Vitor recebeu a flor.|
|141|troca|Hoje cedo, Marina entregou a flor para Rosa na sala 23. Quem recebeu a flor?|Rosa recebeu a flor.|Marina recebeu a flor.|Rosa recebeu a cebe.|Rosa recebeu a flor.|
|142|troca|Hoje cedo, Rosa entregou a flor para Marina na sala 23. Quem recebeu a flor?|Marina recebeu a flor.|Beto recebeu a flor.|Rosa recebeu a cedo.|Marina recebeu a flor.|
|143|troca|Hoje cedo, Vitor entregou a flor para Pedro na sala 24. Quem recebeu a flor?|Pedro recebeu a flor.|Beto.|Vitor recebeu a flor.|Pedro recebeu a flor.|
|144|troca|Hoje cedo, Pedro entregou a flor para Vitor na sala 24. Quem recebeu a flor?|Vitor recebeu a flor.|Beto.|Vitor recebeu a flor.|Vitor recebeu a flor.|
|145|inédita|Lara emprestou o livro para Lucas. Quem emprestou o livro?|Lara emprestou o livro.|Lucas emprestou o livro.|Lucas emprestou o livro.|Lara emprestou o livro.|
|146|inédita|Elisa emprestou a mala para Alice. Quem emprestou a mala?|Elisa emprestou a mala.|Elisa emprestou a mala.|Alice emprestou a mala.|Elisa emprestou a mala.|
|147|inédita|Sofia emprestou a bola para Lara. Quem emprestou a bola?|Sofia emprestou a bola.|Sofia emprestou a bola.|Sofia emprestou a bola.|Sofia emprestou a bola.|
|148|inédita|Beto emprestou a flor para Rosa. Quem emprestou a flor?|Beto emprestou a flor.|Beto emprestou a flor.|Beto emprestou a flor.|Beto emprestou a flor.|
|149|inédita|Ana emprestou o cartão para Rosa. Quem emprestou o cartão?|Ana emprestou o cartão.|Ana emprestou o cartão.|Ana emprestou o cartão.|Ana emprestou o cartão.|
|150|inédita|Pedro emprestou a bola para Diego. Quem emprestou a bola?|Pedro emprestou a bola.|Pedro emprestou a bola.|Di emprestou a bola.|Pedro emprestou a bola.|
|151|inédita|Ana emprestou a caneta para Pedro. Quem emprestou a caneta?|Ana emprestou a caneta.|Ana emprestou a caneta.|Ana emprestou a caneta.|Ana emprestou a caneta.|
|152|inédita|Lara emprestou a bola para Helena. Quem emprestou a bola?|Lara emprestou a bola.|Lara emprestou a bola.|Lara emprestou a bola.|Lara emprestou a bola.|
|153|inédita|Diego emprestou a bola para Hugo. Quem emprestou a bola?|Diego emprestou a bola.|Diego emprestou a bola.|Di emprestou a bola.|Diego emprestou a bola.|
|154|inédita|Bruno emprestou o cartão para Caio. Quem emprestou o cartão?|Bruno emprestou o cartão.|Bruno emprestou o cartão.|Bruno emprestou o cartão.|Bruno emprestou o cartão.|
|155|inédita|Rosa emprestou a flor para Helena. Quem emprestou a flor?|Rosa emprestou a flor.|Rosa emprestou a flor.|Rosa emprestou a flor.|Rosa emprestou a flor.|
|156|inédita|Laura emprestou a bola para Carla. Quem emprestou a bola?|Laura emprestou a bola.|Laura emprestou a bola.|Laura emprestou a bola.|Laura emprestou a bola.|
|157|inédita|Alice emprestou a mala para Beto. Quem emprestou a mala?|Alice emprestou a mala.|Alice emprestou a mala.|Alice emprestou a mala.|Alice emprestou a mala.|
|158|inédita|Elisa emprestou o relógio para Rosa. Quem emprestou o relógio?|Elisa emprestou o relógio.|Elisa emprestou o relógio.|Rosa emprestou o relógio.|Elisa emprestou o relógio.|
|159|inédita|Laura emprestou o cartão para Sofia. Quem emprestou o cartão?|Laura emprestou o cartão.|Laura emprestou o cartão.|Sofia emprestou o cartão.|Laura emprestou o cartão.|
|160|inédita|Paulo emprestou o livro para Bruno. Quem emprestou o livro?|Paulo emprestou o livro.|Paulo emprestou o livro.|Bruno emprestou o livro.|Paulo emprestou o livro.|
|161|inédita|Lia emprestou a bola para Rosa. Quem emprestou a bola?|Lia emprestou a bola.|Lia emprestou a bola.|Lia emprestou a bola.|Liaura emprestou a bola.|
|162|inédita|Helena emprestou a mala para Lia. Quem emprestou a mala?|Helena emprestou a mala.|Helena emprestou a mala.|Helena emprestou a mala.|Helena emprestou a mala.|
|163|inédita|Vitor emprestou a bola para Hugo. Quem emprestou a bola?|Vitor emprestou a bola.|Vitor emprestou a bola.|Vitor emprestou a bola.|Vitor emprestou a bola.|
|164|inédita|Caio emprestou o livro para Pedro. Quem emprestou o livro?|Caio emprestou o livro.|Caio emprestou o livro.|Caio emprestou o livro.|Caio emprestou o livro.|
|165|inédita|Pedro emprestou a mala para João. Quem emprestou a mala?|Pedro emprestou a mala.|Pedro emprestou a mala.|Pedro emprestou a mala.|Pedro emprestou a mala.|
|166|inédita|João emprestou o caderno para Beto. Quem emprestou o caderno?|João emprestou o caderno.|João emprestou o caderno.|Jeto emprestou o caderno.|João emprestou o caderno.|
|167|inédita|Diego emprestou a flor para Tiago. Quem emprestou a flor?|Diego emprestou a flor.|Diego emprestou a flor.|Diego emprestou a flor.|Diego emprestou a flor.|
|168|inédita|Carla emprestou a carta para Lara. Quem emprestou a carta?|Carla emprestou a carta.|Carla emprestou a carta.|Carla emprestou a carta.|Carla emprestou a carta.|
|169|inédita|Tiago emprestou a carta para Julia. Quem emprestou a carta?|Tiago emprestou a carta.|Tiago emprestou a carta.|Julia emprestou a carta.|Tiago emprestou a carta.|
|170|inédita|Paulo emprestou a chave para Sofia. Quem emprestou a chave?|Paulo emprestou a chave.|Paulo emprestou a chave.|Paulo emprestou a chave.|Paulo emprestou a chave.|
|171|inédita|João emprestou a caneta para Carla. Quem emprestou a caneta?|João emprestou a caneta.|João emprestou a caneta.|João emprestou a caneta.|João emprestou a caneta.|
|172|inédita|Marina emprestou a mala para Davi. Quem emprestou a mala?|Marina emprestou a mala.|Marina emprestou a mala.|Davi emprestou a mala.|Marina emprestou a mala.|
|173|inédita|Caio emprestou a bola para Pedro. Quem emprestou a bola?|Caio emprestou a bola.|Carla emprestou a bola.|Caio emprestou a bola.|Caio emprestou a bola.|
|174|nomes|Késia chegou antes de Távino no setor 0. Quem chegou primeiro?|Késia chegou primeiro.|Tiago chegou primeiro.|Tiago chegou primeiro.|Tiago chegou primeiro.|
|175|nomes|Késia chegou depois de Távino no setor 0. Quem chegou primeiro?|Távino chegou primeiro.|Tiago chegou primeiro.|Tiago chegou primeiro.|Tiago chegou primeiro.|
|176|objetos|Leo entregou o zentil para Bia no setor 0. Quem recebeu o zentil?|Bia recebeu o zentil.|Bruno recebeu o livro.|Bia recebeu o zene.|Bia recebeu o zenenenenenu.|
|177|objetos|Bia entregou o zentil para Leo no setor 0. Quem recebeu o zentil?|Leo recebeu o zentil.|Lia recebeu o reco.|Lene recebeu o zene.|Lia recebeu o mochila.|
|178|informal|ó, Késia passou o zentil pra Távino lá no setor 0. quem ficou com isso?|Távino recebeu o zentil.|Tiago chegou primeiro.|Tiago recebeu o zenu.|Tiago recebeu o segio.|
|179|informal|ó, Távino passou o zentil pra Késia lá no setor 0. quem ficou com isso?|Késia recebeu o zentil.|Rafael chegou primeiro.|Tiago recebeu o zene.|Tiago recebeu o zenu.|
|180|cadeia|Késia deu o zentil para Távino. Depois Távino deu o zentil para Zelira. Quem ficou com o zentil?|Zelira ficou com o zentil.|Ana deu o rio.|Teni ficou com o Zeni.|Tenelira ficou com o zeni.|
|181|cadeia|Késia deu o zentil para Zelira. Depois Zelira deu o zentil para Távino. Quem ficou com o zentil?|Távino ficou com o zentil.|Ana deu o rio.|Teni ficou com o Zeni.|Teni ficou com o zeni.|
|182|inferência|Távino chegou depois de Késia. Zelira chegou depois de Távino. Quem chegou primeiro?|Késia chegou primeiro.|Bruno chegou primeiro.|Tiago chegou primeiro.|Tiago chegou primeiro.|
|183|inferência|Távino chegou depois de Zelira. Késia chegou depois de Távino. Quem chegou primeiro?|Zelira chegou primeiro.|Bruno chegou depois.|Tiago chegou primeiro.|Tiago chegou primeiro.|
|184|nomes|Quirino chegou antes de Leomar no setor 1. Quem chegou primeiro?|Quirino chegou primeiro.|Lara chegou primeiro.|Leo chegou primeiro.|Leo chegou primeiro.|
|185|nomes|Quirino chegou depois de Leomar no setor 1. Quem chegou primeiro?|Leomar chegou primeiro.|Lara chegou primeiro.|Leo chegou primeiro.|Leo chegou primeiro.|
|186|objetos|Leo entregou a fumera para Bia no setor 1. Quem recebeu a fumera?|Bia recebeu a fumera.|Beto recebeu a durar para não chegou primeiro.|Bia recebeume.|Bia recebeu a fume.|
|187|objetos|Bia entregou a fumera para Leo no setor 1. Quem recebeu a fumera?|Leo recebeu a fumera.|Lara recebeu a durar para não chegou depois.|Leo recebeume.|Lia recebeu a fume.|
|188|informal|ó, Quirino passou a fumera pra Leomar lá no setor 1. quem ficou com isso?|Leomar recebeu a fumera.|Beto inteira acordou.|Leome recebeumeumeume.|Leomera recebeu a fume.|
|189|informal|ó, Leomar passou a fumera pra Quirino lá no setor 1. quem ficou com isso?|Quirino recebeu a fumera.|Lara chegou primeiro.|Leome recebeume.|Leo recebeu a fume.|
|190|cadeia|Quirino deu a fumera para Leomar. Depois Leomar deu a fumera para Zelira. Quem ficou com a fumera?|Zelira ficou com a fumera.|Lara deu a chave.|Leome ficou com a fume.|Zelira ficou com a fura.|
|191|cadeia|Quirino deu a fumera para Zelira. Depois Zelira deu a fumera para Leomar. Quem ficou com a fumera?|Leomar ficou com a fumera.|Lara deu a mochila.|Leome ficou com a fume.|Lelomera ficou com a fumera.|
|192|inferência|Leomar chegou depois de Quirino. Zelira chegou depois de Leomar. Quem chegou primeiro?|Quirino chegou primeiro.|Lara chegou depois.|Leo chegou primeiro.|Zelira chegou primeiro.|
|193|inferência|Leomar chegou depois de Zelira. Quirino chegou depois de Leomar. Quem chegou primeiro?|Zelira chegou primeiro.|Lara chegou depois.|Leo chegou primeiro.|Zira chegou primeiro.|
|194|nomes|Dárila chegou antes de Késia no setor 2. Quem chegou primeiro?|Dárila chegou primeiro.|Davi chegou primeiro.|Davi chegou primeiro.|Davi chegou primeiro.|
|195|nomes|Dárila chegou depois de Késia no setor 2. Quem chegou primeiro?|Késia chegou primeiro.|Davi chegou primeiro.|Davi chegou primeiro.|Code chegou primeiro.|
|196|objetos|Leo entregou o calimbo para Bia no setor 2. Quem recebeu o calimbo?|Bia recebeu o calimbo.|Beto recebeu o relógio.|Bia recebeu o livro.|Bia recebeu o sebo.|
|197|objetos|Bia entregou o calimbo para Leo no setor 2. Quem recebeu o calimbo?|Leo recebeu o calimbo.|Lia recebeu o reco recebeu o barco recebeu o barco.|Lia recebeu o sebo.|Lia recebeu o sebo.|
|198|informal|ó, Dárila passou o calimbo pra Késia lá no setor 2. quem ficou com isso?|Késia recebeu o calimbo.|Cordou.|Dabo recebeu o vala.|Dabozimu recebeu o sebo.|
|199|informal|ó, Késia passou o calimbo pra Dárila lá no setor 2. quem ficou com isso?|Dárila recebeu o calimbo.|Ana chegou, o cidade inteira acordou.|Dimula recebeu o zi.|Dimubo recebeu o segre.|
|200|cadeia|Dárila deu o calimbo para Késia. Depois Késia deu o calimbo para Leomar. Quem ficou com o calimbo?|Leomar ficou com o calimbo.|Cafael deu o reco.|Lia ficou com o sebo.|Lia ficou com o caderno.|
|201|cadeia|Dárila deu o calimbo para Leomar. Depois Leomar deu o calimbo para Késia. Quem ficou com o calimbo?|Késia ficou com o calimbo.|Lia.|Lia ficou com o fobo.|Rimubo ficou com o bim.|
|202|inferência|Késia chegou depois de Dárila. Leomar chegou depois de Késia. Quem chegou primeiro?|Dárila chegou primeiro.|Lia chegou depois.|Lia chegou primeiro.|De chegou primeiro.|
|203|inferência|Késia chegou depois de Leomar. Dárila chegou depois de Késia. Quem chegou primeiro?|Leomar chegou primeiro.|Davi chegou depois.|Lia chegou primeiro.|Do chegou primeiro.|
|204|nomes|Dárila chegou antes de Ítalo no setor 3. Quem chegou primeiro?|Dárila chegou primeiro.|Davi chegou de um mapa.|Davilo chegou primeiro.|Davilo chegou primeiro.|
|205|nomes|Dárila chegou depois de Ítalo no setor 3. Quem chegou primeiro?|Ítalo chegou primeiro.|Davi chegou de um mapa.|Davilo chegou primeiro.|Cotare chegou primeiro.|
|206|objetos|Leo entregou a navora para Bia no setor 3. Quem recebeu a navora?|Bia recebeu a navora.|Beto recebeu a durar para não chegou, a cidade.|Bia recebeu a navo.|Bia recebeu a nara.|
|207|objetos|Bia entregou a navora para Leo no setor 3. Quem recebeu a navora?|Leo recebeu a navora.|Lara recebeu a nula recebeu a nuvem.|Levo recebeu a navo.|Lia recebeu a nara.|
|208|informal|ó, Dárila passou a navora pra Ítalo lá no setor 3. quem ficou com isso?|Ítalo recebeu a navora.|Davidem o mesmo sonho.|Dara recebeu a na.|Darazuzu recebeu a nara.|
|209|informal|ó, Ítalo passou a navora pra Dárila lá no setor 3. quem ficou com isso?|Dárila recebeu a navora.|Ana chegou, a cidade inteira acordou.|Duvola recebeu a na.|Dara recebeu a nalógio.|
|210|cadeia|Dárila deu a navora para Ítalo. Depois Ítalo deu a navora para Késia. Quem ficou com a navora?|Késia ficou com a navora.|Da a chave.|Sim.|Nina ficou com a nara.|
|211|cadeia|Dárila deu a navora para Késia. Depois Késia deu a navora para Ítalo. Quem ficou com a navora?|Ítalo ficou com a navora.|Ana deu a chave.|Dara ficou com a navo.|Covora ficou com a volralo.|
|212|inferência|Ítalo chegou depois de Dárila. Késia chegou depois de Ítalo. Quem chegou primeiro?|Dárila chegou primeiro.|Davi chegou primeiro.|Dazu chegou primeiro.|Data chegou primeiro.|
|213|inferência|Ítalo chegou depois de Késia. Dárila chegou depois de Ítalo. Quem chegou primeiro?|Késia chegou primeiro.|Davi chegou depois.|Dula chegou primeiro.|Data chegou primeiro.|
|214|nomes|Ruvani chegou antes de Távino no setor 4. Quem chegou primeiro?|Ruvani chegou primeiro.|Rosa chegou primeiro.|Ranivino chegou primeiro.|Ruvinovino chegou primeiro.|
|215|nomes|Ruvani chegou depois de Távino no setor 4. Quem chegou primeiro?|Távino chegou primeiro.|Tiago chegou primeiro.|Ranivino chegou primeiro.|Tuvinovino chegou primeiro.|
|216|objetos|Leo entregou o torquímetro para Bia no setor 4. Quem recebeu o torquímetro?|Bia recebeu o torquímetro.|Beto.|Bia recebeu o vome.|Bia recebeu o presente.|
|217|objetos|Bia entregou o torquímetro para Leo no setor 4. Quem recebeu o torquímetro?|Leo recebeu o torquímetro.|Lia.|Leome recebeu o pesome.|Lia recebeu o seme.|
|218|informal|ó, Ruvani passou o torquímetro pra Távino lá no setor 4. quem ficou com isso?|Távino recebeu o torquímetro.|Beto chegou depois.|Tume recebeume.|Tuseme recebeu o sete.|
|219|informal|ó, Távino passou o torquímetro pra Ruvani lá no setor 4. quem ficou com isso?|Ruvani recebeu o torquímetro.|Beto entre o riouno chegou, o rio.|Rumevame recebeume.|Ruva recebeu o semo.|
|220|cadeia|Ruvani deu o torquímetro para Távino. Depois Távino deu o torquímetro para Mirelu. Quem ficou com o torquímetro?|Mirelu ficou com o torquímetro.|S.|Me ficou com o deme.|Mino ficou com o gamino.|
|221|cadeia|Ruvani deu o torquímetro para Mirelu. Depois Mirelu deu o torquímetro para Távino. Quem ficou com o torquímetro?|Távino ficou com o torquímetro.|Tiago.|Mi ficou com o deme.|Mino ficou com o sino.|
|222|inferência|Távino chegou depois de Ruvani. Mirelu chegou depois de Távino. Quem chegou primeiro?|Ruvani chegou primeiro.|Tiago.|Riva chegou primeiro.|Miva chegou primeiro.|
|223|inferência|Távino chegou depois de Mirelu. Ruvani chegou depois de Távino. Quem chegou primeiro?|Mirelu chegou primeiro.|Rafael chegou depois.|Rino chegou primeiro.|Muvani chegou primeiro.|
|224|nomes|Távino chegou antes de Quirino no setor 5. Quem chegou primeiro?|Távino chegou primeiro.|Tiago chegou primeiro.|Tavino chegou primeiro.|Tavino chegou primeiro.|
|225|nomes|Távino chegou depois de Quirino no setor 5. Quem chegou primeiro?|Quirino chegou primeiro.|Davi chegou primeiro.|Tavino chegou primeiro.|Tavino chegou primeiro.|
|226|objetos|Leo entregou a espátula para Bia no setor 5. Quem recebeu a espátula?|Bia recebeu a espátula.|Bruno recebeu a bola.|Bia recebeu a cartão.|Bia recebeu a mochila.|
|227|objetos|Bia entregou a espátula para Leo no setor 5. Quem recebeu a espátula?|Leo recebeu a espátula.|Lia recebeu a bola.|Leola recebeu a cartão.|Lia recebeu a mochila.|
|228|informal|ó, Távino passou a espátula pra Quirino lá no setor 5. quem ficou com isso?|Quirino recebeu a espátula.|Bruno chegou primeiro.|Tirino recebeu a rua.|Titu recebeu a espino.|
|229|informal|ó, Quirino passou a espátula pra Távino lá no setor 5. quem ficou com isso?|Távino recebeu a espátula.|Carla inteira acordou.|Tirino recebeu a rua.|Tovinovinovino.|
|230|cadeia|Távino deu a espátula para Quirino. Depois Quirino deu a espátula para Ruvani. Quem ficou com a espátula?|Ruvani ficou com a espátula.|Tiago deu a bola.|Rirutu ficou com a rua.|Ranitu deu a gunituni.|
|231|cadeia|Távino deu a espátula para Ruvani. Depois Ruvani deu a espátula para Quirino. Quem ficou com a espátula?|Quirino ficou com a espátula.|Tiago.|Rirutu ficou com a cartão.|Riru ficou com a dino.|
|232|inferência|Quirino chegou depois de Távino. Ruvani chegou depois de Quirino. Quem chegou primeiro?|Távino chegou primeiro.|Rosa chegou primeiro.|Ririno chegou primeiro.|Tivani chegou primeiro.|
|233|inferência|Quirino chegou depois de Ruvani. Távino chegou depois de Quirino. Quem chegou primeiro?|Ruvani chegou primeiro.|Tiago.|Ririno chegou primeiro.|Tivavinovinovino chegou primeiro.|
|234|nomes|Leomar chegou antes de Zuleica no setor 6. Quem chegou primeiro?|Leomar chegou primeiro.|Lia chegou de dentro.|Zoca chegou primeiro.|Zuloca chegou primeiro.|
|235|nomes|Leomar chegou depois de Zuleica no setor 6. Quem chegou primeiro?|Zuleica chegou primeiro.|Beto chegou primeiro.|Zoca chegou primeiro.|Zuloca chegou primeiro.|
|236|objetos|Leo entregou o xilofone para Bia no setor 6. Quem recebeu o xilofone?|Bia recebeu o xilofone.|Beto recebeu o silêncio.|Bia recebeu o isofofo.|Bia recebeu o be.|
|237|objetos|Bia entregou o xilofone para Leo no setor 6. Quem recebeu o xilofone?|Leo recebeu o xilofone.|Lia.|Lefo recebeu o isefo.|Lia recebeu o be.|
|238|informal|ó, Leomar passou o xilofone pra Zuleica lá no setor 6. quem ficou com isso?|Zuleica recebeu o xilofone.|Bruno chegou que o cidade chegou primeiro.|Leofofo recebeu o Zo.|Zocafo recebeu o sebeu.|
|239|informal|ó, Zuleica passou o xilofone pra Leomar lá no setor 6. quem ficou com isso?|Leomar recebeu o xilofone.|Lia um mapa dança de dentro.|Leofofo recebeu o Zo.|Lecafo recebeu o seca.|
|240|cadeia|Leomar deu o xilofone para Zuleica. Depois Zuleica deu o xilofone para Zelira. Quem ficou com o xilofone?|Zelira ficou com o xilofone.|Lavidem o mesmo sonho.|Zo ficou com o Zo.|Zilo ficou com o Ziloca.|
|241|cadeia|Leomar deu o xilofone para Zelira. Depois Zelira deu o xilofone para Zuleica. Quem ficou com o xilofone?|Zuleica ficou com o xilofone.|Lavi deu o silêncio.|Zo ficou com o Zo.|Zilo ficou com o Zilifofilifilifilifilo.|
|242|inferência|Zuleica chegou depois de Leomar. Zelira chegou depois de Zuleica. Quem chegou primeiro?|Leomar chegou primeiro.|Lara chegou depois.|Leca chegou primeiro.|Zelira chegou primeiro.|
|243|inferência|Zuleica chegou depois de Zelira. Leomar chegou depois de Zuleica. Quem chegou primeiro?|Zelira chegou primeiro.|Lara chegou depois.|Leca chegou primeiro.|Zeca chegou primeiro.|
|244|nomes|Leomar chegou antes de Késia no setor 7. Quem chegou primeiro?|Leomar chegou primeiro.|Lia chegou de dentro.|Lia chegou primeiro.|Lia chegou primeiro.|
|245|nomes|Leomar chegou depois de Késia no setor 7. Quem chegou primeiro?|Késia chegou primeiro.|Beto chegou primeiro.|Lia chegou primeiro.|Lia chegou primeiro.|
|246|objetos|Leo entregou a bússola para Bia no setor 7. Quem recebeu a bússola?|Bia recebeu a bússola.|Elisa recebeu a montanha.|Bia recebeu a bime.|Bia recebeu a bisuviso.|
|247|objetos|Bia entregou a bússola para Leo no setor 7. Quem recebeu a bússola?|Leo recebeu a bússola.|Lia recebeu a bola.|Leola recebeu a bime.|Lia recebeu a bisesaso.|
|248|informal|ó, Leomar passou a bússola pra Késia lá no setor 7. quem ficou com isso?|Késia recebeu a bússola.|Encio chegou, um mapa dança de um mapacolhe os passos.|Lia recebeu a beo.|Lia recebeu a bu.|
|249|informal|ó, Késia passou a bússola pra Leomar lá no setor 7. quem ficou com isso?|Leomar recebeu a bússola.|Encio chegou, um mapa dança de um mapacolhe os passos.|Leola recebeu a beo.|Lia recebeu a beo.|
|250|cadeia|Leomar deu a bússola para Késia. Depois Késia deu a bússola para Távino. Quem ficou com a bússola?|Távino ficou com a bússola.|Encio.|Tiago ficou com a bime.|Tiago ficou com a binla.|
|251|cadeia|Leomar deu a bússola para Távino. Depois Távino deu a bússola para Késia. Quem ficou com a bússola?|Késia ficou com a bússola.|Elisa deu a montanha.|Tiago ficou com a bim.|Tia um ficou com a barla.|
|252|inferência|Késia chegou depois de Leomar. Távino chegou depois de Késia. Quem chegou primeiro?|Leomar chegou primeiro.|Tiago.|Lia chegou primeiro.|Tiago chegou primeiro.|
|253|inferência|Késia chegou depois de Távino. Leomar chegou depois de Késia. Quem chegou primeiro?|Távino chegou primeiro.|Lia chegou primeiro.|Lia chegou primeiro.|Tiago chegou primeiro.|
|254|nomes|Zelira chegou antes de Leomar no setor 8. Quem chegou primeiro?|Zelira chegou primeiro.|Rafael chegou primeiro.|Lara chegou primeiro.|Zelira chegou primeiro.|
|255|nomes|Zelira chegou depois de Leomar no setor 8. Quem chegou primeiro?|Leomar chegou primeiro.|Lara chegou de dentro.|Lara chegou primeiro.|Zelira chegou primeiro.|
|256|objetos|Leo entregou o diapasão para Bia no setor 8. Quem recebeu o diapasão?|Bia recebeu o diapasão.|—|Bia recebeu o lopa.|Bia recebeu o sepa.|
|257|objetos|Bia entregou o diapasão para Leo no setor 8. Quem recebeu o diapasão?|Leo recebeu o diapasão.|Lia recebeu o reco.|Leo recebeu o lopa.|Leo recebeu o sepa.|
|258|informal|ó, Zelira passou o diapasão pra Leomar lá no setor 8. quem ficou com isso?|Leomar recebeu o diapasão.|Lara chegou primeiro.|Leora recebeu o Zeo.|Leo recebeu o sepa.|
|259|informal|ó, Leomar passou o diapasão pra Zelira lá no setor 8. quem ficou com isso?|Zelira recebeu o diapasão.|Ana chegou que o cidade.|Leora recebeu o lopa.|Zelipa recebeu o sepa.|
|260|cadeia|Zelira deu o diapasão para Leomar. Depois Leomar deu o diapasão para Zuleica. Quem ficou com o diapasão?|Zuleica ficou com o diapasão.|Lana deu o trem.|Leo ficou com o Zo.|Zulupa ficou com o Zulu.|
|261|cadeia|Zelira deu o diapasão para Zuleica. Depois Zuleica deu o diapasão para Leomar. Quem ficou com o diapasão?|Leomar ficou com o diapasão.|Ana deu o cartão.|Leo ficou com o Zo.|Zulumineo ficou com o Zo.|
|262|inferência|Leomar chegou depois de Zelira. Zuleica chegou depois de Leomar. Quem chegou primeiro?|Zelira chegou primeiro.|Lara chegou depois.|Leo chegou primeiro.|Zulelira chegou primeiro.|
|263|inferência|Leomar chegou depois de Zuleica. Zelira chegou depois de Leomar. Quem chegou primeiro?|Zuleica chegou primeiro.|Lara chegou depois.|Leo chegou primeiro.|Zelira chegou primeiro.|
|264|nomes|Naiomi chegou antes de Quirino no setor 9. Quem chegou primeiro?|Naiomi chegou primeiro.|Nina chegou primeiro.|Naio chegou primeiro.|Naio chegou primeiro.|
|265|nomes|Naiomi chegou depois de Quirino no setor 9. Quem chegou primeiro?|Quirino chegou primeiro.|Davi chegou primeiro.|Naio chegou primeiro.|Naio chegou primeiro.|
|266|objetos|Leo entregou a catraca para Bia no setor 9. Quem recebeu a catraca?|Bia recebeu a catraca.|Beto recebeu a bola.|Bia recebeu a caca.|Bia recebeu a caca.|
|267|objetos|Bia entregou a catraca para Leo no setor 9. Quem recebeu a catraca?|Leo recebeu a catraca.|Lia recebeu a música.|Leo recebeu a cani.|Lia recebeu a caca.|
|268|informal|ó, Naiomi passou a catraca pra Quirino lá no setor 9. quem ficou com isso?|Quirino recebeu a catraca.|Ana chegou primeiro.|Naca recebeu a caho.|Naio recebeu a cabe.|
|269|informal|ó, Quirino passou a catraca pra Naiomi lá no setor 9. quem ficou com isso?|Naiomi recebeu a catraca.|Bruno entre a bola.|Nami recebeu a camu.|Naio recebeu a cabe.|
|270|cadeia|Naiomi deu a catraca para Quirino. Depois Quirino deu a catraca para Ruvani. Quem ficou com a catraca?|Ruvani ficou com a catraca.|Nina deu a bola.|Riruca ficou com a cani.|Rani deu a cani deu a cani.|
|271|cadeia|Naiomi deu a catraca para Ruvani. Depois Ruvani deu a catraca para Quirino. Quem ficou com a catraca?|Quirino ficou com a catraca.|Nina deu a bola.|Riru ficou com a cani.|Rani ficou com a caco.|
|272|inferência|Quirino chegou depois de Naiomi. Ruvani chegou depois de Quirino. Quem chegou primeiro?|Naiomi chegou primeiro.|Rafael chegou depois.|Riruvaniva chegou primeiro.|Raio chegou primeiro.|
|273|inferência|Quirino chegou depois de Ruvani. Naiomi chegou depois de Quirino. Quem chegou primeiro?|Ruvani chegou primeiro.|Rafael chegou depois.|Ririnobe chegou primeiro.|Raio chegou primeiro.|
|274|nomes|Mirelu chegou antes de Késia no setor 10. Quem chegou primeiro?|Mirelu chegou primeiro.|Marina chegou primeiro.|Mire chegou primeiro.|Mire chegou primeiro.|
|275|nomes|Mirelu chegou depois de Késia no setor 10. Quem chegou primeiro?|Késia chegou primeiro.|Elisa chegou de um mapa dança de dentro.|Mire chegou primeiro.|Core chegou primeiro.|
|276|objetos|Leo entregou o alicate para Bia no setor 10. Quem recebeu o alicate?|Bia recebeu o alicate.|Beto recebeu o livro.|Bia recebeu o mundo.|Bia recebeu o presente.|
|277|objetos|Bia entregou o alicate para Leo no setor 10. Quem recebeu o alicate?|Leo recebeu o alicate.|Lia recebeu o presente.|Leo recebeu o fute.|Lia recebeu o presente.|
|278|informal|ó, Mirelu passou o alicate pra Késia lá no setor 10. quem ficou com isso?|Késia recebeu o alicate.|Elisa.|Mire recebeu o funi.|Marla recebeu o presente.|
|279|informal|ó, Késia passou o alicate pra Mirelu lá no setor 10. quem ficou com isso?|Mirelu recebeu o alicate.|Marina chegou primeiro.|Mire ficou com o fula.|Marire recebeu o caderno.|
|280|cadeia|Mirelu deu o alicate para Késia. Depois Késia deu o alicate para Naiomi. Quem ficou com o alicate?|Naiomi ficou com o alicate.|Marina deu o livro.|Mi ficou com o fumo.|Naio ficou com o presente.|
|281|cadeia|Mirelu deu o alicate para Naiomi. Depois Naiomi deu o alicate para Késia. Quem ficou com o alicate?|Késia ficou com o alicate.|Marina deu o livro.|Mi ficou com o fumo.|Naio ficou com o mundo.|
|282|inferência|Késia chegou depois de Mirelu. Naiomi chegou depois de Késia. Quem chegou primeiro?|Mirelu chegou primeiro.|Marina chegou depois.|Miremi chegou primeiro.|Mari chegou primeiro.|
|283|inferência|Késia chegou depois de Naiomi. Mirelu chegou depois de Késia. Quem chegou primeiro?|Naiomi chegou primeiro.|Marina chegou depois.|Mi chegou primeiro.|Miremi chegou primeiro.|
|284|nomes|Ítalo chegou antes de Leomar no setor 11. Quem chegou primeiro?|Ítalo chegou primeiro.|Tiago chegou de um mapa.|Leo chegou primeiro.|Leo chegou primeiro.|
|285|nomes|Ítalo chegou depois de Leomar no setor 11. Quem chegou primeiro?|Leomar chegou primeiro.|Lia chegou de dentro.|Leo chegou primeiro.|Leo chegou primeiro.|
|286|objetos|Leo entregou a ampulheta para Bia no setor 11. Quem recebeu a ampulheta?|Bia recebeu a ampulheta.|Beto.|Bia recebeu a disuta.|Bia recebeu a neta.|
|287|objetos|Bia entregou a ampulheta para Leo no setor 11. Quem recebeu a ampulheta?|Leo recebeu a ampulheta.|Lia recebeu a janela.|Leo recebeu a poge.|Lia recebeu a naruta.|
|288|informal|ó, Ítalo passou a ampulheta pra Leomar lá no setor 11. quem ficou com isso?|Leomar recebeu a ampulheta.|Beto.|Leo recebeu a diseo.|Leo recebeu a sefazo.|
|289|informal|ó, Leomar passou a ampulheta pra Ítalo lá no setor 11. quem ficou com isso?|Ítalo recebeu a ampulheta.|Ana chegou, a cidade inteira acordou.|Leotalo recebeu a setisu.|Duta recebeu a seta.|
|290|cadeia|Ítalo deu a ampulheta para Leomar. Depois Leomar deu a ampulheta para Késia. Quem ficou com a ampulheta?|Késia ficou com a ampulheta.|Lia.|Lia ficou com a hata.|Lia ficou com a faroruta.|
|291|cadeia|Ítalo deu a ampulheta para Késia. Depois Késia deu a ampulheta para Leomar. Quem ficou com a ampulheta?|Leomar ficou com a ampulheta.|Pedro.|Lia ficou com a Logo.|Lia ficou com a huta.|
|292|inferência|Leomar chegou depois de Ítalo. Késia chegou depois de Leomar. Quem chegou primeiro?|Ítalo chegou primeiro.|Lia chegou depois.|Lia chegou primeiro.|Lia chegou primeiro.|
|293|inferência|Leomar chegou depois de Késia. Ítalo chegou depois de Leomar. Quem chegou primeiro?|Késia chegou primeiro.|Lia chegou depois.|Lia chegou primeiro.|Lia chegou primeiro.|
|294|nomes|Leomar chegou antes de Quirino no setor 12. Quem chegou primeiro?|Leomar chegou primeiro.|Lara chegou primeiro.|Leo chegou primeiro.|Leo chegou primeiro.|
|295|nomes|Leomar chegou depois de Quirino no setor 12. Quem chegou primeiro?|Quirino chegou primeiro.|Davi chegou primeiro.|Leo chegou primeiro.|Leo chegou primeiro.|
|296|objetos|Leo entregou o zentil para Bia no setor 12. Quem recebeu o zentil?|Bia recebeu o zentil.|Bruno recebeu o livro.|Bia recebeu o zene.|Bia recebeu o zenenenenenu.|
|297|objetos|Bia entregou o zentil para Leo no setor 12. Quem recebeu o zentil?|Leo recebeu o zentil.|Lia recebeu o reco.|Lene recebeu o zene.|Lia recebeu o mochila.|
|298|informal|ó, Leomar passou o zentil pra Quirino lá no setor 12. quem ficou com isso?|Quirino recebeu o zentil.|Ana chegou primeiro.|Leo recebeu o zene.|Lazo recebeu o zo.|
|299|informal|ó, Quirino passou o zentil pra Leomar lá no setor 12. quem ficou com isso?|Leomar recebeu o zentil.|Beto entre o rio.|Leo recebeu o zene.|Leo recebeu o zo.|
|300|cadeia|Leomar deu o zentil para Quirino. Depois Quirino deu o zentil para Zuleica. Quem ficou com o zentil?|Zuleica ficou com o zentil.|Lara deu o livro.|Zi ficou com o Zi.|Zenuca ficou com o zenoca.|
|301|cadeia|Leomar deu o zentil para Zuleica. Depois Zuleica deu o zentil para Quirino. Quem ficou com o zentil?|Quirino ficou com o zentil.|La.|Zene ficou com o Zene.|Zuloca ficou com o zeno.|
|302|inferência|Quirino chegou depois de Leomar. Zuleica chegou depois de Quirino. Quem chegou primeiro?|Leomar chegou primeiro.|Laura chegou depois.|Leo chegou primeiro.|Zoca chegou primeiro.|
|303|inferência|Quirino chegou depois de Zuleica. Leomar chegou depois de Quirino. Quem chegou primeiro?|Zuleica chegou primeiro.|Laura chegou depois.|Leo chegou primeiro.|Zoca chegou primeiro.|
|304|nomes|Ítalo chegou antes de Mirelu no setor 13. Quem chegou primeiro?|Ítalo chegou primeiro.|Marina chegou de um mapa.|Mirelo chegou primeiro.|Mirelo chegou primeiro.|
|305|nomes|Ítalo chegou depois de Mirelu no setor 13. Quem chegou primeiro?|Mirelu chegou primeiro.|Marina chegou de um maina chegou de dentro.|Mirelo chegou primeiro.|Mirelo chegou primeiro.|
|306|objetos|Leo entregou a fumera para Bia no setor 13. Quem recebeu a fumera?|Bia recebeu a fumera.|Beto recebeu a caneta.|Bia recebeume.|Bia recebeu a fume.|
|307|objetos|Bia entregou a fumera para Leo no setor 13. Quem recebeu a fumera?|Leo recebeu a fumera.|Lara recebeu a nula recebeu a nuvem.|Leo recebeume.|Lia recebeu a fume.|
|308|informal|ó, Ítalo passou a fumera pra Mirelu lá no setor 13. quem ficou com isso?|Mirelu recebeu a fumera.|Marina chegou primeiro.|Mire recebeu a fume.|Mire recebeu a fulo.|
|309|informal|ó, Mirelu passou a fumera pra Ítalo lá no setor 13. quem ficou com isso?|Ítalo recebeu a fumera.|Encio.|Mire recebeu a fume.|Marla recebeu a fure.|
|310|cadeia|Ítalo deu a fumera para Mirelu. Depois Mirelu deu a fumera para Naiomi. Quem ficou com a fumera?|Naiomi ficou com a fumera.|Hucas deu a mochila.|Mireme.|Maio ficou com a fumire.|
|311|cadeia|Ítalo deu a fumera para Naiomi. Depois Naiomi deu a fumera para Mirelu. Quem ficou com a fumera?|Mirelu ficou com a fumera.|A.|Mi.|Mire ficou com a fure.|
|312|inferência|Mirelu chegou depois de Ítalo. Naiomi chegou depois de Mirelu. Quem chegou primeiro?|Ítalo chegou primeiro.|Paulo chegou depois.|Mi chegou primeiro.|Maio chegou primeiro.|
|313|inferência|Mirelu chegou depois de Naiomi. Ítalo chegou depois de Mirelu. Quem chegou primeiro?|Naiomi chegou primeiro.|Elisa.|Mirelo chegou primeiro.|Maio chegou primeiro.|
|314|nomes|Késia chegou antes de Naiomi no setor 14. Quem chegou primeiro?|Késia chegou primeiro.|Ana chegou de dentro dança de dentro.|Namimimi chegou primeiro.|Naio chegou primeiro.|
|315|nomes|Késia chegou depois de Naiomi no setor 14. Quem chegou primeiro?|Naiomi chegou primeiro.|Beto chegou de dentro dança de dentro.|Naio chegou primeiro.|Naio chegou primeiro.|
|316|objetos|Leo entregou o calimbo para Bia no setor 14. Quem recebeu o calimbo?|Bia recebeu o calimbo.|Beto recebeu o relógio.|Bia recebeu o livro.|Bia recebeu o sebo.|
|317|objetos|Bia entregou o calimbo para Leo no setor 14. Quem recebeu o calimbo?|Leo recebeu o calimbo.|Lia recebeu o reco.|Lia recebeu o sebo.|Lia recebeu o sebo.|
|318|informal|ó, Késia passou o calimbo pra Naiomi lá no setor 14. quem ficou com isso?|Naiomi recebeu o calimbo.|Ana chegou, o cidade inteira acordou.|Namibo recebeu o sebo.|Naio recebeu o seni.|
|319|informal|ó, Naiomi passou o calimbo pra Késia lá no setor 14. quem ficou com isso?|Késia recebeu o calimbo.|Ana chegou, faltava uma pequena eternidade.|Nabo recebeu o sebo.|Naio recebeu o sebo.|
|320|cadeia|Késia deu o calimbo para Naiomi. Depois Naiomi deu o calimbo para Yelmo. Quem ficou com o calimbo?|Yelmo ficou com o calimbo.|Ana deu o reco.|Nabomi ficou com o jim.|Naio ficou com o fomo.|
|321|cadeia|Késia deu o calimbo para Yelmo. Depois Yelmo deu o calimbo para Naiomi. Quem ficou com o calimbo?|Naiomi ficou com o calimbo.|Caulo deu o reco.|Namo ficou com o dubomo.|Nelu ficou com o fomi.|
|322|inferência|Naiomi chegou depois de Késia. Yelmo chegou depois de Naiomi. Quem chegou primeiro?|Késia chegou primeiro.|Elisa.|Namomimo chegou primeiro.|Namomi chegou primeiro.|
|323|inferência|Naiomi chegou depois de Yelmo. Késia chegou depois de Naiomi. Quem chegou primeiro?|Yelmo chegou primeiro.|Nina chegou primeiro.|Namomimo chegou primeiro.|Naio chegou primeiro.|
|324|nomes|Dárila chegou antes de Zelira no setor 15. Quem chegou primeiro?|Dárila chegou primeiro.|Diego chegou primeiro.|Zi chegou primeiro.|Zelira chegou primeiro.|
|325|nomes|Dárila chegou depois de Zelira no setor 15. Quem chegou primeiro?|Zelira chegou primeiro.|Diego chegou primeiro.|Zi chegou primeiro.|Zelira chegou primeiro.|
|326|objetos|Leo entregou a navora para Bia no setor 15. Quem recebeu a navora?|Bia recebeu a navora.|Beto recebeu a durar para não chegou primeiro.|Bia recebeu a navo.|Bia recebeu a nara.|
|327|objetos|Bia entregou a navora para Leo no setor 15. Quem recebeu a navora?|Leo recebeu a navora.|Lara recebeu a nuvem.|Levo recebeu a nara.|Lia recebeu a nara.|
|328|informal|ó, Dárila passou a navora pra Zelira lá no setor 15. quem ficou com isso?|Zelira recebeu a navora.|Vitorosa.|Dila recebeu a nazi.|Dira recebeu a navora.|
|329|informal|ó, Zelira passou a navora pra Dárila lá no setor 15. quem ficou com isso?|Dárila recebeu a navora.|Ana chegou primeiro.|Dila recebeu a navola.|Dirira recebeu a nara.|
|330|cadeia|Dárila deu a navora para Zelira. Depois Zelira deu a navora para Ítalo. Quem ficou com a navora?|Ítalo ficou com a navora.|Ana deu a chave.|Zi ficou com a navo.|Zelisira ficou com a naraloralo.|
|331|cadeia|Dárila deu a navora para Ítalo. Depois Ítalo deu a navora para Zelira. Quem ficou com a navora?|Zelira ficou com a navora.|Diego deu a chave.|Zi ficou com a navo.|Zelira ficou com a nara.|
|332|inferência|Zelira chegou depois de Dárila. Ítalo chegou depois de Zelira. Quem chegou primeiro?|Dárila chegou primeiro.|Diego chegou depois.|Zeli chegou primeiro.|Zelu chegou primeiro.|
|333|inferência|Zelira chegou depois de Ítalo. Dárila chegou depois de Zelira. Quem chegou primeiro?|Ítalo chegou primeiro.|Diego chegou depois.|Zeli chegou primeiro.|Dira chegou primeiro.|
|334|nomes|Yelmo chegou antes de Zelira no setor 16. Quem chegou primeiro?|Yelmo chegou primeiro.|Marina chegou primeiro.|Zi chegou primeiro.|Zelira chegou primeiro.|
|335|nomes|Yelmo chegou depois de Zelira no setor 16. Quem chegou primeiro?|Zelira chegou primeiro.|Nina chegou primeiro.|Zi chegou primeiro.|Zelira chegou primeiro.|
|336|objetos|Leo entregou o torquímetro para Bia no setor 16. Quem recebeu o torquímetro?|Bia recebeu o torquímetro.|Beto.|Bia recebeu o vome.|Bia recebeu o presente.|
|337|objetos|Bia entregou o torquímetro para Leo no setor 16. Quem recebeu o torquímetro?|Leo recebeu o torquímetro.|Lia.|Leome recebeu o cirime.|Lia recebeu o seme.|
|338|informal|ó, Yelmo passou o torquímetro pra Zelira lá no setor 16. quem ficou com isso?|Zelira recebeu o torquímetro.|Elisa.|Zimememe recebeume.|Zelira recebeu o sebe.|
|339|informal|ó, Zelira passou o torquímetro pra Yelmo lá no setor 16. quem ficou com isso?|Yelmo recebeu o torquímetro.|Ana chegou depois.|Dimemome ficou com o seme.|Zelizelizeli recebeu o sebe.|
|340|cadeia|Yelmo deu o torquímetro para Zelira. Depois Zelira deu o torquímetro para Naiomi. Quem ficou com o torquímetro?|Naiomi ficou com o torquímetro.|Ana deu o reco.|Zimeme ficou com o pime.|Naio ficou com o hube.|
|341|cadeia|Yelmo deu o torquímetro para Naiomi. Depois Naiomi deu o torquímetro para Zelira. Quem ficou com o torquímetro?|Zelira ficou com o torquímetro.|Alice.|Zime ficou com o Zi.|Naio ficou com o Zaio.|
|342|inferência|Zelira chegou depois de Yelmo. Naiomi chegou depois de Zelira. Quem chegou primeiro?|Yelmo chegou primeiro.|Nina chegou depois.|Zelimo chegou primeiro.|Nelira chegou primeiro.|
|343|inferência|Zelira chegou depois de Naiomi. Yelmo chegou depois de Zelira. Quem chegou primeiro?|Naiomi chegou primeiro.|Pedro chegou primeiro.|Zelimi chegou primeiro.|Neleleli chegou primeiro.|
|344|nomes|Quirino chegou antes de Leomar no setor 17. Quem chegou primeiro?|Quirino chegou primeiro.|Lara chegou de dentro.|Leo chegou primeiro.|Leo chegou primeiro.|
|345|nomes|Quirino chegou depois de Leomar no setor 17. Quem chegou primeiro?|Leomar chegou primeiro.|Lara chegou de dentro.|Leo chegou primeiro.|Leo chegou primeiro.|
|346|objetos|Leo entregou a espátula para Bia no setor 17. Quem recebeu a espátula?|Bia recebeu a espátula.|Bruno recebeu a bola.|Bia recebeu a cartão.|Bia recebeu a mochila.|
|347|objetos|Bia entregou a espátula para Leo no setor 17. Quem recebeu a espátula?|Leo recebeu a espátula.|Lia recebeu a bola.|Leola recebeu a cartão.|Lia recebeu a mochila.|
|348|informal|ó, Quirino passou a espátula pra Leomar lá no setor 17. quem ficou com isso?|Leomar recebeu a espátula.|Beto entre o espelho.|Leola recebeu a rua.|Leo recebeu aino.|
|349|informal|ó, Leomar passou a espátula pra Quirino lá no setor 17. quem ficou com isso?|Quirino recebeu a espátula.|Ana chegou primeiro.|Leotu recebeu a peseo.|Latu recebeu a setu.|
|350|cadeia|Quirino deu a espátula para Leomar. Depois Leomar deu a espátula para Késia. Quem ficou com a espátula?|Késia ficou com a espátula.|Lia.|Lia ficou com a ze.|Lia ficou com a lansa.|
|351|cadeia|Quirino deu a espátula para Késia. Depois Késia deu a espátula para Leomar. Quem ficou com a espátula?|Leomar ficou com a espátula.|Elisa deu a bola.|Lia ficou com a cartão.|Lia ficou com a mochila.|
|352|inferência|Leomar chegou depois de Quirino. Késia chegou depois de Leomar. Quem chegou primeiro?|Quirino chegou primeiro.|Lia.|Lia chegou primeiro.|Lia chegou primeiro.|
|353|inferência|Leomar chegou depois de Késia. Quirino chegou depois de Leomar. Quem chegou primeiro?|Késia chegou primeiro.|Lia chegou depois.|Lia chegou primeiro.|Lia chegou primeiro.|
|354|nomes|Ítalo chegou antes de Dárila no setor 18. Quem chegou primeiro?|Ítalo chegou primeiro.|Rosa chegou primeiro.|Davi chegou primeiro.|Datalo chegou primeiro.|
|355|nomes|Ítalo chegou depois de Dárila no setor 18. Quem chegou primeiro?|Dárila chegou primeiro.|Davi chegou de um mapa.|Davi chegou primeiro.|Data chegou primeiro.|
|356|objetos|Leo entregou o xilofone para Bia no setor 18. Quem recebeu o xilofone?|Bia recebeu o xilofone.|Beto recebeu o silêncio chegou que o silêncio.|Bia recebeu o zafo.|Bia recebeu o be.|
|357|objetos|Bia entregou o xilofone para Leo no setor 18. Quem recebeu o xilofone?|Leo recebeu o xilofone.|Lia.|Lefo recebeu o za.|Lia recebeu o be.|
|358|informal|ó, Ítalo passou o xilofone pra Dárila lá no setor 18. quem ficou com isso?|Dárila recebeu o xilofone.|Cre chegou que o rio.|Dola recebeu o zo.|Donefofo recebeu o seja.|
|359|informal|ó, Dárila passou o xilofone pra Ítalo lá no setor 18. quem ficou com isso?|Ítalo recebeu o xilofone.|Bruno chegou primeiro.|Dota recebeu o zo.|Dazuzozo recebeu o sezozozozozozozo.|
|360|cadeia|Ítalo deu o xilofone para Dárila. Depois Dárila deu o xilofone para Leomar. Quem ficou com o xilofone?|Leomar ficou com o xilofone.|Rosa deu o silêncio.|Lafo ficou com o Zo.|Dofo ficou com o ilefo.|
|361|cadeia|Ítalo deu o xilofone para Leomar. Depois Leomar deu o xilofone para Dárila. Quem ficou com o xilofone?|Dárila ficou com o xilofone.|Lia.|Lefo ficou com o Zo.|Dofolafilo ficou com o zilo.|
|362|inferência|Dárila chegou depois de Ítalo. Leomar chegou depois de Dárila. Quem chegou primeiro?|Ítalo chegou primeiro.|Lia chegou depois.|Lehi chegou primeiro.|Dozu chegou primeiro.|
|363|inferência|Dárila chegou depois de Leomar. Ítalo chegou depois de Dárila. Quem chegou primeiro?|Leomar chegou primeiro.|Davi chegou depois.|Dozozozo chegou primeiro.|Dozozo chegou primeiro.|
|364|nomes|Leomar chegou antes de Mirelu no setor 19. Quem chegou primeiro?|Leomar chegou primeiro.|Lara chegou de dentro.|Mere chegou primeiro.|Mere chegou primeiro.|
|365|nomes|Leomar chegou depois de Mirelu no setor 19. Quem chegou primeiro?|Mirelu chegou primeiro.|Marina chegou de dentro.|Mere chegou primeiro.|Mere chegou primeiro.|
|366|objetos|Leo entregou a bússola para Bia no setor 19. Quem recebeu a bússola?|Bia recebeu a bússola.|Elisa recebeu a montanha.|Bia recebeu a bime.|Bia recebeu a bisuviso.|
|367|objetos|Bia entregou a bússola para Leo no setor 19. Quem recebeu a bússola?|Leo recebeu a bússola.|Lia recebeu a bola.|Leola recebeu a bime.|Lia recebeu a bisesaso.|
|368|informal|ó, Leomar passou a bússola pra Mirelu lá no setor 19. quem ficou com isso?|Mirelu recebeu a bússola.|Encio.|Meola recebeu a be.|Marlaso recebeu a baro.|
|369|informal|ó, Mirelu passou a bússola pra Leomar lá no setor 19. quem ficou com isso?|Leomar recebeu a bússola.|Encio chegou primeiro.|Leola recebeu a be.|Leo recebeu a beo.|
|370|cadeia|Leomar deu a bússola para Mirelu. Depois Mirelu deu a bússola para Ruvani. Quem ficou com a bússola?|Ruvani ficou com a bússola.|Elisa deu a montanha.|Mila ficou com a bimula.|Muse ficou com a bisivaniso.|
|371|cadeia|Leomar deu a bússola para Ruvani. Depois Ruvani deu a bússola para Mirelu. Quem ficou com a bússola?|Mirelu ficou com a bússola.|Elisa deu a montanha.|Mila ficou com a bimula.|Mire ficou com a bezire.|
|372|inferência|Mirelu chegou depois de Leomar. Ruvani chegou depois de Mirelu. Quem chegou primeiro?|Leomar chegou primeiro.|Rufael chegou depois.|Mova chegou primeiro.|Muvani chegou primeiro.|
|373|inferência|Mirelu chegou depois de Ruvani. Leomar chegou depois de Mirelu. Quem chegou primeiro?|Ruvani chegou primeiro.|Laura chegou depois.|Meva chegou primeiro.|Mevani chegou primeiro.|
