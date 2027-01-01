"""Cria comparação reproduzível das duas versões, sem juiz externo."""
import json
from pathlib import Path
from collections import Counter
base=Path(__file__).resolve().parent
old,new=[json.loads((base/f"v170-offline-1.{v}.json").read_text("utf8")) for v in (6,7)]
assert len(old)==len(new)==124
raw=json.loads((base/"raw170.json").read_text("utf8"))
assert [r["prompt"] for r in raw]==[r["turns"][0] for r in new[100:]]
assert all(a["turns"]==b["turns"] and a["criterion"]==b["criterion"] for a,b in zip(old,new))
report=["# Norix 1.7 × 1.6 — português local","",
        "As duas versões responderam ao mesmo conjunto por HTTP local com o Qwen desativado e sua função de geração bloqueada. Completos conta diálogos respondidos até o fim, independentemente de qualidade. Uma recusa interrompe o diálogo. Os primeiros 100 casos são conhecidos. Os 24 seguintes foram escritos antes do treino, com formatos visíveis no desenvolvimento e entradas exatas excluídas. Os últimos seis pedem cautela. Neles uma recusa pode ser correta.",
        "","|Grupo|Casos|1.6 completos|1.7 completos|","|---|---:|---:|---:|"]
for group,n in Counter(r["group"] for r in new[:100]).items():
    counts=[sum(r["complete"] for r in rows[:100] if r["group"]==group) for rows in (old,new)]
    report.append(f"|{group}|{n}|{counts[0]}|{counts[1]}|")
print("\n".join(report[-9:]))
report+=["","## Revisão manual",
"Nos 100 casos, 40 → 43 respostas adequadas. Os ganhos foram 1, 13 e 14. As 40 conversas já completas preservaram todas as respostas. A primeira execução da 1.7 (v170-initial.json) já completava 43, mas errou o caso 1 e também o extra 104 ao acrescentar uma expressão temporal incoerente. O tratamento de emoções sem data foi corrigido e o conjunto repetido. Esses dois resultados finais são testes de regressão.",
"",
"Nas 18 reformulações positivas, conferi intenção, nomes, emoção, data e local sem aceitar entidades inventadas. Só os pesos, sem filtro, acertaram 4/18 na 1.6 (101, 103, 109, 117) e 15/18 na 1.7 (erros 104, 106 e 111). A nova rede repetiu 12 respostas corretas do treino e produziu três corretas inéditas. No app a cobertura útil foi de 0 para 16/18. O filtro recusou a troca de preocupação por insegurança e a invenção de um mercado. Ambas as versões recusaram os seis controles 119–124. As recusas não contam como acertos de conversa.",
"",
"Teste sintético adicional com 2.367 entradas e 231 respostas distintas reservadas. O alvo textual segue o estilo da 1.7. A rede nova coincidiu literalmente em 2.367 e a anterior em 346. A igualdade literal penaliza paráfrases válidas. Há moldes em comum com o treino e este teste não mede fluência livre. A revisão manual não foi cega.",
"","A origem pt-neural-170 identifica a rede nova. pt-neural identifica a rede de português da 1.6. As demais origens incluem regras, cálculo e outros modelos locais. Nos casos 101–124, as colunas brutas mostram cada Transformer isolado, inclusive quando o app recusou a saída. Respostas coincidentes com o treino são marcadas na última coluna.",
         "","|Caso e critério|App 1.6|App 1.7|Rede 1.6|Rede 1.7|","|---|---|---|---|---|"]
for i,(a,b) in enumerate(zip(old,new)):
    cells=[str(i+1)+". "+" → ".join(a["turns"])+"<br>"+a["criterion"]]
    for r in (a,b):
        cells.append(r["trace"][-1]["origin"]+" · "+r["trace"][-1]["answer"] if r["complete"] else "Fora do escopo")
    if i>=100:
        item=raw[i-100]
        cells.extend([item["old"],item["new"]+(" (vista)" if item["seen"] else "")])
    else:
        cells.extend(["",""])
    report.append("|"+"|".join(c.replace("|","&#124;").replace("\n","<br>") for c in cells)+"|")
    if a["trace"]!=b["trace"] or i>=100:
        print(i+1,cells[2])
(base.parent/"AVALIACAO-1.7.md").write_text("\n".join(report)+"\n","utf8")
