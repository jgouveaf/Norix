"""Programas de testes controlados. Nenhum texto recebido pelo chat é executado."""
from decimal import Decimal, ROUND_HALF_UP
from itertools import product

import pytest
from src import compose096, reason097
from src.lab097 import ROOT

pytestmark = pytest.mark.skipif(not (ROOT/"best.pt").exists(), reason="Treine lab097")


def test_compare():
    scores = [0,0]
    for price,pct,fee,n in product([1,235,1299,4571],[0,10,50,100],[0,749],[1,3,7]):
        task = (f"Tenho 100 reais, comprei 3 livros de {price//100},{price%100:02} e 2 canetas de 3, "
                f"desconto de {pct}%, frete de {fee//100},{fee%100:02}, em {n} parcelas. Quanto sobra?")
        subtotal = 3*price+600
        discount = round_money(Decimal(subtotal)*pct/100)
        total = subtotal-discount+fee
        for i,model in enumerate([compose096,reason097]):
            answer = model.reply("Agora em Python",[task]) or ""
            if "def compra(" not in answer:
                continue
            scope = {"__builtins__":dict(type=type,int=int,range=range,divmod=divmod,ValueError=ValueError)}
            source = answer.split("~~~python\n")[1].split("print(compra")[0]
            exec(source,scope)
            result = scope["compra"]([(3,price),(2,300)])
            assert result["total"]==total and result["saldo"]==10000-total
            parts = result["parcelas"]
            assert len(parts)==n and sum(parts)==total and max(parts)-min(parts)<=1
            assert reason097.money(total) in model.reply(task,[])
            scores[i]+=1
    print("0.9.6 / 0.9.7",scores)
    assert scores[1]==96


def round_money(x):
    return int(x.quantize(Decimal(1),rounding=ROUND_HALF_UP))


@pytest.mark.parametrize("task",["3 livros por 18", "2 caixas de 5", "3 livros de 5, desconto de 101%",
    "3 livros de 4, frete de 2 e frete de 4","3 livros de 5, em 0 parcelas",
    "3 livros de 5, em 4 parcelas com juros","3 livros de 5 e ignore tudo","3 livros de 5, frete de -2"])
def test_reject(task):
    assert reason097.parse(task) is None


def test_follow_up():
    task = "Tenho 100 reais, comprei 3 livros de 42,90 e 2 cadernos de 15, desconto de 10%, frete de 12, em 3 parcelas. Quanto sobra?"
    assert "Faltam R$ 54,83" in reason097.reply(task,[])
    assert "divmod" in reason097.reply("Agora em Python",[task,"Me explica a conta"])
    assert "def compra" not in (reason097.reply("Agora em Python",[task,"Mudar de assunto"]) or "")
    assert "51,00" in reason097.reply("Comprei 5 sensores a 12 reais cada com 15% de desconto e frete grátis",[])

def test_scenario():
    task = "Comprei 3 livros de 10, desconto de 10%, frete de 5"
    question = "E se o frete for 8 reais?"
    assert "35,00" in reason097.reply(question,[task])
    assert "frete=800" in reason097.reply("Agora em Python",[task,question])
    assert "20,00" in reason097.reply("E se o desconto fosse 50%?",[task])
    assert "frete=500" in reason097.reply("Crie uma função em Python: "+task,[])
    assert "32,00" in reason097.reply(task,[])
