"""MiniGPT de palavras. O gerador recebe texto, nunca a resposta de referência."""
import json
import re
import time
from functools import lru_cache
from pathlib import Path
import torch
from .model import MiniGPT, ModelConfig

ROOT=Path(__file__).resolve().parents[1]/"outputs/lab170"


def tokens(text):
    return re.findall(r"\w+|[^\w\s]",text)


def encode(text,vocab):
    return [vocab.get(w,1) for w in tokens(text)]


def pack(rows,vocab):
    x,y=[],[]
    for q,a in rows:
        inp=encode(q.lower(),vocab)+[2]
        out=encode(a,vocab)+[3]
        pad=41-len(inp)-len(out)
        assert pad>=0
        x.append((inp+out+[0]*pad)[:-1])
        y.append([-100]*(len(inp)-1)+out+[-100]*pad)
    return torch.tensor(x),torch.tensor(y)


def train(steps):
    from .corpus170 import split
    torch.manual_seed(170)
    torch.set_num_threads(2)
    trainset,val,_=split()
    vocab={w:i+4 for i,w in enumerate(sorted({w for q,a in trainset for w in tokens(q.lower()+" "+a)}))}
    cfg=ModelConfig(len(vocab)+4,context=40,width=64,layers=2,heads=4)
    net=MiniGPT(cfg)
    x,y=pack(trainset,vocab)
    vx,vy=pack(val,vocab)
    opt=torch.optim.AdamW(net.parameters(),lr=.003)
    best=float("inf")
    print(len(x),len(vx),sum(p.numel() for p in net.parameters()),flush=True)
    if steps>50:
        ROOT.mkdir(exist_ok=False)
        (ROOT/"config.json").write_text(json.dumps(dict(config=cfg.to_dict(),vocab=vocab)),encoding="utf8")
    start=time.perf_counter()
    for step in range(1,steps+1):
        idx=torch.randint(len(x),(32,))
        loss=net(x[idx],y[idx])[1]
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(),1.)
        opt.step()
        if step%100==0 or step==steps:
            with torch.no_grad():
                v=sum(net(a,b)[1].item()*(b!=-100).sum().item() for a,b in zip(vx.split(64),vy.split(64)))/(vy!=-100).sum().item()
            print(step,round(loss.item(),5),round(v,5),round(time.perf_counter()-start,2),flush=True)
            if steps>50 and v<best:
                best=v
                torch.save(net.state_dict(),ROOT/"tmp.pt")
                (ROOT/"tmp.pt").replace(ROOT/"best.pt")


@lru_cache(maxsize=1)
def load():
    data=json.loads((ROOT/"config.json").read_text("utf8"))
    net=MiniGPT(ModelConfig(**data["config"]))
    net.load_state_dict(torch.load(ROOT/"best.pt",map_location="cpu",weights_only=True))
    return net.eval(),data["vocab"]


@torch.inference_mode()
def generate(questions):
    """Agrupar por comprimento, sem padding no prefixo causal."""
    net,vocab=load()
    words={i:w for w,i in vocab.items()}
    groups={}
    answers=[""]*len(questions)
    for i,q in enumerate(questions):
        seq=encode(q.lower(),vocab)+[2]
        if len(seq)<=net.config.context:
            groups.setdefault(len(seq),[]).append((i,seq))
    for size,rows in groups.items():
        for start in range(0,len(rows),64):
            block=rows[start:start+64]
            ids=torch.tensor([seq for _,seq in block])
            while ids.size(1)<=net.config.context:
                logits,_=net(ids)
                ids=torch.cat((ids,logits[:,-1].argmax(-1,keepdim=True)),1)
                if (ids[:,size:]==3).any(1).all():
                    break
            for (index,_),out in zip(block,ids[:,size:].tolist()):
                if 3 in out:
                    text=" ".join(words.get(i,"�") for i in out[:out.index(3)])
                    answers[index]=re.sub(r" ([,.!?])",r"\1",text)
    return answers


if __name__=="__main__":
    import sys
    train(int(sys.argv[1]))
