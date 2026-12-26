"""Continuação interativa offline usando somente checkpoint próprio salvo."""
from __future__ import annotations

import argparse
import json
import secrets
from pathlib import Path

import torch

from src.model import MiniGPT, ModelConfig
from src.tokenizer import CharTokenizer


class Generator:
    def __init__(self, model: MiniGPT, tokenizer: CharTokenizer, device: str):
        self.model = model.eval()
        self.tokenizer = tokenizer
        self.device = device

    @classmethod
    def load(cls, folder: Path, device: str = "cpu") -> "Generator":
        if device == "cuda" and not torch.cuda.is_available():
            raise ValueError("CUDA indisponível neste Python.")
        metadata = json.loads((folder / "config.json").read_text(encoding="utf-8"))
        if metadata.get("architecture") != "mini-gpt-char-v1":
            raise ValueError("Checkpoint de arquitetura incompatível.")
        tokenizer = CharTokenizer.load(folder / "vocab.json")
        config = ModelConfig(**metadata["model"])
        if config.vocab_size != tokenizer.vocab_size:
            raise ValueError("Vocabulário e modelo não combinam.")
        model = MiniGPT(config)
        model.load_state_dict(torch.load(folder / "weights.pt", map_location="cpu", weights_only=True))
        return cls(model.to(device), tokenizer, device)

    def complete(self, prompt: str, max_new_tokens: int = 120,
                 temperature: float = 0.8, top_k: int = 40, seed: int | None = None) -> str:
        if not prompt.strip() or not 1 <= max_new_tokens <= 500 or not 0 < temperature <= 2:
            raise ValueError("Digite texto, escolha 1 a 500 tokens e temperatura entre 0 e 2.")
        if top_k < 1:
            raise ValueError("top-k deve ser positivo.")
        ids = self.tokenizer.encode(prompt)
        random = torch.Generator().manual_seed(seed if seed is not None else secrets.randbits(63))
        generated: list[int] = []
        with torch.inference_mode():
            for _ in range(max_new_tokens):
                x = torch.tensor([ids[-self.model.config.context:]], dtype=torch.long, device=self.device)
                logits, _ = self.model(x)
                scores = logits[0, -1].float().cpu() / temperature
                scores[0] = float("-inf")  # <UNK> nunca é uma saída útil.
                count = min(top_k, scores.numel() - 1)
                threshold = torch.topk(scores, count).values[-1]
                scores[scores < threshold] = float("-inf")
                next_id = int(torch.multinomial(torch.softmax(scores, dim=-1), 1, generator=random).item())
                ids.append(next_id)
                generated.append(next_id)
        return self.tokenizer.decode(generated)


def parser() -> argparse.ArgumentParser:
    command = argparse.ArgumentParser(description="Mini-LLM experimental da NEXUS; saída pode não fazer sentido.")
    command.add_argument("--model-dir", type=Path, required=True)
    command.add_argument("--prompt", help="Uma geração; sem este argumento, abre o modo interativo")
    command.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    command.add_argument("--max-new-tokens", type=int, default=120)
    command.add_argument("--temperature", type=float, default=0.8)
    command.add_argument("--top-k", type=int, default=40)
    command.add_argument("--seed", type=int)
    return command


def main() -> None:
    args = parser().parse_args()
    try:
        generator = Generator.load(args.model_dir, args.device)
        if args.prompt is not None:
            print(args.prompt + generator.complete(args.prompt, args.max_new_tokens,
                                                   args.temperature, args.top_k, args.seed))
            return
        print("Mini-LLM experimental. Digite sair para fechar. As respostas são continuações, não conhecimento confiável.")
        while True:
            try:
                question = input("Você> ").strip()
            except (EOFError, KeyboardInterrupt):
                print()
                break
            if question.casefold() in {"sair", "exit", "quit"}:
                break
            if not question:
                continue
            prompt = f"P: {question}\nR: "
            answer = generator.complete(prompt, args.max_new_tokens, args.temperature, args.top_k)
            print("NEXUS> " + answer)
    except (OSError, KeyError, ValueError, RuntimeError) as exc:
        raise SystemExit(f"Não foi possível gerar: {exc}") from exc


if __name__ == "__main__":
    main()
