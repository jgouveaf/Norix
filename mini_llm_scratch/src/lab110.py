"""Treino de intenções de horários e continuidade de conversa em português."""
import sys
import json
from pathlib import Path
from functools import lru_cache
import torch
from .lab096 import model, train, rows, encode

ROOT = Path(__file__).resolve().parents[1]/"outputs/lab110"
DATA = {
    "end": ("saí às 9h e levei 20 minutos|comecei às 7h e trabalhei 2 horas|parti às 8h e demorei 35 minutos|se eu sair às 10h e levar 3 horas que horas chego|comecei às 8h estudei 1h e fiz uma pausa de 5 minutos|saio às 6h e levo 40 minutos|que horas termino se começar às 9h e trabalhar 3 horas|iniciei às 11h e levei meia hora", "saí às 13h e levei 25 minutos que horas cheguei", "parti às 23h e demorei uma hora e meia|comecei às 8h e estudei 2 horas que horas terminei"),
    "start": ("preciso chegar às 9h e levo 15 minutos|quero chegar às 11h e demoro 30 minutos|que horas devo sair para chegar às 5h|tenho que chegar às 8h e levo uma hora|pra chegar às 7h levo meia hora quando saio|para chegar às 19h e levar 20 minutos que horas saio", "preciso chegar às 14h e demoro 10 minutos", "tenho que chegar às 9h e demoro meia hora|quero chegar às 17h e levo 40 minutos que horas saio"),
    "elapsed": ("das 8h às 10h|quanto tempo passou das 18h até 20h|de 3h a 5h quanto tempo passou|quanto tempo entre 7h e 14h|das 22h até 6h com pausa de 10 minutos|das 9h às 11h quanto tempo deu|trabalhei das 3h às 7h com intervalo de uma hora", "quanto tempo das 12h até 15h", "entre 4h e 9h quanto tempo passou|trabalhei das 7h às 18h com uma pausa de meia hora"),
    "explain": ("como chegou nisso|me explica a conta|por que|como você calculou|como assim|mostre os passos|explica melhor|me mostra o cálculo|mostra a conta|como vc chegou nesse resultado", "me explique melhor", "como você chegou nesse resultado|explica a conta pra mim"),
    "other": ("oi|manda um código|que horas são|quanto é 12 mais 2|quero sair|não quero calcular|desenhe um relógio|crie um alarme|vou chegar tarde|marque para as 9h|salve esse horário|acorde às 6h|que horas abre a loja|qual a capital", "me acorde às 8h", "faça um programa|quero saber o horário do ônibus")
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
