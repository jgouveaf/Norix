"""Experimento de geração causal com perda apenas na resposta."""
import json
import random
import re
import string
import time
from functools import lru_cache
from pathlib import Path

import torch
from .model import ModelConfig, MiniGPT
from .tokenizer import CharTokenizer
from .language import normalize

ROOT = Path(__file__).resolve().parents[1]/"outputs/lab150"


def samples(seed, n, exclude):
    rng = random.Random(seed)
    out = {}
    while len(out)<n:
        kind = len(out)%3
        if kind==0:
            word = "".join(rng.choices(string.ascii_lowercase,k=7))
            q,a = "inverta a palavra "+word,word[::-1]
        else:
            x,y = rng.sample(range(10,100),2)
            op = "maior" if kind==1 else "menor"
            q = f"qual o {op} entre {x} e {y}"
            a = str(max(x,y) if kind==1 else min(x,y))
        if q not in exclude:
            out[q]=a
    return out


def split():
    reserved=Path(__file__).resolve().parents[2]/"nexusai-web/scripts/cases150.txt"
    excluded={normalize(t) for line in reserved.read_text("utf8").splitlines()
              for t in line.split("|")[0].split(">")}
    train=samples(150,6000,excluded)
    val=samples(151,300,set(train)|excluded)
    test=samples(152,300,set(train)|set(val)|excluded)
    return train,val,test


def batch(rows,tok):
    data=[]
    for q,a in rows.items():
        context=tok.encode(q+"=")
        tokens=context+tok.encode(a+"!")
        data.append((tokens+[0]*(36-len(tokens)),[-100]*(len(context)-1)+tokens[len(context):]+[-100]*(36-len(tokens))))
    x,y=map(torch.tensor,zip(*data))
    return x[:,:-1],y


@torch.inference_mode()
def generate(net,tok,qs,limit=9):
    ids=torch.tensor([tok.encode(q+"=") for q in qs])
    size=ids.size(1)
    for _ in range(min(limit,net.config.context-size+1)):
        logits,_=net(ids)
        ids=torch.cat([ids,logits[:,-1].argmax(-1,keepdim=True)],1)
        if (ids[:,size:]==tok.encode("!")[0]).any(1).all():
            break
    return [tok.decode(row).split("!")[0] for row in ids[:,size:].tolist()]


@lru_cache(maxsize=1)
def load():
    tok=CharTokenizer.load(ROOT/"tokenizer.json")
    net=MiniGPT(ModelConfig(**json.loads((ROOT/"config.json").read_text())))
    net.load_state_dict(torch.load(ROOT/"best.pt",map_location="cpu",weights_only=True))
    return net.eval(),tok


def answer(prompt):
    q=normalize(prompt)
    if re.fullmatch(r"inverta a palavra [a-z]{7}|qual o (?:maior|menor) entre [1-9]\d e [1-9]\d",q):
        net,tok=load()
        return generate(net,tok,[q])[0]
    return None


def train(steps):
    torch.manual_seed(150)
    torch.set_num_threads(2)
    data,val,_=split()
    tok=CharTokenizer.train([q+"="+a+"!" for q,a in data.items()])
    cfg=ModelConfig(tok.vocab_size,context=36,width=64,layers=2,heads=4)
    net=MiniGPT(cfg)
    x,y=batch(data,tok)
    vx,vy=batch(val,tok)
    opt=torch.optim.AdamW(net.parameters(),lr=.003)
    best=float("inf")
    if steps>50:
        ROOT.mkdir(exist_ok=False)
        tok.save(ROOT/"tokenizer.json")
        (ROOT/"config.json").write_text(json.dumps(cfg.to_dict()))
    start=time.perf_counter()
    for i in range(1,steps+1):
        ix=torch.randint(len(x),(48,))
        loss=net(x[ix],y[ix])[1]
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(),1.)
        opt.step()
        if i%100==0 or i==steps:
            with torch.no_grad():
                v=net(vx,vy)[1].item()
            print(i,round(loss.item(),5),round(v,5),round(time.perf_counter()-start,2),flush=True)
            if v<best and steps>50:
                best=v
                torch.save(net.state_dict(),ROOT/"best.pt")


if __name__=="__main__":
    import sys
    train(int(sys.argv[1]))
