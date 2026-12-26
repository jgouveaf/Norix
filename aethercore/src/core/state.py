"""Estado tipado e persistível do quadro branco e do grafo de tarefas."""
from __future__ import annotations

from enum import StrEnum
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, validate_assignment=True)


class TaskStatus(StrEnum):
    RUNNING = "RUNNING"
    APPROVED = "APPROVED"
    BLOCKED = "BLOCKED"
    WAITING_APPROVAL = "WAITING_APPROVAL"


class ReviewStatus(StrEnum):
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


class Subtask(StrictModel):
    id: str = Field(pattern=r"^[a-z][a-z0-9_-]{0,39}$")
    description: str = Field(min_length=1, max_length=4000)
    acceptance_criteria: list[str] = Field(min_length=1, max_length=12)
    depends_on: list[str] = Field(default_factory=list)
    done: bool = False

    @field_validator("acceptance_criteria")
    @classmethod
    def nonempty_criteria(cls, value: list[str]) -> list[str]:
        if any(not item.strip() for item in value):
            raise ValueError("Critérios de aceite vazios não são permitidos.")
        return value


class TaskGraph(StrictModel):
    tasks: list[Subtask] = Field(default_factory=list, max_length=32)

    @model_validator(mode="after")
    def valid_dependencies(self) -> "TaskGraph":
        ids = [task.id for task in self.tasks]
        if len(ids) != len(set(ids)):
            raise ValueError("IDs de subtarefas duplicados.")
        deps = {task.id: task.depends_on for task in self.tasks}
        if any(dep not in deps or dep == task_id for task_id, items in deps.items() for dep in items):
            raise ValueError("Dependência ausente ou circular.")
        visiting: set[str] = set()
        done: set[str] = set()

        def visit(task_id: str) -> None:
            if task_id in visiting:
                raise ValueError("Ciclo no grafo de tarefas.")
            if task_id in done:
                return
            visiting.add(task_id)
            for dep in deps[task_id]:
                visit(dep)
            visiting.remove(task_id)
            done.add(task_id)

        for task_id in ids:
            visit(task_id)
        return self


class Artifact(StrictModel):
    path: str = Field(min_length=1)
    description: str = Field(min_length=1)
    sha256: str | None = None


class ToolCall(StrictModel):
    name: str = Field(min_length=1, max_length=80)
    arguments: dict[str, str | int | bool | list[str]] = Field(default_factory=dict)


class AgentDecision(StrictModel):
    summary: str = Field(min_length=1, max_length=4000)
    tool_call: ToolCall | None = None
    plan: list[Subtask] = Field(default_factory=list)
    artifacts: list[Artifact] = Field(default_factory=list)
    open_issues: list[str] = Field(default_factory=list)
    review: ReviewStatus | None = None
    failures: list[str] = Field(default_factory=list)


class BlackboardState(StrictModel):
    task_id: str = Field(default_factory=lambda: uuid4().hex)
    goal: str = Field(min_length=1, max_length=12000)
    graph: TaskGraph = Field(default_factory=TaskGraph)
    artifacts: list[Artifact] = Field(default_factory=list)
    open_issues: list[str] = Field(default_factory=list)
    decisions: list[str] = Field(default_factory=list)
    iteration: int = Field(default=0, ge=0, le=100)
    status: TaskStatus = TaskStatus.RUNNING
    last_review: ReviewStatus | None = None


class Event(StrictModel):
    task_id: str
    agent: str
    kind: str
    message: str
    iteration: int

