"""Treino de etapas de cálculo em português."""
import sys
import json
from pathlib import Path
from functools import lru_cache
import torch
from .lab096 import model, train, rows, encode

ROOT = Path(__file__).resolve().parents[1]/"outputs/lab099"
DATA = {
    "filter": ("separe os pares|filtre os ímpares|pegue os maiores que 4|mantenha os positivos|só os menores que 8|deixe apenas os negativos","filtre os pares","separe os maiores que 32|fica só com os ímpares"),
    "double": ("dobre|dobre os valores|multiplique por 2|calcule o dobro|duplique os números","dobre tudo","dobra os que sobraram|quero o dobro"),
    "square": ("eleve ao quadrado|calcule os quadrados|eleve tudo ao quadrado|quadrado","ao quadrado","eleva ao quadrado|quero os quadrados"),
    "unique": ("remova duplicados|sem repetir|tire os repetidos|elimine duplicatas|deixe valores únicos","sem duplicatas","tira os repetidos|retire duplicados"),
    "sum": ("some|some os valores|faça a soma|soma tudo|qual o total","some tudo","soma os que sobraram|me dá o total"),
    "mean": ("média|calcule a média|tire a média|qual a média","faça a média","me dá a média|quero a média"),
    "count": ("conte|quantos sobraram|quantidade|conte os valores","quantos restaram","quantos ficaram|conte os que sobraram"),
    "code": ("agora em python|crie uma função|gere o código|em python|transforme isso em código","faz em python","me manda isso em python|mostra o código"),
    "other": ("mude o assunto|oi|apague|projeto|esqueça|desenhe|arquivo|salve tudo","obrigado","manda uma foto|outro tema")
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
