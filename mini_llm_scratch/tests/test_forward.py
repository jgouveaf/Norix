"""Causalidade, gradientes e tokenização do modelo próprio."""
import torch
import pytest

from src.model import MiniGPT, ModelConfig
from src.tokenizer import CharTokenizer
from src.sft import load_examples
from src.train import read_documents, split_documents


def test_shapes_and_backward():
    model = MiniGPT(ModelConfig(vocab_size=20, context=8, width=16, layers=2, heads=4))
    tokens = torch.randint(0, 20, (2, 8))
    logits, loss = model(tokens, tokens)
    assert logits.shape == (2, 8, 20)
    assert loss.ndim == 0 and torch.isfinite(loss)
    loss.backward()
    assert model.token_embedding.weight.grad is not None
    assert torch.isfinite(model.token_embedding.weight.grad).all()


def test_future_token_does_not_change_previous_logits():
    torch.manual_seed(123)
    model = MiniGPT(ModelConfig(vocab_size=20, context=8, width=16, layers=2, heads=4)).eval()
    first = torch.tensor([[1, 2, 3, 4, 5]], dtype=torch.long)
    second = torch.tensor([[1, 2, 3, 18, 19]], dtype=torch.long)
    with torch.inference_mode():
        a, _ = model(first)
        b, _ = model(second)
    torch.testing.assert_close(a[:, :3], b[:, :3])


def test_tokenizer_roundtrip_and_unknown(tmp_path):
    tokenizer = CharTokenizer.train(["Olá, mundo!", "A NEXUS aprende."])
    path = tmp_path / "vocab.json"
    tokenizer.save(path)
    loaded = CharTokenizer.load(path)
    assert loaded.decode(loaded.encode("Olá, mundo!")) == "Olá, mundo!"
    assert loaded.encode("🕷") == [0]
    assert loaded.decode([0]) == "�"


def test_documents_split_before_windows_and_duplicates_removed(tmp_path):
    corpus = tmp_path / "docs.txt"
    documents = [f"Documento {index} com texto suficiente para esta prova." for index in range(8)]
    corpus.write_text("\n\n".join(documents + [documents[0].upper()]), encoding="utf-8")
    unique, _ = read_documents(corpus, context=10)
    assert len(unique) == 8
    splits, indices = split_documents(unique, seed=2026)
    assert sum(map(len, splits.values())) == 8
    assert len(set(sum(indices.values(), []))) == 8


def test_sft_only_scores_assistant_tokens(tmp_path):
    tokenizer = CharTokenizer.train(["P: abc?\nR: resposta curta."])
    examples = tmp_path / "pairs.jsonl"
    examples.write_text("\n".join('{"user":"abc?","assistant":"resposta."}'
                                     for _ in range(8)), encoding="utf-8")
    with pytest.raises(ValueError, match="oito pares distintos"):
        load_examples(examples, tokenizer, context=32)
    examples.write_text("\n".join(
        f'{{"user":"abc{index}?","assistant":"resposta."}}' for index in range(8)), encoding="utf-8")
    rows = load_examples(examples, tokenizer, context=32)
    prefix_length = len("P: abc0?\nR: ")
    assert all(token == -100 for token in rows[0][1][:prefix_length - 1])
    assert rows[0][1][prefix_length - 1] != -100
