"""O roteador extrai entidades e só publica texto gerado pelos pesos locais."""
import json
import hashlib
import re
from functools import lru_cache
import torch
from mini_llm_scratch.src.lab190 import ROOT,THEMES,NAMES,THINGS,DAYS,digest,tokenizer
from mini_llm_scratch.src.model import MiniGPT,ModelConfig
from mini_llm_scratch.src.corpus170 import clean


@lru_cache(maxsize=1)
def load():
    data=json.loads((ROOT/"config.json").read_text())
    if digest()!=data["bpe"]:
        raise ValueError("BPE incompatível com o checkpoint")
    net=MiniGPT(ModelConfig(**data["model"]))
    net.load_state_dict(torch.load(ROOT/"best.pt",map_location="cpu",weights_only=True))
    return net.eval(),tokenizer()


@torch.inference_mode()
def generate(q):
    net,tok=load()
    ids=tok.encode(q+"\n").ids
    start=len(ids)
    if start>=net.config.context or 0 in ids:
        return ""
    # Diversificar a abertura de textos criativos de forma reproduzível.
    creative=q.startswith(("conto:","verso:"))
    rng=torch.Generator().manual_seed(int.from_bytes(hashlib.sha256(q.encode()).digest()[:8],"big"))
    while len(ids)<=net.config.context:
        logits,_=net(torch.tensor([ids]))
        scores=logits[0,-1]
        if creative and len(ids)==start:
            values,indices=scores.topk(8)
            token=int(indices[torch.multinomial(values.softmax(0),1,generator=rng)])
        else:
            token=int(scores.argmax())
        if token==0:
            return tok.decode(ids[start:]).strip()
        ids.append(token)
    return ""


def entities(q,choices):
    words=q.split()
    return sorted([v for v in choices if clean(v.split()[-1]) in words],
                  key=lambda v:words.index(clean(v.split()[-1])))


def parse(prompt):
    if len(prompt)>175 or re.search(r'[\d"\n;]',prompt):
        return None
    q=clean(prompt)
    if re.search(r"\b(nao|sem|ou|mas|exceto|talvez|se|traduza|repita|rima|rimem|exatamente|terror|suspense)\b",q):
        return None
    if re.search(r"\b(conto|microconto|historia|verso|poema|poetica)\b",q):
        subjects=entities(q,THEMES)
        if len(subjects)==2:
            style="verso" if re.search(r"\b(verso|poema|poetica)\b",q) else "conto"
            return style+": "+" e ".join(subjects),subjects,style
        return None
    people=entities(q,NAMES)
    if len(people)==2:
        a,b=people
        m=re.fullmatch(r"\w+ chegou (antes|depois) de \w+ quem chegou (primeiro|depois|por ultimo)",q)
        if m:
            order=m[1]
            ask="depois" if m[2]=="por ultimo" else m[2]
            return f"{a} chegou {order} de {b}. Quem chegou {ask}?",[a,b],"order"
        objects=entities(q,THINGS)
        m=re.fullmatch(r"\w+ (deu|emprestou|entregou) [ao] \w+ para \w+ quem (recebeu|deu|emprestou|entregou) [ao] \w+",q)
        if m and len(objects)==1 and m[2] in (m[1],"recebeu"):
            obj=objects[0]
            if q.endswith(clean(obj)):
                return f"{a} {m[1]} {obj} para {b}. Quem {m[2]} {obj}?",[a,b],"transfer"
    days=entities(q,DAYS)
    m=re.fullmatch(r"(?:a|o|mudei o|mudei a) (\w+) (?:mudou |foi adiada |passou )?de \w+ (?:pra|para) \w+ (?:qual e o novo dia|em qual dia ficou|quando e agora)",q)
    if m and len(days)==2:
        return f"A reunião mudou de {days[0]} para {days[1]}. Qual é o novo dia?",days,"date"
    return None


def reply(prompt):
    parsed=parse(prompt)
    if not parsed:
        return None
    q,required,kind=parsed
    text=generate(q)
    if not text.endswith((".","!","?")) or "�" in text:
        return None
    if kind in ("conto","verso"):
        if not set(required).issubset(entities(clean(text),THEMES)):
            return None
    else:
        a,b=required
        if kind=="order":
            first,last=(a,b) if " antes " in q else (b,a)
            expected=first if q.endswith("primeiro?") else last
            if not text.endswith(q.split("Quem ")[1][:-1]+"."):
                return None
        elif kind=="transfer":
            expected=b if "Quem recebeu" in q else a
            if not text.endswith(q.split("Quem ")[1][:-1]+"."):
                return None
        else:
            expected=b
        if set(required).intersection(text.strip(".!?").split())!={expected}:
            return None
    return text
