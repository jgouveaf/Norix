"""Comparação da etapa 3, com saídas brutas. Sem passar pelo app."""
import json
import torch
from .stage203 import OUT,ROOT,MiniGPT,ModelConfig,dataset,tokenizer,supervised,sha,digest
from .probe203 import probes
from .eval_lora200 import cases,generate,norm,grams


def main():
    torch.set_num_threads(2)
    tok = tokenizer()
    cfg = json.loads((OUT/"config.json").read_text())
    assert cfg["logs"][-1]["step"]==cfg["steps"] and cfg["bpe"]==digest()
    splits = dataset(tok)
    assert sha(json.dumps(splits).encode())==cfg["data"]
    original = supervised()
    old = cases(*original)
    new = probes()
    rows = old+new
    assert not {norm(q) for s in splits for q,_ in s}.intersection(norm(q) for _,q,_ in rows)
    net = MiniGPT(ModelConfig(**cfg["model"]))
    report = []
    for label,path,train in [("1.9",ROOT/"best.pt",original[0]),("1500",OUT/"equal.pt",splits[0]),
                            ("etapa3",OUT/"best.pt",splits[0])]:
        net.load_state_dict(torch.load(path,map_location="cpu",weights_only=True))
        answers = {norm(a) for _,a in train}
        triples = set().union(*(grams(a) for _,a in train))
        scores = []
        for (group,q,a),text in zip(rows,generate(net.eval(),tok,rows)):
            seq = grams(text)
            scores.append(dict(group=group,q=q,target=a,text=text,exact=norm(a)==norm(text),
                               name=norm(text).split()[:1]==norm(a).split()[:1],
                               copy=norm(text) in answers,target_seen=norm(a) in answers,
                               overlap=len(seq&triples)/len(seq) if seq else None))
        report.append(dict(model=label,checkpoint=sha(path.read_bytes()),results=scores))
        for key in list(dict.fromkeys(s["group"] for s in scores))+["antigos","novos200"]:
            sub = scores[:len(old)] if key=="antigos" else scores[len(old):] if key=="novos200" else [
                s for s in scores if s["group"]==key]
            print(label,key,len(sub),*[sum(s[k] for s in sub) for k in ("exact","name","copy","target_seen")],
                  sum(a["exact"] and b["exact"] for a,b in zip(sub[::2],sub[1::2]) if a["group"]!="inédita"),
                  sum(s["exact"] and not s["copy"] for s in sub),flush=True)
    (OUT/"evaluation.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),"utf8")


if __name__=="__main__":
    main()
