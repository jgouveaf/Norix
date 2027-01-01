"""Notas manuais da rodada inicial. Use outros julgamentos para novas rodadas."""
from collections import Counter
from pathlib import Path
import json
import statistics

base=Path(__file__).resolve().parent
errors=[{12,13,17,19,25,26,27,28,29,30,40,57,61,62,65,66,67,68,69},
        {12,17,19,40,57,59,61,62,63,65,66,67,68,69}]
runs=[]
for version,failed in zip(("1.4","1.5"),errors):
    rows=[json.loads(x) for x in (base/f"v150-nexus-{version}-100.jsonl").read_text("utf8").splitlines()]
    offline=json.loads((base/f"offline-{version}.json").read_text("utf8"))
    assert len(rows)==len(offline)==100
    for i,(r,o) in enumerate(zip(rows,offline),1):
        assert i==r["id"]==o["id"]
        r["ok"]=i not in failed
        r["local"]=o["complete"]
        if r["local"]:
            assert all(x["answer"]==y["answer"] for x,y in zip(o["trace"],r["trace"],strict=True))
    runs.append(rows)
    turns=[t for r in rows for t in r["trace"]]
    print(version,Counter(t["origin"] for t in turns),statistics.median(t["ms"] for t in turns))
report=["# Norix 1.5 e 1.4 — avaliação de desenvolvimento",
"","Última resposta de cada conversa julgada manualmente pelo critério indicado. Local exige todos os turnos na rodada sem Qwen. Os formatos foram conhecidos durante o desenvolvimento. IDs 26–30, 41–45, 51–55 e 86–90 usam valores aleatórios separados antes do treino. As versões eram visíveis na revisão. Uma passagem por versão, sem semente fixa para Qwen. A variação nas tarefas abertas pode ser aleatória. Os tempos nos JSONL incluem a espera do motor local com outras tarefas simultâneas.",
"","|Grupo|1.4 acertos|1.5 acertos|1.4 locais|1.5 locais|","|---|---:|---:|---:|---:|"]
for group in [*dict.fromkeys(r["group"] for r in rows),"Total"]:
    numbers=[sum(r[k] for r in run if group in ("Total",r["group"])) for k in ("ok","local") for run in runs]
    report.append("|"+group+"|"+"|".join(map(str,numbers))+"|")
print("\n".join(report[-10:]))
report+=["","verified indica texto neural conferido por algoritmo. logic indica correção por algoritmo. native reúne os recursos locais anteriores, incluindo regras e classificadores. qwen indica uso do modelo aberto.",
"","|Pedido e critério|1.4|1.5|","|---|---|---|"]
def cell(text):
    return text.replace("|","&#124;").replace("\n","<br>")
for a,b in zip(*runs):
    assert a["turns"]==b["turns"] and a["criterion"]==b["criterion"]
    cells=[str(a["id"])+". "+cell(" → ".join(a["turns"]))+"<br>**"+cell(a["criterion"])+"**"]
    for r in (a,b):
        t=r["trace"][-1]
        cells.append(("✓" if r["ok"] else "✗")+" "+t["origin"]+"<br>"+cell(t["answer"]))
    report.append("|"+"|".join(cells)+"|")
(base.parent/"AVALIACAO-1.5.md").write_text("\n".join(report)+"\n","utf8")
