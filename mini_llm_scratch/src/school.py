"""Nexus Escola. Classificação neural local e operações limitadas, sem eval."""
import ast
import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path

import torch
from torch import nn

ROOT = Path(__file__).resolve().parents[1] / "outputs/lab093b"
LABELS = ("plural", "singular", "who", "where", "when", "add", "subtract",
          "multiply", "divide", "length", "index", "upper", "unknown")
GROUP = ("Português",)*2 + ("Interpretação",)*3 + ("Matemática",)*4 + ("Python",)*3 + ("Fora do escopo",)
REFUSAL = "Não consegui resolver com segurança. Experimente uma das perguntas de exemplo."


def features(text):
    text = unicodedata.normalize("NFD", text.casefold())
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = re.sub(r"""(['"]).*?\1""", " valor ", text)
    # Mantenha o sinal e a presença dos números, sem usar seus valores.
    text = re.sub(r"\d+", " numero ", text)
    words = re.findall(r"[a-z]+|[+*/\[\]-]", text)
    result = []
    for word in words:
        result.extend([word] * (10 if word in "+-*/" else 2))
        padded = "^" + word + "$"
        result += ["#" + padded[i:i+3] for i in range(len(padded)-2)]
    return result


class Intent(nn.Module):
    def __init__(self, size):
        super().__init__()
        self.embed = nn.EmbeddingBag(size, 32, mode="mean", padding_idx=0)
        self.head = nn.Linear(32, len(LABELS))

    def forward(self, ids):
        return self.head(self.embed(ids))


def encode(text, vocab):
    return [vocab.get(token, 0) for token in features(text)] or [0]


@lru_cache(maxsize=1)
def load():
    vocab = json.loads((ROOT / "vocab.json").read_text(encoding="utf8"))
    net = Intent(len(vocab)+1)
    net.load_state_dict(torch.load(ROOT / "best.pt", weights_only=True, map_location="cpu"))
    return net.eval(), vocab


def available():
    return all((ROOT / f).is_file() for f in ("best.pt", "vocab.json"))


@torch.inference_mode()
def predict(text):
    net, vocab = load()
    scores = net(torch.tensor([encode(text, vocab)])).softmax(-1)[0]
    return LABELS[int(scores.argmax())], float(scores.max())


def solve(label, text):
    if label in ("plural", "singular"):
        # Subconjunto explícito para evitar inventar flexões irregulares.
        words = "gato casa livro carro mesa cadeira copo escola bola porta menino menina sapato amigo flor janela cachorro rato pato banana caneta estrela ponte barco rua caderno moeda fruta chave loja".split()
        pairs = {w: w + ("es" if w.endswith("r") else "s") for w in words}
        if label == "singular":
            pairs = {v:k for k,v in pairs.items()}
        hits = [pairs[w] for w in re.findall(r"\w+", text.lower()) if w in pairs]
        return hits[0] if len(hits) == 1 else None
    if label in ("who", "where", "when"):
        # Uma frase factual e uma pergunta. Aceita sujeito simples, lugar e horário.
        match = re.fullmatch(r"([A-ZÀ-Ú][a-zá-ú]+) (?:foi|chegou|voltou|correu|estudou|trabalhou|ficou|brincou) (?:ao|à|na|no|em|para a|para o) ([\wÀ-ú ]+?) às (\d{1,2}h)\.\s*[^.?!]+\??", text)
        if match and int(match[3][:-1]) < 24:
            return match[{"who":1, "where":2, "when":3}[label]]
    if label in ("add", "subtract", "multiply", "divide"):
        if re.search(r"[.,]\d|[=^%()]|(?:^|[^\d\s])\s*-\s*\d", text):
            return None
        if not re.fullmatch(r"[\w À-ú]*?\b\d{1,6}\s*(?:[+*/-]|e|mais|menos|vezes|por|dividido por)\s*\d{1,6}\s*\??", text, re.I):
            return None
        if re.search(r"\b(não|nunca|sem|resto|negativo|metade|dobro|quadrado|raiz|potência)\b", text, re.I):
            return None
        nums = re.findall(r"\d+", text)
        if len(nums) != 2 or any(len(n)>6 for n in nums):
            return None
        a,b = map(int, nums)
        operators = re.findall(r"[+*/-]", text)
        if operators and operators != [{"add":"+","subtract":"-","multiply":"*","divide":"/"}[label]]:
            return None
        if label == "divide":
            return str(a//b) if b and a % b == 0 else None
        return str({"add":a+b, "subtract":a-b, "multiply":a*b}[label])
    if label in ("length", "index", "upper"):
        # Só literais planos. Nenhum comando do usuário é executado.
        literal = r"""(?:'[^'\\\n]{0,80}'|"[^"\\\n]{0,80}"|\[[\d, ]{0,80}\])"""
        expr = {"length":rf"len\(\s*({literal})\s*\)", "index":rf"({literal})\[(\d{{1,2}})\]",
                "upper":rf"({literal})\.upper\(\)"}[label]
        match = re.fullmatch(r"[\w :À-ú]*?" + expr + r"\s*\??", text)
        if not match:
            return None
        try:
            value = ast.literal_eval(match[1])
            if label == "length":
                return str(len(value))
            if label == "index":
                return str(value[int(match[2])])
            if isinstance(value, str):
                return value.upper() or None
        except (ValueError, SyntaxError, IndexError):
            return None


def answer(text):
    text = text.strip()
    if not text or len(text)>240 or "\n" in text:
        return REFUSAL
    label, confidence = predict(text)
    return (solve(label, text) if confidence >= .65 else None) or REFUSAL
