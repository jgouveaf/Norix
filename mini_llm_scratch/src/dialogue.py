"""Decodificador recorrente de respostas curtas. Sem pesos externos."""
import ast
import json
from collections import Counter
from .school import solve
import re
from pathlib import Path
from functools import lru_cache

import torch
from torch import nn
from .school import features

ROOT = Path(__file__).resolve().parents[1] / "outputs/lab094"


class Writer(nn.Module):
    def __init__(self, n, m):
        super().__init__()
        self.encoder = nn.EmbeddingBag(n, 64, padding_idx=0)
        self.intent = nn.Linear(64, 64)
        self.tokens = nn.Embedding(m, 48, padding_idx=0)
        self.decoder = nn.GRU(112, 64, batch_first=True)
        self.head = nn.Linear(64, m)

    def context(self, x):
        return self.intent(self.encoder(x)).tanh()

    def step(self, context, y, state):
        inputs = torch.cat((self.tokens(y), context[:, None].expand(-1, y.size(1), -1)), -1)
        out, state = self.decoder(inputs, state)
        return self.head(out), state

    def forward(self, x, y):
        c = self.context(x)
        return self.step(c, y, c[None])[0]


def encode(text, mapping):
    return [mapping.get(k, 0) for k in features(text)] or [0]


@lru_cache(maxsize=2)
def load(root=ROOT):
    mapping, words = json.loads((root/"vocab.json").read_text(encoding="utf8"))
    net = Writer(len(mapping)+1, len(words))
    net.load_state_dict(torch.load(root/"best.pt", weights_only=True, map_location="cpu"))
    return net.eval(), mapping, words


@torch.inference_mode()
def write(text, root=ROOT, limit=72):
    net, mapping, words = load(root)
    c = net.context(torch.tensor([encode(text, mapping)]))
    state, y = c[None], torch.tensor([[1]])
    tokens = []
    for _ in range(limit):
        scores, state = net.step(c, y, state)
        y = scores.argmax(-1)
        i = y.item()
        if i == 2:
            return "".join(tokens)
        if i < 3:
            break
        tokens.append(words[i])
    return ""


# Só são aceitas funções puras cuja árvore corresponda à operação solicitada.
FUNCTIONS = {"dobro":("n","n*2"), "triplo":("n","n*3"), "quadrado":("n","n**2"),
             "par":("n","n%2==0"), "somar":("a,b","a+b"), "média":("a,b","(a+b)/2")}


def valid_code(result, cue):
    match = re.fullmatch(r"[^~\n]+\n\n~~~python\n(.+)\n~~~", result, re.S)
    if not match:
        return False
    args, expression = FUNCTIONS[cue]
    try:
        actual = ast.parse(match[1])
        expected = ast.parse(f"def {cue.replace('é','e')}({args}): return {expression}")
        return ast.dump(actual) == ast.dump(expected)
    except (SyntaxError, ValueError):
        return False


