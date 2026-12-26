"""Despacho tipado de ferramentas para uma tarefa isolada."""
from __future__ import annotations

import asyncio
from pathlib import Path

from src.tools.browser import BrowserTool
from src.tools.filesystem import WorkspaceFiles
from src.tools.sandbox_sh import DockerSandbox
from src.tools.search import LocalSearch


class ToolRegistry:
    def __init__(self, task_id: str, workspace: Path, container: str):
        task_root = workspace.resolve() / task_id
        task_root.mkdir(parents=True, exist_ok=True)
        self.files = WorkspaceFiles(task_root)
        self.sandbox = DockerSandbox(container, task_id)
        self.browser = BrowserTool(task_root)
        self.searcher = LocalSearch()

    @staticmethod
    def requires_approval(name: str) -> bool:
        return name in {"deploy_external", "delete_external", "authenticated_post"}

    async def call(self, name: str, args: dict) -> dict | str | list:
        if name == "filesystem_read":
            return {"content": self.files.read(str(args["path"]))}
        if name == "filesystem_write":
            return self.files.write(str(args["path"]), str(args["content"]))
        if name == "sandbox_run":
            return await asyncio.to_thread(self.sandbox.run, str(args["command"]))
        if name == "sandbox_test":
            return await asyncio.to_thread(self.sandbox.run, str(args["command"]), qa=True)
        if name == "sandbox_start_server":
            return await asyncio.to_thread(self.sandbox.start_server, str(args["command"]))
        if name == "browser_inspect":
            return await self.browser.inspect(str(args.get("url", "http://127.0.0.1:8765")), local_only=True)
        if name == "browser_read":
            result = await self.browser.inspect(str(args["url"]), local_only=False)
            result.pop("screenshot_base64", None)
            return result
        if name == "search":
            return await self.searcher.search(str(args["query"]))
        if self.requires_approval(name):
            raise ValueError("Ferramenta reservada para aprovação humana; execução indisponível.")
        raise ValueError("Ferramenta desconhecida.")
