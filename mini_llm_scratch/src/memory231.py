"""Memória extrativa experimental local. Aprende a selecionar trechos, sem gravar conversas."""
import json
import random
import re
from pathlib import Path
import torch
from torch import nn
from .lora200 import sha

OUT = Path(__file__).resolve().parents[1]/"outputs/lab200-stage31"
LIMIT = 96
UNKNOWN = "Não encontrei essa informação nesta conversa."


def words(s):
    return list(re.finditer(r"[^\W_]+(?:[-'][^\W_]+)*|[^\w\s]",s))


def key(w):
    return w.casefold()


def examples(seed,n):
    rng = random.Random(seed)
    choose = rng.choice
    def name():
        return "".join(choose("bcdfghjklmnprstvz")+choose("aeiou") for _ in range(3)).capitalize()
    def pet(species):
        return choose(["Meu {} se chama ","O nome do meu {} é ","Meu {} chama ","Tenho um {} chamado "]).format(species)
    def ask(species):
        return choose(["Como se chama meu {}?","Qual o nome do meu {}?","Como chama o meu {}?","Qual é o nome do {}?"]).format(species)
    rows = []
    for i in range(n):
        a,b,c = name(),name(),name()
        if len({a,b,c})<3:
            continue
        x,y = rng.sample(["cachorro","gato","coelho","peixe","papagaio","hamster","amigo","vizinho"],2)
        obj = choose(["o brinquedo","a mochila","o barco","a bola","o livro","a caixa","o instrumento","a pedra"])
        attr = choose(["verde","de madeira","azul","que brilha","do jardim","de viagem","vermelha","de vidro"])
        desc = obj+" "+attr
        k = i%10
        history = [pet(x)+a+"."]
        q,ans = ask(x),a
        if k==1:
            history.append(pet(y)+b+".")
            if choose([0,1]):
                q,ans = ask(y),b
        elif k==2:
            history.append(choose(["Corrigindo, ","Na verdade, ","Ops, "])+pet(x).lower()+b+".")
            ans = b
        elif k==3:
            history.append(choose(["Corrigindo, é ","Errei, o nome certo é ","Na verdade é ","O nome correto é "])+b+".")
            ans = b
        elif k==4:
            history = [a+choose([" significa "," quer dizer "," é "])+desc+"."]
            q,ans = choose(["O que significa ","O que quer dizer ","O que é "])+a+"?",desc
        elif k==5:
            history = [choose(["Chamo ","Aqui chamamos ","Eu chamo "])+desc+" de "+a+"."]
            q,ans = choose(["Como chamo ","Como chamamos "])+desc+"?",a
        elif k==6:
            history = [pet(x)+a+" e ele gosta de "+desc+"."]
            if choose([0,1]):
                q,ans = choose(["Do que ele gosta?","Do que "+a+" gosta?","O que ele gosta?"]),desc
        elif k==7:
            history = [a+" significa "+desc+".",b+" significa a peça "+c+"."]
            if choose([0,1]):
                history.reverse()
            q,ans = "O que significa "+a+"?",desc
        elif k==8:
            q,ans = ask(y),None
        elif k==9:
            history = [a+" significa "+desc+"."]
            q,ans = "O que significa "+b+"?",None
        if rng.random()<.45:
            history.insert(0,choose(["Bom dia!","Oi, tudo bem?","Hoje eu trabalhei."]))
        if rng.random()<.4:
            history.append(choose(["Vamos conversar.","Hoje choveu.","Valeu!","Estava pensando nisso."]))
        rows.append((history,q,ans))
    return rows


