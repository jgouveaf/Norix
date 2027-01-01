"""Teste diagnóstico direto dos pesos. Sem filtros, roteador ou correção."""
import json
import random
import re
import hashlib
import torch
from .lora200 import OUT, ROOT, restore, pack, tokenizer, supervised, MiniGPT, ModelConfig
from .lab190 import NAMES, THINGS, CONTEXT


def norm(s):
    return " ".join(re.findall(r"\w+",s.casefold()))


def grams(s):
    words = norm(s).split()
    return set(zip(words,words[1:],words[2:]))


def cases(tr,va):
    rng = random.Random(2200)
    known = {norm(q) for q,_ in tr+va}
    result = []
    def add(group, q, answer):
        assert norm(q) not in known
        known.add(norm(q))
        result.append((group,q,answer))
    for group,names in [("ordem",NAMES),("novos","Inês Danilo Mateus Vânia Laraísa Jonas Débora Saulo Célia Lúcio Beatriz Edgar".split())]:
        for i in range(24):
            a,b = rng.sample(names,2)
            for rel,first in [("antes",a),("depois",b)]:
                add(group,f"{a} chegou {rel} de {b} na oficina {i+1}. Quem chegou primeiro?",
                    f"{first} chegou primeiro.")
    for i in range(24):
        a,b = rng.sample(NAMES,2)
        obj = rng.choice(THINGS)
        for sender,receiver in [(a,b),(b,a)]:
            add("troca",f"Hoje cedo, {sender} entregou {obj} para {receiver} na sala {i+1}. Quem recebeu {obj}?",
                f"{receiver} recebeu {obj}.")
    # Mesmo formato de treino com resposta completa ausente até na validação.
    pairs = [(a,b,obj) for a in NAMES for b in NAMES if a!=b for obj in THINGS]
    rng.shuffle(pairs)
    seen = {norm(a) for _,a in tr+va}
    for a,b,obj in pairs:
        q = f"{a} emprestou {obj} para {b}. Quem emprestou {obj}?"
        ans = f"{a} emprestou {obj}."
        if norm(ans) not in seen and norm(q) not in known:
            add("inédita",q,ans)
            seen.add(norm(ans))
        if len(result)==192:
            break
    return result


@torch.inference_mode()
def generate(net,tok,rows):
    # Agrupar por comprimento para decodificação sem padding.
    output = [""]*len(rows)
    groups = {}
    for i,(_,q,_) in enumerate(rows):
        ids = tok.encode(q+"\n").ids
        groups.setdefault(len(ids),[]).append((i,ids))
    for start,group in groups.items():
        x = torch.tensor([ids for _,ids in group])
        done = torch.zeros(len(group),dtype=torch.bool)
        for _ in range(min(32,CONTEXT-start+1)):
            token = net(x)[0][:,-1].argmax(-1)
            done |= token==0
            x = torch.cat([x,token[:,None]],1)
            if done.all():
                break
        for (i,_),ids in zip(group,x[:,start:].tolist()):
            if 0 in ids:
                output[i] = tok.decode(ids[:ids.index(0)])
    return output


@torch.inference_mode()
def loss(net, tensors):
    device = next(net.parameters()).device
    x,y = tensors
    total = 0.
    for a,b in zip(x.split(24),y.split(24)):
        end = int((b!=-100).any(0).nonzero()[-1])+1
        total += net(a[:,:end].to(device),b[:,:end].to(device))[1].item() * int((b!=-100).sum())
    return total / int((y!=-100).sum())


def main():
    torch.set_num_threads(2)
    tr,va = supervised()
    rows = cases(tr,va)
    answers = {norm(a) for _,a in tr}
    triples = set().union(*(grams(a) for _,a in tr))
    tok = tokenizer()
    base = MiniGPT(ModelConfig(**json.loads((ROOT/"config.json").read_text())["model"]))
    base.load_state_dict(torch.load(ROOT/"best.pt",map_location="cpu",weights_only=True))
    report = []
    for folder in ("plain","laplace"):
        cfg = json.loads((OUT/folder/"config.json").read_text())
        assert cfg["logs"][-1]["step"] == cfg["steps"]
        assert cfg["data"] == hashlib.sha256(json.dumps([tr,va]).encode()).hexdigest()
    packed = [pack(tok,split) for split in [tr,va]]
    print("casos",len(rows),hashlib.sha256(json.dumps(rows).encode()).hexdigest())
    for name in ["1.9","plain","laplace"]:
        net = base.eval() if name=="1.9" else restore(OUT/name)
        if torch.cuda.is_available():
            net.cuda()
        train_ce,val_ce = [loss(net,t) for t in packed]
        print(name,train_ce,val_ce,flush=True)
        net.cpu()
        outputs = generate(net,tok,rows)
        scores = []
        for (group,q,a),text in zip(rows,outputs):
            seq = grams(text)
            overlap = len(seq & triples)/len(seq) if seq else None
            scores.append(dict(group=group,q=q,target=a,text=text,exact=norm(text)==norm(a),
                               entity=norm(text).split()[:1]==norm(a).split()[:1],
                               copy=norm(text) in answers,target_seen=norm(a) in answers,
                               overlap=overlap))
        report.append(dict(model=name,train=train_ce,val=val_ce,results=scores))
        for key in ["ordem","novos","troca","inédita","total"]:
            subset = [s for s in scores if key=="total" or s["group"]==key]
            print(name,key,len(subset),*[sum(s[k] for s in subset) for k in
                  ("exact","entity","copy","target_seen")],
                  sum(s["overlap"] is not None for s in subset),
                  sum((s["overlap"] or 0)>=.8 for s in subset),
                  sum(s["copy"] and not s["exact"] for s in subset),
                  sum(a["exact"] and b["exact"] for a,b in zip(subset[::2],subset[1::2]) if a['group']!='inédita'),flush=True)
    (OUT/"evaluation.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),"utf8")


if __name__=="__main__":
    main()
