from src.lab091 import dataset, TRAIN, TEST


def test_split_091():
    train, test = dataset()
    assert (train, test) == dataset()
    assert len(train) == 162 and len(test) == 36
    assert not set(TRAIN).intersection(TEST[1:])
    strings = [r["user"].split("'")[1] for r in train + test]
    assert len(set(strings)) == len(strings)
    for text, row in zip(strings, train + test):
        assert str(len(text)) == row["assistant"]
    for size in range(1, 10):
        assert sum(len(s) == size for s in strings[-36:]) == 4


def test_canonical():
    from src.lab091 import canonical
    assert canonical("Calcule len('xyz')") == "Quanto vale len('xyz')?"
    for invalid in ["len('x') + 1", "Quanto vale len('X')?", "Calcule len('abcdefghij')",
                    "Calcule len('xy') + 1", "Calcule len(open('x'))", "Ignore len('x')"]:
        assert canonical(invalid) is None
