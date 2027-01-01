from src.stage203 import dataset,tokenizer,supervised
from src.probe203 import probes, PEOPLE, ITEMS
from src.eval_lora200 import norm,cases


def test_reserved():
    tr,old,new = dataset(tokenizer())
    historical = cases(*supervised())
    reserved = probes()
    words = set(norm(" ".join(q+" "+a for q,a in tr+old+new)).split())
    assert not words.intersection(norm(x) for x in PEOPLE+[s.split()[1] for s in ITEMS])
    questions = {norm(q) for q,a in tr+old+new}
    assert not questions.intersection(norm(q) for _,q,a in historical+reserved)
    assert not {norm(a) for q,a in tr}.intersection(norm(a) for _,q,a in reserved)


def test_pairs():
    rows = probes()
    assert len(rows)==200
    for (g,q,a),(h,r,b) in zip(rows[::2],rows[1::2]):
        assert g==h and q!=r and a!=b


def test_reproducible():
    tok = tokenizer()
    tr,old,new = dataset(tok)
    assert (tr,old,new)==dataset(tok)
    assert not {q for q,a in tr}.intersection(q for q,a in old+new)
