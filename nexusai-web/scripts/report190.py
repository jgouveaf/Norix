"""Relatório das rodadas revisadas. Não atribui qualidade a respostas desconhecidas."""
from pathlib import Path
import json, re, sys
web=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(web.parent),str(web)]
from mini_llm_scratch.src.lab190 import supervised, corpus, STORIES, VERSES
from native_engine.generative190 import parse

def norm(s):
    return " ".join(re.findall(r"\w+",s.casefold()))

def read(name):
    return json.loads((web/"scripts"/(name+".json")).read_text("utf8"))

old,first,new=map(read,["v190-offline-1.8","v190-first","v190-offline-1.9"])
assert len(old)==len(first)==len(new)==200
assert old[:150]==new[:150]==first[:150]
tr,_=supervised()
answers={norm(a) for _,a in tr}
book=norm(" ".join(corpus()[0][40:]))

def audit(rows):
    forms=set()
    seen={}
    for row in rows[150:]:
        if not row["complete"]:
            continue
        text=norm(row["trace"][0]["answer"])
        seen[row["id"]]=text in answers or text in book
        if row["id"]<=175:
            _,(a,b),_=parse(row["turns"][0])
            forms.add(re.sub(r"\b("+norm(a)+"|"+norm(b)+r")\b","@",text))
    return len(forms),seen

initial,_=audit(first)
final,seen=audit(new)
def entry(r):
    parts=[t["answer"] for t in r["trace"]]
    if not r["complete"]:
        parts.append("—")
    return " / ".join(parts).replace("|","&#124;").replace("\n","<br>")

report=f"""# Norix 1.9 e 1.8 em 200 casos locais

Mesmos pedidos via HTTP, com Qwen desativado e chamada externa bloqueada. Cada caso começa sem histórico. O traço indica recusa, inclusive após resposta parcial. A tabela mede conclusão. A revisão manual dos novos casos considerou presença dos dois temas e ação ou imagem poética, ou a relação pedida no gabarito. As 150 saídas anteriores permaneceram idênticas entre as versões.

|Grupo|1.8|1.9 inicial|1.9 final|
|---|---:|---:|---:|
"""
for lo,hi,name in [(0,100,"Base"),(100,150,"Informal"),(150,175,"Criatividade"),(175,200,"Compreensão"),(0,200,"Total")]:
    report+="|"+name+"|"+"|".join(f"{sum(r['complete'] for r in rows[lo:hi])}/{hi-lo}" for rows in (old,first,new))+"|\n"
report+=f"""
Na [primeira rodada](scripts/v190-first.json), a resposta 181 inverteu a ordem de chegada. Na final um verificador rejeita contradições e esse caso ficou sem resposta. A variação do primeiro token criativo passou de {initial} para {final} estruturas distintas ao substituir os dois temas por marcadores. Os pesos permaneceram iguais. Avaliação de desenvolvimento com versões visíveis e ajustes após observar o teste.

Das respostas criativas finais, {sum(not v for i,v in seen.items() if i<=175)} não foram encontradas literalmente no treino. Em compreensão foram {sum(not v for i,v in seen.items() if i>175)}. A comparação ignora caixa, pontuação e espaços e procura resposta completa no ajuste ou trecho no pré-treino. Há apenas {len(STORIES)} moldes narrativos e {len(VERSES)} poéticos no ajuste. Combinar temas reservados com frases conhecidas não comprova criatividade aberta. Regras reconhecem os pedidos e extraem entidades. Só os novos acertos vieram do Transformer com BPE.

|Nº|Pedido|Critério|1.8|1.9|Resposta 1.9 vista no treino novo?|
|---|---|---|---|---|---|
"""
for a,b in zip(old,new):
    i=b["id"]
    flag=("sim" if seen[i] else "não") if i in seen else "—"
    report+=f"|{i}|{' → '.join(b['turns'])}|{b['criterion']}|{entry(a)}|{entry(b)}|{flag}|\n"
(web/"AVALIACAO-1.9.md").write_text(report,"utf8")
print(initial,final,seen)