def encode(vocab,hist,q,answer=None):
    # Excluir turnos inteiros quando a janela enche.
    question = [key(m.group()) for m in words(q)]
    tokens = ["<null>"]+question+["<sep>"]
    if len(tokens)>=LIMIT:
        raise ValueError("Pergunta longa demais")
    turns = []
    size = len(tokens)
    for s in reversed(hist[-16:]):
        matches = words(s)
        if size+len(matches)+1>LIMIT:
            break
        turns.append((s,matches))
        size += len(matches)+1
    spans = {}
    for turn,(s,matches) in enumerate(reversed(turns)):
        for m in matches:
            spans[len(tokens)] = (turn,s,m.start(),m.end())
            tokens.append(key(m.group()))
        tokens.append("<sep>")
    ids = [vocab.get(t,1) for t in tokens]
    # Identidade local de palavras inéditas, inclusive referências na pergunta.
    local = {}
    tags = [local.setdefault(t,len(local)+1) if i==1 else 0 for t,i in zip(tokens,ids)]
    match = [int(t in question) for t in tokens]
    mask = [int(i==0 or i in spans) for i in range(size)]
    target = [0,0]
    if answer:
        expected = [key(m.group()) for m in words(answer)]
        for i in spans:
            if tokens[i:i+len(expected)]==expected:
                target = [i,i+len(expected)-1]
        if not target[0]:
            raise ValueError(answer)
    return [ids,tags,match,mask],target,spans


class Selector(nn.Module):
    def __init__(self,count):
        super().__init__()
        self.lex = nn.Embedding(count,64,padding_idx=0)
        self.pos = nn.Embedding(LIMIT,64)
        self.same = nn.Embedding(2,64)
        self.local = nn.Embedding(LIMIT+1,64,padding_idx=0)
        layer = nn.TransformerEncoderLayer(64,4,128,.08,batch_first=True)
        self.encoder = nn.TransformerEncoder(layer,2,enable_nested_tensor=False)
        self.head = nn.Linear(64,2)

    def forward(self,x):
        ids,tags,match,mask = x.unbind(1)
        state = self.lex(ids)+self.pos(torch.arange(ids.size(1),device=x.device))+self.same(match)+self.local(tags)
        encoded = self.encoder(state,src_key_padding_mask=ids.eq(0))
        return self.head(encoded).transpose(1,2).masked_fill(mask[:,None,:]==0,-1e9)


def batch(rows,vocab):
    encoded = [encode(vocab,*r) for r in rows]
    width = max(len(x[0]) for x,_,_ in encoded)
    return (torch.tensor([[f+[0]*(width-len(f)) for f in x] for x,_,_ in encoded]),
            torch.tensor([y for _,y,_ in encoded]))


def train():
    torch.manual_seed(231)
    torch.set_num_threads(2)
    tr,va = examples(231,18000),examples(232,1200)
    from collections import Counter
    counts = Counter(key(m.group()) for h,q,_ in tr for s in h+[q] for m in words(s))
    vocab = {w:i+2 for i,w in enumerate(sorted(w for w,n in counts.items() if n>=50))}
    vocab.update({"<null>":len(vocab)+2,"<sep>":len(vocab)+3})
    device = "cuda" if torch.cuda.is_available() else "cpu"
    net = Selector(len(vocab)+2).to(device)
    opt = torch.optim.AdamW(net.parameters(),lr=.0015)
    x,y = (t.to(device) for t in batch(tr,vocab))
    vx,vy = (t.to(device) for t in batch(va,vocab))
    OUT.mkdir()
    cfg = dict(seed=231,val_seed=232,counts=[len(tr),len(va)],vocab=vocab,
               params=sum(p.numel() for p in net.parameters()),device=device,
               data=sha(json.dumps([tr,va]).encode()),logs=[])
    best = float("inf")
    for i in range(1,1801):
        idx = torch.randint(len(tr),(48,),device=device)
        pred = net(x[idx])
        loss = nn.functional.cross_entropy(pred.transpose(1,2),y[idx])
        opt.zero_grad()
        loss.backward()
        nn.utils.clip_grad_norm_(net.parameters(),1.,error_if_nonfinite=True)
        opt.step()
        if i%150==0:
            with torch.no_grad():
                net.eval()
                out = torch.cat([net(chunk) for chunk in vx.split(64)])
                val = nn.functional.cross_entropy(out.transpose(1,2),vy).item()
                acc = (out.argmax(2)==vy).all(1).float().mean().item()
                net.train()
            print(i,val,acc,flush=True)
            cfg["logs"].append([i,val,acc])
            if val<best:
                best = val
                cfg["best"] = i
                torch.save(net.state_dict(),OUT/"best.pt")
            (OUT/"config.json").write_text(json.dumps(cfg,indent=2))


if __name__=="__main__":
    train()
