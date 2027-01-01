"""Revisão humana da primeira execução. Não reutilizar notas em novos testes."""
import json
from pathlib import Path

root=Path(__file__).resolve().parent
failures=[
    {1,2,3,6,7,8,9,10,11,17,19,20,24,27,34,35,62,68,74,84,88,91,93,95},
    {1,2,3,6,8,9,10,11,14,17,19,20,24,27,74,91,93}
]
lines=["# Norix 1.4 × 1.3 — primeira rodada", "",
"Revisão manual com versões visíveis. Cada caso vale um ponto pelo atendimento do pedido final conforme o critério, sem pontuação parcial. Falhas gramaticais que inviabilizam usar a mensagem contam como erro. Na criatividade exigimos o tema e as restrições. Repetição da mesma palavra não conta como rima. Em programação aceitamos o literal ou a variável e consideramos a linha de código. Os turnos anteriores servem de contexto. A coluna local exige todos os turnos sem Qwen.", "",
"Os casos foram escritos antes das mudanças, mas estavam visíveis durante o desenvolvimento. É um conjunto de desenvolvimento, sem garantia de generalização. Uma execução por versão, temperatura 0,25, até 512 tokens, sem semente fixa. Sem conta ou anexos. A nota inclui o Qwen quando acionado. O histórico bruto está nos JSONL. Depois da avaliação, a grafia de Médiana foi corrigida.", "",
"|Grupo|1.3 acertos|1.4 acertos|1.3 local|1.4 local|","|---|---:|---:|---:|---:|"]
runs=[]
for i,version in enumerate(("1.3","1.4")):
    rows=[json.loads(line) for line in (root/f"nexus-{version}-100.jsonl").read_text("utf8").splitlines()]
    assert [r["id"] for r in rows]==list(range(1,101))
    for row in rows:
        assert len(row["turns"])==len(row["trace"])
        row["ok"]=row["id"] not in failures[i]
        row["local"]=all(t["origin"]=="native" for t in row["trace"])
    runs.append(rows)
    trace=[t for row in rows for t in row["trace"]]
    print(version,len(trace),sum(t["origin"]=="native" for t in trace),sum(r["ok"] and r["local"] for r in rows))
for group in [*dict.fromkeys(r["group"] for r in rows), "Total"]:
    counts=[sum(r[k] for r in run if group in ("Total",r["group"])) for k in ("ok","local") for run in runs]
    lines.append("|"+group+"|"+"|".join(map(str,counts))+"|")
print("\n".join(lines[-6:]))
lines+=["","## Respostas finais","", "|Caso e critério|1.3|1.4|","|---|---|---|"]
def clean(t):
    return t.replace("|",r"\|").replace("\n","<br>")
for a,b in zip(*runs):
    assert a["turns"]==b["turns"] and a["criterion"]==b["criterion"]
    cells=[str(a["id"])+". "+clean(" → ".join(a["turns"]))+"<br>**"+clean(a["criterion"])+"**"]
    for row in (a,b):
        last=row["trace"][-1]
        cells.append(("✓" if row["ok"] else "✗")+" "+last["origin"]+"<br>"+clean(last["answer"]))
    lines.append("|"+"|".join(cells)+"|")
(root.parent/"AVALIACAO-1.4.md").write_text("\n".join(lines)+"\n","utf8")
