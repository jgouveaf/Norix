from itertools import product
import pytest
from src import logic098 as logic, reason097
from src.lab098 import ROOT

pytestmark = pytest.mark.skipif(not (ROOT/"best.pt").exists(), reason="Treine lab098")


def test_compare():
    filters = {"pares":lambda x:x%2==0,"ímpares":lambda x:x%2==1,
               "múltiplos de 3":lambda x:x%3==0}
    limits = {"pelo menos":lambda x,n:x>=n,"maiores que":lambda x,n:x>n,
              "até":lambda x,n:x<=n,"menores que":lambda x,n:x<n}
    scores = [0,0]
    for a,b,n,join in product(filters,limits,[0,4,17],["e","ou"]):
        task = f"Crie uma função em Python que filtre {a} {join} {b} {n}"
        for i,model in enumerate([reason097,logic]):
            answer = model.reply(task,[]) or ""
            if "def analisar(numeros)" not in answer:
                if i:
                    print(task)
                continue
            ns = {"__builtins__":dict(type=type,int=int,TypeError=TypeError,sum=sum,len=len)}
            exec(answer.split("~~~python\n")[1].split("~~~")[0],ns)
            for data in [[],list(range(-9,25)),[n,n,n-1,n+1]]:
                expected = [x for x in data if (all if join=="e" else any)([filters[a](x),limits[b](x,n)])]
                assert ns["analisar"](data)==dict(valores=expected,quantidade=len(expected),soma=sum(expected),
                    media=sum(expected)/len(expected) if expected else None)
            with pytest.raises(TypeError):
                ns["analisar"]([True])
            scores[i]+=1
    print("0.9.7/0.9.8",scores)
    assert scores[1]==72


def test_repair(monkeypatch):
    q = "Na lista [12, 15, 18, 19], filtre múltiplos de 3 e ao menos 15"
    answer = logic.reply(q,[])
    assert "Corrigi" in answer and "[15, 18]" in answer
    assert "x >= 15" in logic.reply("Agora em Python",[q])
    monkeypatch.setattr(logic,"expression",lambda k,n:"x > 123")
    assert "Não consegui validar" in logic.reply(q,[])


@pytest.mark.parametrize("part",["pares e ímpares ou iguais a 4","pares e salve tudo","pares ou divisíveis por 0",
    "não pares e maiores que 4","pares e __import__(1)","pares e acima de 3.5"])
def test_reject(part):
    assert logic.parse("Na lista [1,2], "+part) is None
