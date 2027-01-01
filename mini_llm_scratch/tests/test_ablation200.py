import torch
import pytest
from src.ablation200 import dispersion, objective
from src.model import MiniGPT, ModelConfig


def test_matches_explicit_pairs_and_gradients():
    w = torch.randn(19, 8, requires_grad=True)
    u = torch.nn.functional.normalize(w, dim=1)
    reference = (u @ u.T).square()[~torch.eye(19, dtype=torch.bool)].mean()
    actual = dispersion(w)
    torch.testing.assert_close(actual, reference)
    torch.testing.assert_close(torch.autograd.grad(actual, w)[0],
                               torch.autograd.grad(reference, w)[0])


def test_orthogonal_and_collapsed():
    assert dispersion(torch.eye(8)).item() == 0.
    assert dispersion(torch.ones(8, 4)).item() == 1.


def test_disabled_and_enabled():
    net = MiniGPT(ModelConfig(vocab_size=20, context=8, width=16, layers=2, heads=4))
    names = list(net.state_dict())
    x = torch.randint(20, (3, 8))
    ce = net(x, x)[1]
    w = net.token_embedding.weight
    assert objective(ce, w, 0.) is ce
    loss = objective(ce, w, .01)
    assert loss > ce
    loss.backward()
    assert w.grad.norm().isfinite() and w.grad.norm() > 0
    assert names == list(net.state_dict())


@pytest.mark.parametrize("strength", [-1., float("nan"), float("inf")])
def test_invalid_strength(strength):
    with pytest.raises(ValueError):
        objective(torch.tensor(1.), torch.eye(4), strength)
