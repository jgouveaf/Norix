"""Experimento controlado de previsão de len em Python, sem executar entradas."""
import json
import random
import sys
from pathlib import Path

ROOT = Path("outputs/lab09")


def cases(seed, count):
    rng = random.Random(seed)
    seen = set()
    for _ in range(count):
        for size in range(1, 10):
            while True:
                text = "".join(rng.choices("abcdefghijklmnopqrstuvwxyz", k=size))
                if text not in seen:
                    seen.add(text)
                    break
            yield {"user": f"Quanto vale len('{text}')?", "assistant": str(len(text))}


def prepare():
    rows = list(cases(2026, 22))
    ROOT.mkdir(parents=True, exist_ok=False)
    corpus = Path("data/sample_corpus.txt").read_text(encoding="utf8")
    # Cobertura de caracteres sem incluir os pares de avaliação.
    docs = [f"Exemplo {i}. Python usa len('abc') para medir uma string. Quanto vale a medida? P: pergunta\nR: resposta. Dígitos 0123456789. Letras abcdefghijklmnopqrstuvwxyz." for i in range(6)]
    (ROOT / "base.txt").write_text(corpus + "\n\n" + "\n\n".join(docs), encoding="utf8")
    for name, data in [("ajuste", rows[:162]), ("prova", rows[162:])]:
        (ROOT / f"{name}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in data), encoding="utf8")


def compare():
    import torch
    from src.chat import Generator
    torch.set_num_threads(2)
    models = [Generator.load(ROOT / name / "best") for name in ("base", "sft")]
    scores = [0, 0]
    shifted = 0
    rows = []
    for line in (ROOT / "prova.jsonl").read_text(encoding="utf8").splitlines():
        item = json.loads(line)
        prefix = "P: " + item["user"] + "\nR: "
        values = [m.complete(prefix, 1, top_k=1, seed=2026) for m in models]
        for i, value in enumerate(values):
            scores[i] += int(value == item["assistant"])
        other = prefix.replace("Quanto vale", "Qual o valor de")
        prediction = models[1].complete(other, 1, top_k=1, seed=2026)
        shifted += int(prediction == item["assistant"])
        rows.append(dict(item, base=values[0], sft=values[1], reformulada=prediction))
    (ROOT / "comparacao.json").write_text(json.dumps(rows, indent=2), encoding="utf8")
    print("Acertos base e ajuste", scores, "reformulada", shifted, "total", len(rows))


if __name__ == "__main__":
    {"prepare": prepare, "compare": compare}[sys.argv[1]]()
