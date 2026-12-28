"""Servidor isolado e teste completo com Chromium. Requer o motor iniciado."""
import os
import subprocess
import time
import uuid
from pathlib import Path
from playwright.sync_api import sync_playwright, expect


port = 3019
base = f"http://127.0.0.1:{port}"
db = "check-" + uuid.uuid4().hex + ".db"
env = dict(os.environ, DATABASE_URL="file:./"+db, NEXTAUTH_URL=base)
Path("prisma", db).touch()
subprocess.run(["node","node_modules/prisma/build/index.js","migrate","deploy"],env=env,check=True)
server = subprocess.Popen(["node","node_modules/next/dist/bin/next","start","--hostname","127.0.0.1","--port",str(port)], env=env)
try:
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(base_url=base)
        req = page.request
        for _ in range(60):
            if server.poll() is not None:
                raise RuntimeError("Servidor de teste parou")
            try:
                if req.get("/login").ok:
                    break
            except Exception:
                time.sleep(.5)
        account = dict(name="Teste de revisão", email=f"{uuid.uuid4()}@local.test", password="local-test-1234")
        assert req.post("/api/register",data=account).ok
        csrf = req.get("/api/auth/csrf").json()["csrfToken"]
        req.post("/api/auth/callback/credentials",form={**account,"csrfToken":csrf,"json":"true"})
        page.goto("/")
        toggle = page.get_by_role("button", name="Planejar e revisar")
        expect(toggle).to_be_visible(timeout=20000)
        toggle.click()
        expect(toggle).to_have_attribute("aria-pressed", "true")
        expect(page.get_by_role("button", name="Criar imagem")).to_have_count(0)
        field = page.get_by_label("Pergunta", exact=True)
        expect(field).to_have_attribute("maxlength", "1500")
        field.fill("Proponha dois passos para testar uma calculadora com soma e subtração.")
        with page.expect_response("**/api/chat", timeout=240000) as reply:
            field.press("Enter")
        assert reply.value.ok, reply.value.text()
        assert reply.value.request.post_data_json["review"] is True
        expect(toggle).to_be_enabled(timeout=180000)
        alerts = page.locator("main").get_by_role("alert").all_text_contents()
        assert not alerts, alerts
        expect(page.locator("main")).to_contain_text("Verifica", ignore_case=True)
        chat_id = reply.value.request.post_data_json["chatId"]
        messages = req.get("/api/chats/" + chat_id).json()["chat"]["messages"]
        assert len(messages) == 2 and messages[1]["role"] == "assistant"
        text = messages[1]["content"]
        assert "rascunho preliminar" not in text.lower()
        toggle.click()
        expect(field).to_have_attribute("placeholder", "Pergunte ou descreva a imagem que quer criar…")
        print("OK Chromium", text[:180])
        browser.close()

finally:
    server.terminate()
    server.wait(timeout=15)
    for suffix in ("","-journal","-wal","-shm"):
        Path("prisma",db+suffix).unlink(missing_ok=True)
