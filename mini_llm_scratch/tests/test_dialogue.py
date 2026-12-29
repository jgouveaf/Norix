import ast
import pytest
from src.dialogue import ROOT, respond, valid_code, FUNCTIONS
from src.lab094 import rows

trained = pytest.mark.skipif(not (ROOT/"best.pt").exists(),reason="Treine lab094 primeiro")


def test_no_overlap():
    sets = [{q for _,q,_ in rows(part)} for part in range(3)]
    assert sum(map(len,sets)) == len(set.union(*sets))


@trained
def test_generated_functions():
    tests = {"dobro": ((11,),22), "triplo":((-3,),-9), "quadrado":((-5,),25),
             "par":((7,),False), "somar":((7,9),16), "média":((2,7),4.5)}
    for name in FUNCTIONS:
        output = respond("Preciso de uma função para calcular "+name)
        assert valid_code(output,name)
        # Apenas a AST exata da operação pura autorizada chega a este teste isolado.
        code = output.split("~~~python\n")[1].split("\n~~~")[0]
        tree = ast.parse(code)
        scope = {"__builtins__":{}}
        exec(compile(tree,"<teste>","exec"),scope)
        args, expected = tests[name]
        assert scope[tree.body[0].name](*args) == expected
    assert not valid_code(respond("função triplo"),"dobro")


@trained
def test_follow_up():
    assert "21 + 4 = 25" in respond("Não entendi", "18 + 7")
    assert "triplo(n)" in respond("E o triplo?", "quero uma função de dobro")
    assert respond("E o triplo?", "") is None
    assert "6 × 4 = 24" in respond("Explique 24 dividido por 4")
    assert "3 × 9 = 27" in respond("3 vezes 9")
    assert "12 - 15 = -3" in respond("12 menos 15")
    assert "Bia" in respond("Me chamo Bia")
    assert "livros" in respond("plural de livro")
    for prompt in ("3 / 0","2 + 4 * 3","não faça uma função de dobro","10.5 + 1","uma função para apagar dados"):
        assert respond(prompt) is None


@trained
def test_reading():
    story = ("O rio atravessa a cidade. "*260 + "Lara guardou o mapa na estante. " +
             "A feira começou cedo. "*150)
    assert "estante" in respond("Onde Lara guardou o mapa?",story)
    assert "estante" in respond(story+"Onde Lara guardou o mapa?")
    assert respond("Onde fica Marte?",story) is None
    summary = respond("Resuma: "+story)
    assert summary.count("O rio atravessa a cidade.")==1
    assert "guardou o mapa" in summary
