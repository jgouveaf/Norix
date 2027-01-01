"""MiniGPT próprio sobre o BPE da 1.8. Pré-treino literário e ajuste supervisionado."""
import hashlib
import json
import random
import sys
import time
from pathlib import Path
from functools import lru_cache
import torch
from tokenizers import Tokenizer
from .model import MiniGPT, ModelConfig
from .lab180 import corpus, ROOT as BPE

ROOT=BPE.parent/"lab190"
CONTEXT=96
NAMES="Lia Caio Lara Ana João Sofia Pedro Diego Helena Lucas Bruno Carla Rafael Hugo Marina Alice Davi Julia Elisa Beto Rosa Nina Vitor Paulo Laura Tiago".split()
DAYS="segunda terça quarta quinta sexta sábado domingo".split()
THINGS="a caneta|o livro|a chave|a carta|o cartão|a mochila|a bola|o presente|a flor|a mala|o caderno|o relógio".split("|")
THEMES=("a lua|a noite|a cidade|o vento|o mar|a chave|a carta|a chuva|o gato|o relógio|o silêncio|a janela|"
        "o espelho|o barco|a névoa|o tempo|o rio|a ponte|a estrela|o céu|o fogo|o robô|a flor|o livro|a porta|"
        "o trem|a sombra|o sol|a montanha|o farol|a música|a árvore|a praia|o medo|a estrada|a nuvem|o sonho|a saudade").split("|")
STORIES=[
    "Quando {a} perdeu a voz, {b} aprendeu a cantar. Nunca mais houve silêncio.",
    "Naquela manhã, {a} encontrou {b} no bolso de um menino. Era ali que o mundo começava.",
    "Um dia, {a} pediu ajuda. Só {b} respondeu. Desde então, viajam juntos.",
    "{a} guardava um segredo. Quando {b} chegou, a cidade inteira acordou.",
    "Ninguém viu quando {a} levou {b} embora. De manhã, faltava uma cor no mundo.",
    "Dizem que {a} inventou {b} para não dormir sem companhia.",
    "{a} chamou por três noites. Na quarta, {b} respondeu de dentro da parede.",
    "Quando {a} desapareceu, {b} deixou uma pista. Era um mapa da nossa infância.",
]
VERSES=[
    "{a} borda o horizonte enquanto {b} ensaia um adeus.",
    "Entre {a} e {b}, um minuto aprende a durar para sempre.",
    "{a} dança devagar e {b} recolhe os passos.",
    "No avesso do mundo, {a} e {b} dividem o mesmo sonho.",
    "Onde {a} termina, {b} acende uma pequena eternidade.",
    "Há um lugar entre {a} e {b} onde a pressa não entra.",
]


def tokenizer():
    return Tokenizer.from_file(str(BPE/"bpe.json"))


def digest():
    return hashlib.sha256((BPE/"bpe.json").read_bytes()).hexdigest()


def supervised():
    rng=random.Random(190)
    folder=Path(__file__).resolve().parents[2]/"nexusai-web/scripts"
    reserved={q.lower().strip() for f in ("cases150","informal180","new190")
              for line in (folder/(f+".txt")).read_text("utf8").splitlines()
              for q in line.split("|")[0].split(">")}
    # Reservar também todos os pares temáticos e pares de nomes das perguntas.
    import re
    def held(a,b):
        return any(all(re.search(r"\b"+w.split()[-1].lower()+r"\b",q) for w in (a,b)) for q in reserved)
    train,val=[],[]
    for i,a in enumerate(THEMES):
        for j,b in enumerate(THEMES):
            if i>=j or held(a,b):
                continue
            dest=val if rng.random()<.065 else train
            for x,y in [(a,b),(b,a)]:
                for genre,templates in [("conto",STORIES),("verso",VERSES)]:
                    for template in rng.sample(templates,2):
                        text=template.format(a=x,b=y)
                        dest.append((f"{genre}: {x} e {y}",text[0].upper()+text[1:]))
    for i,a in enumerate(NAMES):
        for b in NAMES[i+1:]:
            if held(a,b):
                continue
            dest=val if rng.random()<.065 else train
            for x,y in [(a,b),(b,a)]:
                for order in ("antes","depois"):
                    for ask in ("primeiro","depois"):
                        ans=x if (order=="antes")== (ask=="primeiro") else y
                        dest.append((f"{x} chegou {order} de {y}. Quem chegou {ask}?",f"{ans} chegou {ask}."))
                for verb in ("deu","emprestou","entregou"):
                    item=rng.choice(THINGS)
                    for ask,who in [(verb,x),("recebeu",y)]:
                        dest.append((f"{x} {verb} {item} para {y}. Quem {ask} {item}?",f"{who} {ask} {item}."))
    for x in DAYS:
        for y in DAYS:
            if x==y or held(x,y):
                continue
            dest=val if rng.random()<.1 else train
            for subject in ("A aula","A reunião","A consulta","A viagem","A partida","A conversa"):
                for verb in ("mudou","foi adiada","passou"):
                    dest.append((f"{subject} {verb} de {x} para {y}. Qual é o novo dia?",f"O novo dia é {y}."))
    return train,val


