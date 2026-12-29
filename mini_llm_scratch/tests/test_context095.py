import ast
import pytest
from src.lab095 import ROOT, rows, BLOCKS
from src.context095 import reply, Context

trained = pytest.mark.skipif(not (ROOT/"best.pt").exists(),reason="Treine lab095")


def test_split():
    prompts = [q for part in range(3) for _,q,_ in rows(part)]
    assert len(prompts)==len(set(prompts))==154


@trained
def test_budget():
    past = ["Tenho 300 reais","Gastei 10,30 em peças","Paguei 15,70 por peças"]
    assert "274,00" in reply("Quanto sobrou?",past)
    assert "ultrapassou" in reply("E se eu gastar mais 285?",past)
    past.extend(["E se eu gastar mais 285?", "Corrija peças para 8,40"])
    assert "291,60" in reply("Qual o saldo?",past)
    assert "291,60" not in reply("Qual o saldo?",[])
    assert "inicial" in reply("Qual o saldo?",past+["zera tudo"])
    assert "inicial" in reply("Qual o saldo?",past+["oi"]*16)
    assert reply("Tenho 3.000 reais",[]) is None


@trained
def test_project():
    past = ["Meu projeto se chama Rosa","O prazo é quinta","Tenho 20 reais","Renomeie o projeto para Lua"]
    assert "Lua" in reply("Qual o prazo?",past) and "quinta" in reply("Quando entrego?",past)
    assert reply("Quando entrego?",past+["Meu projeto se chama Céu"]) is None


@pytest.mark.parametrize("key,addon", [("notas","turma"),("palavras","ordenar"),("gastos","ordenar")])
@trained
def test_program(key,addon):
    generated = Context(program=key,extended=True,tests=True).code().split("~~~python\n")[1].split("\n~~~")[0]
    tree = ast.parse(generated)
    # Execute somente árvores idênticas às três funções puras auditadas neste projeto.
    expected = ast.parse("\n\n".join(BLOCKS[k] for k in [key,addon,"teste "+key]))
    assert ast.dump(tree)==ast.dump(expected)
    ns = {}
    exec(compile(tree,"<laboratório>","exec"),ns)
    ns["testar_"+key]()
    if key=="notas":
        assert ns["avaliar_turma"]({"Ana":[3,9],"Lu":[9,9]},8)=={"Ana":(6,False),"Lu":(9,True)}
        for bad in ([],[-1],[11]):
            with pytest.raises(ValueError):
                ns["analisar_notas"](bad)
    else:
        assert ns["ordenar"]({"z":2,"b":2,"c":3})==[("c",3),("b",2),("z",2)]
        if key=="palavras":
            assert ns["contar_palavras"]("Ação, ação! 123") == {"ação":2}
        else:
            with pytest.raises(ValueError):
                ns["total_por_categoria"]([("café",-1)])


def test_unknown():
    assert reply("Crie um programa de notas em Java",[]) is None
    assert reply("Inclua testes",[]) is None
