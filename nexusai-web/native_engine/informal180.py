"""Classificação BPE seguida de checagens locais e geração das redes anteriores."""
import re
from mini_llm_scratch.src.corpus170 import clean,items,places,topics,names,events,DAYS
from mini_llm_scratch.src.lab180 import classify
from native_engine.portuguese170 import reply as generate
from native_engine.portuguese160 import reply as social
from mini_llm_scratch.src.conversation140 import recall
from mini_llm_scratch.src.conversation130 import interpret

ALIASES={"busao":"onibus","trampo":"trabalho","firma":"trabalho","facul":"faculdade",
         "dog":"cachorro","doguinho":"cachorro","cel":"celular","fonezinho":"fone",
         "hj":"hoje","amanha":"amanha","pq":"por que","q":"que","n":"nao",
         "pfvr":"por favor","obg":"obrigado","vlw":"valeu","dms":"demais"}
OBJECTS={clean(t.split()[-1]):t for t in items}
LOCATIONS={clean(t.split()[-1]):t for t in places}
PEOPLE={clean(t):t for t in names}
EVENTS={clean(t):t for t in events}
TOPICS={clean(t):t for t in topics}
DAYS_MAP={clean(t):t for t in DAYS+["hoje","amanhã"]}
MOODS={"nervoso":"nervoso","nervosa":"nervosa","ansioso":"ansioso","ansiosa":"ansiosa",
       "ansiedade":"ansioso","pilhado":"ansioso","preocupado":"preocupado","preocupada":"preocupada",
       "preocupando":"preocupado","inseguro":"inseguro","insegura":"insegura"}
SMALL={
    "win":(r"passei|ganhei|consegui|aprovad[oa]","passei no concurso"),
    "listen":(r"desabafar|me escuta|me ouve","só quero desabafar"),
    "rest":(r"cansad[oa]|exaust[oa]|descansar|pausa","tô cansado"),
    "bye":(r"fui|boa noite|vou dormir|ate logo","vou dormir"),
    "miss":(r"saudade|saudades|sinto falta","tô com saudade"),
}


def single(words,table):
    found=words & table.keys()
    return table[next(iter(found))] if len(found)==1 else None


def expand_time(prompt):
    return re.sub(r"\bhj\b","hoje",prompt,flags=re.I)


def translation(prompt):
    return bool(re.search(r"\b(?:traduz|traduza|traduzir|traduce|traducao)\b",clean(prompt)))


def reply(prompt,recent):
    if len(prompt)>140 or re.search(r'[;"“”\n\d]',prompt):
        return None
    q=" ".join(ALIASES.get(w,w) for w in clean(prompt).split())
    words=set(q.split())
    if words & {"se","talvez","ela","ele","dele","dela","amiga","amigo","irmao","irma",
                "traduz","traduza","repita","significa","nunca","envie","cancele","ou","mas"}:
        return None
    if "nao" in words and not re.search(r"\bnao (?:acho|encontro|to achando|saquei|entendi)\b",q):
        return None
    if recent:
        short=re.sub(r"\b(?:msm|mesmo|hein|mano|ai|que)\b","",q)
        short=" ".join(short.split())
        if short in ("onde eu moro","onde moro"):
            return recall("qual minha cidade",recent),"context"
        if short in ("qual cor eu curto mais","qual minha cor preferida"):
            return recall("qual minha cor favorita",recent),"context"
        if re.fullmatch(r"qual o nome d[oa] m(?:eu|inha) \w+",short):
            return recall(short,recent),"context"
        if short in ("como eu me chamo","como me chamo","como chama meu projeto"):
            return interpret(short,recent),"context"
    label,confidence=classify(prompt)
    if confidence<.65:
        return None
    if label=="lost" and re.search(r"\b(?:cad[e]|perdi|esqueci|larguei|sumiu|sumi|procurando|botei|nao acho|deixei)\b",q):
        obj=single(words,OBJECTS)
        place=single(words,LOCATIONS)
        if not obj or len(words & LOCATIONS.keys())>1:
            return None
        return generate(f"perdi {obj} {place or ''}"),"bpe-neural"
    if label=="emotion":
        event=single(words,TOPICS)
        mood=single(words,MOODS)
        if "frio na barriga" in q:
            mood="nervoso"
        day=single(words,DAYS_MAP)
        if event and mood and len(words & DAYS_MAP.keys())<=1:
            return generate(f"estou {mood} com a {event}"+(" de "+day if day else "")),"bpe-neural"
    if label=="invite" and re.search(r"\b(?:cham\w*|convit\w*|convid\w*)\b",q):
        name=single(words,PEOPLE)
        event=single(words,EVENTS)
        day=single(words,DAYS_MAP)
        if name and event and day:
            return generate(f"convide {name} para a {event} de {day}"),"bpe-neural"
        if not name and not event:
            return "Quem você quer convidar e para qual evento?","bpe-guided"
    if label=="gratitude" and "presente" in words and "pelo" in words and not words & PEOPLE.keys():
        return generate("agradeça pelo presente"),"bpe-neural"
    if label in SMALL:
        pattern,canonical=SMALL[label]
        if re.search(r"\b(?:"+pattern+r")\b",q) and "?" not in prompt:
            return social(canonical),"bpe-neural"
    if label=="thanks" and words & {"obrigado","obrigada","valeu","brigadao"}:
        return "Por nada! Pode contar comigo.","bpe-guided"
    if label=="hello" and len(words)<=6 and words & {"oi","eae","eai","sussa","beleza"}:
        return "Tudo certo por aqui! Como você tá?","bpe-guided"
    if label=="explain" and "nao" in words:
        return "Qual parte ficou confusa? Manda o trecho que eu explico de outro jeito.","bpe-guided"
    return None
