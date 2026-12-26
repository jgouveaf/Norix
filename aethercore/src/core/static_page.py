"""Página informativa sem scripts. Só texto estruturado sai do modelo."""
import asyncio
import base64
import json
import os
from html import escape

from playwright.async_api import async_playwright, Error
from pydantic import BaseModel, ConfigDict, Field

from src.core.state import Artifact, ReviewStatus, TaskGraph, TaskStatus


class Page(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    title: str = Field(min_length=1, max_length=90)
    intro: str = Field(min_length=1, max_length=320)
    items: list[str] = Field(min_length=1, max_length=6)

    def render(self):
        if any(not item.strip() or len(item) > 220 for item in self.items):
            raise ValueError("Itens vazios ou acima de 220 caracteres.")
        title = escape(self.title)
        cards = "".join(f"<li>{escape(item)}</li>" for item in self.items)
        return f"""<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>{title}</title><style>
body{{background:#101522;color:#f6f6ff;font:18px/1.55 system-ui;margin:0;overflow-wrap:anywhere}}
main{{max-width:960px;margin:auto;padding:8vh 6vw}}
h1{{font-size:clamp(32px,6vw,64px);line-height:1.1;border-left:6px solid #69ead2;padding-left:20px}}
p{{color:#c3cde2;max-width:65ch}}
ul{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(230px,100%),1fr));gap:16px;padding:0}}
li{{background:#1d263a;border-radius:16px;padding:24px;list-style:none;border-top:2px solid #69ead2}}
</style><main><h1>{title}</h1><p>{escape(self.intro)}</p><ul>{cards}</ul></main></html>"""


async def inspect(html, page):
    async with async_playwright() as driver:
        try:
            browser = await driver.chromium.launch(headless=True)
        except Error:
            browser = await driver.chromium.launch(channel="chrome", headless=True)
        try:
            tab = await browser.new_page(java_script_enabled=False, offline=True)
            errors = []
            tab.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
            for width in (375, 960):
                await tab.set_viewport_size({"width": width, "height": 640})
                await tab.set_content(html)
                if (await tab.title() != page.title or not await tab.locator("h1").is_visible()
                        or await tab.locator("li").all_text_contents() != page.items
                        or await tab.evaluate("document.documentElement.scrollWidth > innerWidth") or errors):
                    raise ValueError(f"Falha de conteúdo, console ou largura em {width}px.")
            return await tab.screenshot(type="png", full_page=True)
        finally:
            await browser.close()


async def create_page(runtime, state, tools, emit):
    if len(state.goal) > 800:
        raise ValueError("Descreva a página em até 800 caracteres.")
    vision = os.getenv("LOCAL_VISION_MODEL")
    if not vision:
        raise ValueError("A revisão exige o modelo visual local.")
    agents = runtime.agents
    llm = agents["architect"].llm
    messages = [{"role": "user", "content": state.goal}]
    calls, observations = [], []
    emit("architect", "start", "Planejando página informativa sem scripts.")
    plan = await agents["architect"].run(state, tools, max_tools=0)
    if not plan.decision.plan:
        raise ValueError("Plano vazio.")
    state.graph = TaskGraph(tasks=plan.decision.plan)
    state.decisions.append(plan.decision.summary)
    messages.append({"role": "architect", "content": plan.decision.model_dump_json()})
    emit("architect", "plan", plan.decision.summary)
    for i in range(1, runtime.max_iterations + 1):
        state.iteration = i
        runtime.memory.save_state(state)
        context = json.dumps([state.goal, state.graph.model_dump(), state.open_issues], ensure_ascii=False)
        raw = await llm.complete([
            {"role": "system", "content": "Você escreve uma página informativa em português. Retorne apenas JSON com title (até 90 caracteres), intro (até 320) e items (lista de 1 a 6 textos curtos de até 220 caracteres). Sem HTML. Não invente dados."},
            {"role": "user", "content": context}], response_format={"type":"json_object"}, max_tokens=512)
        messages.append({"role":"builder", "content":raw})
        try:
            page = Page.model_validate_json(raw)
            html = page.render()
        except ValueError:
            state.open_issues = ["Corrija o formato JSON e respeite os limites de texto."]
            emit("builder", "invalid", state.open_issues[0])
            continue
        result = tools.files.write(f"versao-{i}.html", html)
        calls.append({"name":"filesystem_write", "result":result})
        emit("builder", "result", page.title)
        png = await asyncio.wait_for(inspect(tools.files.read(result["path"]), page), 45)
        (tools.files.root / f"qa-{i}.png").write_bytes(png)
        observations.append(f"Rodada {i} passou em 375 e 960 px, sem erro de console.")
        emit("qa_critic", "browser", observations[-1])
        review = await llm.complete([
            {"role":"system","content":"Revise a captura e o pedido. Só aprove se o conteúdo atender ao pedido e estiver legível. Recuse funcionalidades além de texto estático. Responda em JSON com review (APPROVED ou REJECTED) e summary (motivo breve em português)."},
            {"role":"user","content":[{"type":"text","text":state.goal},
                {"type":"image_url","image_url":{"url":"data:image/png;base64,"+base64.b64encode(png).decode()}}]}],
            profile="vision", model=vision, response_format={"type":"json_object"}, max_tokens=256)
        from src.core.state import AgentDecision
        verdict = AgentDecision.model_validate_json(review)
        messages.append({"role":"qa_critic", "content":review})
        state.last_review = verdict.review
        state.decisions.append(verdict.summary)
        if verdict.review is ReviewStatus.APPROVED and not verdict.failures and not verdict.open_issues:
            saved = tools.files.write("index.html", html)
            state.artifacts = [Artifact(path="index.html", description=page.title, sha256=saved["sha256"])]
            for item in state.graph.tasks:
                item.done = True
            state.open_issues.clear()
            state.status = TaskStatus.APPROVED
            runtime.trajectories.save(state, messages, calls, observations)
            emit("qa_critic", "approved", verdict.summary)
            return
        state.open_issues = [verdict.summary, *verdict.failures, *verdict.open_issues]
        emit("qa_critic", "rejected", verdict.summary)
    state.status = TaskStatus.BLOCKED
    emit("orchestrator", "blocked", "Limite de rodadas atingido.")
