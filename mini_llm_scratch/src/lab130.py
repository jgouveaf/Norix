"""Treino de intenções em português informal."""
import sys
import json
from pathlib import Path
from functools import lru_cache
import torch
from .lab096 import model, train, rows, encode

ROOT = Path(__file__).resolve().parents[1]/"outputs/lab130"
DATA = {
    "user": ("quem sou eu|como me chamo|qual meu nome|lembra meu apelido|como vai me chamar|sabe o meu nome|qual é meu apelido|como cê me chama|diz meu nome", "qual era meu nome", "recorda meu apelido|fala como eu me chamo"),
    "project": ("nome do projeto|qual o projeto atual|lembra do meu projeto|como chama meu projeto|qual o nome do projeto|me fala o nome do projeto|que nome dei ao projeto|como ficou o nome do projeto", "qual era o projeto", "lembra o nome do projeto atual|me diz como se chama o projeto"),
    "balance": ("qual o saldo|quanto resta|quanto sobrou|quanto ainda tenho|quanto dinheiro sobrou|quanto me resta|qual meu saldo|sobrou quanto|quanto ainda posso gastar", "quanto resta pra gastar", "quanto eu ainda tenho|me diz quanto sobrou"),
    "explain": ("explica de novo|não entendi|pode explicar outra vez|me explica melhor|não saquei a conta|como chegou nessa conta|explica passo a passo|não peguei explica mais uma vez", "explica a conta de novo", "não entendi explica melhor|me explica outra vez"),
    "reset": ("zera o contexto|esqueça o assunto|vamos trocar de assunto|muda de assunto|esquece isso|deixa esse assunto pra lá|comece do zero|esquece o papo|vamos recomeçar|outro assunto", "vamos mudar de assunto", "troca o assunto|deixa isso pra lá"),
    "other": ("crie um programa|quem é ele|não mude nada|quero uma foto|oi|mude o prazo|como vai|quanto é vinte|que horas são|meu amigo|não esqueca|escreva um texto|desenhe uma casa|nunca apague isso", "tudo bem", "qual a capital|me dá um exemplo")
}
LABELS = tuple(DATA)


@lru_cache(maxsize=1)
def load():
    vocab = json.loads((ROOT/"vocab.json").read_text(encoding="utf8"))
    net = model(len(vocab),LABELS)
    net.load_state_dict(torch.load(ROOT/"best.pt",map_location="cpu",weights_only=True))
    return net.eval(), vocab


@torch.inference_mode()
def classify(text):
    net,vocab = load()
    probs = net(torch.tensor([encode(text,vocab)])).softmax(1)[0]
    return LABELS[int(probs.argmax())],float(probs.max())


def export():
    # A média dos vetores seguida da camada linear equivale à média das
    # projeções individuais mais o viés. Não há quantização nem retreino.
    net, vocab = load()
    with torch.inference_mode():
        scores = net[0].weight @ net[1].weight.T
        data = {"labels": LABELS, "vocab": vocab, "scores": scores.tolist(),
                "bias": net[1].bias.tolist()}
    target = ROOT/"inference.json"
    tmp = target.with_suffix(".tmp")
    tmp.write_text(json.dumps(data), encoding="utf8")
    tmp.replace(target)


if __name__=="__main__":
    if sys.argv[1]=="train":
        train(DATA,ROOT)
        export()
    elif sys.argv[1]=="export":
        export()
    elif sys.argv[1]=="evaluate":
        cases = [(q,LABELS[i],*classify(q)) for q,i in rows(2,DATA)]
        print("Acertos",sum(a==b for _,a,b,_ in cases),len(cases))
        print([row for row in cases if row[1]!=row[2]])
        (ROOT/"report.json").write_text(json.dumps(cases,ensure_ascii=False),encoding="utf8")
