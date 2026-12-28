from src.lab092 import FRESH, TEST, TRAIN, augment, dataset, fresh
from src.tokenizer import CharTokenizer


def test_no_reuse():
    train, test = dataset()
    previous = {row["user"].split("'")[1] for row in train + test}
    assert not previous.intersection(fresh())
    assert len(set(fresh())) == 36
    assert not set(FRESH).intersection(TRAIN + TEST)


def test_variants_preserve_target():
    prefix = "P: Calcule len('abc')?\nR: "
    tok = CharTokenizer(sorted(set(prefix + "".join(TRAIN) + "3")))
    x = tok.encode(prefix)
    y = [-100]*(len(x)-1) + tok.encode("3")
    rows = augment([(x, y)], tok, 48)
    assert len(rows) == 12
    for inputs, targets in rows:
        assert [t for t in targets if t != -100] == tok.encode("3")
        end = targets.index(tok.encode("3")[0]) + 1
        assert tok.decode(inputs[:end]).endswith("len('abc')?\nR: ")
        assert len(inputs) == len(targets) == 48
