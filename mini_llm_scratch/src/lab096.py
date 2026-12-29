"""Aprende operações isoladas. Nenhum programa completo no treino."""
import json
import sys
from functools import lru_cache
from pathlib import Path

import torch
from torch import nn
from torch.nn.utils.rnn import pad_sequence
from .school import features, encode

ROOT = Path(__file__).resolve().parents[1] / "outputs/lab096"
# As colunas são separadas por família de enunciado antes da expansão.
DATA = {
    "even": ("pares|valores pares|apenas os pares|números pares", "os que são pares", "somente pares|só os números pares"),
    "odd": ("ímpares|valores ímpares|apenas os ímpares|números ímpares", "os que são ímpares", "somente ímpares|só números ímpares"),
    "positive": ("positivos|maiores que zero|valores positivos|números positivos","só positivos","somente os positivos|os números acima de zero"),
    "negative": ("negativos|menores que zero|valores negativos|números negativos","só negativos","somente negativos|os números abaixo de zero"),
    "above": ("maiores que 4|acima de 10|maiores do que 3|números acima de 8","valores maiores que 5","só os maiores que 21|os que ficam acima de 27"),
    "below": ("menores que 8|abaixo de 2|menores do que 5|números abaixo de 12","valores menores que 11","só os menores que 18|os que ficam abaixo de 25"),
    "unique": ("remova duplicados|sem repetições|tire os repetidos|sem duplicatas|únicos","elimine repetidos","retire as duplicatas|remover valores repetidos"),
    "asc": ("ordene|crescente|do menor para o maior|ordem crescente","ordene em ordem crescente","classifique em ordem crescente|organize do menor para o maior"),
    "desc": ("decrescente|do maior para o menor|ordem decrescente|ordene de forma decrescente","ordene em ordem decrescente","classifique em ordem decrescente|organize do maior para o menor"),
    "square": ("quadrado|eleve ao quadrado|calcule os quadrados|ao quadrado","elevar ao quadrado","quero os quadrados|eleve cada um ao quadrado"),
    "double": ("dobre|dobro|multiplique por dois|duplique","calcule o dobro","dobre cada valor|retorne o dobro"),
    "sum": ("some|soma|total|faça a soma|some tudo","calcule a soma","some os valores|quero o total"),
    "mean": ("média|calcule a média|média aritmética|tire a média","faça a média","quero a média|retorne a média"),
    "count": ("conte|quantidade|quantos sobraram|conte os números","conte tudo","conte os itens|quero a quantidade"),
    "other": ("arquivo|agrupe|envie|mostre o texto|salve em disco|mediana|porcentagem|não faça|gráfico|escreva uma carta","gere uma foto","quero um site|desenhe uma casa")
}
LABELS = tuple(DATA)


def rows(split, data=DATA):
    for i, variants in enumerate(data.values()):
        for text in variants[split].split("|"):
            for prefix in (["","agora ","depois ","por favor "] if split==0 else [""]):
                yield prefix+text, i


def model(size, labels=LABELS):
    return nn.Sequential(nn.EmbeddingBag(size+1,48,padding_idx=0),nn.Linear(48,len(labels)))


def train(data=DATA, root=ROOT):
    torch.manual_seed(906)
    torch.set_num_threads(2)
    samples = list(rows(0,data))
    vocab = {t:i+1 for i,t in enumerate(sorted({w for q,_ in samples for w in features(q)}))}
    def pack(data):
        return (pad_sequence([torch.tensor(encode(q,vocab)) for q,_ in data],batch_first=True),
                torch.tensor([i for _,i in data]))
    x,y = pack(samples)
    vx,vy = pack(list(rows(1,data)))
    net = model(len(vocab),data)
    optimizer = torch.optim.AdamW(net.parameters(),lr=.035)
    best = float("inf")
    root.mkdir(parents=True,exist_ok=False)
    (root/"vocab.json").write_text(json.dumps(vocab),encoding="utf8")
    for epoch in range(1,51):
        for idx in torch.randperm(len(y)).split(32):
            loss = nn.functional.cross_entropy(net(x[idx]),y[idx])
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
        with torch.no_grad():
            val = nn.functional.cross_entropy(net(vx),vy).item()
        if val < best:
            best, step = val, epoch
            torch.save(net.state_dict(),root/"best.pt")
    print(len(samples),len(vy),step,best)


@lru_cache(maxsize=1)
def load():
    vocab = json.loads((ROOT/"vocab.json").read_text(encoding="utf8"))
    net = model(len(vocab))
    net.load_state_dict(torch.load(ROOT/"best.pt",map_location="cpu",weights_only=True))
    return net.eval(),vocab


@torch.inference_mode()
def classify(q):
    net,vocab = load()
    scores = net(torch.tensor([encode(q,vocab)])).softmax(1)[0]
    return LABELS[int(scores.argmax())],float(scores.max())


def evaluate():
    torch.set_num_threads(2)
    results = []
    for q,i in rows(2):
        pred,p = classify(q)
        results.append(dict(question=q,expected=LABELS[i],pred=pred,p=p))
        if pred!=LABELS[i] or p<.55:
            print(q, LABELS[i], pred, round(p,3))
    print("exatos",sum(r["pred"]==r["expected"] for r in results),len(results))
    (ROOT/"report.json").write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding="utf8")


if __name__=="__main__":
    {"train":train,"evaluate":evaluate}[sys.argv[1]]()
