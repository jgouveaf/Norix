"""Transformer decoder-only causal, sem pesos ou componentes pré-treinados."""
from __future__ import annotations

from dataclasses import asdict, dataclass

import torch
from torch import nn
from torch.nn import functional as F


@dataclass(frozen=True)
class ModelConfig:
    vocab_size: int
    context: int = 128
    width: int = 128
    layers: int = 2
    heads: int = 4
    dropout: float = 0.0

    def validate(self) -> None:
        if min(self.vocab_size, self.context, self.width, self.layers, self.heads) < 1:
            raise ValueError("As dimensões do modelo devem ser positivas.")
        if self.width % self.heads or not 0 <= self.dropout < 1:
            raise ValueError("Largura deve ser divisível pelas cabeças; dropout entre 0 e 1.")

    def to_dict(self) -> dict:
        return asdict(self)


class CausalAttention(nn.Module):
    def __init__(self, config: ModelConfig):
        super().__init__()
        self.heads = config.heads
        self.head_width = config.width // config.heads
        self.dropout = config.dropout
        self.qkv = nn.Linear(config.width, 3 * config.width)
        self.out = nn.Linear(config.width, config.width)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        batch, length, width = x.shape
        q, k, v = self.qkv(x).split(width, dim=-1)
        def arrange(value: torch.Tensor) -> torch.Tensor:
            return value.reshape(batch, length, self.heads, self.head_width).transpose(1, 2)
        attended = F.scaled_dot_product_attention(
            arrange(q), arrange(k), arrange(v), is_causal=True,
            dropout_p=self.dropout if self.training else 0.0)
        return self.out(attended.transpose(1, 2).contiguous().reshape(batch, length, width))


class Block(nn.Module):
    def __init__(self, config: ModelConfig):
        super().__init__()
        self.norm1 = nn.LayerNorm(config.width)
        self.attention = CausalAttention(config)
        self.norm2 = nn.LayerNorm(config.width)
        self.mlp = nn.Sequential(nn.Linear(config.width, 4 * config.width), nn.GELU(),
                                 nn.Linear(4 * config.width, config.width), nn.Dropout(config.dropout))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = x + self.attention(self.norm1(x))
        return x + self.mlp(self.norm2(x))


class MiniGPT(nn.Module):
    def __init__(self, config: ModelConfig):
        super().__init__()
        config.validate()
        self.config = config
        self.token_embedding = nn.Embedding(config.vocab_size, config.width)
        self.position_embedding = nn.Embedding(config.context, config.width)
        self.blocks = nn.ModuleList(Block(config) for _ in range(config.layers))
        self.norm = nn.LayerNorm(config.width)
        self.head = nn.Linear(config.width, config.vocab_size, bias=False)
        self.apply(self._initialize)

    @staticmethod
    def _initialize(module: nn.Module) -> None:
        if isinstance(module, (nn.Linear, nn.Embedding)):
            nn.init.normal_(module.weight, mean=0.0, std=0.02)
            if isinstance(module, nn.Linear) and module.bias is not None:
                nn.init.zeros_(module.bias)

    def forward(self, tokens: torch.Tensor, targets: torch.Tensor | None = None):
        if tokens.ndim != 2 or tokens.dtype != torch.long or not 1 <= tokens.shape[1] <= self.config.context:
            raise ValueError("Tokens devem ser uma matriz int64 dentro do contexto.")
        if targets is not None and targets.shape != tokens.shape:
            raise ValueError("Alvos devem ter o mesmo formato dos tokens.")
        positions = torch.arange(tokens.shape[1], device=tokens.device)
        x = self.token_embedding(tokens) + self.position_embedding(positions)[None, :, :]
        for block in self.blocks:
            x = block(x)
        logits = self.head(self.norm(x))
        loss = F.cross_entropy(logits.reshape(-1, logits.size(-1)).float(),
                               targets.reshape(-1), ignore_index=-100) if targets is not None else None
        return logits, loss
