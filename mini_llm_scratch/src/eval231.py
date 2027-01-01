"""Diálogos reservados, sem ajustes pelo resultado."""
import json
import random
import re
import torch
from .memory231 import OUT,UNKNOWN,examples,sha
from .recall231 import respond
from .stage203 import OUT as PREVIOUS,MiniGPT,ModelConfig,tokenizer
from .eval_lora200 import generate,norm


def cases():
    rng = random.Random(3107)
    rows = []
    names = ["Zorvak","Nívia","Célio","Xirlim","Naxu","João Pedro","Téo-Lu","Rívia","Guto","Fynx",
             "Mimi","Sálvia","Ubiraci","Pingo","Mochi","Dandara","Kiwi","Malu","Zezé","Tucupi"]
    objects = ["um sino de vidro","a caneca roxa","um mapa dobrável","a lupa laranja","o carrinho lilás"]
    for i,a in enumerate(names):
        b = names[(i+7)%20]
        d = objects[i%5]
        h = [f"Meu cachorro se chama {a}."]
        q = "Qual é o nome do meu cachorro?"
        rows.extend([
            ("nome",h,q,a),
            ("correção",h+[f"Corrigindo, é {b}."],q,b),
            ("distração",h+["Amanhã volto aqui.",f"Meu gato se chama {b}."],q,a),
            ("definição",[f"{a} significa {d}."],f"O que significa {a}?",d),
            ("inversa",[f"Eu chamo {d} de {a}."],f"Como chamo {d}?",a),
            ("preferência",[f"Meu cachorro se chama {a} e ele gosta de {d}."],"Do que ele gosta?",d),
            ("duas palavras",[f"{a} significa {d}.",f"{b} significa uma roda quadrada."],f"O que significa {a}?",d),
            ("ausente",h, "Qual o nome do meu gato?",None),
            ("termo ausente",[f"{a} significa {d}."],f"O que significa {b}?",None),
            ("paráfrase",[f"Meu cachorro se chama {a}.","Tô de volta!"],"Como chama meu cachorro mesmo?",a)
        ])
    return rows


def correct(text,target):
    if target is None:
        return text==UNKNOWN
    # Aceitar apenas o valor completo ou a moldura breve, sem outros nomes.
    return norm(text) in {norm(p+target) for p in ("","O nome é ","Ele gosta de ",
        "Nesta conversa, significa ","Você chama de ","O nome do meu cachorro é ","O nome do cachorro é ")}


def main():
    torch.set_num_threads(2)
    cfg = json.loads((PREVIOUS/"config.json").read_text())
    net = MiniGPT(ModelConfig(**cfg["model"]))
    net.load_state_dict(torch.load(PREVIOUS/"best.pt",map_location="cpu",weights_only=True))
    rows = cases()
    prompts = [(k,"\n".join(h+[q]),a) for k,h,q,a in rows]
    tok = tokenizer()
    assert max(len(tok.encode(q+"\n").ids) for _,q,_ in prompts)<96
    training = examples(231,18000)+examples(232,1200)
    known = {norm("\n".join(h+[q])) for h,q,a in training}
    assert not known.intersection(norm(q) for _,q,_ in prompts)
    assert len(set(q for _,q,_ in prompts))==200
    report = []
    for row,old in zip(rows,generate(net.eval(),tok,prompts)):
        k,h,q,a = row
        new = respond(h,q)
        report.append(dict(group=k,history=h,q=q,target=a,stage3=old,stage31=new,
                           old=correct(old,a),new=correct(new or "",a)))
    for k in dict.fromkeys(r["group"] for r in report):
        sub = [r for r in report if r["group"]==k]
        print(k,sum(r["old"] for r in sub),sum(r["new"] for r in sub),flush=True)
    (OUT/"eval.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),"utf8")


if __name__=="__main__":
    main()
