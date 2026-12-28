"""Ajuste supervisionado opcional dos pesos próprios, sem modelo externo."""
from __future__ import annotations

import argparse
import json
import random
import time
from contextlib import nullcontext
from pathlib import Path

import torch

from src.chat import Generator
from src.train import save_checkpoint


def load_examples(path: Path, tokenizer, context: int) -> list[tuple[list[int], list[int]]]:
    if path.suffix.lower() != ".jsonl" or not path.is_file():
        raise ValueError("Indique exemplos em um arquivo .jsonl local.")
    rows = []
    seen = set()
    for line_number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not line.strip():
            continue
        try:
            item = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"JSON inválido na linha {line_number}.") from exc
        if not isinstance(item, dict) or not isinstance(item.get("user"), str) or not isinstance(item.get("assistant"), str):
            raise ValueError(f"Linha {line_number} precisa de user e assistant em texto.")
        question, answer = item["user"].strip(), item["assistant"].strip()
        if not question or not answer:
            raise ValueError(f"Linha {line_number} tem pergunta ou resposta vazia.")
        key = question.casefold()
        if key in seen:
            continue
        seen.add(key)
        prefix = f"P: {question}\nR: "
        if 0 in tokenizer.encode(answer):
            raise ValueError(f"Resposta da linha {line_number} contém caracteres fora do vocabulário próprio.")
        ids = tokenizer.encode(prefix + answer)
        if len(ids) > context + 1:
            raise ValueError(f"Exemplo da linha {line_number} excede o contexto {context}; encurte-o.")
        targets = ids[1:] + [-100] * (context - len(ids) + 1)
        for index in range(len(prefix) - 1):
            targets[index] = -100
        inputs = ids[:-1] + [0] * (context - len(ids) + 1)
        rows.append((inputs, targets))
    if len(rows) < 8:
        raise ValueError("São necessários oito pares distintos para treino, validação e teste.")
    return rows


def batch(rows: list[tuple[list[int], list[int]]], indices: list[int], device: str):
    return (torch.tensor([rows[index][0] for index in indices], dtype=torch.long, device=device),
            torch.tensor([rows[index][1] for index in indices], dtype=torch.long, device=device))


def evaluate(model, rows, device: str) -> float:
    model.eval()
    total_loss = 0.0
    total_tokens = 0
    with torch.inference_mode():
        for start in range(0, len(rows), 8):
            indices = list(range(start, min(start + 8, len(rows))))
            x, y = batch(rows, indices, device)
            _, loss = model(x, y)
            count = int((y != -100).sum().item())
            total_loss += float(loss.item()) * count
            total_tokens += count
    return total_loss / total_tokens


def train(args: argparse.Namespace) -> dict:
    if args.quick:
        args.steps, args.eval_every, args.batch_size = 10, 2, 4
    if min(args.steps, args.eval_every, args.batch_size) < 1 or args.learning_rate <= 0:
        raise ValueError("Parâmetros de ajuste inválidos.")
    output = args.output.resolve()
    if output.exists():
        raise ValueError("Escolha uma pasta nova para preservar os pesos de origem.")
    device = "cuda" if args.device == "auto" and torch.cuda.is_available() else args.device
    if device == "auto":
        device = "cpu"
    generator = Generator.load(args.model_dir, device)
    model, tokenizer = generator.model, generator.tokenizer
    examples = load_examples(args.examples, tokenizer, model.config.context)
    order = list(range(len(examples)))
    random.Random(args.seed).shuffle(order)
    validation_count = max(1, round(len(order) * 0.15))
    test_count = max(1, round(len(order) * 0.15))
    sets = {"validation": [examples[index] for index in order[:validation_count]],
            "test": [examples[index] for index in order[validation_count:validation_count + test_count]],
            "train": [examples[index] for index in order[validation_count + test_count:]]}
    if getattr(args, "augment_len", False):
        from src.lab092 import augment
        sets["train"] = augment(sets["train"], tokenizer, model.config.context)
    output.mkdir(parents=True)
    (output / "split.json").write_text(json.dumps({"seed": args.seed,
        "validation": order[:validation_count],
        "test": order[validation_count:validation_count + test_count],
        "train": order[validation_count + test_count:]}, indent=2) + "\n", encoding="utf-8")
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.learning_rate)
    scaler = torch.amp.GradScaler("cuda", enabled=device == "cuda")
    sampler = random.Random(args.seed)
    best_loss = float("inf")
    best_step = 0
    started = time.perf_counter()
    for step in range(1, args.steps + 1):
        model.train()
        selected = [sampler.randrange(len(sets["train"])) for _ in range(args.batch_size)]
        x, y = batch(sets["train"], selected, device)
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
            raise RuntimeError("Ajuste ultrapassou 4 GB reservados na GPU.")
        if step == 1 or step % args.eval_every == 0 or step == args.steps:
            train_loss = evaluate(model, sets["train"], device)
            validation_loss = evaluate(model, sets["validation"], device)
            metrics = {"step": step, "train_loss": train_loss, "validation_loss": validation_loss,
                       "base_checkpoint": str(args.model_dir.resolve())}
            with (output / "metrics.jsonl").open("a", encoding="utf-8") as file:
                file.write(json.dumps(metrics) + "\n")
            print(f"passo={step} treino={train_loss:.4f} validação={validation_loss:.4f}", flush=True)
            if validation_loss < best_loss:
                best_loss, best_step = validation_loss, step
                save_checkpoint(output / "best", model, tokenizer, model.config, metrics)
    save_checkpoint(output / "last", model, tokenizer, model.config, metrics)
    model.load_state_dict(torch.load(output / "best" / "weights.pt", map_location=device, weights_only=True))
    candidate_test_loss = evaluate(model, sets["test"], device)
    base_model = Generator.load(args.model_dir, device).model
    base_test_loss = evaluate(base_model, sets["test"], device)
    report = {"device": device, "best_step": best_step, "best_validation_loss": best_loss,
              "base_test_loss": base_test_loss, "test_loss": candidate_test_loss,
              "train_examples": len(sets["train"]), "validation_examples": len(sets["validation"]),
              "test_examples": len(sets["test"]),
              "elapsed_seconds": round(time.perf_counter() - started, 2),
              "peak_cuda_reserved_bytes": torch.cuda.max_memory_reserved() if device == "cuda" else 0,
              "base_checkpoint": str(args.model_dir.resolve())}
    (output / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"teste_final={report['test_loss']:.4f} melhor_passo={best_step}", flush=True)
    return report


def main() -> None:
    command = argparse.ArgumentParser(description="Ajusta o Mini-LLM próprio com pares revisados.")
    command.add_argument("--model-dir", type=Path, required=True)
    command.add_argument("--examples", type=Path, required=True)
    command.add_argument("--output", type=Path, required=True)
    command.add_argument("--device", choices=("auto", "cpu", "cuda"), default="auto")
    command.add_argument("--augment-len", action="store_true", help="Varia apenas enunciados de treino do laboratório len 0.9.2")
    command.add_argument("--quick", action="store_true")
    command.add_argument("--steps", type=int, default=100)
    command.add_argument("--eval-every", type=int, default=20)
    command.add_argument("--batch-size", type=int, default=8)
    command.add_argument("--learning-rate", type=float, default=0.0001)
    command.add_argument("--seed", type=int, default=2026)
    args = command.parse_args()
    try:
        train(args)
    except (OSError, KeyError, ValueError, RuntimeError) as exc:
        raise SystemExit(f"Ajuste não concluído: {exc}") from exc


if __name__ == "__main__":
    main()
