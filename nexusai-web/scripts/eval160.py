"""Mesmos 100 casos da 1.5 e avaliação independente de geração."""
from pathlib import Path
import sys,json,torch
from collections import Counter

base=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(base),str(base.parent)]
from mini_llm_scratch.src.corpus160 import split
from mini_llm_scratch.src.lab160 import generate
from mini_llm_scratch.src import lab150

torch.set_num_threads(2)
train,val,test=split()
known={a for _,a in train}
assert known.isdisjoint(a for _,a in test+val)
assert set(a for _,a in val).isdisjoint(a for _,a in test)
assert len({q for q,_ in train+val+test})==len(train+val+test)
questions=[q for q,_ in test]
answers=generate(questions)
audit=[dict(question=q,target=a,output=b,exact=a==b,novel=b not in known)
       for (q,a),b in zip(test,answers,strict=True)]
print("reservados",len(audit),sum(r["exact"] for r in audit),len(set(r["output"] for r in audit if r["exact"])),flush=True)
(base/"scripts/heldout160.json").write_text(json.dumps(audit,ensure_ascii=False,indent=1),"utf8")
# Desafio fora dos moldes. Nenhuma das duas redes recebe regras ou ferramentas.
extra=["A prova de amanhã tá me deixando nervoso","Eu queria convidar Ana pra reunião na sexta",
       "No escritório eu perdi o estojo","Sábado tem competição e estou ansiosa",
       "Poderia chamar Bruno pra aula de segunda?","Onde eu procuro a caneta que perdi no quarto?",
       "Fico nervosa com a apresentação de amanhã","A entrevista de hoje me preocupa",
       "Convide Sofia para almoçar amanhã","Me ajuda a achar o telefone que deixei no parque"]
old,tok=lab150.load()
for q,a in zip(extra,generate(extra)):
    print(q,"=>",a,"/ 1.5",lab150.generate(old,tok,[q[-27:]])[0],flush=True)