def pack(tok,pairs):
    xs,ys=[],[]
    for q,a in pairs:
        prefix=tok.encode(q+"\n").ids
        output=tok.encode(a).ids+[0]
        pad=CONTEXT+1-len(prefix)-len(output)
        if pad<0:
            raise ValueError((q,a,pad))
        xs.append((prefix+output+[0]*pad)[:-1])
        ys.append([-100]*(len(prefix)-1)+output+[-100]*pad)
    return torch.tensor(xs),torch.tensor(ys)


def train(pre,steps,pilot=False):
    torch.manual_seed(190)
    torch.set_num_threads(2)
    device="cuda" if torch.cuda.is_available() else "cpu"
    book,sha=corpus()
    if sha!=json.loads((BPE/"training.json").read_text())["sha256"]:
        raise ValueError("Fonte do pré-treino mudou.")
    tok=tokenizer()
    cfg=ModelConfig(tok.get_vocab_size(),context=CONTEXT,width=96,layers=3,heads=4)
    net=MiniGPT(cfg).to(device)
    tr,va=supervised()
    x,y=pack(tok,tr)
    vx,vy=pack(tok,va)
    def blocks(parts):
        ids=tok.encode("\n".join(parts)).ids
        return torch.tensor(ids[:len(ids)//97*97]).view(-1,97)
    bt,bv=blocks(book[40:]),blocks(book[:40])
    print(device,sum(p.numel() for p in net.parameters()),len(tr),len(va),len(bt),len(bv),flush=True)
    if not pilot:
        ROOT.mkdir(exist_ok=False)
    logs=[]
    for phase,(n,xx,yy,ax,ay) in enumerate([(pre,bt[:,:-1],bt[:,1:],bv[:,:-1],bv[:,1:]),(steps,x,y,vx,vy)]):
        opt=torch.optim.AdamW(net.parameters(),lr=.0015)
        best=float("inf")
        start=time.perf_counter()
        for i in range(1,n+1):
            idx=torch.randint(len(xx),(16,))
            batch=yy[idx]
            stop=int((batch!=-100).any(0).nonzero()[-1])+1
            loss=net(xx[idx,:stop].to(device),batch[:,:stop].to(device))[1]
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),1.)
            opt.step()
            if i==n or i%150==0:
                with torch.no_grad():
                    v=sum(net(a.to(device),b.to(device))[1].item()*int((b!=-100).sum()) for a,b in zip(ax.split(24),ay.split(24)))/int((ay!=-100).sum())
                log=dict(phase=phase,step=i,train=round(loss.item(),5),val=round(v,5),
                         seconds=round(time.perf_counter()-start,2),peakMB=round(torch.cuda.max_memory_allocated()/1e6))
                print(log,flush=True)
                logs.append(log)
                if v<best:
                    best=v
                    if not pilot:
                        torch.save(net.state_dict(),ROOT/("natural.pt" if not phase else "best.pt"))
        if not pilot and not phase:
            net.load_state_dict(torch.load(ROOT/"natural.pt",map_location=device,weights_only=True))
    if not pilot:
        (ROOT/"config.json").write_text(json.dumps(dict(model=cfg.to_dict(),bpe=digest(),source=sha,logs=logs),indent=2))


if __name__=="__main__":
    train(15,15,True) if "pilot" in sys.argv else train(450,1500)
