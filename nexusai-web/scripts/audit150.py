"""Inferência direta dos dois checkpoints, sem solver nem Qwen."""
from pathlib import Path
import sys
import json
import re
import torch

base=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(base),str(base.parent)]
from native_engine.generator import NativeGenerator,DEFAULT_CHECKPOINT
from mini_llm_scratch.src.lab150 import load,generate,split
from mini_llm_scratch.src.language import normalize

torch.set_num_threads(2)
net,tok=load()
original=NativeGenerator(DEFAULT_CHECKPOINT)
original._load()
train,val,test=split()
assert not (train.keys()&val.keys() or train.keys()&test.keys() or val.keys()&test.keys())
print("Parâmetros",sum(p.numel() for p in net.parameters()))
for i in range(3):
    questions=list(test)[i::3]
    predictions=generate(net,tok,questions)
    print("Teste neural",i,sum(test[q]==a for q,a in zip(questions,predictions)),len(questions))


@torch.inference_mode()
def baseline(q):
    ids=original.tokenizer.encode(q+"=").ids
    start=len(ids)
    for _ in range(10):
        logits,_=original.model(torch.tensor([ids[-128:]]))
        ids.append(int(logits[0,-1].argmax()))
    return original.tokenizer.decode(ids[start:]).split("!")[0].strip()


results=[]
for line in (base/"scripts/cases150.txt").read_text("utf8").splitlines():
    if line.startswith("# "):
        continue
    prompt,goal=line.split("|")
    q=normalize(prompt.split(">")[-1])
    assert q not in train and q not in val
    supported=bool(re.fullmatch(r"inverta a palavra [a-z]{7}|qual o (?:maior|menor) entre [1-9]\d e [1-9]\d",q))
    new=generate(net,tok,[q[-27:]])[0]
    old=baseline(q)
    results.append(dict(prompt=prompt,goal=goal,supported=supported,original=old,neural=new))
for k in ("original","neural"):
    print(k,sum(row[k]==row["goal"] for row in results if row["supported"]),sum(row["supported"] for row in results))
(base/"scripts/raw150.json").write_text(json.dumps(results,ensure_ascii=False,indent=2),"utf8")
