import torch
from src.lora200 import MiniGPT, ModelConfig, attach, laplace


def test_zero_start_frozen_and_gradient():
    torch.manual_seed(7)
    model = MiniGPT(ModelConfig(vocab_size=20, context=8, width=16, layers=2, heads=4))
    x = torch.randint(20, (3,8))
    base = model(x)[0].detach()
    frozen = [(p, p.detach().clone()) for p in model.parameters()]
    attach(model,4,8,0.)
    torch.testing.assert_close(model(x)[0],base)
    params = [p for p in model.parameters() if p.requires_grad]
    assert len(params)==18
    opt = torch.optim.AdamW(params)
    for _ in range(2):
        opt.zero_grad()
        model(x,x)[1].backward()
        opt.step()
    assert all(p.grad.norm()>0 for p in params)
    assert all(p.grad is None and torch.equal(p,old) for p,old in frozen)
    assert not torch.equal(model(x)[0],base)


def test_laplace():
    p = torch.tensor([-2.,0.,1.],requires_grad=True)
    penalty = laplace([p,torch.ones(1)])
    assert penalty.item()==1.
    penalty.backward()
    torch.testing.assert_close(p.grad,torch.tensor([-.25,0.,.25]))
