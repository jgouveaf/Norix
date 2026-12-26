"""Grava somente trajetórias aprovadas como dados locais para treino futuro."""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

from src.core.state import BlackboardState, TaskStatus


class TrajectoryLogger:
    def __init__(self, root: Path):
        self.root = root.resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def save(self, state: BlackboardState, messages: list[dict], tool_calls: list[dict],
             observations: list[str]) -> Path:
        if state.status is not TaskStatus.APPROVED or not re.fullmatch(r"[a-f0-9]{32}", state.task_id):
            raise ValueError("Apenas tarefas aprovadas podem virar trajetória.")
        target = self.root / f"{state.task_id}.jsonl"
        payload = {"task_id": state.task_id, "messages": messages, "tool_calls": tool_calls,
                   "observations": observations, "outcome": state.model_dump(mode="json")}
        # O_EXCL impede substituir evidências de uma tarefa já registrada.
        fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(json.dumps(payload, ensure_ascii=False) + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        return target
