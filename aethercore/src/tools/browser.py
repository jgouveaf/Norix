"""Inspeção de páginas com Playwright, screenshot e erros de console."""
from __future__ import annotations

import base64
import ipaddress
from pathlib import Path
from urllib.parse import urlparse

from playwright.async_api import Error as PlaywrightError, async_playwright


def checked_url(url: str, local_only: bool) -> str:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("URL inválida.")
    host = parsed.hostname
    if local_only:
        if host not in {"localhost", "127.0.0.1"} or parsed.port != 8765 or parsed.scheme != "http":
            raise ValueError("QA só pode abrir a página do sandbox em 127.0.0.1:8765.")
    else:
        if parsed.scheme != "https":
            raise ValueError("Pesquisa externa exige HTTPS.")
        try:
            address = ipaddress.ip_address(host)
        except ValueError:
            address = None
        if address and not address.is_global:
            raise ValueError("Endereço privado bloqueado na pesquisa.")
    return url


class BrowserTool:
    def __init__(self, screenshot_root: Path):
        self.screenshot_root = screenshot_root.resolve()
        self.screenshot_root.mkdir(parents=True, exist_ok=True)

    async def inspect(self, url: str, local_only: bool = True) -> dict:
        checked_url(url, local_only)
        qa_origin = "http://" + urlparse(url).netloc if local_only else ""
        async with async_playwright() as playwright:
            try:
                browser = await playwright.chromium.launch(headless=True)
            except PlaywrightError as exc:
                if "Executable doesn't exist" not in str(exc):
                    raise
                # O Chrome instalado também usa Chromium e evita download duplicado no Windows.
                browser = await playwright.chromium.launch(channel="chrome", headless=True)
            try:
                page = await browser.new_page(viewport={"width": 1280, "height": 800})
                async def guard(route):
                    target = route.request.url
                    if target.startswith(("data:", "blob:")):
                        await route.continue_()
                        return
                    try:
                        checked_url(target, local_only)
                        if local_only and ("http://" + urlparse(target).netloc) != qa_origin:
                            raise ValueError("Requisição saiu do sandbox.")
                    except ValueError:
                        await route.abort()
                        return
                    await route.continue_()
                await page.route("**/*", guard)
                errors: list[str] = []
                page.on("console", lambda msg: errors.append(msg.text[:500]) if msg.type == "error" else None)
                page.on("pageerror", lambda exc: errors.append(str(exc)[:500]))
                response = await page.goto(url, wait_until="networkidle", timeout=20_000)
                screenshot = await page.screenshot(type="png", full_page=False)
                if len(screenshot) > 2_000_000:
                    raise ValueError("Screenshot grande demais.")
                target = self.screenshot_root / "qa-screenshot.png"
                target.write_bytes(screenshot)
                return {"url": page.url, "status": response.status if response else 0,
                        "title": await page.title(), "text": (await page.locator("body").inner_text())[:6000],
                        "console_errors": errors[:20], "screenshot_path": str(target),
                        "screenshot_base64": base64.b64encode(screenshot).decode("ascii")}
            finally:
                await browser.close()
