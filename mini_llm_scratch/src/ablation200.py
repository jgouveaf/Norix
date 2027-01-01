"""Norix 2.0, etapa 1. Reprodução isolada do pré-treino da 1.9."""
import argparse
import hashlib
import json
import math
import time
from pathlib import Path

import torch
import torch.nn.functional as F

from .lab190 import BPE, CONTEXT, ROOT, MiniGPT, ModelConfig, corpus, digest, tokenizer


def dispersion(weight):
    """Média de cos² entre tokens distintos, sem construir a matriz V x V."""
    u = F.normalize(weight.float(), dim=1)
    n = len(u)
    if n < 2:
        raise ValueError("São necessários pelo menos dois tokens")
    diagonal = u.square().sum(1).square().sum()
    return ((u.T @ u).square().sum() - diagonal) / (n * (n - 1))


def objective(ce, weight, lambda_dispersion):
    if not math.isfinite(lambda_dispersion) or lambda_dispersion < 0:
        raise ValueError("Peso de dispersão inválido")
    if lambda_dispersion == 0:
        return ce
    return ce + lambda_dispersion * weight.size(1) * dispersion(weight)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def data():
    book, source = corpus()
    original = json.loads((ROOT / "config.json").read_text())
    if source != original["source"] or digest() != original["bpe"]:
        raise ValueError("Corpus ou BPE diferente da 1.9")
    tok = tokenizer()

    def blocks(parts):
        ids = tok.encode("\n".join(parts)).ids
        size = CONTEXT + 1
        return torch.tensor(ids[:len(ids)//size*size]).view(-1, size)

    cfg = ModelConfig(**original["model"])
    if cfg.vocab_size != tok.get_vocab_size() or cfg.context != CONTEXT:
        raise ValueError("Dimensões incompatíveis")
    return cfg, blocks(book[40:]), blocks(book[:40]), source


def run(cfg, train, val, seed, strength, directory, steps, interval, device):
    torch.manual_seed(seed)
    if device == "cuda":
        torch.cuda.reset_peak_memory_stats()
    net = MiniGPT(cfg).to(device)
    initial = sha(b"".join(p.detach().cpu().numpy().tobytes() for p in net.parameters()))
    opt = torch.optim.AdamW(net.parameters(), lr=.0015)
    indices = hashlib.sha256()
    logs = []
    best = math.inf
    directory.mkdir()
    start = time.perf_counter()
    weight = net.token_embedding.weight
    with torch.no_grad():
        initial_cos2 = dispersion(weight).item()
    for i in range(1, steps+1):
        idx = torch.randint(len(train), (16,))
        indices.update(idx.numpy().tobytes())
        batch = train[idx].to(device)
        ce = net(batch[:, :-1], batch[:, 1:])[1]
        loss = objective(ce, weight, strength)
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(), 1.)
        opt.step()
        if i % interval and i != steps:
            continue
        with torch.no_grad():
            net.eval()
            validation = sum(net(b[:, :-1].to(device), b[:, 1:].to(device))[1].item()
                             * len(b) for b in val.split(24)) / len(val)
            cos2 = dispersion(weight).item()
            net.train()
        if not all(map(math.isfinite, (validation, cos2, loss.item()))):
            raise FloatingPointError("Treino instável")
        logs.append(dict(step=i, train_ce=ce.item(), objective=loss.item(),
                         val_ce=validation, mean_cos2=cos2,
                         seconds=time.perf_counter()-start,
                         peak_MB=torch.cuda.max_memory_allocated()/1e6 if device=="cuda" else None))
        if validation < best:
            best = validation
            torch.save(net.state_dict(), directory / "natural.pt")
        print(seed, strength, i, round(validation, 6), round(cos2, 7), flush=True)
    result = dict(seed=seed, lambda_dispersion=strength, initial_sha=initial,
                  batches_sha=indices.hexdigest(), initial_cos2=initial_cos2,
                  parameters=sum(p.numel() for p in net.parameters()), logs=logs)
    (directory / "metrics.json").write_text(json.dumps(result, indent=2))
    return result


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--seeds", nargs="+", type=int, default=[190, 191, 192])
    p.add_argument("--lambda-dispersion", type=float, default=.01)
    p.add_argument("--steps", type=int, default=450)
    p.add_argument("--interval", type=int, default=150)
    p.add_argument("--output", type=Path, default=BPE.parent / "lab200-stage1")
    args = p.parse_args()
    if (min(args.steps, args.interval) < 1 or len(set(args.seeds)) != len(args.seeds)
            or not math.isfinite(args.lambda_dispersion) or args.lambda_dispersion < 0):
        p.error("Passos e intervalo positivos, sementes únicas e lambda finito não negativo")
    torch.set_num_threads(2)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    cfg, train, val, source = data()
    args.output.mkdir(exist_ok=False)
    report = dict(model=cfg.to_dict(), torch=torch.__version__, cuda=torch.version.cuda,
                  device=torch.cuda.get_device_name() if device=="cuda" else device,
                  optimizer="AdamW", lr=.0015, clip=1., batch=16, steps=args.steps,
                  interval=args.interval, seeds=args.seeds, source=source, bpe=digest(),
                  train_sha=sha(train.numpy().tobytes()), val_sha=sha(val.numpy().tobytes()),
                  script_sha=sha(Path(__file__).read_bytes()), runs=[])
    for seed in args.seeds:
        for name, strength in [("baseline", 0.), ("dispersion", args.lambda_dispersion)]:
            if name == "dispersion" and not strength:
                continue
            result = run(cfg, train, val, seed, strength, args.output/f"{seed}-{name}",
                         args.steps, args.interval, device)
            if name == "dispersion":
                for key in ("initial_sha", "batches_sha", "parameters"):
                    if result[key] != report["runs"][-1][key]:
                        raise RuntimeError(f"Comparação sem pareamento em {key}")
            report["runs"].append(result)
            (args.output / "report.json").write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
