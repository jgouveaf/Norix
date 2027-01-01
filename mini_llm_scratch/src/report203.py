"""Renderiza a comparação sem alterar os resultados."""
from pathlib import Path
import json

root = Path(__file__).resolve().parents[1]
out = root/"outputs/lab200-stage3"
runs = json.loads((out/"evaluation.json").read_text("utf8"))
cfg = json.loads((out/"config.json").read_text())
assert len(runs)==3 and all(len(r["results"])==373 for r in runs)
lines = [f"# Etapa 3 — diagnóstico dos pesos da Norix 2.0",
         "",f"Comparação direta com geração gulosa em CPU e limite de 32 tokens. Checkpoint selecionado no passo {cfg['best']} pela média das duas perdas de validação. O controle de 1.500 passos é a versão experimental com o mesmo número de atualizações do treino da 1.9. A 1.9 usa seu melhor checkpoint histórico.",
         "","|Grupo|Casos|1.9|1.500 passos|Etapa 3|","|---|---:|---:|---:|---:|"]
for lo,hi,label in [(0,173,"Histórico"),(173,373,"Reservado")]:
    groups = list(dict.fromkeys(s["group"] for s in runs[0]["results"][lo:hi]))
    for g in groups+[None]:
        batch = [[s for s in run["results"][lo:hi] if g is None or s["group"]==g] for run in runs]
        lines.append(f"|{g or label}|{len(batch[0])}|"+"|".join(str(sum(s["exact"] for s in part)) for part in batch)+"|")
    for metric,fn in [
        ("Primeiro nome correto",lambda p:sum(s["name"] for s in p)),
        ("Cópias integrais",lambda p:sum(s["copy"] for s in p)),
        ("Corretas ausentes do ajuste",lambda p:sum(s["exact"] and not s["copy"] for s in p)),
        ("Trigramas com sobreposição ≥80%",lambda p:sum((s["overlap"] or 0)>=.8 for s in p)),
        ("Sem três palavras",lambda p:sum(s["overlap"] is None for s in p)),
        ("Pares completos",lambda p:sum(a["exact"] and b["exact"] for a,b in zip(p[::2],p[1::2]) if a["group"]!="inédita"))]:
        lines.append(f"|{label} · {metric}|{(72 if lo==0 else 100) if metric=='Pares completos' else hi-lo}|"+"|".join(str(fn(p)) for p in batch)+"|")
lines.extend(["","Acerto exige a frase do gabarito ignorando caixa e pontuação. O primeiro nome é uma medida parcial. Cópias e trigramas são comparados às respostas do ajuste de cada versão. A sobreposição é a proporção de trigramas distintos presentes no treino. Saídas sem trigramas não contam como alta sobreposição. As 29 recombinações históricas não formam pares. Os casos são sintéticos e correlacionados. O texto do pedido fornece os nomes e objetos. As respostas podem combinar partes conhecidas. Não há medida de criatividade aberta.",
              "","|Caso|Grupo|Pergunta|Gabarito|1.9|1.500 passos|Etapa 3|","|---|---|---|---|---|---|---|"])
for i,parts in enumerate(zip(*(r["results"] for r in runs)),1):
    s = parts[0]
    assert all(p["q"]==s["q"] for p in parts)
    lines.append(f"|{i}|{s['group']}|{s['q']}|{s['target']}|"+"|".join(p["text"].replace("|","&#124;").replace("\n"," ") or "—" for p in parts)+"|")
(root/"RESULTADOS-203.md").write_text("\n".join(lines)+"\n","utf8")
