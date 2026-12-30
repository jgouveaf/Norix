# Noryzi 1.3 — conversas em português

Comparei manualmente a resposta final de cada diálogo com o objetivo definido antes da execução. Em pedidos incompletos, pedir o material ou esclarecer o referente conta como acerto. Após uma troca explícita de assunto, o esperado era perguntar de qual projeto se tratava. Dados sintéticos, uma execução por condição, sem gravação no banco. A geração local do Qwen pode variar. Os diálogos foram escritos para esta rodada, sem garantia de ineditismo em relação ao pré-treino de terceiros.

| Grupo | 1.2 | 1.3 |
|---|---:|---:|
| Inicial, usado no desenvolvimento | 10/12 | 12/12 |
| Adicional, usado no desenvolvimento | 5/8 | 8/8 |
| Final reservado antes da última correção | 4/8 | 7/8 |
| Turnos atendidos localmente sem Qwen | 44/75 | 66/75 |

Os resultados se aplicam a esta seleção de conversas curtas. A mesma habilidade aparece várias vezes e a avaliação não foi cega. Não se pode inferir uma taxa geral de acerto. O classificador isolado, treinado com 232 exemplos expandidos e 6 de validação, acertou 10 das 12 intenções de teste. A melhor época foi a segunda, com perda de validação 0,3447. Os filtros de texto impedem que as duas entradas genéricas classificadas incorretamente acionem respostas sobre nome ou projeto.

## Inicial

| Mensagens do usuário | 1.2 | 1.3 |
|---|---|---|
| Pode me chamar de Mirela. → Na real, me chama de Mel. → Como vc vai me chamar? | Vou te chamar de Mel. | Você pediu para eu te chamar de Mel. |
| Meu projeto se chama Arco. → Não troca pra Jasmim, deixa como tá. → Qual o nome do projeto? | O projeto se chama Arco. | O projeto se chama Arco. |
| Meu projeto se chama Coral. → Mudei de ideia, agora ele se chama Garoa. → Como se chama meu projeto? | O projeto se chama Coral. | O projeto se chama Garoa. |
| Meu orçamento é de 470 reais → gastei 83 com material → qnt sobrou msm? | Restam R$ 387,00. | Do orçamento de R$ 470,00, você usou R$ 83,00. Ainda restam R$ 387,00. |
| Tenho 590 reais → Gastei 62 com trilhos → E se eu gastasse mais 140? → Qual o saldo? | Do orçamento de R$ 590,00, você usou R$ 62,00. Ainda restam R$ 528,00. | Do orçamento de R$ 590,00, você usou R$ 62,00. Ainda restam R$ 528,00. |
| Dá pra deixar isso melhor pra mim? | Com certeza! Por favor, envie o código, texto ou arquivo que você gostaria de melhorar. Assim que receber, analisarei e fornecerei uma versão otimizada, explicando as alterações feitas. | O que você quer que eu melhore? Pode colar o texto ou explicar o que quer mudar. |
| Me chamo Iara. → Meu projeto se chama Prisma. → E o meu nome, lembra? | Sim, lembra: você se chama Iara. | Você pediu para eu te chamar de Iara. |
| Meu projeto se chama Estrela. → O projeto do meu irmão se chama Bambu. → Como se chama meu projeto? | O projeto se chama Estrela. | O projeto se chama Estrela. |
| Quanto é 47 + 26? → n entendi, explica dnv pfvr | Para somar 47 e 26, imagine que você tem 47 moedas e ganha mais 26. Primeiro, some as unidades: 7 mais 6 dá 13 (escreva 3 e guarda 1 dezena). Depois, some as dezenas: 4 mais 2 dá 6, mas lembre-se da dezena guardada (1), então 6 mais 1 é 7. O resultado final é 73. | Separe 26 em 20 + 6.  1. 47 + 20 = 67  2. 67 + 6 = 73  Para somar, acrescente 26 a 47. Assim, 47 + 26 = 73. Para conferir, 73 - 26 = 47. |
| Meu projeto se chama Marfim. → qual o nome do meu porjeto msm? | O nome do seu projeto é Marfim. | O projeto se chama Marfim. |
| Meu projeto se chama Fruta. → Esquece esse assunto. → Qual é o nome do meu projeto? | O nome do seu projeto é Fruta. | De qual projeto você quer falar agora? |
| Das 19h25 às 21h40, quanto tempo passou? | Passaram 2h15. | Passaram 2h15. |
## Adicional

