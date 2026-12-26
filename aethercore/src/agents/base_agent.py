"""Loop de decisão, ferramenta e observação, com permissões por perfil."""
from __future__ import annotations

import json
from dataclasses import dataclass, field

from src.core.state import AgentDecision, BlackboardState


class ApprovalRequired(RuntimeError):
    def __init__(self, tool_name: str, arguments: dict):
        self.tool_name = tool_name
        self.arguments = arguments
        super().__init__(f"A ferramenta {tool_name} exige aprovação humana.")


@dataclass
class AgentRun:
    decision: AgentDecision
    observations: list[str] = field(default_factory=list)
    calls: list[dict] = field(default_factory=list)
    vision_observed: bool = False


class Agent:
    def __init__(self, name: str, profile: str, instruction: str, allowed_tools: set[str], llm):
        self.name = name
        self.profile = profile
        self.instruction = instruction
        self.allowed_tools = allowed_tools
        self.llm = llm

    async def run(self, state: BlackboardState, tools, incoming: list[str] | None = None,
                  max_tools: int = 8) -> AgentRun:
        observations = list(incoming or [])[-6:]
        calls: list[dict] = []
        vision_png: str | None = None
        vision_observed = False
        instruction = self.instruction + "\nFerramentas permitidas: " + ", ".join(sorted(self.allowed_tools)) + "."
        for _ in range(max_tools + 1):
            if vision_png:
                vision_observed = True
            decision = await self.llm.decision(self.name, instruction,
                                               state.model_dump(mode="json"), self.profile,
                                               observations, vision_png_base64=vision_png)
            vision_png = None
            if decision.tool_call is None:
                return AgentRun(decision, observations, calls, vision_observed)
            tool = decision.tool_call
            if tool.name not in self.allowed_tools:
                raise ValueError(f"{self.name} tentou usar ferramenta não permitida: {tool.name}")
            if tools.requires_approval(tool.name):
                raise ApprovalRequired(tool.name, tool.arguments)
            try:
                result = await tools.call(tool.name, tool.arguments)
            except Exception as exc:
                result = {"error": f"{type(exc).__name__}: {str(exc)[:500]}"}
            if tool.name == "browser_inspect" and isinstance(result, dict):
                vision_png = result.pop("screenshot_base64", None)
            calls.append({"name": tool.name, "arguments": tool.arguments, "result": result})
            observations.append(json.dumps({"tool": tool.name, "arguments": tool.arguments,
                                            "result": result}, ensure_ascii=False)[:6000])
            observations = observations[-6:]
        raise RuntimeError(f"{self.name} excedeu o limite de chamadas de ferramenta.")
