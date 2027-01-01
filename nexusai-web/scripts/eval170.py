"""Avaliação sem roteador e sem serviços externos."""
from pathlib import Path
import json
import sys
import torch

base=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(base),str(base.parent)]
from mini_llm_scratch.src import lab160, lab170
from mini_llm_scratch.src.corpus170 import split,clean

torch.set_num_threads(2)
train,val,test=split()
assert len({q for q,_ in train+val+test})==len(train+val+test)
known={a for _,a in train}
assert not known.intersection(a for _,a in val+test)
assert not {a for _,a in val}.intersection(a for _,a in test)
print("pares",len(train),len(val),len(test),flush=True)
cases=[line.split("|")[0] for line in (base/"scripts/transfer170.txt").read_text("utf8").splitlines() if not line.startswith("#")]
assert not {clean(q) for q in cases}.intersection(q for q,_ in train+val+test)
out=[]
for lab in (lab160,lab170):
    print("vocabulário",len(lab.load()[1]),flush=True)
    answers=lab.generate([q for q,_ in test])
    exact=[a for (_,a),b in zip(test,answers,strict=True) if a==b]
    print("exatas no padrão 1.7",len(exact),len(set(exact)),flush=True)
    out.append(lab.generate([clean(q) if lab==lab170 else q.lower() for q in cases]))
    if lab==lab170:
        results=[dict(question=q,target=a,output=b,exact=a==b) for (q,a),b in zip(test,answers)]
        (base/"scripts/heldout170.json").write_text(json.dumps(results,ensure_ascii=False,indent=1),"utf8")
rows=[dict(prompt=q,old=a,new=b,seen=b in known) for q,a,b in zip(cases,*out)]
(base/"scripts/raw170.json").write_text(json.dumps(rows,ensure_ascii=False,indent=1),"utf8")
