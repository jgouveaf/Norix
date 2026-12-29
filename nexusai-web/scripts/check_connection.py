"""Servidor isolado e teste completo com Chromium. Requer o motor iniciado."""
import os
import subprocess
import time
import uuid
from pathlib import Path
from playwright.sync_api import sync_playwright, expect


port = 3022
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
        account = dict(name="Teste Conexão", email=f"{uuid.uuid4()}@local.test", password="local-test-1234")
        assert req.post("/api/register",data=account).ok
        csrf = req.get("/api/auth/csrf").json()["csrfToken"]
        req.post("/api/auth/callback/credentials",form={**account,"csrfToken":csrf,"json":"true"})
        page.route("**/api/models",lambda route: route.abort(),times=1)
        page.goto("/")
        field = page.get_by_label("Pergunta",exact=True)
        expect(field).to_be_enabled(timeout=45000)
        expect(page.locator("main")).not_to_contain_text("Failed to fetch")
        page.route("**/api/chat",lambda route: route.abort(),times=1)
        field.fill("18 + 7")
        field.press("Enter")
        expect(page.locator("main")).to_contain_text("Seu texto foi preservado",timeout=20000)
        expect(field).to_have_value("18 + 7")
        send = page.get_by_label("Enviar pergunta",exact=True)
        expect(send).to_be_enabled(timeout=30000)
        with page.expect_response("**/api/chat",timeout=90000) as reply:
            field.press("Enter")
        chat = reply.value.request.post_data_json["chatId"]
        expect(page.locator("main")).to_contain_text("25",timeout=30000)
        expect(field).to_be_enabled()
        count = []
        def disconnect_after_save(route):
            count.append(1)
            response = route.fetch(timeout=90000)
            assert response.ok
            route.abort()
        page.route("**/api/chat",disconnect_after_save)
        field.fill("Me chamo Rafa")
        field.press("Enter")
        expect(page.locator("main")).to_contain_text("Prazer, Rafa",timeout=100000)
        expect(field).to_have_value("")
        assert len(count)==1
        rows = req.get("/api/chats/"+chat).json()["chat"]["messages"]
        assert len(rows)==4 and rows[-2]["content"]=="Me chamo Rafa"
        print("OK modelos, rascunho, falha após gravação, sem reenvio duplicado")
        browser.close()

finally:
    server.terminate()
    server.wait(timeout=15)
    for suffix in ("","-journal","-wal","-shm"):
        Path("prisma",db+suffix).unlink(missing_ok=True)
