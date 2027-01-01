"""Corpus sintético em português. Divisão por situação antes das paráfrases."""
import random

TOPICS = {
    "entrevista":"revise os pontos que quer destacar",
    "prova":"resolva uma questão de cada vez",
    "apresentação":"ensaie a primeira frase em voz alta",
    "reunião":"anote os assuntos mais importantes",
    "viagem":"confira o que precisa levar",
    "aula":"separe o material que vai usar",
    "competição":"lembre do que treinou",
    "mudança":"organize uma caixa de cada vez",
    "formatura":"combine o horário com a turma",
    "estreia":"repasse a abertura com calma",
    "consulta":"anote suas dúvidas",
    "defesa":"revise as ideias centrais",
}
TIMES = ["de hoje","de amanhã","de segunda","de terça","de quarta","de quinta","de sexta","de sábado","de domingo"]
FEELINGS = {
    "ansioso":"É normal sentir ansiedade",
    "ansiosa":"É normal sentir ansiedade",
    "nervoso":"Faz sentido sentir nervosismo",
    "nervosa":"Faz sentido sentir nervosismo",
    "preocupado":"Entendo sua preocupação",
    "preocupada":"Entendo sua preocupação",
    "inseguro":"É compreensível sentir insegurança",
    "insegura":"É compreensível sentir insegurança",
}
ITEMS = ["o livro","a mochila","o celular","a carteira","a chave","o estojo","o caderno","a caneta","o relógio","a bolsa","a jaqueta","o cartão"]
PLACES = ["na sala","na cozinha","no quarto","na escola","no escritório","na varanda","no carro","no parque","na biblioteca","no ônibus","na garagem","na academia"]
NAMES = "Ana Bruno Carla Diego Eva Fábio Gabriela Hugo Iris João Lara Marina Pedro Sofia Tiago".split()
EVENTS = "aula reunião entrevista apresentação viagem prova festa corrida visita conversa oficina partida".split()
DAYS = "segunda terça quarta quinta sexta sábado domingo".split()


def situations():
    for i,topic in enumerate(TOPICS):
        for j,time in enumerate(TIMES):
            for k,mood in enumerate(FEELINGS):
                prompts=[f"{start} {mood} com a {topic} {time}" for start in ("tô","estou","fiquei","eu tô")]
                # Separar também variantes de gênero que levam à mesma resposta.
                yield (0,i,j,k//2),prompts,f"{FEELINGS[mood]} com a {topic} {time}. Se quiser, {TOPICS[topic]}."
    for i,item in enumerate(ITEMS):
        for j,place in enumerate(PLACES):
            prompts=[f"{start} {item} {place}" for start in ("perdi","esqueci","deixei","não acho")]
            yield (1,i,j),prompts,f"Você lembra onde usou {item} pela última vez {place}? Comece por ali."
    for i,name in enumerate(NAMES):
        for j,event in enumerate(EVENTS):
            for k,day in enumerate(DAYS):
                prompts=[f"{verb} {name} para a {event} de {day}" for verb in ("convide","chame","convida","chama")]
                yield (2,i,j,k),prompts,f"Oi, {name}! Quer vir à {event} de {day} comigo?"
    # Conversa curta. Variar os enunciados sem misturar o mesmo par no teste.
    for i,(forms,reply) in enumerate([
        (["só preciso falar","só quero desabafar","só quero falar","quero desabafar","me escuta"],"Pode falar no seu ritmo. Estou aqui pra ouvir."),
        (["tô cansado","tô cansada","estou exausto","estou exausta","tô sem energia"],"Tudo bem fazer uma pausa. A gente continua quando você quiser."),
        (["vou dormir","vou sair","até depois","tô indo embora","vou nessa"],"Até mais! A gente se fala depois."),
        (["tô com saudade","estou com saudade","sinto saudade","sinto falta"],"Saudade aperta, né? Quer me contar do que mais sente falta?"),
        (["ganhei um prêmio","ganhei uma medalha","ganhei um troféu","passei no concurso"],"Parabéns pela conquista! Como foi receber essa notícia?"),
    ]):
        ends=[["sem dicas","sem conselhos","sem ouvir conselhos","sem opinião"],
              ["e vou descansar","e quero descansar","e preciso de uma pausa","hoje"],
              ["boa noite","até amanhã","até logo","tchau"],
              ["dos meus amigos","dos meus colegas","da minha família","da minha turma"],
              ["de música","de poesia","de arte","de desenho"]][i]
        yield (3,i),[f"{a} {b}" for a in forms for b in ends]+forms,reply


def split():
    from .language import normalize
    from pathlib import Path
    reserved=Path(__file__).resolve().parents[2]/"nexusai-web/scripts/cases150.txt"
    excluded={normalize(t).replace(",","") for line in reserved.read_text("utf8").splitlines()
              for t in line.split("|")[0].split(">")}
    groups={}
    for key,qs,a in situations():
        groups.setdefault(key,[]).extend((q,a) for q in qs if normalize(q) not in excluded)
    rng=random.Random(160)
    result=[[],[],[]]
    for domain in range(4):
        keys=[k for k in groups if k[0]==domain]
        rng.shuffle(keys)
        n=len(keys)//10 if domain!=3 else 0
        for i,key in enumerate(keys):
            result[1 if i<n else 2 if i<2*n else 0].extend(groups[key])
    return result
