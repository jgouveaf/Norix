"""Cria perfis distintos que compartilham uma única instância do modelo local."""
from __future__ import annotations

from pathlib import Path

import yaml

from src.agents.base_agent import Agent


def make_agents(llm, config_path: Path | None = None) -> dict[str, Agent]:
    path = config_path or Path(__file__).resolve().parents[2] / "config" / "agents.yaml"
    settings = yaml.safe_load(path.read_text(encoding="utf-8"))
    expected = {"architect", "builder", "qa_critic", "researcher"}
    if set(settings) != expected:
        raise ValueError("Configuração de agentes incompleta.")
    return {name: Agent(name, item["profile"], item["instruction"], set(item["tools"]), llm)
            for name, item in settings.items()}
