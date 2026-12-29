"""Treino de relações numéricas em português."""
import sys
import json
from pathlib import Path
from functools import lru_cache
import torch
from .lab096 import model, train, rows, encode

ROOT = Path(__file__).resolve().parents[1]/"outputs/lab098"
DATA = {
    "gt": ("maior que 4|acima de 8|mais de 3|maiores que 2|superior a 7","maior do que 10","maiores do que 28|acima de 41"),
    "ge": ("pelo menos 2|maior ou igual a 4|no mínimo 3|a partir de 2|maiores ou iguais a 9","mínimo de 3","ao menos 15|no mínimo 18"),
    "lt": ("menor que 8|abaixo de 2|menos de 5|menores que 1|inferior a 4","menor do que 20","menores do que 21|abaixo de 17"),
    "le": ("até 6|no máximo 11|menor ou igual a 3|menores ou iguais a 6|máximo de 1","até 22","no máximo 45|menor ou igual a 72"),
    "eq": ("igual a 7|exatamente 3|iguais a 5","igual a 8","exatamente 36|iguais a 49"),
    "ne": ("diferente de 1|diferentes de 7|exceto 4","diferente de 5","exceto 17|diferentes de 28"),
    "div": ("divisível por 4|múltiplo de 5|múltiplos de 3|divisíveis por 6","divisível por 9","múltiplos de 13|divisíveis por 14"),
    "even": ("par|pares|é par|são pares","os pares","valor par|números pares"),
    "odd": ("ímpar|ímpares|é ímpar|são ímpares","os ímpares","valor ímpar|números ímpares"),
    "other": ("soma|quadrado|escreva|apague|negue|divida|arquivo|por cento","calcule","salve tudo|envie agora")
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
