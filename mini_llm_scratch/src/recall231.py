"""Inferência sem estado. Só o checkpoint fica no cache."""
import json
import re
from functools import lru_cache
import torch
from .memory231 import OUT,Selector,encode,UNKNOWN,words

QUESTION = re.compile(r"(?:qual (?:é )?o nome d[oa]|como (?:se )?chama(?:mos)? |como chamo |o que (?:significa|quer dizer|é) |do que .+ gosta|o que ele gosta)",re.I)
FACT = re.compile(r"(?:meu \w+ (?:se )?chama |o nome do meu |tenho um \w+ chamado |[\w'-]+ (?:significa|quer dizer) |(?:eu |aqui )?chamo |aqui chamamos |corrigindo|errei,|na verdade|o nome correto é )",re.I)


@lru_cache(maxsize=1)
def load():
    vocab = json.loads((OUT/"config.json").read_text())["vocab"]
    net = Selector(len(vocab)+2)
    net.load_state_dict(torch.load(OUT/"best.pt",map_location="cpu",weights_only=True))
    return net.eval(),vocab


@torch.inference_mode()
def extract(history,question):
    if not history:
        return None
    net,vocab = load()
    try:
        data,_,spans = encode(vocab,history,question)
    except ValueError:
        return None
    prob,idx = net(torch.tensor([data]))[0].softmax(1).max(1)
    i,j = idx.tolist()
    if min(prob.tolist())<.75 or i not in spans or j not in spans or not 0<=j-i<10:
        return None
    turn,s,start,_ = spans[i]
    if turn!=spans[j][0]:
        return None
    value = s[start:spans[j][-1]]
    if not re.fullmatch(r"[\w '’-]{1,85}",value):
        return None
    return value


def explicit(facts,q):
    """Limites textuais em declarações explícitas. Evita truncar nomes compostos."""
    def lookup(pattern, text):
        return re.fullmatch(pattern,text,re.I)
    query = q.rstrip(" ?.")
    term = lookup(r"o que (?:significa|quer dizer|é) (.+)",query)
    inverse = lookup(r"como (?:chamo|chamamos) (.+)",query)
    pref = lookup(r"(?:do|o) que (.+) gosta",query)
    if not (term or inverse or pref):
        return None
    for fact in reversed(facts):
        s = fact.rstrip(" .!")
        if term:
            m = lookup(re.escape(term[1])+r" (?:significa|quer dizer|é) (.+)",s)
            if m:
                return f"Nesta conversa, significa {m[1]}."
        if inverse:
            m = lookup(r"(?:eu |aqui )?(?:chamo|chamamos) "+re.escape(inverse[1])+r" de (.+)",s)
            if m:
                return f"Você chama de {m[1]}."
        if pref:
            m = lookup(r"meu \w+ (?:se )?chama (.+?) e ele gosta de (.+)",s)
            if m and pref[1].casefold() in ("ele",m[1].casefold()):
                return f"Ele gosta de {m[2]}."
    return UNKNOWN


def respond(history,prompt):
    q = prompt.strip()
    if len(q)>280:
        return None
    if FACT.match(q) and not q.endswith("?"):
        return "Entendi. Vou usar essa informação nesta conversa."
    if not QUESTION.match(q):
        return None
    facts = [s.strip() for s in history[-16:] if FACT.match(s.strip()) and not s.strip().endswith("?")]
    if not facts:
        return UNKNOWN if re.match(r"(qual (?:é )?o nome do meu|como (?:se )?chama (?:o )?meu)",q,re.I) else None
    literal = explicit(facts,q)
    if literal:
        return literal
    value = extract(facts,q)
    if not value:
        return UNKNOWN
    lower = q.casefold()
    if "gosta" in lower:
        return f"Ele gosta de {value}."
    if lower.startswith("o que "):
        return f"Nesta conversa, significa {value}."
    if lower.startswith(("como chamo","como chamamos")):
        return f"Você chama de {value}."
    return f"O nome é {value}."
