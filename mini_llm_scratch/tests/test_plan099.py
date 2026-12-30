from itertools import product
import pytest
from src import plan099 as new, logic098 as old
from src.lab099 import ROOT

pytestmark = pytest.mark.skipif(not (ROOT/"best.pt").exists(),reason="Treine lab099")


def test_plans():
    filters = {"separe os pares":lambda x:x%2==0,"pegue os positivos":lambda x:x>0,
               "filtre os maiores que 3":lambda x:x>3}
    transforms = {"dobre":lambda x:x+x,"eleve ao quadrado":lambda x:x*x}
    totals = {"some":sum,"conte":len,"calcule a média":lambda a:sum(a)/len(a) if a else None}
    scores = [0,0]
    for f,t,a,reverse in product(filters,transforms,totals,[True,False]):
        ops = [t,f] if reverse else [f,t]
        history = ["Tenho a lista [-2, 2, 2, 3, 7]",ops[0],"depois "+ops[1],"tira os repetidos",a]
        for i,model in enumerate([old,new]):
            answer = model.reply("Me manda isso em Python",history) or ""
            if "def resolver(" not in answer:
                if i:
                    print(history)
                continue
            scope = {"__builtins__":dict(any=any,type=type,int=int,list=list,dict=dict,len=len,sum=sum,TypeError=TypeError)}
            exec(answer.split("~~~python\n")[1].split("print(resolver")[0],scope)
            for values in [[],[-2,2,2,3,7],list(range(-8,9))]:
                expected = []
                for x in values:
                    if filters[f](transforms[t](x) if reverse else x) and transforms[t](x) not in expected:
                        expected.append(transforms[t](x))
                assert scope["resolver"](values)==totals[a](expected)
            scores[i]+=1
    print("0.9.8/0.9.9",scores)
    assert scores[1]==36


def test_correction():
    task = "Use [1, 2, 2, 4, 7], separe os pares, tire os repetidos, dobre e some"
    assert "**12**" in new.reply(task,[])
    assert "**6**" in new.reply("Na verdade, calcule a média",[task])
    assert "**[4, 8]**" in new.reply("Volta um passo",[task])
    assert "def resolver(" in new.reply("Me manda isso em Python",[task,"Na verdade, calcule a média"])
    assert new.plan([task,"outro tema","me manda isso em python"]) is None
    assert new.stage("dobra os que sobraram")==("double",None)
    assert new.plan(["[1,2], some e dobre"]) is None
    assert new.plan(["[1,2], salve e apague"]) is None
    assert new.reply("Na lista [12, 15, 18, 19], filtre múltiplos de 3 e ao menos 15",[]).startswith("Corrigi")
