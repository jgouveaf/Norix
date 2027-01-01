"""Segunda amostra congelada após desenvolvimento. Compara valores textuais."""
import json
import torch
from .eval231 import PREVIOUS,MiniGPT,ModelConfig,generate,tokenizer,correct,OUT,respond
from .memory231 import UNKNOWN


def cases():
    names = ["Zanuri","Orfeu","Verde Mar","Dóli","Júlio César","Mizka","Ravi","Naná","Ivo","Lua Nova"]
    for i,a in enumerate(names):
        b = names[(i+1)%10]
        h = [f"Tenho um coelho chamado {a}."]
        d = ["uma fita azul","um barquinho de papel"][i%2]
        yield "nome",h,"Como se chama meu coelho?",a
        yield "correção",h+[f"Na verdade é {b}."],"Como se chama meu coelho?",b
        yield "termo",[f"{a} quer dizer {d}."],f"O que quer dizer {a}?",d
        yield "ausente",h,"Como se chama meu peixe?",None
        yield "informal",[f"Meu gato chama {a}."],"Lembra como eu chamei meu gato?",a
        yield "troca",[f"{a} significa amarelo.",f"{a} significa cinza."],f"O que significa {a}?","cinza"


def main():
    torch.set_num_threads(2)
    rows = list(cases())
    cfg = json.loads((PREVIOUS/"config.json").read_text())
    net = MiniGPT(ModelConfig(**cfg["model"]))
    net.load_state_dict(torch.load(PREVIOUS/"best.pt",map_location="cpu",weights_only=True))
    old = generate(net.eval(),tokenizer(),[(k,"\n".join(h+[q]),a) for k,h,q,a in rows])
    data = []
    for (k,h,q,a),text in zip(rows,old):
        new = respond(h,q)
        data.append(dict(group=k,history=h,q=q,target=a,stage3=text,stage31=new,
                         old=correct(text,a),new=correct(new or "",a)))
    (OUT/"check.json").write_text(json.dumps(data,indent=2,ensure_ascii=False),"utf8")
    for k in sorted({r["group"] for r in data}):
        print(k,*[sum(r[f] for r in data if r["group"]==k) for f in ("old","new")])


if __name__=="__main__":
    main()
