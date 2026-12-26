"""Vocabulário de caracteres aprendido somente dos documentos de treino."""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class CharTokenizer:
    alphabet: tuple[str, ...]

    @classmethod
    def train(cls, documents: list[str]) -> "CharTokenizer":
        if not documents:
            raise ValueError("É necessário ao menos um documento de treino.")
        characters = sorted(set("".join(documents)))
        if not characters:
            raise ValueError("Os documentos de treino estão vazios.")
        return cls(tuple(characters))

    @property
    def vocab_size(self) -> int:
        return len(self.alphabet) + 1

    def encode(self, text: str) -> list[int]:
        lookup = {char: index + 1 for index, char in enumerate(self.alphabet)}
        return [lookup.get(char, 0) for char in text]

    def decode(self, ids: list[int]) -> str:
        if any(not 0 <= index < self.vocab_size for index in ids):
            raise ValueError("ID de token fora do vocabulário.")
        return "".join("�" if index == 0 else self.alphabet[index - 1] for index in ids)

    def save(self, path: Path) -> None:
        path.write_text(json.dumps({"type": "char-v1", "alphabet": list(self.alphabet)},
                                   ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    @classmethod
    def load(cls, path: Path) -> "CharTokenizer":
        data = json.loads(path.read_text(encoding="utf-8"))
        alphabet = data.get("alphabet")
        if data.get("type") != "char-v1" or not isinstance(alphabet, list) or not alphabet:
            raise ValueError("Vocabulário incompatível.")
        if any(not isinstance(char, str) or len(char) != 1 for char in alphabet):
            raise ValueError("Vocabulário de caracteres inválido.")
        if alphabet != sorted(set(alphabet)):
            raise ValueError("Vocabulário com caracteres repetidos ou fora de ordem.")
        return cls(tuple(alphabet))
