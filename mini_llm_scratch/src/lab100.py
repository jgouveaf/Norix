"""Treino de intenções de porcentagem em português."""
import sys
import json
from pathlib import Path
from functools import lru_cache
import torch
from .lab096 import model, train, rows, encode

ROOT = Path(__file__).resolve().parents[1]/"outputs/lab100"
DATA = {
    "part": ("quanto é 5 por cento de 94|calcule 8 por cento de 21|3 por cento de 9|quanto dá 4 por cento de 18|quanto vale 2 por cento de 100", "qual o valor de 7 por cento de 120", "me diga quanto dá 19 por cento de 38|quanto seria 6 por cento de 53"),
    "discount": ("desconto de 4 por cento em 22|reduza 23 em 8 por cento|aplique 3 por cento de desconto em 9|20 com desconto de 5 por cento|90 com 8 por cento de desconto|diminua 15 em 6 por cento", "reduza 89 em 11 por cento", "quero aplicar desconto de 25 por cento em 37|diminua o preço de 21 em 7 por cento"),
    "increase": ("aumente 47 em 5 por cento|reajuste 3 em 9 por cento|40 com aumento de 8 por cento|50 com 2 por cento de acréscimo|acrescente 8 por cento a 6|aumento de 15 por cento em 20", "aumente 82 em 21 por cento", "quero um acréscimo de 4 por cento em 30|aumente o valor de 12 em 9 por cento"),
    "change": ("variação percentual de 8 para 13|de 14 para 12 qual a variação percentual|qual a variação de 60 para 80 em porcentagem|mudança percentual de 100 para 71|de 33 para 29 qual a variação", "variação de 9 para 11", "me diga a mudança percentual de 13 para 5|qual foi a variação percentual de 85 para 54"),
    "ratio": ("7 é quantos por cento de 88|9 representa quantos por cento de 39|que porcentagem de 38 é 8|5 corresponde a quantos por cento de 19|qual a porcentagem que 4 representa de 15", "6 equivale a quantos por cento de 12", "18 são quantos por cento de 90|que porcentagem de 100 corresponde a 43"),
    "other": ("novo chat|oi|me ensine porcentagem|qual a capital|some 6 e 1|agora em python|revisar código|quanto é 2 mais 4|qual o desconto|escreva uma carta|taxa de juros", "como vai", "código em python|quero somar 2 e 7")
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
