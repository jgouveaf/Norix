"""Treino curto e avaliação cega por famílias de perguntas."""
import json
import sys

import torch
from torch.nn.utils.rnn import pad_sequence
from src.school import LABELS, GROUP, ROOT, Intent, features, encode, predict, solve, REFUSAL

# Separação por famílias, antes de gerar instâncias. Último campo reservado à prova.
PATTERNS = {
"plural": ("plural de {}|passe {} para o plural|escreva {} no plural|qual o plural da palavra {}",
           "quero o plural de {}", "como fica {} no plural?|diga a forma plural de {}"),
"singular": ("singular de {}|passe {} para o singular|escreva {} no singular|qual o singular da palavra {}",
             "quero o singular de {}", "como fica {} no singular?|diga a forma singular de {}"),
"who": ("Quem foi?|Quem chegou?|Qual pessoa fez isso?|Quem é a pessoa?", "Quem estava lá?", "Quem fez a ação?|Qual foi a pessoa mencionada?"),
"where": ("Onde foi?|Qual é o lugar?|Aonde chegou?|Em qual local?", "Em que lugar foi?", "Onde isso aconteceu?|Qual local foi citado?"),
"when": ("Quando foi?|Que horas eram?|Qual o horário?|A que horas chegou?", "Quando aconteceu?", "Em que horário foi isso?|A que horas ocorreu?"),
"add": ("{} + {}|quanto dá {} mais {}|some {} e {}|soma de {} e {}", "adicione {} mais {}", "calcule {} + {}?|qual a soma entre {} e {}?"),
"subtract": ("{} - {}|quanto dá {} menos {}|subtraia {} menos {}|diferença entre {} e {}", "calcule {} menos {}", "quanto vale {} - {}?|qual a diferença de {} e {}?"),
"multiply": ("{} * {}|quanto dá {} vezes {}|multiplique {} por {}|produto de {} e {}", "quanto é {} vezes {}", "resolva {} * {}|qual o produto entre {} e {}?"),
"divide": ("{} / {}|quanto dá {} dividido por {}|divida {} por {}|divisão de {} por {}", "calcule {} dividido por {}", "quanto vale {} / {}?|qual o resultado de {} dividido por {}?"),
"length": ("len({})|quanto vale len({})|em python len({})|resultado de len({})", "mostre len({})", "o que retorna len({})?|calcule len({})"),
"index": ("{}[{}]|valor de {}[{}]|em python {}[{}]|resultado de {}[{}]", "mostre {}[{}]", "o que retorna {}[{}]?|calcule {}[{}]"),
"upper": ("{}.upper()|valor de {}.upper()|em python {}.upper()|resultado de {}.upper()", "mostre {}.upper()", "o que retorna {}.upper()?|calcule {}.upper()"),
"unknown": ("conte uma história|gere uma imagem|qual a previsão do tempo|explique a lua|quem descobriu o brasil|como estudar inglês|qual é a capital da china|escreva um programa",
            "faça uma receita|onde mora o presidente", "qual a cor do céu?|quem ganhou a copa?|conte uma piada|como instalar python?|explique frações|crie uma imagem de um gato|qual é a moeda do japão?|o que é fotossíntese?")}


