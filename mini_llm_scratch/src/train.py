"""Pré-treino de próximo caractere, com divisão por documento e checkpoint."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import re
import time
from contextlib import nullcontext
from pathlib import Path

import torch

from src.model import MiniGPT, ModelConfig
from src.tokenizer import CharTokenizer


def read_documents(path: Path, context: int) -> tuple[list[str], list[int]]:
    if path.suffix.lower() != ".txt" or not path.is_file():
        raise ValueError("Indique um arquivo .txt UTF-8 local.")
    raw = path.read_text(encoding="utf-8-sig")
    documents = [item.strip() for item in re.split(r"\n\s*\n", raw) if item.strip()]
    unique: list[str] = []
    seen: set[str] = set()
    for document in documents:
        normalized = " ".join(document.casefold().split())
        if normalized not in seen and len(document) > context + 1:
            seen.add(normalized)
            unique.append(document)
    if len(unique) < 6:
        raise ValueError("São necessários seis documentos distintos maiores que o contexto, separados por linhas vazias.")
    return unique, list(range(len(unique)))


def split_documents(documents: list[str], seed: int) -> tuple[dict[str, list[str]], dict[str, list[int]]]:
    indices = list(range(len(documents)))
    random.Random(seed).shuffle(indices)
    validation_count = max(1, round(len(indices) * 0.15))
    test_count = max(1, round(len(indices) * 0.15))
    if len(indices) - validation_count - test_count < 2:
        raise ValueError("Treino precisa de pelo menos dois documentos.")
    parts = {"validation": indices[:validation_count],
             "test": indices[validation_count:validation_count + test_count],
             "train": indices[validation_count + test_count:]}
    return {name: [documents[index] for index in rows] for name, rows in parts.items()}, parts


class Windows:
    def __init__(self, documents: list[str], tokenizer: CharTokenizer, context: int):
        self.rows = [torch.tensor(tokenizer.encode(document), dtype=torch.long) for document in documents]
        self.context = context
        self.items = [(row, start) for row, tokens in enumerate(self.rows)
                      for start in range(0, len(tokens) - context)]
        if not self.items:
            raise ValueError("Documentos curtos demais para o contexto escolhido.")

    def batch(self, indices: list[int], device: str) -> tuple[torch.Tensor, torch.Tensor]:
        pairs = []
        for index in indices:
            row, start = self.items[index]
            tokens = self.rows[row]
            pairs.append((tokens[start:start + self.context], tokens[start + 1:start + self.context + 1]))
        return (torch.stack([pair[0] for pair in pairs]).to(device),
                torch.stack([pair[1] for pair in pairs]).to(device))


def evaluate(model: MiniGPT, pool: Windows, device: str, limit: int = 64) -> float:
    was_training = model.training
    model.eval()
    sample = [round(index * (len(pool.items) - 1) / max(1, min(limit, len(pool.items)) - 1))
              for index in range(min(limit, len(pool.items)))]
    losses = []
    with torch.inference_mode():
        for start in range(0, len(sample), 8):
            x, y = pool.batch(sample[start:start + 8], device)
            _, loss = model(x, y)
            losses.append((float(loss.item()), x.size(0)))
    model.train(was_training)
    return sum(loss * count for loss, count in losses) / sum(count for _, count in losses)


def save_checkpoint(folder: Path, model: MiniGPT, tokenizer: CharTokenizer,
                    config: ModelConfig, metadata: dict) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    temp = folder / "weights.pt.tmp"
    torch.save({key: value.detach().cpu() for key, value in model.state_dict().items()}, temp)
    os.replace(temp, folder / "weights.pt")
    tokenizer.save(folder / "vocab.json")
    (folder / "config.json").write_text(json.dumps({"architecture": "mini-gpt-char-v1",
        "model": config.to_dict(), **metadata}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def train(args: argparse.Namespace) -> dict:
    if args.quick:
        args.steps, args.context, args.width, args.layers = 12, 48, 64, 1
        args.heads, args.batch_size, args.eval_every = 4, 4, 4
    if min(args.steps, args.context, args.width, args.layers, args.heads,
           args.batch_size, args.eval_every) < 1 or args.learning_rate <= 0:
        raise ValueError("Parâmetros de treino inválidos.")
    output = args.output.resolve()
    if output.exists():
        raise ValueError(f"Saída já existe; escolha outra pasta para preservar pesos: {output}")
    documents, _ = read_documents(args.corpus, args.context)
    splits, indices = split_documents(documents, args.seed)
    tokenizer = CharTokenizer.train(splits["train"])
    config = ModelConfig(vocab_size=tokenizer.vocab_size, context=args.context,
                         width=args.width, layers=args.layers, heads=args.heads)
    config.validate()
    device = "cuda" if args.device == "auto" and torch.cuda.is_available() else args.device
    if device == "auto":
        device = "cpu"
    if device == "cuda" and not torch.cuda.is_available():
        raise ValueError("CUDA não está disponível neste Python; use --device cpu.")
    if device == "cpu":
        torch.set_num_threads(min(4, torch.get_num_threads()))
    torch.manual_seed(args.seed)
    model = MiniGPT(config).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.learning_rate)
    scaler = torch.amp.GradScaler("cuda", enabled=device == "cuda")
    pools = {name: Windows(rows, tokenizer, args.context) for name, rows in splits.items()}
    generator = random.Random(args.seed)
    output.mkdir(parents=True)
    (output / "split.json").write_text(json.dumps({"corpus_sha256": hashlib.sha256(args.corpus.read_bytes()).hexdigest(),
        "seed": args.seed, "indices": indices, "document_count": len(documents)}, indent=2) + "\n", encoding="utf-8")
    started = time.perf_counter()
    best_validation = float("inf")
    best_step = 0
    last_metrics = {}
    try:
        for step in range(1, args.steps + 1):
            model.train()
            chosen = [generator.randrange(len(pools["train"].items)) for _ in range(args.batch_size)]
            x, y = pools["train"].batch(chosen, device)
            optimizer.zero_grad(set_to_none=True)
            context = torch.autocast(device_type="cuda", dtype=torch.float16) if device == "cuda" else nullcontext()
            with context:
                _, loss = model(x, y)
            scaler.scale(loss).backward()
            scaler.unscale_(optimizer)
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            scaler.step(optimizer)
            scaler.update()
            if device == "cuda" and torch.cuda.max_memory_reserved() >= 4 * 1024**3:
                raise RuntimeError("Treino ultrapassou 4 GB reservados na GPU; reduza lote ou contexto.")
            if step == 1 or step % args.eval_every == 0 or step == args.steps:
                train_loss = evaluate(model, pools["train"], device)
                validation_loss = evaluate(model, pools["validation"], device)
                last_metrics = {"step": step, "train_loss": train_loss, "validation_loss": validation_loss}
                with (output / "metrics.jsonl").open("a", encoding="utf-8") as file:
                    file.write(json.dumps(last_metrics) + "\n")
                print(f"passo={step} treino={train_loss:.4f} validação={validation_loss:.4f}", flush=True)
                if validation_loss < best_validation:
                    best_validation, best_step = validation_loss, step
                    save_checkpoint(output / "best", model, tokenizer, config, last_metrics)
        save_checkpoint(output / "last", model, tokenizer, config, last_metrics)
        # O teste reservado só é medido depois de escolher o melhor checkpoint.
        best_weights = torch.load(output / "best" / "weights.pt", map_location=device, weights_only=True)
        model.load_state_dict(best_weights)
        test_loss = evaluate(model, pools["test"], device)
        report = {"device": device, "parameters": sum(p.numel() for p in model.parameters()),
                  "steps": args.steps, "best_step": best_step, "best_validation_loss": best_validation,
                  "test_loss": test_loss, "elapsed_seconds": round(time.perf_counter() - started, 2),
                  "peak_cuda_reserved_bytes": torch.cuda.max_memory_reserved() if device == "cuda" else 0,
                  "corpus": str(args.corpus.resolve()), "checkpoint": str((output / "best").resolve())}
        (output / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"teste_final={test_loss:.4f} melhor_passo={best_step} parâmetros={report['parameters']}", flush=True)
        return report
    except Exception:
        # Preserva checkpoints válidos já gravados para diagnóstico; não os promove automaticamente.
        raise


def parser() -> argparse.ArgumentParser:
    command = argparse.ArgumentParser(description="Treina o Mini-LLM da NEXUS com pesos aleatórios.")
    command.add_argument("--corpus", type=Path, required=True, help=".txt UTF-8; documentos separados por linha vazia")
    command.add_argument("--output", type=Path, required=True)
    command.add_argument("--device", choices=("auto", "cpu", "cuda"), default="auto")
    command.add_argument("--quick", action="store_true", help="12 passos e rede pequena para testar o fluxo")
    command.add_argument("--steps", type=int, default=400)
    command.add_argument("--context", type=int, default=128)
    command.add_argument("--width", type=int, default=128)
    command.add_argument("--layers", type=int, default=2)
    command.add_argument("--heads", type=int, default=4)
    command.add_argument("--batch-size", type=int, default=16)
    command.add_argument("--eval-every", type=int, default=50)
    command.add_argument("--learning-rate", type=float, default=0.0005)
    command.add_argument("--seed", type=int, default=2026)
    return command


def main() -> None:
    args = parser().parse_args()
    try:
        train(args)
    except (OSError, ValueError, RuntimeError) as exc:
        raise SystemExit(f"Treino não concluído: {exc}") from exc


if __name__ == "__main__":
    main()
