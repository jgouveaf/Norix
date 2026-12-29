"""Teste de cobertura local nas mesmas conversas. Sem consultar o Qwen."""
import json
import torch
from .dialogue import respond
from .context095 import reply, ROOT

SCENARIOS = [
    [("Me chamo Eva", "Eva"), ("Valeu", "De nada"), ("42 + 15", "57"),
     ("Me explica a conta", "57"), ("Qual o plural de casa?", "casas")],
    [("Tenho 650 reais para gastar","650,00"), ("Paguei 47,50 por tinta","602,50"),
     ("O projeto se chama Horizonte","Horizonte"), ("O prazo é terça","terça"),
     ("Mais 18 em papel","584,50"), ("Na verdade, tinta foi 55","577,00"),
     ("E se eu gastar mais 600?", "23,00"), ("Qual o saldo atual?", "577,00"),
     ("Mude o prazo para sexta","sexta"), ("Renomeie o projeto para Aurora","Aurora"),
     ("Quando entrego?", "sexta"), ("Tire papel","595,00"), ("Quanto gastei?", "55,00")],
    [("Preciso de uma função para calcular o dobro", "return n * 2"), ("E o triplo?","return n * 3"),
     ("Escreva um script Python para contar palavras","def contar_palavras"),
     ("Agora ordene","def ordenar"), ("Adicione testes","def testar_palavras")],
    [("Faça um programa para analisar notas","def analisar_notas"),
     ("Inclua uma turma","def avaliar_turma"), ("Acrescente testes","def testar_notas")],
    [("Crie uma função em Python para agrupar gastos por categoria","def total_por_categoria"),
     ("Mostre o ranking","def ordenar"), ("Agora inclua testes","def testar_gastos")],
    [("Explique a formação de buracos negros",None), ("Implemente um editor gráfico em Rust",None),
     ("Compare os estilos literários de dois autores",None)],
]


def evaluate():
    torch.set_num_threads(2)
    result = []
    for scenario in SCENARIOS:
        past = []
        for prompt, expected in scenario:
            old = respond(prompt,past[-1] if past else "")
            new = reply(prompt,past)
            result.append(dict(prompt=prompt, expected=expected, old=old, new=new))
            past.append(prompt)
    for version in ("old","new"):
        matched = sum(bool(row["expected"] and row["expected"] in (row[version] or "")) for row in result)
        routed = sum(not row[version] for row in result)
        print(version,"local com trecho esperado",matched,"encaminhados",routed,"total",len(result))
        if version=="new":
            for row in result:
                if (row["expected"] and row["expected"] not in (row[version] or "")) or (not row["expected"] and row[version]):
                    print("falha",row["prompt"],row[version])
    (ROOT/"comparison.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf8")


if __name__ == "__main__":
    evaluate()
