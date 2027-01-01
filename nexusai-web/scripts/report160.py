from pathlib import Path
import json
from collections import Counter

root=Path(__file__).resolve().parent
old,new=[json.loads((root/f"v160-offline-1.{v}.json").read_text("utf8")) for v in (5,6)]
assert len(old)==len(new)==100
report=["# Norix 1.6 × 1.5 com Qwen bloqueado","",
        "Mesmos pedidos, critérios e ordem de cases150.txt. Cada diálogo começa vazio. A execução para na primeira recusa de cada diálogo. A contagem de completos mede cobertura. A revisão manual das respostas finais considerou as 35 da 1.5 e as 40 da 1.6 adequadas aos critérios. As versões estavam visíveis. Os casos eram conhecidos durante o desenvolvimento. Não comparar com a nota híbrida da 1.5.",
        "","|Grupo|Casos|1.5 completos|1.6 completos|","|---|---:|---:|---:|"]
for group,n in Counter(r["group"] for r in new).items():
    counts=[sum(r["complete"] for r in rows if r["group"]==group) for rows in (old,new)]
    report.append(f"|{group}|{n}|{counts[0]}|{counts[1]}|")
report+=["","Os cinco ganhos são turnos sociais. Todas as respostas adicionais também aparecem no treino. As 35 respostas finais anteriores permaneceram iguais. A 1.6 não completou os outros 60 casos.","",
         "O teste separado do Transformer, sem roteador, gerou a resposta esperada em 904 paráfrases de 183 situações reservadas. São 183 respostas distintas ausentes do treino, recombinando frases de estrutura conhecida. Em dez reformulações livres avaliadas manualmente, cinco respostas atenderam ao pedido. A exposição do modelo no app é restrita a formatos conhecidos.",
         "","pt-neural = Transformer de português. verified = rede anterior com conferência. logic = correção determinística. native = recursos locais anteriores.","",
         "|Pedido e critério|1.5|1.6|","|---|---|---|"]
for a,b in zip(old,new):
    assert a["turns"]==b["turns"]
    if a["complete"]:
        assert a["trace"]==b["trace"]
    cells=[str(a["id"])+". "+" → ".join(a["turns"])+"<br>"+a["criterion"]]
    for r in (a,b):
        cells.append(r["trace"][-1]["origin"]+" · "+r["trace"][-1]["answer"] if r["complete"] else "Fora do escopo")
    report.append("|"+"|".join(cells)+"|")
(root.parent/"AVALIACAO-1.6.md").write_text("\n".join(report)+"\n","utf8")
