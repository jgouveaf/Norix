"""Norix 2.0 etapa 3. Ajuste integral, sem alterações no motor de produção."""
import argparse
import json
import random
import time
import torch
from .lab190 import NAMES,THINGS,CONTEXT,ROOT,MiniGPT,ModelConfig,tokenizer,pack,supervised,digest
from .lora200 import sha

OUT = ROOT.parent/"lab200-stage3"


def extra(seed,count):
    rng = random.Random(seed)
    def word():
        return "".join(rng.choice("bcdfghjlmnprstvz")+rng.choice("aeiou") for _ in range(rng.randint(2,4)))
    def person():
        return word().capitalize() if rng.random()<.7 else rng.choice(NAMES+["Leo","Bia"])
    rows = []
    for i in range(count):
        a,b,c = person(),person(),person()
        if len({a,b,c})<3:
            continue
        obj = rng.choice(THINGS) if rng.random()<.4 else rng.choice(["o ","a "])+word()
        place = rng.choice([""," na loja"," no clube"," no pátio"," na garagem"," no galpão "+str(rng.randrange(50))])
        k = i%10
        if k<3:
            for rel,first,last in [("antes",a,b),("depois",b,a)]:
                ask = rng.choice(["primeiro","primeiro","depois"])
                who = first if ask=="primeiro" else last
                q = f"{a} chegou {rel} de {b}{place}."
                ans = f"{who} chegou {ask}."
                rows.append((q+f" Quem chegou {ask}?",ans))
                if k==0:
                    rows.append((q+f" Quem foi que chegou {ask}?",ans))
        elif k<6:
            verb = rng.choice(["deu","entregou","emprestou","passou"])
            for x,y in [(a,b),(b,a)]:
                stmt = rng.choice(["","Ontem, ","De manhã, "])+f"{x} {verb} {obj} para {y}{place}."
                rows.append((stmt+f" Quem recebeu {obj}?",f"{y} recebeu {obj}."))
                if k==3:
                    rows.append((stmt+f" Quem {verb} {obj}?",f"{x} {verb} {obj}."))
                if k==4:
                    rows.append((f"{x} passou {obj} pra {y}. quem ficou com isso?",f"{y} recebeu {obj}."))
        elif k==6:
            for x,y in [(b,c),(c,b)]:
                q = f"{a} deu {obj} para {x}. Depois {x} deu {obj} para {y}."
                rows.append((q+f" Quem ficou com {obj}?",f"{y} ficou com {obj}."))
                rows.append((q+" Explique.",f"{x} recebeu e repassou. {y} ficou com {obj}."))
        elif k==7:
            for rel,first,last in [("antes",a,c),("depois",c,a)]:
                facts = [f"{a} chegou {rel} de {b}.",f"{b} chegou {rel} de {c}."]
                rng.shuffle(facts)
                for ask,who in [("primeiro",first),("depois",last)]:
                    rows.append((" ".join(facts)+f" Quem chegou {ask}?",f"{who} chegou {ask}."))
        elif k==8:
            # Distrator incorreto no pedido. A perda supervisiona só a correção.
            rows.append((f"{a} deu {obj} para {b}. Foi {a} quem recebeu?",f"Não. {b} recebeu {obj}."))
            rows.append((f"{a} deu {obj} para {b}. Foi {b} quem recebeu?",f"Sim. {b} recebeu {obj}."))
        else:
            tool,effect = rng.choice([("a agulha de papel","apontou o caminho"),("o pincel","pintou o silêncio"),
                                      ("o sino","acordou a rua"),("a lanterna","iluminou o sonho")])
            rows.append((f"Una {tool} e {obj} numa história.",f"{a} achou {obj}. Logo, {tool} {effect}."))
    return rows


def dataset(tok):
    tr,va = supervised()
    seen = {q for q,_ in tr+va}
    def unique(rows):
        result = []
        for q,a in rows:
            if q in seen or len(tok.encode(q+"\n").ids)+len(tok.encode(a).ids)>CONTEXT:
                continue
            seen.add(q)
            result.append((q,a))
        return result
    return tr+unique(extra(203,11500)),va,unique(extra(204,500))


def train(out,steps):
    torch.manual_seed(190)
    torch.set_num_threads(2)
    cfg = json.loads((ROOT/"config.json").read_text())
    assert digest()==cfg["bpe"]
    tok = tokenizer()
    splits = dataset(tok)
    print([len(s) for s in splits],flush=True)
    (x,y),*valid = [pack(tok,s) for s in splits]
    net = MiniGPT(ModelConfig(**cfg["model"]))
    net.load_state_dict(torch.load(ROOT/"natural.pt",map_location="cpu",weights_only=True))
    device = "cuda" if torch.cuda.is_available() else "cpu"
    net.to(device)
    out.mkdir()
    opt = torch.optim.AdamW(net.parameters(),lr=.0015)
    log = dict(model=cfg["model"],bpe=digest(),base=sha((ROOT/"natural.pt").read_bytes()),
               data=sha(json.dumps(splits).encode()),counts=list(map(len,splits)),seed=190,
               data_seeds=[203,204],torch=torch.__version__,device=device,lr=.0015,batch=16,
               steps=steps,optimizer="AdamW",clip=1.,logs=[])
    best = float("inf")
    start = time.perf_counter()
    for i in range(1,steps+1):
        idx = torch.randint(len(x),(16,))
        target = y[idx]
        end = int((target!=-100).any(0).nonzero()[-1])+1
        loss = net(x[idx,:end].to(device),target[:,:end].to(device))[1]
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(),1.,error_if_nonfinite=True)
        opt.step()
        if i%300 and i!=steps:
            continue
        with torch.no_grad():
            net.eval()
            vals = [sum(net(a.to(device),b.to(device))[1].item()*int((b!=-100).sum())
                        for a,b in zip(vx.split(32),vy.split(32)))/int((vy!=-100).sum())
                    for vx,vy in valid]
            net.train()
        score = sum(vals)/2
        if score<best:
            best = score
            log["best"] = i
            torch.save(net.state_dict(),out/"best.pt")
        if i==1500:
            torch.save(net.state_dict(),out/"equal.pt")
        log["logs"].append(dict(step=i,loss=loss.item(),val=vals,seconds=time.perf_counter()-start,
                                peakMB=torch.cuda.max_memory_allocated()/1e6 if device=="cuda" else None))
        (out/"config.json").write_text(json.dumps(log,indent=2))
        print(i,vals,flush=True)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--steps",type=int,default=3000)
    parser.add_argument("--output",type=type(OUT),default=OUT)
    args = parser.parse_args()
    train(args.output,args.steps)
