"""Carrega pesos próprios uma vez e produz continuações em pequenos trechos."""
import hashlib
import json
import secrets
from pathlib import Path
from threading import Lock
from typing import Iterator

from tokenizers import Tokenizer


MODEL_ID = "nexus-original-v1"
DEFAULT_CHECKPOINT = Path(__file__).parent / "checkpoints" / MODEL_ID


class NativeGenerator:
    def __init__(self, folder: Path):
        self.folder = folder
        required = ("weights.pt", "config.json", "tokenizer.json", "manifest.json")
        missing = [name for name in required if not (folder / name).is_file()]
        if missing:
            raise FileNotFoundError(f"Checkpoint incompleto: {', '.join(missing)} em {folder}")
        config = json.loads((folder / "config.json").read_text(encoding="utf-8"))
        manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
        if config.get("architecture") != "bpe-transformer-v1" or manifest.get("model_id") != MODEL_ID:
            raise ValueError("Arquitetura ou manifesto do checkpoint incompatível.")
        with (folder / "weights.pt").open("rb") as weights:
            if hashlib.file_digest(weights, "sha256").hexdigest() != manifest["weights_sha256"]:
                raise ValueError("Hash dos pesos não confere com o modelo NEXUS aprovado.")
        if hashlib.sha256((folder / "tokenizer.json").read_bytes()).hexdigest() != config["tokenizer_sha256"]:
            raise ValueError("Hash do tokenizador não confere.")
        self.tokenizer = Tokenizer.from_file(str(folder / "tokenizer.json"))
        if self.tokenizer.get_vocab_size() != config["vocab_size"]:
            raise ValueError("Vocabulário incompatível.")
        self.digest = manifest["weights_sha256"]
        self.config = config
        self.lock = Lock()
        self.model = None

    def _load(self):
        import torch
        from native_engine.transformer import CharacterTransformer
        with (self.folder / "weights.pt").open("rb") as weights:
            if hashlib.file_digest(weights, "sha256").hexdigest() != self.digest:
                raise ValueError("Os pesos mudaram desde a inicialização.")
        config = self.config
        torch.set_num_threads(min(2, torch.get_num_threads()))
        model = CharacterTransformer(config["vocab_size"], config["context"],
                                          config["width"], config["layers"],
                                          config["heads"], config["dropout"])
        model.load_state_dict(torch.load(self.folder / "weights.pt", map_location="cpu", weights_only=True, mmap=True))
        self.model = model.eval()

    def stream(self, prompt: str, max_new_tokens: int = 96, temperature: float = 0.65,
               seed: int | None = None) -> Iterator[str]:
        if not prompt.strip() or len(prompt) > 2000:
            raise ValueError("Digite um texto de 1 a 2000 caracteres.")
        if not 1 <= max_new_tokens <= 128 or not 0 < temperature <= 2:
            raise ValueError("Quantidade de tokens ou temperatura inválida.")
        ids = self.tokenizer.encode(prompt).ids
        if not ids:
            raise ValueError("O texto não gerou tokens para este modelo.")
        with self.lock:
            if self.model is None:
                self._load()
        import torch
        emitted = self.tokenizer.decode(ids)
        random = torch.Generator().manual_seed(seed if seed is not None else secrets.randbits(63))
        unk_id = self.tokenizer.token_to_id("[UNK]")
        with self.lock, torch.inference_mode():
            for _ in range(max_new_tokens):
                x = torch.tensor([ids[-self.model.context:]], dtype=torch.long)
                logits, _ = self.model(x)
                scores = logits[0, -1].clone() / temperature
                if unk_id is not None:
                    scores[unk_id] = float("-inf")
                top_scores, top_ids = torch.topk(scores, min(40, scores.numel()))
                sampled = torch.multinomial(torch.softmax(top_scores, dim=-1), 1, generator=random).item()
                ids.append(top_ids[sampled].item())
                decoded = self.tokenizer.decode(ids)
                # Um token BPE pode terminar no meio de um caractere UTF-8.
                # Só envia texto quando o prefixo já emitido continua estável.
                if decoded.startswith(emitted):
                    delta = decoded[len(emitted):]
                    if delta and "\ufffd" not in delta:
                        emitted = decoded
                        yield delta
