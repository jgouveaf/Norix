"""BPE byte a byte e classificador de intenções, treinados localmente."""
import hashlib
import json
import random
import re
import sys
import time
from pathlib import Path
from functools import lru_cache
import torch
from torch import nn
from tokenizers import Tokenizer, models, trainers, pre_tokenizers, decoders
from .corpus170 import clean, items, places, topics, events, names

BASE=Path(__file__).resolve().parents[1]
ROOT=BASE/"outputs/lab180"
SOCIAL={
    "listen":"me escuta|queria desabafar|só queria falar um pouco|sem conselho quero falar|preciso desabafar|pode me ouvir sem dar dicas|só quero desabafar sem conselhos|quero falar sem opinião",
    "rest":"to exausto|tô cansado demais|vou descansar um pouco|preciso parar pra descansar|vou dar uma pausa|to quebrado de cansaço",
    "bye":"vou dormir|partiu cama|falou fui|até mais tarde|tô saindo|to indo dormir|que sono boa noite|fui dormir",
    "win":"passei na prova|consegui a vaga|ganhei o concurso|fui aprovado no vestibular|passei na faculdade|consegui passar no exame|ganhei uma competição",
    "thanks":"obrigado pela força|obg mesmo|valeu demais|brigadão pela ajuda|muito obrigada|vlw pela dica|obrigado por tudo|valeu de verdade",
    "miss":"saudade dos amigos|tô sentindo falta da turma|bateu saudade|que saudade da minha família|saudade demais do pessoal",
    "hello":"e aí beleza|eae suave|oi tudo bem|fala beleza|eai tudo tranquilo|oi bom dia|tudo sussa|tudo certo aí",
    "explain":"não entendi a conta|n saquei|to boiando|não compreendi nada|não entendi isso|explica de novo|não peguei a explicação",
    "other":"traduza essa frase|não quero convite|conserte meu código|meu colega foi aprovado|não passei|se eu perder|perdi a prova|tô feliz|meu amigo está triste|qual o resultado|o que significa saudade|hora de trabalhar"
}
LABELS=tuple(SOCIAL)+("lost","emotion","invite","gratitude")


def reserved():
    folder=BASE.parent/"nexusai-web/scripts"
    return {clean(t) for file in ("cases150.txt","transfer170.txt","informal180.txt")
            for line in (folder/file).read_text("utf8").splitlines()
            for t in line.split("|")[0].split(">")}


def corpus():
    raw=(BASE/"outputs/pg54829.txt").read_bytes()
    book=re.split(r"(?m)^\*\*\* (?:START|END) OF THE PROJECT GUTENBERG.*$",raw.decode("utf-8-sig"))[1]
    excluded=reserved()
    natural=list(dict.fromkeys(" ".join(p.split()) for p in re.split(r"\n\s*\n",book) if len(p.strip())>=45 and clean(p) not in excluded))
    rng=random.Random(180)
    rng.shuffle(natural)
    return natural,hashlib.sha256(raw).hexdigest()


def examples():
    rng=random.Random(180)
    excluded=reserved()
    rows={}
    def add(q,k):
        q=clean(q)
        if q not in excluded:
            rows[q]=k
    for k,phrases in SOCIAL.items():
        for q in phrases.split("|"):
            for prefix in ("","mano ","poxa ","pô ","cara ","olha ","ei ","véi "):
                for suffix in (""," aí"," msm"," viu"," hj"," de vdd"):
                    add(prefix+q+suffix,k)
    for _ in range(1800):
        prefix=rng.choice(["","mano ","pô ","véi ","cara ","ei ","por favor "])
        end=rng.choice([""," pfv"," aí"," pfvr"," blz"," dms"])
        item=rng.choice(items+["o telefone","o fone","o celular","o caderno"])
        place=rng.choice(places+["no busão","na facul","no trampo","na firma",""])
        def phrase(words):
            return rng.choice(words.split("|"))
        add(prefix+phrase("perdi|n acho|sumiu|cadê|esqueci|tô procurando|larguei|onde botei|não encontro")+" "+item+" "+place+end,"lost")
        mood=phrase("nervoso|preocupada|pilhado|com ansiedade|inseguro|ansiosa|com frio na barriga|preocupado")
        add(prefix+phrase("tô|to|fiquei|estou|tava")+" "+mood+" "+phrase("com a|pra|c a|por causa da")+" "+rng.choice(list(topics))+end,"emotion")
        add(prefix+phrase("chama|bora chamar|convida|faz um convite pra|escreve um convitinho pro|queria convidar")+" "+rng.choice(names)+" pra "+rng.choice(events)+" de "+phrase("sexta|sábado|hoje|amanhã|segunda")+end,"invite")
        add(prefix+phrase("agradece|como agradecer|quero agradecer|escreve um agradecimento|me ajuda a agradecer")+" pelo "+phrase("presente|livro|café|convite|bolo|carinho|apoio|cartão|favor")+end,"gratitude")
    data=sorted(rows.items())
    rng.shuffle(data)
    return data


