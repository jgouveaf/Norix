"""Confere as entidades sem preencher a resposta do Transformer."""
import re
from mini_llm_scratch.src.corpus170 import clean,topics,items,names,events,places,DAYS,FEELINGS

OBJECTS={clean(s.split()[-1]) for s in items}
LOCATIONS={clean(s.split()[-1]) for s in places}
PEOPLE={clean(s) for s in names}
EVENTS={clean(s) for s in events}|{clean(s) for s in topics}
DATES={clean(s) for s in DAYS}|{"hoje","amanha"}
GIFTS=set("livro presente convite apoio favor cartao bolo conselho carinho cafe abraco".split())
MOODS={clean(m):clean(t.split()[-1]) for m,t in FEELINGS.items()}
MOODS.update({v:v for v in list(MOODS.values())})
MOODS["preocupa"]="preocupacao"
BLOCK=re.compile(r"\b(?:nunca|jamais|se|talvez|sem|nem|nao|ou|mas|dele|dela|ele|ela|amigo|amiga|irmao|irma|vizinho|traduz\w*|repita|explique|significa|mande|envie|cancele|agende|desmarque)\b")


def inspect(text):
    if len(text)>135 or re.search(r'["“”\x60;\n\d]',text):
        return None
    q=clean(text)
    if BLOCK.search(re.sub(r"^nao (?:acho|encontro|to achando) ","",q)):
        return None
    words=set(q.split())
    obj,place,people,event,date,gift=[words & group for group in (OBJECTS,LOCATIONS,PEOPLE,EVENTS,DATES,GIFTS)]
    emotions={MOODS[w] for w in words if w in MOODS}
    if any(len(x)>1 for x in (obj,place,people,event,date,gift,emotions)):
        return None
    if words & {"agradecer","agradeca","agradece"} and gift and not (event or date or place or emotions):
        return "thanks",gift|people
    if emotions and event and not (people or obj or place) and not text.strip().endswith("?"):
        return "feeling",emotions|event|date
    if obj and not (people or event or date or emotions) and re.search(
            r"\b(?:perdi|esqueci|deixei|sumiu|desapareceu|achar|procuro|nao acho|nao encontro|nao to achando)\b",q):
        return "object",obj|place
    if people and event and date and not (emotions or obj or place) and words & {
            "chamar","chame","chama","convida","convide","convite","convidar"}:
        return "invite",people|event|date
    return None


def reply(prompt):
    parsed=inspect(prompt)
    if not parsed:
        return None
    from mini_llm_scratch.src.lab170 import generate
    kind,required=parsed
    q=clean(prompt)
    # Uma alteração de agenda não é um dia da semana. Remover a oração
    # intermediária se a mensagem já contiver evento e emoção explícitos.
    if kind=="feeling" and not required & DATES:
        mood=next((w for w in q.split() if w in MOODS and w not in MOODS.values()),None)
        if mood:
            q=f"estou {mood} com a {next(iter(required & EVENTS))}"
    answer=generate([q])[0]
    words=set(clean(answer).split())
    if not answer.endswith((".","?","!")) or "�" in answer:
        return None
    fields={"feeling":EVENTS|DATES|set(MOODS.values()),
            "invite":EVENTS|DATES|PEOPLE, "object":OBJECTS|LOCATIONS,
            "thanks":GIFTS|PEOPLE}
    if (words & fields[kind])!=required:
        return None
    if kind=="feeling":
        first=clean(answer.split(".")[0])
        if not re.search(r" com a \w+(?: de (?:hoje|amanha|segunda|terca|quarta|quinta|sexta|sabado|domingo))?$", first):
            return None
    if kind=="invite" and not answer.startswith("Oi,"):
        return None
    if kind=="thanks" and "agradeco" not in words:
        return None
    if kind=="object" and "usou" not in words:
        return None
    return answer