def rows(part):
    words = ["gato casa livro carro mesa cadeira copo escola bola porta menino menina",
             "sapato amigo janela cachorro", "rato pato banana caneta estrela ponte barco rua"][part].split()
    places = ["praia praça rua loja escola biblioteca feira estação cidade sala cozinha pista",
              "vila quadra garagem ponte", "ilha fazenda praça sala mata loja aula oficina"][part].split()
    names = ["Ana Eva Bia Caio Ivo Rui Lia Davi Alan José Luís Nara", "Luan Lara Téo Rita",
             "Alice Paulo Vitor Rosa Clara Nina Pedro Raul"][part].split()
    for label, patterns in PATTERNS.items():
        for pattern in patterns[part].split("|"):
            if label == "unknown":
                yield label, pattern, REFUSAL
                continue
            for i, word in enumerate(words):
                if label in ("plural", "singular"):
                    args, target = (word, word+"s") if label=="plural" else (word+"s", word)
                elif label in ("when", "where", "who"):
                    hour = f"{(i*3+part)%24}h"
                    verb = ["estudou", "ficou", "trabalhou", "brincou"][i%4]
                    context = f"{names[i]} {verb} na {places[i]} às {hour}. "
                    yield label, context + pattern, {"who": names[i], "where": places[i], "when":hour}[label]
                    continue
                elif label in ("add","subtract","multiply","divide"):
                    a,b = 7 + i + 20*part, i%6+2
                    args = (a*b,b) if label=="divide" else (a,b)
                    target = str({"add":a+b,"subtract":a-b,"multiply":a*b,"divide":a}[label])
                else:
                    value = [i+10*part, 4, i+1, 9] if i%2 and label!="upper" else word
                    args = (repr(value), i%3) if label=="index" else (repr(value),)
                    target = str(len(value)) if label=="length" else str(value[i%3]) if label=="index" else word.upper()
                yield label, pattern.format(*(args if isinstance(args,tuple) else (args,))), target


def train():
    torch.manual_seed(903)
    torch.set_num_threads(2)
    train, valid = list(rows(0)), list(rows(1))
    vocab = {t:i+1 for i,t in enumerate(sorted({t for _,q,_ in train for t in features(q)}))}
    net = Intent(len(vocab)+1)
    opt = torch.optim.AdamW(net.parameters(),lr=.025)
    def pack(data):
        x = pad_sequence([torch.tensor(encode(q,vocab)) for _,q,_ in data],batch_first=True)
        return x, torch.tensor([LABELS.index(label) for label,_,_ in data])
    x,y = pack(train)
    vx,vy = pack(valid)
    ROOT.mkdir(parents=True,exist_ok=False)
    (ROOT/"vocab.json").write_text(json.dumps(vocab),encoding="utf8")
    best = float("inf")
    for epoch in range(1,61):
        for ids in torch.randperm(len(x)).split(32):
            loss = torch.nn.functional.cross_entropy(net(x[ids]),y[ids])
            opt.zero_grad()
            loss.backward()
            opt.step()
        with torch.no_grad():
            val = torch.nn.functional.cross_entropy(net(vx),vy).item()
            if val < best:
                best = val
                step = epoch
                torch.save(net.state_dict(),ROOT/"best.pt")
    print("treino",len(train),"validação",len(valid),"melhor época",step,"perda",best)


def extra():
    # Novo lote de controle definido antes do segundo treino.
    for i in range(10):
        a,b = 73+i,i+2
        yield "add", f"me diga quanto é {a}+{b}", str(a+b)
        yield "subtract", f"resolva {a} menos {b}", str(a-b)
        yield "multiply", f"quanto fica {a} vezes {b}?", str(a*b)
        yield "divide", f"calcule para mim {a*b}/{b}", str(a)


def evaluate():
    torch.set_num_threads(2)
    results = []
    for truth, question, expected in rows(2):
        pred, confidence = predict(question)
        actual = (solve(pred, question) if confidence >= .65 else None) or REFUSAL
        results.append(dict(group=GROUP[LABELS.index(truth)],question=question,truth=truth,pred=pred,
                            confidence=confidence,expected=expected,actual=actual))
    for group in dict.fromkeys(GROUP):
        subset = [r for r in results if r["group"]==group]
        print(group,len(subset),"intenção",sum(r["pred"]==r["truth"] for r in subset),
              "resposta",sum(r["expected"]==r["actual"] for r in subset))
    from src.school import answer
    extra_results = [dict(question=q,expected=a,actual=answer(q)) for _,q,a in extra()]
    print("controle matemática", sum(r["expected"]==r["actual"] for r in extra_results), "/", len(extra_results))
    (ROOT/"extra.json").write_text(json.dumps(extra_results,ensure_ascii=False,indent=2),encoding="utf8")
    (ROOT/"report.json").write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding="utf8")


if __name__ == "__main__":
    {"train":train,"evaluate":evaluate}[sys.argv[1]]()
