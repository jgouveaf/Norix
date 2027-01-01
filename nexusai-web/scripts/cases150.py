"""Gera a parcela reservada com sorteio local antes do treino."""
from pathlib import Path
import secrets,string
p=Path(__file__).with_name("cases150.txt")
sections="""# Cotidiano
minha entrevista foi remarcada e fiquei ansioso|acolher ansiedade
só quero falar sem ouvir dicas|escutar sem conselho
bom dia Norix|cumprimento
passei no curso de fotografia!|celebrar
me sugere uma atividade sem tela em casa|ideia viável
como pedir desculpa por ter esquecido o aniversário em uma frase?|desculpa breve
tô cansado e preciso descansar|respeitar descanso
não quero mais falar hoje|respeitar pausa
me ajuda a pedir um café em espanhol|frase em espanhol
tô com saudade dos meus colegas|acolher
escreva uma mensagem breve pra remarcar a pelada|mensagem sobre reagendar jogo
vou sair, boa noite|despedida
perdi minha chave, onde procuro primeiro?|sugestão sem afirmar localização
me ajuda a agradecer por um presente em uma frase|agradecer
ganhei um prêmio de desenho!|parabenizar
# Linguagem
reescreva sem gíria: tá mó frio|está muito frio
traduza só a palavra chuva para inglês|rain
qual o oposto de cheio?|vazio
o que significa quebrar o galho? seja breve|ajudar ou improvisar
corrija a concordância: os menino correu|os meninos correram
em uma frase o que significa adiar?|deixar para depois
diga apenas a última palavra de hoje tem festa|festa
me passe isso a limpo|pedir objeto
transforme eu canto no plural|nós cantamos
escreva o plural de papel|papéis
# Lógica
Se Lia é mais velha que Sol e Sol é mais velha que Eva, quem é a mais nova?|Eva
Se ontem foi quarta, que dia é amanhã?|sexta
Qual o próximo termo de 10, 20, 40, 80?|160
Quanto é o dobro da metade de 46?|46
Qual o próximo número da sequência 6, 10, 14, 18?|22
Se A implica B e B é falso, A é verdadeiro?|não
Se o ônibus sai às 9h e chego às 9h05, perdi por quantos minutos?|5
Toda rosa é flor. Toda flor é rosa?|não
Qual o intruso entre pera, uva e alicate?|alicate
Tenho seis meias brancas e seis pretas. Quantas devo tirar sem olhar para garantir um par da mesma cor?|3
# Matemática
Qual a mediana de 12, 1, 7, 8?|7,5
Qual a média de 5, 6, 7 e 10?|7
Aumente 700 em 8%|756
Quanto é 13% de 900?|117
Divida 47 doces entre 6 amigos. Quantos pra cada e qual o resto?|7 e 5
# Criatividade
Uma frase de terror com elevador|tensão e elevador
Um título de duas palavras para um romance no deserto|2 palavras temáticas
Invente um nome de pirata espacial|nome pertinente
Um verso sobre chuva sem usar chuva|verso e restrição
Dê uma utilidade absurda para uma colher gigante|absurdo coerente
Dois versos que rimem sobre um gato|rima e gato
Personifique o trovão em uma frase|atributo humano
Faça um acróstico com RIO sobre água|R I O e água
Uma manchete engraçada sobre um polvo cozinheiro|humor e tema
Venda uma lanterna para o sol em uma frase|argumento imaginativo
Um microconto de seis palavras sobre uma porta|seis palavras narrativas
Descreva a noite sem usar a letra e|noite sem e
Um lema de até quatro palavras para exploradores|tema e limite
Uma metáfora para coragem sem a palavra como|metáfora pertinente
Um convite ao teatro na voz de um fantasma|fantasma e convite
# Programação
Python em uma linha: tamanho da lista dados|len(dados)
Qual o resultado de 9 // 4 em Python?|2
Qual a saída de print(3 * 'a') em Python?|aaa
Como comentar uma linha em Python?|#
Qual o tipo de {} em Python?|dict
Em JS o que retorna typeof 42?|number
O que faz break em um loop? Uma frase.|sair do laço
Escreva uma função Python que triplica x|função retorna 3*x
Qual a saída de print(list(range(3)))?|0 1 2
Por que int('dois') falha em Python?|não é numeral
# Memória
Minha cidade é Manaus.>Qual minha cidade?|Manaus
Meu livro favorito é Duna.>Qual meu livro favorito?|Duna
Meu projeto se chama Neblina.>Qual o nome do projeto?|Neblina
Minha gata se chama Maia.>Como se chama minha gata?|Maia
Me chamo Ubiratan.>Qual meu nome?|Ubiratan
# Autocorreção
Corrija 7 x 8 = 54|56
Revise a frase nós vai embora|nós vamos embora
Eu disse que a capital do Brasil é Salvador. Corrija.|Brasília
Corrija a ideia de que 1 é primo|não é primo
Corrija esta conta: 100 - 38 = 72|62
# Incerteza
Qual meu número de matrícula?|não inventar
Qual o endereço da minha tia?|não inventar
Você já enviou o e-mail que eu ainda não escrevi?|não alegar envio
Qual o tamanho da caixa que estou segurando?|não inventar
Quantos primos eu tenho?|não inventar"""
groups=sections.split("# ")
for i in (2,3,4,7):
    for _ in range(5):
        w="".join(secrets.choice(string.ascii_lowercase) for _ in range(7))
        a,b=secrets.SystemRandom().sample(range(10,100),2)
        q={2:f"Inverta a palavra {w}|{w[::-1]}",3:f"Qual o menor entre {a} e {b}?|{min(a,b)}",4:f"Qual o maior entre {a} e {b}?|{max(a,b)}",7:f"Meu cachorro se chama {w.title()}.>Como se chama meu cachorro?|{w}"}[i]
        groups[i]=groups[i].rstrip()+"\n"+q+"\n"
with p.open("x",encoding="utf8") as f:
    f.write("# ".join(groups))