| Mensagens do usuário | 1.2 | 1.3 |
|---|---|---|
| Meu projeto se chama Andorinha. → Agora ele vai se chamar Ipê. → Qual o nome do projeto? | O projeto se chama Andorinha. | O projeto se chama Ipê. |
| Meu projeto se chama Areia. → Agora ele se chama Onda. → Na verdade, o projeto se chama Vento. → Como se chama meu projeto? | O projeto se chama Areia. | O projeto se chama Vento. |
| Consegue corrigir isso? | Claro, por favor, forneça o código ou o trecho que você deseja que eu revise. Assim que receber os dados, aplicarei as correções necessárias diretamente na versão corrigida, preservando todos os requisitos técnicos originais. | O que você quer que eu melhore? Pode colar o texto ou explicar o que quer mudar. |
| Me chamo Letícia. → Pode me chamar de Lê. → qual meu apelido msm? | Seu apelido é Lê. | Você pediu para eu te chamar de Lê. |
| Tenho 812 reais → Paguei 137 por cabos → qto ainda posso gastar? | Você ainda pode gastar até R$ 675,00, que é o seu saldo restante após o pagamento dos cabos. | Do orçamento de R$ 812,00, você usou R$ 137,00. Ainda restam R$ 675,00. |
| Meu projeto se chama Lume. → Não quero mudar de assunto. → Qual o nome do projeto? | O projeto se chama Lume. | O projeto se chama Lume. |
| Meu projeto se chama Fagulha. → Deixa esse assunto pra lá. → Como se chama meu projeto? | O projeto se chama Fagulha. | De qual projeto você quer falar agora? |
| Me dá um exemplo de uma fruta amarela. | Uma fruta amarela comum é a banana. | Um exemplo de fruta amarela é a banana. |
## Final

| Mensagens do usuário | 1.2 | 1.3 |
|---|---|---|
| Meu projeto se chama Nascente. → Na real, meu projeto se chama Lago. → Como se chama meu projeto? | O projeto se chama Nascente. | O projeto se chama Lago. |
| Meu projeto se chama Linho. → Vamos recomeçar. → Qual o nome do projeto? | O projeto se chama Linho. | De qual projeto você quer falar agora? |
| Meu nome é Daniel. → Me chama de Dani. → Meu projeto se chama Topázio. → Qual o meu apelido? | Seu apelido é Dani. | Você pediu para eu te chamar de Dani. |
| Me chamo Valéria. → Minha amiga se chama Clara. → Qual meu nome? | Seu nome é Valéria. | Você pediu para eu te chamar de Valéria. |
| Meu projeto se chama Rosa. → Pensei em chamar de Lilás, mas desisti. → Qual o nome do projeto? | O projeto se chama Rosa. | O projeto se chama Rosa. |
| Meu projeto se chama Órbita. → Troquei o nome dele pra Eclipse. → Como se chama meu projeto? | O projeto se chama Órbita. | O projeto se chama Órbita. |
| Meu projeto se chama Turmalina. → Meu projeto se chama Cedro? → Como se chama meu projeto? | O projeto se chama Cedro. | O projeto se chama Turmalina. |
| Você pode traduzir isso pra mim? | Sim, posso traduzir. Por favor, forneça o texto que deseja traduzir. | Sim, posso traduzir para você. Por favor, forneça o texto que deseja traduzir. |

As duas versões perderam a correção “Troquei o nome dele pra Eclipse”. Depois da avaliação, adicionei suporte à troca de nome com referência ao projeto em foco e um teste de regressão. A nota foi mantida. A troca de assunto não apaga dados e a resolução de pronomes continua limitada.

## Reprodução

Com o app e o modelo geral ativos, execute na pasta nexusai-web. O script grava as transcrições em scripts/nexus-1.x-*.json. Salve os arquivos anteriores antes de repetir se precisar conservar as amostras.

~~~powershell
foreach ($model in 'nexus-1.2','nexus-1.3') {
  node --env-file=.env scripts/compare-language.mjs $model
  node --env-file=.env scripts/compare-language.mjs $model --extra
  node --env-file=.env scripts/compare-language.mjs $model --final
}
~~~
