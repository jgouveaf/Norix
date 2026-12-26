"""Comandos limitados dentro de um container Docker por tarefa."""
from __future__ import annotations

import re
import shlex
import subprocess
from pathlib import Path


class SandboxUnavailable(RuntimeError):
    pass


class DockerSandbox:
    BUILDER = {"python", "python3", "pytest", "git", "node", "npm", "ls", "cat", "pwd"}
    QA = {"python", "python3", "pytest", "npm"}

    def __init__(self, container: str, task_id: str):
        if not re.fullmatch(r"[a-zA-Z0-9_-]{1,80}", container):
            raise ValueError("Nome de container inválido.")
        if not re.fullmatch(r"[a-f0-9]{32}", task_id):
            raise ValueError("ID da tarefa inválido.")
        self.container = container
        self.workdir = f"/workspace/{task_id}"

    def preflight(self) -> None:
        """Falha rapidamente antes de consumir tempo do modelo se o container não existe."""
        try:
            result = subprocess.run(
                ["docker", "inspect", "--format", "{{.State.Running}}", self.container],
                capture_output=True, text=True, encoding="utf-8", errors="replace",
                timeout=5, check=False,
            )
        except (FileNotFoundError, subprocess.TimeoutExpired) as exc:
            raise SandboxUnavailable(
                "Docker não respondeu. Verifique se a virtualização e o Docker Desktop estão ativos."
            ) from exc
        if result.returncode != 0:
            raise SandboxUnavailable(
                "Container do sandbox ausente. Execute 'docker compose up -d --build sandbox' em aethercore."
            )
        if result.stdout.strip().lower() != "true":
            raise SandboxUnavailable("Container do sandbox está parado; inicie-o antes da tarefa.")

    def _exec(self, argv: list[str], timeout: int = 45) -> dict[str, str | int]:
        if not 1 <= timeout <= 120:
            raise ValueError("Tempo limite inválido.")
        command = ["docker", "exec", "--workdir", self.workdir, self.container, *argv]
        try:
            result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout, check=False)
        except (FileNotFoundError, subprocess.TimeoutExpired) as exc:
            raise SandboxUnavailable(f"Sandbox indisponível: {type(exc).__name__}") from exc
        return {"returncode": result.returncode, "stdout": result.stdout[:20_000], "stderr": result.stderr[:10_000]}

    @staticmethod
    def _arguments(command: str, qa: bool) -> list[str]:
        if not command or len(command) > 1200 or any(char in command for char in "\n\r;&|><`$\\"):
            raise ValueError("Use um comando simples, sem operadores de shell.")
        argv = shlex.split(command)
        allowed = DockerSandbox.QA if qa else DockerSandbox.BUILDER
        if not argv or Path(argv[0]).name not in allowed or Path(argv[0]).name != argv[0]:
            raise ValueError("Executável fora da lista permitida.")
        if qa:
            executable = argv[0]
            if executable in {"python", "python3"} and (len(argv) < 3 or argv[1:3] not in (["-m", "pytest"], ["-m", "compileall"])):
                raise ValueError("QA pode executar apenas pytest ou compileall.")
            if executable == "npm" and argv[1:3] not in (["run", "build"], ["run", "test"]):
                raise ValueError("QA pode executar apenas build ou test via npm.")
        return argv

    def run(self, command: str, qa: bool = False, timeout: int = 45) -> dict[str, str | int]:
        return self._exec(self._arguments(command, qa), timeout)

    def start_server(self, command: str) -> dict[str, str | int]:
        argv = self._arguments(command, qa=False)
        if argv[0] in {"python", "python3"} and argv[1:3] == ["-m", "http.server"]:
            if "8765" not in argv or "0.0.0.0" not in argv:
                raise ValueError("Servidor HTTP deve usar 0.0.0.0:8765 dentro do container.")
        elif argv[0] != "npm" or argv[1:3] != ["run", "dev"]:
            raise ValueError("Servidor permitido: http.server ou npm run dev.")
        try:
            result = subprocess.run(["docker", "exec", "-d", "--workdir", self.workdir,
                                     self.container, *argv], capture_output=True, text=True,
                                    timeout=10, check=False)
        except (FileNotFoundError, subprocess.TimeoutExpired) as exc:
            raise SandboxUnavailable(f"Servidor sandbox indisponível: {type(exc).__name__}") from exc
        return {"returncode": result.returncode, "stdout": result.stdout[:1000], "stderr": result.stderr[:1000]}

    def checkpoint(self, iteration: int) -> dict[str, str | int]:
        if iteration < 1:
            raise ValueError("Iteração inválida.")
        # Git fica exclusivamente no diretório novo da tarefa, nunca no repositório do usuário.
        if self._exec(["git", "rev-parse", "--is-inside-work-tree"])["returncode"] != 0:
            initialized = self._exec(["git", "init"])
            if initialized["returncode"] != 0:
                return initialized
        added = self._exec(["git", "add", "-A"])
        if added["returncode"] != 0:
            return added
        return self._exec(["git", "-c", "user.name=AetherCore", "-c", "user.email=local@aether.invalid",
                           "commit", "--allow-empty", "-m", f"checkpoint: iter-{iteration}"])

    def rollback(self) -> dict[str, str | int]:
        reset = self._exec(["git", "reset", "--hard", "HEAD"])
        if reset["returncode"] != 0:
            return reset
        return self._exec(["git", "clean", "-fd"])
