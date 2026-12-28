"""Servidor isolado e teste completo com Chromium. Requer o motor iniciado."""
import os
import subprocess
import time
import uuid
from pathlib import Path
from playwright.sync_api import sync_playwright, expect


port = 3020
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
        account = dict(name="Teste Escola", email=f"{uuid.uuid4()}@local.test", password="local-test-1234")
        assert req.post("/api/register",data=account).ok
        csrf = req.get("/api/auth/csrf").json()["csrfToken"]
        req.post("/api/auth/callback/credentials",form={**account,"csrfToken":csrf,"json":"true"})
        page.goto("/")
        page.get_by_role("button", name="Experimentar Nexus Escola", exact=False).click(timeout=30000)
        field = page.get_by_label("Exercício", exact=True)
        expect(field).to_have_attribute("maxlength","240")
        for question,expected in [
            ("Qual o plural de livro?", "livros"),
            ("Ana estudou na escola às 9h. Onde foi?", "escola"),
            ("18 + 7", "25"),
            ("len('casa')", "4"),
            ("Quanto é 12 / 0?", "Não consegui"),
        ]:
            if expected == "Não consegui":
                field.fill(question)
            elif expected == "livros":
                page.get_by_role("button", name=question, exact=True).click()
            else:
                field.fill(question)
            with page.expect_response("**/api/chat",timeout=90000) as reply:
                field.press("Enter")
            assert reply.value.ok, reply.value.status
            data = reply.value.request.post_data_json
            assert data["model"] == "nexus-escola-0.9.3"
            expect(field).to_be_enabled(timeout=90000)
            messages = req.get("/api/chats/"+data["chatId"]).json()["chat"]["messages"]
            answer = messages[-1]["content"]
            print(question,answer,flush=True)
            assert messages[-1]["role"]=="assistant" and answer.startswith(expected)
            expect(page.locator("main")).to_contain_text(expected)
        assert len(messages)==10
        print("OK Escola")
        browser.close()

finally:
    server.terminate()
    server.wait(timeout=15)
    for suffix in ("","-journal","-wal","-shm"):
        Path("prisma",db+suffix).unlink(missing_ok=True)
