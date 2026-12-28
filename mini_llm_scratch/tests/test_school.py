from src.lab093 import rows, extra
from src.school import solve, features, REFUSAL, available, answer
import pytest


def test_separate():
    parts = [list(rows(i)) for i in range(3)] + [list(extra())]
    keys = [q.casefold() for part in parts for _,q,_ in part]
    assert len(keys) == len(set(keys))
    assert list(map(len,parts)) == [584,50,200,40]
    assert features("2 + 4") == features("123 + 99")


def test_solve():
    for part in (rows(0), rows(1), rows(2), extra()):
        for label, q, expected in part:
            assert (solve(label,q) or REFUSAL) == expected, q


def test_bounds():
    for label, text in [("index","[3,4][2]"),("length","len(open('file'))"),
                        ("upper","__import__('os').upper()"), ("add","1+2+3"),
                        ("multiply","2**3"), ("divide","4 / 0"), ("add","3.5 + 2"),
                        ("divide","1 / 2"), ("plural","plural de pão")]:
        assert solve(label,text) is None


@pytest.mark.skipif(not available(), reason="Treine o laboratório 0.9.3")
def test_local():
    for text in ["Qual o plural de livro?", "Ana estudou na escola às 9h. Onde foi?", "18 + 7", "len('casa')"]:
        assert answer(text) != REFUSAL
    assert answer("len(open('arquivo'))") == REFUSAL
