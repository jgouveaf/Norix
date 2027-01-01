"""Validar domínio e entidades sem compor ou corrigir a resposta do modelo."""
import re
from mini_llm_scratch.src.corpus160 import TOPICS,TIMES,FEELINGS,ITEMS,PLACES,NAMES,EVENTS,DAYS


def match(prompt):
    if not 1<=len(prompt)<=120 or "?" in prompt:
        return None
    q=" ".join(prompt.casefold().strip(" .!").replace(","," ").split())
    q=re.sub("^norix ","",q)
    m=re.fullmatch(r"(?:eu )?(?:estou|tô|to|fiquei) (\w+) com a (\w+) (de \w+)",q)
    if m and m[1] in FEELINGS and m[2] in TOPICS and m[3] in TIMES:
        return q.replace("to ","tô ",1) if q.startswith("to ") else q,[m[2],m[3]]
    m=re.fullmatch(r"(?:perdi|esqueci|deixei|não acho) ([oa] \w+) (n[oa] \w+)",q)
    if m and m[1] in ITEMS and m[2] in PLACES:
        return q,[m[1],m[2]]
    m=re.fullmatch(r"(?:chame|chama|convide|convida) (\w+) para a (\w+) de (\w+)",q)
    if m and m[1].title() in NAMES and m[2] in EVENTS and m[3] in DAYS:
        return q,[m[1],m[2],m[3]]
    short=(
        r"(?:só preciso falar|só quero desabafar|só quero falar|quero desabafar|me escuta)(?: sem (?:dicas|conselhos|ouvir dicas|ouvir conselhos|opinião))?",
        r"(?:tô cansad[oa]|estou exaust[oa]|tô sem energia)(?: e (?:vou descansar|quero descansar|preciso descansar|preciso de uma pausa)| hoje)?",
        r"(?:vou dormir|vou sair|até depois|tô indo embora|vou nessa)(?: boa noite| até amanhã| até logo| tchau)?",
        r"(?:tô com saudade|estou com saudade|sinto saudade|sinto falta)(?: dos meus (?:amigos|colegas)| da minha (?:família|turma))?",
        r"ganhei (?:um prêmio|uma medalha|um troféu)(?: de (?:música|poesia|arte|desenho))?",
    )
    if any(re.fullmatch(p,q) for p in short):
        return q,[]
    return None


def reply(prompt):
    parsed=match(prompt)
    if parsed is None:
        return None
    from mini_llm_scratch.src.lab160 import generate
    q,required=parsed
    text=generate([q])[0]
    if text.endswith((".","?","!")) and "�" not in text and all(
            re.search(r"\b"+re.escape(w)+r"\b",text.casefold()) for w in required):
        return text
    return None
