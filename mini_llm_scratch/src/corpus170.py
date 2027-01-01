"""Situações agrupadas pela resposta antes de separar treino, validação e teste."""
import random
import re
from pathlib import Path
from .corpus160 import TOPICS, FEELINGS, PLACES, ITEMS, NAMES, EVENTS, DAYS, TIMES
from .language import normalize

topics = dict(TOPICS, palestra="ensaie a introdução", avaliação="revise um assunto por vez",
              cirurgia="anote as perguntas para a equipe", seleção="releia os requisitos",
              prova="resolva uma questão por vez", oficina="organize o material",
              gravação="teste o microfone", cerimônia="confira o horário")
items = ITEMS + ["o telefone","o fone","a garrafa","o carregador","a mala",
                 "o documento","a aliança","o casaco","a pasta","o brinquedo"]
places = PLACES + ["no aeroporto","no mercado","no trabalho","na faculdade","na praia","no cinema"]
names = NAMES + "Luísa André Bianca Davi Helena Elisa Rafael Lucas Alice Beatriz".split()
events = EVENTS + "palestra sessão avaliação conversa estreia caminhada apresentação reunião celebração".split()
events = list(dict.fromkeys(events))


def clean(q):
    return re.sub(r"[^\w ]","",normalize(q)).strip()


def pairs():
    for topic,tip in topics.items():
        for time in TIMES+[""]:
            event=f"a {topic} {time}".strip()
            for mood,feeling in FEELINGS.items():
                answer=f"{feeling} com {event}. Se quiser, {tip}."
                noun=feeling.split()[-1]
                for q in (f"estou {mood} com {event}",f"tô {mood} por causa d{event}",
                          f"{event} me deixa {mood}",f"fico {mood} com {event}",
                          f"{event} me causa {noun}",f"com {event} fiquei {mood}",
                          f"minha {topic} {time} mudou e fiquei {mood}",
                          f"{event} está me deixando {mood}",f"sinto {noun} com {event}"):
                    yield q,answer
    for item in items:
        for place in places+[""]:
            question=f"Você lembra onde usou {item} pela última vez {place}".rstrip()
            answer=question+"? Comece por ali."
            poss="minha" if item.startswith("a ") else "meu"
            for q in (f"perdi {item} {place}",f"{place} esqueci {item}",f"não encontro {item} {place}",
                      f"acho que perdi {item} {place}",f"{item} sumiu {place}",
                      f"não acho {poss} {item[2:]} {place}",f"onde procuro {item} {place}",
                      f"deixei {item} {place} onde procuro",f"esqueci {item} {place} me ajuda",f"me ajuda a achar {item} {place}",f"{poss} {item[2:]} desapareceu {place}"):
                yield q,answer
    for name in names:
        for event in events:
            for day in DAYS:
                occasion=f"{event} de {day}"
                answer=f"Oi, {name}! Quer vir à {occasion} comigo?"
                for q in (f"convide {name} para a {occasion}",f"chame {name} pra {occasion}",
                          f"queria convidar {name} para a {occasion}",f"convite para {name} vir na {occasion}",
                          f"para a {occasion} chame {name}",f"pode chamar {name} pra {occasion}",
                          f"convida {name} pra {occasion} por favor",f"queria chamar {name} para a {occasion}",f"faz um convite para {name} ir à {occasion}"):
                    yield q,answer
    for item in ("livro","presente","convite","apoio","favor","cartão","bolo","conselho","carinho","café","abraço"):
        for name in names+[""]:
            prefix=f"{name}, agradeço" if name else "Agradeço"
            answer=f"{prefix} de coração pelo {item}!"
            who=f" {name}" if name else ""
            for q in (f"agradeça{who} pelo {item}", f"quero agradecer{who} por um {item}",
                      f"mensagem curta para agradecer{who} o {item}", f"me ajuda a agradecer{who} pelo {item}",
                      f"como agradecer{who} por um {item} em uma frase"):
                yield q,answer


def split():
    folder=Path(__file__).resolve().parents[2]/"nexusai-web/scripts"
    exclude={clean(t) for file in ("cases150.txt","transfer170.txt")
             for line in (folder/file).read_text("utf8").splitlines()
             for t in line.split("|")[0].split(">")}
    groups={}
    for q,a in pairs():
        q=clean(q)
        if q not in exclude:
            groups.setdefault(a,set()).add(q)
    rng=random.Random(170)
    result=[[],[],[]]
    keys=sorted(groups)
    rng.shuffle(keys)
    for i,a in enumerate(keys):
        split_id=i%20
        result[split_id if split_id in (1,2) else 0].extend((q,a) for q in sorted(groups[a]))
    return result
