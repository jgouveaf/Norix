"""Corpus didático local para respostas com lacunas e Python."""
import json
import re
import sys

import torch
from torch.nn.utils.rnn import pad_sequence
from .dialogue import ROOT, Writer, encode, features, write

# Os campos entre chaves são preenchidos com dados do pedido ou do cálculo.
LESSONS = {
"saudacao": ("oi|olá|bom dia|e aí|boa noite|oi nexus", "olá nexus", "e aí nexus|oi tudo bem",
             "Olá! O que você quer fazer hoje?"),
"agradecimento": ("valeu|obrigado|obrigada|muito obrigado|agradeço|valeu nexus", "muito obrigada", "obrigado pela ajuda|valeu mesmo",
                  "De nada! Se quiser, podemos continuar."),
"duvida": ("não entendi|fiquei confuso|estou perdido|não saquei|estou confusa", "não consegui entender", "não entendi nada|tô perdido",
           "Qual parte ficou confusa? Posso explicar com um exemplo."),
"nome": ("me chamo Ana|sou o Bruno|meu nome é Carlos|pode me chamar de Lia|eu me chamo Pedro", "meu nome é Joana", "me chamo Júlio|meu nome é Alice",
         "Prazer, {nome}! Como posso ajudar?"),
"texto": ("resuma o texto|segundo o texto|qual o trecho|o que diz a passagem|ache a informação no texto|resumo", "resuma a passagem", "mostre o trecho relevante|resuma o relato",
          "O texto destaca o seguinte:\n\n{trecho}"),
"plural": ("plural de casa|escreva no plural|qual o plural|passe para o plural", "plural de livro", "diga o plural de janela|quero o plural de carro",
           "O plural de “{palavra}” é “{resposta}”."),
"singular": ("singular de portas|escreva no singular|qual o singular|passe para o singular", "singular de casas", "diga o singular de livros|quero o singular de bolas",
             "O singular de “{palavra}” é “{resposta}”."),
"add": ("2 + 3|somar|some|mais|explique a soma|calcule 3 + 2", "6 + 8", "preciso somar 13 e 9|mostre 52 + 7",
        "Para somar, acrescente {b} a {a}. Assim, {a} + {b} = {r}. Para conferir, {r} - {b} = {a}."),
"subtract": ("8 - 2|menos|subtrair|subtração|explique a diferença|calcule 7 - 3", "8 - 4", "me ajuda com 31 - 6|quanto dá 14 menos 5",
             "Para subtrair, retire {b} de {a}. Assim, {a} - {b} = {r}. Confira pela soma: {r} + {b} = {a}."),
"multiply": ("4 * 3|vezes|multiplique|multiplicação|explique o produto|calcule 8 * 2", "7 * 5", "explique 12 vezes 4|calcule 23 * 5",
             "Multiplicar {a} por {b} é juntar {b} grupos de {a}. O resultado é {a} × {b} = {r}."),
"divide": ("8 / 2|dividido por|divida|divisão|explique a divisão|calcule 6 / 2", "16 / 4", "explique 48 dividido por 6|me ajuda com 72 / 9",
           "Distribua {a} em {b} grupos iguais. Cada grupo recebe {r}, pois {r} × {b} = {a}."),
}
# Funções puras pequenas. Os exemplos são montados algoritmicamente, sem outro modelo.
for name, cue, stub, expr in [
    ("dobro","dobro","n","n * 2"), ("triplo","triplo","n","n * 3"),
    ("quadrado","quadrado","n","n ** 2"), ("par","par","n","n % 2 == 0"),
    ("somar","somar","a, b","a + b"), ("media","média","a, b","(a + b) / 2"),
]:
    LESSONS[name] = (
        "|".join(prefix+cue for prefix in ["função ", "código ", "python ", "crie uma função em python para ", "preciso de uma função para "]),
        "faça em python "+cue, "quero uma função de "+cue+"|escreva código python para "+cue,
        f"Em Python, você pode usar esta função:\n\n~~~python\ndef {name}({stub}):\n    return {expr}\n~~~")


def rows(part):
    for label, lesson in LESSONS.items():
        for question in lesson[part].split("|"):
            yield label, question, lesson[3]


def tokenize(text):
    return re.findall(r"\{\w+\}|\w+| +|[^\w ]", text)


def train(data_source=rows, output=ROOT, seed=904, epochs=80):
    torch.manual_seed(seed)
    torch.set_num_threads(2)
    data = list(data_source(0))
    vocab = {w:i+1 for i,w in enumerate(sorted({w for _,q,_ in data for w in features(q)}))}
    words = ["PAD","START","END"]+sorted({w for _,_,a in data for w in tokenize(a)})
    net = Writer(len(vocab)+1,len(words))
    def pack(examples):
        x = pad_sequence([torch.tensor(encode(q,vocab)) for _,q,_ in examples],batch_first=True)
        y = pad_sequence([torch.tensor([1]+[words.index(t) for t in tokenize(a)]+[2]) for _,_,a in examples],batch_first=True)
        return x,y
    x,y = pack(data)
    vx,vy = pack(list(data_source(1)))
    opt = torch.optim.AdamW(net.parameters(),lr=.012)
    def loss(a,b):
        logits = net(a,b[:,:-1])
        return torch.nn.functional.cross_entropy(logits.transpose(1,2), b[:,1:],ignore_index=0)
    output.mkdir(parents=True,exist_ok=False)
    (output/"vocab.json").write_text(json.dumps([vocab,words]),encoding="utf8")
    best = float("inf")
    for epoch in range(1,epochs+1):
        for ids in torch.randperm(len(x)).split(32):
            opt.zero_grad()
            value = loss(x[ids],y[ids])
            value.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),1.)
            opt.step()
        with torch.no_grad():
            val = loss(vx,vy).item()
        if val < best:
            best, step = val, epoch
            torch.save(net.state_dict(),output/"best.pt")
        if epoch%20==0:
            print(epoch, value.item(), val,flush=True)
    print(len(data),step,best)


def evaluate():
    torch.set_num_threads(2)
    report = []
    for label, q, expected in rows(2):
        output = write(q)
        report.append(dict(label=label, prompt=q, expected=expected, output=output))
        if output != expected:
            print("erro",label, q, output[:70])
    print(sum(r["output"]==r["expected"] for r in report),"/",len(report))
    (ROOT/"report.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf8")


if __name__=="__main__":
    {"train":train, "evaluate":evaluate}[sys.argv[1]]()
