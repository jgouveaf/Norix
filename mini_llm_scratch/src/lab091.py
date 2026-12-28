"""Ajuste local de len. Mesmas strings e checkpoint inicial do laboratório 0.9."""
import json
import random
import re
import sys
from pathlib import Path

from src.lab09 import ROOT as OLD, cases

ROOT = Path("outputs/lab091")
TRAIN = ("Quanto vale", "Calcule", "Avalie", "Resolva", "Calcule em python", "Diga o valor de",
         "Quanto dá", "Diga se sabe", "Mostre", "Em python", "Me diga", "Calcule agora")
TEST = ("Quanto vale", "Qual o valor de", "Quanto retorna", "O que resulta de", "Determine")


def dataset():
    rows = list(cases(2026, 22))
    rng = random.Random(901)
    for row in rows[:162]:
        row["user"] = row["user"].replace(TRAIN[0], rng.choice(TRAIN))
    return rows[:162], rows[162:]


def prepare():
    train, _ = dataset()
    ROOT.mkdir(parents=True, exist_ok=False)
    (ROOT / "ajuste.jsonl").write_text("".join(json.dumps(row) + "\n" for row in train), encoding="utf8")


def canonical(question):
    """Padroniza apenas consultas simples, sem avaliar a expressão."""
    match = re.fullmatch(
        r"(?:quanto (?:vale|retorna|dá)|qual o valor de|o que resulta de|determine|calcule|avalie)"
        r"\s+(len\('[a-z]{1,9}'\))\??", question.strip(), flags=re.ASCII | re.IGNORECASE)
    if not match or not match[1].islower():
        return None
    return f"Quanto vale {match[1]}?"


def compare():
    import torch
    from src.chat import Generator
    torch.set_num_threads(2)
    models = [Generator.load(folder / "sft/best") for folder in (OLD, ROOT)]
    _, test = dataset()
    results = []
    for wording in TEST:
        scores = [0, 0, 0]
        for row in test:
            question = row["user"].replace(TRAIN[0], wording)
            prompt = f"P: {question}\nR: "
            preds = [m.complete(prompt, 1, top_k=1, seed=2026) for m in models]
            normalized = canonical(question)
            preds.append(models[0].complete(f"P: {normalized}\nR: ", 1, top_k=1, seed=2026) if normalized else None)
            for i, value in enumerate(preds):
                scores[i] += int(value == row["assistant"])
            results.append(dict(question=question, expected=row["assistant"], old=preds[0], new=preds[1], normalized_old=preds[2]))
        print(wording, scores, "/", len(test))
    (ROOT / "comparacao.json").write_text(json.dumps(results, indent=2), encoding="utf8")


if __name__ == "__main__":
    {"prepare": prepare, "compare": compare}[sys.argv[1]]()
