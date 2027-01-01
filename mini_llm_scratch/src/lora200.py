"""Etapa 2. Adaptadores treinados sobre natural.pt, isolados do app."""
import argparse
import hashlib
import json
import math
import time
from pathlib import Path

import torch
from torch import nn
from .lab190 import ROOT, ModelConfig, MiniGPT, tokenizer, supervised, digest, pack

OUT = ROOT.parent / "lab200-stage2"


def sha(data):
    return hashlib.sha256(data).hexdigest()


class LoRA(nn.Module):
    def __init__(self, base, rank, alpha, dropout):
        super().__init__()
        self.base = base.requires_grad_(False)
        self.down = nn.Linear(base.in_features, rank, bias=False)
        self.up = nn.Linear(rank, base.out_features, bias=False)
        nn.init.zeros_(self.up.weight)
        self.drop = nn.Dropout(dropout)
        self.scale = alpha / rank

    def forward(self, x):
        return self.base(x) + self.scale * self.up(self.down(self.drop(x)))


def attach(model, rank, alpha, dropout):
    model.requires_grad_(False)
    for name, layer in list(model.named_modules()):
        if isinstance(layer, nn.Linear):
            parent, _, key = name.rpartition(".")
            setattr(model.get_submodule(parent), key, LoRA(layer, rank, alpha, dropout))
    return model


def laplace(params):
    # Prior de Laplace centrado em zero para A e B, normalizado pelo tamanho.
    return torch.cat([p.flatten() for p in params]).abs().mean()


def model(cfg):
    net = MiniGPT(ModelConfig(**cfg["model"]))
    path = ROOT / "natural.pt"
    if sha(path.read_bytes()) != cfg["natural"] or digest() != cfg["bpe"]:
        raise ValueError("Base ou BPE incompatível")
    net.load_state_dict(torch.load(path, map_location="cpu", weights_only=True))
    return attach(net, cfg["rank"], cfg["alpha"], cfg["dropout"])


def restore(folder):
    cfg = json.loads((folder / "config.json").read_text())
    net = model(cfg)
    saved = torch.load(folder / "adapter.pt", map_location="cpu", weights_only=True)
    if set(saved) != {k for k,p in net.named_parameters() if p.requires_grad}:
        raise ValueError("Adaptador incompleto")
    net.load_state_dict(saved, strict=False)
    return net.eval()


def train(folder, cfg, batches, data):
    folder.mkdir()
    device = "cuda" if torch.cuda.is_available() else "cpu"
    torch.manual_seed(cfg["seed"])
    net = model(cfg).to(device)
    params = [p for p in net.parameters() if p.requires_grad]
    cfg.update(trainable=sum(p.numel() for p in params), device=device,
               gpu=torch.cuda.get_device_name() if device=="cuda" else None, logs=[])
    opt = torch.optim.AdamW(params, lr=cfg["lr"])
    if device=="cuda":
        torch.cuda.reset_peak_memory_stats()
    (x,y),(vx,vy) = data
    best = math.inf
    start = time.perf_counter()
    for i,idx in enumerate(batches, 1):
        target = y[idx]
        stop = int((target!=-100).any(0).nonzero()[-1])+1
        ce = net(x[idx,:stop].to(device), target[:,:stop].to(device))[1]
        loss = ce + cfg["lambda_laplace"] * laplace(params)
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(params, 1.)
        opt.step()
        if i % 150 and i != len(batches):
            continue
        with torch.no_grad():
            net.eval()
            val = sum(net(a.to(device),b.to(device))[1].item()*int((b!=-100).sum())
                      for a,b in zip(vx.split(24),vy.split(24))) / int((vy!=-100).sum())
            net.train()
        if not math.isfinite(val):
            raise FloatingPointError("Validação inválida")
        cfg["logs"].append(dict(step=i,train_ce=ce.item(),val=val,l1=laplace(params).item(),
                                seconds=time.perf_counter()-start,
                                peakMB=torch.cuda.max_memory_allocated()/1e6 if device=="cuda" else None))
        print(folder.name,i,val,flush=True)
        if val < best:
            best = val
            cfg["best"] = i
            torch.save({k:p.detach().cpu() for k,p in net.named_parameters() if p.requires_grad},
                       folder/"adapter.pt")
        (folder/"config.json").write_text(json.dumps(cfg,indent=2))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--output",type=Path,default=OUT)
    p.add_argument("--rank",type=int,default=16)
    p.add_argument("--alpha",type=float,default=32.)
    p.add_argument("--dropout",type=float,default=.05)
    p.add_argument("--lambda-laplace",type=float,default=.01)
    args = p.parse_args()
    if not (0 < args.rank <= 96 and 0 < args.alpha < math.inf and
            0 <= args.dropout < 1 and 0 <= args.lambda_laplace < math.inf):
        p.error("Hiperparâmetros inválidos")
    torch.set_num_threads(2)
    torch.manual_seed(190)
    original = json.loads((ROOT/"config.json").read_text())
    # Reproduzir o consumo do RNG do pré-treino da 1.9 antes do ajuste.
    MiniGPT(ModelConfig(**original["model"]))
    for _ in range(450):
        torch.randint(1120,(16,))
    tr,va = supervised()
    assert (len(tr),len(va)) == (11602,846)
    batches = torch.stack([torch.randint(len(tr),(16,)) for _ in range(1500)])
    cfg = dict(seed=190,model=original["model"],bpe=original["bpe"],torch=torch.__version__,
               natural=sha((ROOT/"natural.pt").read_bytes()),data=sha(json.dumps([tr,va]).encode()),
               batches=sha(batches.numpy().tobytes()),rank=args.rank,alpha=args.alpha,
               dropout=args.dropout,lr=.0015,optimizer="AdamW",clip=1.,batch=16,steps=1500)
    data = [pack(tokenizer(),pairs) for pairs in (tr,va)]
    args.output.mkdir()
    for name, strength in [("laplace",args.lambda_laplace),("plain",0.)]:
        if name=="laplace" and not strength:
            continue
        train(args.output/name,dict(cfg,lambda_laplace=strength),batches,data)


if __name__ == "__main__":
    main()