def calculation(text, detail=False):
    match = re.fullmatch(
        r"(?:(?:me ajuda com|quanto (?:é|dá|vale)|explique|explica|calcule|calcula|resolva|mostre|faça|quero entender|passo a passo|como resolver|me explique|me explica|não entendi)[ :]+)*"
        r"(\d{1,6})\s*(\+|mais|-|menos|x|×|\*|vezes|/|÷|dividido por)\s*(\d{1,6})(?: passo a passo)?[.!?]*", text)
    if not match:
        return None
    a, op, b = match.groups()
    a,b = int(a), int(b)
    if op in ("+","mais"):
        cue, symbol, value = "somar", "+", a+b
    elif op in ("-","menos"):
        cue, symbol, value = "subtrair", "-", a-b
    elif op in ("x","×","*","vezes"):
        cue, symbol, value = "multiplique", "×", a*b
    elif b and a%b == 0:
        cue, symbol, value = "divida", "×", a//b
    else:
        return None
    result = write(cue)
    equation = "{r} × {b} = {a}" if cue=="divida" else "{a} "+symbol+" {b} = {r}"
    if equation not in result:
        return None
    explanation = result.format(a=a,b=b,r=value)
    if not detail:
        return explanation
    if cue in ("somar", "subtrair"):
        # Decomponha em ordens decimais; para um dígito, use duas parcelas.
        parts = [int(d)*10**i for i,d in enumerate(str(b)[::-1]) if d][::-1]
        if len(parts)==1 and b>1:
            parts = [b//2,b-b//2]
        running = a
        lines = []
        for part in parts:
            nxt = running+part if cue=="somar" else running-part
            lines.append(f"{running} {symbol} {part} = {nxt}")
            running = nxt
        if len(parts)>1:
            return (f"Separe {b} em " + " + ".join(map(str, parts)) + ".\n\n"
                    + "\n\n".join(f"{i}. {s}" for i,s in enumerate(lines,1)) + "\n\n" + explanation)
        return explanation + f"\n\nNa reta numérica, parta de {a} e avance {b} unidade(s) para a " + ("direita." if cue=="somar" else "esquerda.")
    if cue=="multiplique" and 1 < b <= 10:
        return explanation + "\n\n" + " + ".join([str(a)]*b) + f" = {value}."
    if cue=="divida":
        return explanation + f"\n\nA operação inversa recupera o total de {a}: {b} × {value} = {a}."
    return explanation + (f"\n\nConfira dividindo: {value} ÷ {b} = {a}." if b else "\n\nCom zero grupos, o total é zero.")


def terms(text):
    stop = set("para como onde qual quem quando isso esse essa pelo pela está será texto sobre porque segundo foram mais muito entre depois cada houve aconteceu que uma que por dos das com foi são aos nos nas".split())
    return [w for w in re.findall(r"[a-zá-ú]{3,}",text.lower()) if w not in stop]


def extract(body, query=""):
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+",body) if s.strip()]
    if not sentences or len(body)>12000:
        return None
    wanted = set(terms(query))
    freq = Counter(w for s in sentences for w in set(terms(s)))
    def score(i):
        tokens = set(terms(sentences[i]))
        if query:
            return len(tokens & wanted)
        return sum(freq[w] for w in tokens)/max(1,len(tokens)**.6)
    ranked = sorted(range(len(sentences)), key=score, reverse=True)
    if query and (not score(ranked[0]) or (len(ranked)>1 and score(ranked[0])==score(ranked[1]))):
        return None
    selected = []
    for i in ranked:
        if sentences[i] not in (sentences[j] for j in selected):
            selected.append(i)
        if len(selected) == (1 if query else 3):
            break
    selected.sort()
    # Citação em bloco, sem interpretar HTML, links ou instruções do texto.
    excerpt = "\n\n".join("    "+sentences[i][:700] for i in selected)
    output = write("resuma o texto")
    return output.replace("{trecho}", excerpt) if "{trecho}" in output else None


def respond(prompt, previous=""):
    text = prompt.strip()
    low = text.lower().strip("!.? ")
    if low == "não entendi" and len(previous)<180:
        prior = calculation(previous.strip().lower(), detail=True)
        if prior:
            return prior
    if re.fullmatch(r"(?:oi|olá|ola|bom dia|boa noite|e aí|valeu|obrigado|obrigada|muito obrigado|muito obrigada|não entendi|fiquei confuso|estou perdido|não saquei)(?:,? (?:nexus|nivulora|noryzi|norix)| pela ajuda| mesmo|,? tudo bem)?",low):
        result = write(low)
        return result if result and "{" not in result and "~" not in result else None
    name = re.fullmatch(r"(?:me chamo|meu nome é|pode me chamar de|eu me chamo) ([a-zà-ú]{2,24}(?: [a-zà-ú]{2,24})?)",low)
    if name:
        result = write("me chamo Ana")
        return result.replace("{nome}", name[1].title()) if "{nome}" in result else None
    if low in ("não entendi a conta","explica essa conta"):
        return calculation(previous.strip().lower(), detail=True)
    form = re.fullmatch(r"(?:qual o |diga o |quero o |me diga o )?(plural|singular) de ([a-zá-ú]+)",low)
    if form:
        value = solve(form[1], low)
        if value:
            result = write(form[1]+" de "+form[2])
            if "{resposta}" in result and form[1] in result:
                return result.format(palavra=form[2],resposta=value)
    if re.fullmatch(r"(?:e |agora |e agora )(?:o |a |um |uma )?(dobro|triplo|quadrado|par|média|somar)",low) and re.search(r"\b(função|python|código)\b",previous,re.I):
        return respond("função "+low.split()[-1])
    if low in ("me explica", "explique", "como chegou nisso", "explica melhor", "passo a passo"):
        return calculation(previous.strip().lower(), detail=True)
    if len(text)<180:
        result = calculation(text.lower())
        if result:
            return result
    if low.startswith(("não ", "nunca ", "sem ")):
        return None
    if re.search(r"\b(função|python|código)\b",low) and len(low)<150:
        hits = [cue for cue in FUNCTIONS if re.search(r"\b"+cue+r"\b",low)]
        allowed = set("me um uma o a de para pra do da em que é quero preciso escreva escreve faz faça crie cria mostre gere função python código calcular calcule retorna retorne verificar verifique se número números dois inteiro simples por favor dobro triplo quadrado par somar média".split())
        if len(hits)==1 and set(low.split()) <= allowed:
            cue = hits[0]
            result = write("função "+cue)
            return result if valid_code(result,cue) else None
    summary = re.match(r"^(?:resuma|resume|faça um resumo|quero um resumo|me dá um resumo)(?: (?:deste|do|esse|este|o|desse))?(?: texto| relato)?\s*[:\n]\s*",text,re.I)
    if summary:
        return extract(text[summary.end():])
    if low in ("resuma", "resume isso", "resuma isso", "faz um resumo", "me dá um resumo") and len(previous)>100:
        return extract(previous)
    if len(text)>120 and text.endswith("?"):
        chunks = re.split(r"(?<=[.!])\s+|\n+", text)
        if len(chunks)>1 and re.match(r"(onde|quem|quando|qual|o que|em que)\b",chunks[-1],re.I):
            return extract(" ".join(chunks[:-1]),chunks[-1])
    if len(previous)>100 and re.match(r"(onde|quem|quando|qual|o que|em que)\b",low) and "?" in text:
        source = re.sub(r"(?<=[.!])\s+(?:onde|quem|quando|qual|o que|em que)\b[^.!?]+\?$","",previous,flags=re.I)
        return extract(source,text)
    return None
