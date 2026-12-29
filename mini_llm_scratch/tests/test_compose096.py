"""Prova de composição. Somente pedidos fixos deste arquivo são executados."""
from itertools import product
import pytest
from src import compose096 as new, context095 as old
from src.lab096 import ROOT

pytestmark = pytest.mark.skipif(not (ROOT/"best.pt").exists(), reason="Treine lab096 primeiro")


def compare():
    filters = {"pares":lambda x:x%2==0, "ímpares":lambda x:x%2!=0,
               "positivos":lambda x:x>0, "negativos":lambda x:x<0}
    transforms = {"dobre":lambda xs:[2*x for x in xs],
                  "eleve ao quadrado":lambda xs:[x**2 for x in xs],
                  "remova duplicados":lambda xs:sorted(set(xs))}
    totals = {"some":sum,"conte":len,"calcule a média":lambda xs:sum(xs)/len(xs)}
    cases = [[],[0],[-7,-2,2,0,7,7,-7],[3,4,4,-1,-2,-2,0]]
    passed = [0,0]
    for a,b,c,reverse in product(filters,transforms,totals,[False,True]):
        ops = [a,b] if not reverse else [b,a]
        prompt = f"Crie uma função em Python: {ops[0]}, {ops[1]} e {c}"
        for i,engine in enumerate([old,new]):
            answer = engine.reply(prompt,[]) or ""
            if "def processar(numeros):" not in answer:
                if i:
                    print("Sem função", prompt)
                continue
            source = answer.split("def processar(numeros):",1)[1].split("~~~")[0]
            scope = {"__builtins__":dict(list=list,dict=dict,sum=sum,len=len,ValueError=ValueError)}
            exec("def processar(numeros):"+source,scope)
            for values in cases:
                xs = transforms[b](values) if reverse else values
                xs = list(filter(filters[a],xs))
                if not reverse:
                    xs = transforms[b](xs)
                data = values.copy()
                if not xs and c=="calcule a média":
                    with pytest.raises(ValueError):
                        scope["processar"](data)
                else:
                    assert scope["processar"](data)==totals[c](xs),prompt
                assert data==values
            passed[i]+=1
    return passed


def test_combinations():
    scores = compare()
    print("0.9.5 e 0.9.6 com interface processar(numeros)",scores)
    assert scores[1]==72


def test_dialogue():
    history = ["Na lista [9, 4, 4, 3, -2]", "pegue os pares", "remova duplicados"]
    assert "**2**" in new.reply("agora some",history)
    assert "dict.fromkeys" in new.reply("Agora em Python",history+["agora some"])
    assert "**[9, 4]**" in new.reply("Na lista [9, 4, 3], maiores que 3 e ordene em ordem decrescente",[])
    assert "Não há" in new.reply("Na lista [1], pares e calcule a média",[])
    assert "**6**" in new.reply("Na lista [4, 2, 2, 7], pegue os pares, remova duplicados e some",[])


@pytest.mark.parametrize("q",["remova pares","não some","pares ou ímpares","some e dobre",
                               "pares, apague o disco","pares, __import__(1)","menores que 2.5",
                               "ordene e corte os dois primeiros","menores que 1000000"])
def test_reject(q):
    assert new.parse("Na lista [1,2], "+q) is None

@pytest.mark.parametrize("prompt,expected",[
    ("Qual é a média dos pares na lista [8, 2, 3]?", "5"),
    ("Na lista [3,3,4,6], quantos ímpares sem repetir?", "1"),
    ("Some os positivos da lista [-9, 8, 4]", "12"),
    ("Na lista [7, -4, 1], dobre os negativos", "[-8]"),
    ("Na lista [1, -1, 2, 3], calcule a soma dos maiores que 1", "5"),
])
def test_questions(prompt,expected):
    assert f"**{expected}**" in new.reply(prompt,[])
