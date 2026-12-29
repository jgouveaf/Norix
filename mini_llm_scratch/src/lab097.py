"""Classificador de cláusulas de problemas de compra. Treino local em CPU."""
import sys
import json
from pathlib import Path
from functools import lru_cache
import torch
from .lab096 import model, train, rows, encode

ROOT = Path(__file__).resolve().parents[1]/"outputs/lab097"
DATA = {
    "item": ("3 livros de 8 reais|4 pilhas a 7 cada|2 peças por 3 cada|comprei 4 jogos de 10|5 canetas a 3 reais|2 itens de 5 cada",
             "6 cadernos de 30 reais", "8 sensores de 17,90|comprei 9 figurinhas a 2 reais cada|2 motores por 34 cada"),
    "budget": ("tenho 50 reais|orçamento de 20|meu limite é 400|tenho R$ 42|posso gastar 99|orçamento 60",
               "tenho 32", "meu orçamento é de 300 reais|posso gastar até 67|tenho 127,50 reais"),
    "discount": ("desconto de 5%|10% de desconto|desconto 4%|cupom de 20%|3% off",
                 "desconto de 15%", "com desconto de 9%|cupom de 16%|ganhei 7% de desconto"),
    "shipping": ("frete de 5 reais|frete 12|entrega de 10|8 reais de frete|frete grátis|envio de 7",
                 "frete R$ 10", "com frete de 4,10|mais 6 de frete|entrega grátis"),
    "split": ("em 3 parcelas|divida em 4 vezes|2 parcelas|em 3 vezes|parcele em 5 vezes|dividir em 2 parcelas",
              "em 9 parcelas", "divida em 6 parcelas|em 12 vezes|parcele em 8 parcelas"),
    "other": ("paguei juros|troque o assunto|sem desconto|frete dobrado|qual o preço|não comprei|sem juros|dois descontos",
              "calcule o imposto", "juros mensais|não aplique desconto|taxa extra")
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


if __name__=="__main__":
    if sys.argv[1]=="train":
        train(DATA,ROOT)
    elif sys.argv[1]=="evaluate":
        cases = [(q,LABELS[i],*classify(q)) for q,i in rows(2,DATA)]
        print("Acertos",sum(a==b for _,a,b,_ in cases),len(cases))
        print([row for row in cases if row[1]!=row[2]])
        (ROOT/"report.json").write_text(json.dumps(cases,ensure_ascii=False),encoding="utf8")
