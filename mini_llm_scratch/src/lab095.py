"""Aprende fragmentos de programa e frases para continuação contextual."""
import json
import sys
from .lab094 import train
from .dialogue import ROOT as OLD, write

ROOT = OLD.parent / "lab095"
# Cada função é um alvo independente. A composição é feita somente após decodificar.
BLOCKS = {
    "notas": """def analisar_notas(notas, corte=7):
    if not notas:
        raise ValueError("Lista vazia")
    if not 0 <= corte <= 10:
        raise ValueError("Corte inválido")
    if any(not 0 <= n <= 10 for n in notas):
        raise ValueError("Nota inválida")
    media = sum(notas) / len(notas)
    return media, media >= corte""",
    "palavras": r"""def contar_palavras(texto):
    import re
    totais = {}
    for palavra in re.findall(r"[^\W\d_]+", texto.casefold()):
        totais[palavra] = totais.get(palavra, 0) + 1
    return totais""",
    "gastos": """def total_por_categoria(gastos):
    totais = {}
    for categoria, centavos in gastos:
        if type(centavos) is not int or centavos < 0:
            raise ValueError("Valor inválido")
        totais[categoria] = totais.get(categoria, 0) + centavos
    return totais""",
    "ordenar": """def ordenar(totais):
    return sorted(totais.items(), key=lambda par: (-par[1], par[0]))""",
    "turma": """def avaliar_turma(turma, corte=7):
    resultado = {}
    for nome, notas in turma.items():
        resultado[nome] = analisar_notas(notas, corte)
    return resultado""",
    "teste notas": """def testar_notas():
    assert analisar_notas([6, 8]) == (7, True)
    assert analisar_notas([3, 5]) == (4, False)""",
    "teste palavras": """def testar_palavras():
    assert contar_palavras("Sol sol!") == {"sol": 2}
    assert contar_palavras("") == {}""",
    "teste gastos": """def testar_gastos():
    assert total_por_categoria([("a", 2), ("a", 3)]) == {"a": 5}
    assert total_por_categoria([]) == {}""",
}
PHRASES = {
    "saldo": "Do orçamento de R$ {total}, você usou R$ {usado}. Ainda restam R$ {livre}.",
    "excesso": "Os gastos somam R$ {usado}. Você ultrapassou o orçamento de R$ {total} em R$ {livre}.",
    "simular": "Com mais R$ {extra} de gasto, o total seria R$ {novo}.",
    "detalhar": "Estes são os gastos informados nesta conversa:",
    "projeto": "O projeto se chama {nome}.",
    "prazo": "O prazo de {nome} é {data}.",
}
TARGETS = {**BLOCKS, **PHRASES}


def rows(part):
    instructions = (
        ["", "gere ", "crie ", "faça ", "mostre ", "agora ", "quero ", "preciso de "],
        ["me dê "], ["por favor gere ", "pode mostrar "])
    for key, answer in TARGETS.items():
        for prefix in instructions[part]:
            yield key, prefix+key, answer


def evaluate():
    import torch
    torch.set_num_threads(2)
    results = []
    for key, q, expected in rows(2):
        output = write(q, ROOT, 240)
        results.append(dict(key=key, question=q, actual=output, correct=output==expected))
    (ROOT/"report.json").write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding="utf8")
    print("Exatos",sum(r["correct"] for r in results),"/",len(results))
    for key, target in TARGETS.items():
        result = write(key,ROOT,240)
        print(key,result==target,len(result))


if __name__ == "__main__":
    if sys.argv[1]=="train":
        train(rows,ROOT,905,80)
    elif sys.argv[1]=="evaluate":
        evaluate()