def model(n):
    return nn.Sequential(nn.EmbeddingBag(n,48,padding_idx=0),nn.Linear(48,len(LABELS)))


def pack(tok,rows):
    x=[torch.tensor(tok.encode(q).ids[:48]) for q,_ in rows]
    return nn.utils.rnn.pad_sequence(x,batch_first=True),torch.tensor([LABELS.index(k) for _,k in rows])


def train(epochs):
    torch.set_num_threads(2)
    torch.manual_seed(180)
    start=time.perf_counter()
    natural,digest=corpus()
    rows=examples()
    val,trainset=rows[:800],rows[800:]
    tok=Tokenizer(models.BPE())
    tok.pre_tokenizer=pre_tokenizers.ByteLevel(add_prefix_space=False)
    tok.decoder=decoders.ByteLevel()
    tok.train_from_iterator(natural+[q for q,_ in trainset],trainers.BpeTrainer(
        vocab_size=2400,min_frequency=2,initial_alphabet=pre_tokenizers.ByteLevel.alphabet(),
        special_tokens=["[PAD]"],show_progress=False))
    x,y=pack(tok,trainset)
    vx,vy=pack(tok,val)
    net=model(tok.get_vocab_size())
    opt=torch.optim.AdamW(net.parameters(),lr=.025)
    print(len(natural),sum(map(len,natural)),len(trainset),len(val),tok.get_vocab_size(),flush=True)
    if epochs>1:
        ROOT.mkdir(exist_ok=False)
        tok.save(str(ROOT/"bpe.json"))
    best=float("inf")
    for epoch in range(epochs):
        for idx in torch.randperm(len(x)).split(128):
            loss=nn.functional.cross_entropy(net(x[idx]),y[idx])
            opt.zero_grad()
            loss.backward()
            opt.step()
        with torch.no_grad():
            v=nn.functional.cross_entropy(net(vx),vy).item()
            score=int((net(vx).argmax(1)==vy).sum())
        if v<best and epochs>1:
            best=v
            torch.save(net.state_dict(),ROOT/"best.pt")
            (ROOT/"training.json").write_text(json.dumps(dict(sha256=digest,paragraphs=len(natural),chars=sum(map(len,natural)),train=len(x),validation=len(vx),epoch=epoch+1,loss=v,correct=score,labels=LABELS),indent=2))
        print(epoch+1,round(v,5),score,round(time.perf_counter()-start,2),flush=True)


@lru_cache(maxsize=1)
def load():
    tok=Tokenizer.from_file(str(ROOT/"bpe.json"))
    net=model(tok.get_vocab_size())
    net.load_state_dict(torch.load(ROOT/"best.pt",weights_only=True,map_location="cpu"))
    return tok,net.eval()


@torch.inference_mode()
def classify(q):
    tok,net=load()
    ids=tok.encode(clean(q)).ids
    if not 1<=len(ids)<=48:
        return "other",0.
    probs=net(torch.tensor([ids])).softmax(1)[0]
    return LABELS[int(probs.argmax())],float(probs.max())


if __name__=="__main__":
    train(int(sys.argv[1]))
