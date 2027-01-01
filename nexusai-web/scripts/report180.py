"""Relatório de revisão manual da rodada 1.8. Revalidar notas se mudar as respostas."""
import json
import re
import sys
from collections import Counter
from pathlib import Path
from tokenizers import Tokenizer

here=Path(__file__).resolve().parent
root=here.parents[1]/"mini_llm_scratch"
sys.path.insert(0,str(root.parent))
from mini_llm_scratch.src.corpus170 import clean


def read(p):
    return json.loads(p.read_text("utf8"))


old,new=[read(here/f"v180-offline-1.{v}.json") for v in (7,8)]
first=read(here/"v180-first.json")
assert len(old)==len(new)==len(first)==150
assert old[:100]==new[:100]
assert all(a["turns"]==b["turns"]==c["turns"] for a,b,c in zip(old,new,first))
vocab=read(root/"outputs/lab170/config.json")["vocab"]
tok=Tokenizer.from_file(str(root/"outputs/lab180/bpe.json"))
bad={112:"Omitiu hoje",118:"Omitiu hoje",150:"Interpretou tradução como desabafo"}


def grade(r):
    if not r["complete"]:
        return "Sem resposta"
    i=r["id"]
    text=r["trace"][-1]["answer"]
    if i in bad and (i==150 or "hoje" not in text):
        return bad[i]
    return "Adequada"


report=["# Norix 1.8 × 1.7 — português informal",
"","Duas versões, mesmo servidor HTTP local de teste, Qwen desativado e chamada externa bloqueada por teste. Cada caso começa vazio. Uma recusa encerra o caso e não ganha ponto, mesmo nas perguntas ambíguas. Revisão manual com versões visíveis. Os 50 diálogos novos foram escritos antes do treino, com exclusão das entradas normalizadas do conjunto supervisionado. Os temas e as frases eram conhecidos durante a implementação. Esta é uma avaliação de desenvolvimento.",
"","A primeira rodada da 1.8 está em scripts/v180-first.json. Corrigimos o tratamento de hj e o encaminhamento de traduções após revisar as falhas. A rodada final mede também essas correções. Não houve novo treino.",
"","|Grupo|Casos|1.7 adequadas|1.8 inicial|1.8 final|","|---|---:|---:|---:|"]
for lo,hi in [(0,100),(100,150)]:
    def count(run,group=None):
        return sum(grade(r)=="Adequada" for r in run[lo:hi] if not group or r["group"]==group)
    for group,n in Counter(r["group"] for r in old[lo:hi]).items():
        report.append(f"|{group}|{n}|{count(old,group)}|{count(first,group)}|{count(new,group)}|")
    report.append(f"|**Subtotal**|{hi-lo}|{count(old)}|{count(first)}|{count(new)}|")
report+=["","## Cobertura de entrada",
"","A contagem antiga usa as palavras normalizadas do lab170. A nova testa reconstrução exata das mensagens com BPE byte a byte, antes da normalização do classificador. Tokens de palavras e subpalavras não têm o mesmo tamanho. Codificar uma frase sem perda não prova compreensão."]
for rows in (old[:100],old[100:]):
    qs=[q for row in rows for q in row["turns"]]
    words=[w for q in qs for w in re.findall(r"\w+|[^\w\s]",clean(q))]
    ids=[tok.encode(q).ids for q in qs]
    exact=sum(tok.decode(seq)==q for q,seq in zip(qs,ids))
    report.append(f"\n- {len(rows)} casos, {len(qs)} mensagens. O vocabulário anterior desconhecia {sum(w not in vocab for w in words)}/{len(words)} tokens. BPE recuperou {exact}/{len(qs)} mensagens. Maior entrada com {max(map(len,ids))} unidades.")
print("\n".join(report[6:]))
print(Counter(r["trace"][-1]["origin"] for r in new[100:] if r["complete"]))
report+=["","BPE-neural combina classificação, regras de normalização e geração pelas redes anteriores. BPE-guided usa uma frase guiada. Context recupera informações por regras. Pt-neural identifica as redes de português anteriores. As outras origens incluem lógica e especialistas locais.",
"","|Caso e critério|1.7|1.8 inicial|1.8 final|","|---|---|---|---|"]
for a,b,c in zip(old,first,new):
    cells=[str(a["id"])+". "+" → ".join(a["turns"])+"<br>"+a["criterion"]]
    for row in (a,b,c):
        if row["complete"]:
            event=row["trace"][-1]
            cells.append(grade(row)+" · "+event["origin"]+"<br>"+event["answer"])
        else:
            cells.append("Sem resposta")
    report.append("|"+"|".join(cell.replace("|","&#124;").replace("\n","<br>") for cell in cells)+"|")
(here.parent/"AVALIACAO-1.8.md").write_text("\n".join(report)+"\n","utf8")
