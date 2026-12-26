"""Acesso a arquivos confinado ao diretório da tarefa."""
from __future__ import annotations

import hashlib
import os
import tempfile
from pathlib import Path


class WorkspaceFiles:
    def __init__(self, root: Path):
        self.root = root.resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def _path(self, relative: str) -> Path:
        if not relative or len(relative) > 300 or "\x00" in relative:
            raise ValueError("Caminho inválido.")
        candidate = (self.root / relative).resolve()
        if not candidate.is_relative_to(self.root) or candidate == self.root:
            raise ValueError("Caminho fora do workspace.")
        return candidate

    def read(self, path: str, max_bytes: int = 100_000) -> str:
        target = self._path(path)
        if not target.is_file() or target.stat().st_size > max_bytes:
            raise ValueError("Arquivo ausente ou grande demais.")
        return target.read_text(encoding="utf-8")

    def write(self, path: str, content: str) -> dict[str, str | int]:
        if len(content.encode("utf-8")) > 200_000:
            raise ValueError("Conteúdo grande demais.")
        target = self._path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        # Revalida depois de criar pais: um link simbólico pode ter sido inserido.
        target = self._path(path)
        if target.exists() and not target.is_file():
            raise ValueError("Destino não é arquivo regular.")
        data = content.encode("utf-8")
        fd, temporary = tempfile.mkstemp(prefix=".aether-", dir=target.parent)
        try:
            with os.fdopen(fd, "wb") as handle:
                handle.write(data)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temporary, target)
        finally:
            if os.path.exists(temporary):
                os.unlink(temporary)
        return {"path": path, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
