import json
import math
from functools import lru_cache
from pathlib import Path
from .language import features


@lru_cache(maxsize=2)
def weights(lab):
    path = Path(__file__).resolve().parents[1]/"outputs"/lab/"inference.json"
    return json.loads(path.read_text(encoding="utf8"))


def classify(text, lab):
    data = weights(lab)
    ids = [data["vocab"][w] for w in features(text) if w in data["vocab"]]
    scores = list(data["bias"])
    if ids:
        for k in range(len(scores)):
            scores[k] += sum(data["scores"][i][k] for i in ids) / len(ids)
    peak = max(scores)
    return data["labels"][scores.index(peak)], 1 / sum(math.exp(x - peak) for x in scores)
