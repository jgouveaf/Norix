"""Variação de enunciados após a divisão. Prova independente sem normalização."""
import json
import random
import re
from pathlib import Path
from src.lab091 import ROOT as PREVIOUS, TRAIN, TEST, dataset
from src.lab09 import ROOT as OLD

ROOT = Path("outputs/lab092")
FRESH = ("Descubra", "Diga o resultado de", "Qual seria", "Me mostre quanto vale")


def augment(rows, tokenizer, context):
    examples = []
    for inputs, targets in rows:
        positions = [i for i, token in enumerate(targets) if token != -100]
        if len(positions) != 1:
            raise ValueError("Esperado um único dígito.")
        prefix = tokenizer.decode(inputs[:positions[0] + 1])
        match = re.fullmatch(r"P: .+ (len\('[a-z]+'\)\?)\nR: ", prefix)
        if not match:
            raise ValueError("Use apenas os exemplos do laboratório 0.9.1.")
        label = targets[positions[0]]
        for wording in TRAIN:
            ids = tokenizer.encode(f"P: {wording} {match[1]}\nR: ")
            if len(ids) > context or 0 in ids:
                raise ValueError("Enunciado fora do vocabulário ou do contexto.")
            y = [-100] * context
            y[len(ids)-1] = label
            examples.append((ids + [0]*(context-len(ids)), y))
    return examples


def fresh():
    rng = random.Random(902)
    train, test = dataset()
    seen = {row["user"].split("'")[1] for row in train + test}
    for size in range(1, 10):
        for _ in range(4):
            while True:
                text = "".join(rng.choices("abcdefghijklmnopqrstuvwxyz", k=size))
                if text not in seen:
                    seen.add(text)
                    yield text
                    break


def compare():
    import torch
    from src.chat import Generator
    torch.set_num_threads(2)
    models = [Generator.load(folder / "sft/best") for folder in (OLD, PREVIOUS, ROOT)]
    _, test = dataset()
    rows = []
    for wording in TEST + FRESH:
        strings = list(fresh()) if wording in FRESH else [row["user"].split("'")[1] for row in test]
        scores = [0]*3
        for value in strings:
            prompt = f"P: {wording} len('{value}')?\nR: "
            if 0 in models[0].tokenizer.encode(prompt):
                raise ValueError(prompt)
            preds = [m.complete(prompt, 1, top_k=1, seed=2026) for m in models]
            for i, pred in enumerate(preds):
                scores[i] += int(pred == str(len(value)))
            rows.append(dict(prompt=prompt, expected=str(len(value)), predictions=preds))
        print(wording, scores, "/ 36")
    (ROOT / "comparacao.json").write_text(json.dumps(rows, indent=2), encoding="utf8")


if __name__ == "__main__":
    compare()
