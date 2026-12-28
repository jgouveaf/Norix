"""Servidor isolado e teste completo com Chromium. Requer o motor iniciado."""
import io
import sqlite3
import os
import subprocess
import time
import uuid
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from PIL import Image

port = 3018
base = f"http://127.0.0.1:{port}"
db = "check-" + uuid.uuid4().hex + ".db"
env = dict(os.environ, DATABASE_URL="file:./"+db, NEXTAUTH_URL=base)
if os.getenv("NEXUS_TEST_NO_MODEL") == "1":
    env["NEXUS_IMAGE_MODEL"] = str(Path("prisma",db+".missing").resolve())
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
        account = dict(name="Teste PNG", email=f"{uuid.uuid4()}@local.test", password="local-test-1234")
        assert req.post("/api/register",data=account).ok
        csrf = req.get("/api/auth/csrf").json()["csrfToken"]
        req.post("/api/auth/callback/credentials",form={**account,"csrfToken":csrf,"json":"true"})
        assert "nexus-0.8.1" in req.get("/api/models").json()["models"]
        with sqlite3.connect(Path("prisma",db)) as conn:
            conn.execute('UPDATE User SET credits=0 WHERE email=?', (account["email"],))
        conn.close()
        def chat(model):
            return req.post("/api/chats",data={"model":model}).json()["chat"]["id"]
        old = chat("nexus-0.7.1")
        data = dict(chatId=old,prompt="abacaxi",requestId=str(uuid.uuid4()))
        assert req.post("/api/images",data=data).status == 400
        data["chatId"] = chat("nexus-0.8.1")
        for invalid in ({"prompt":" "},{"steps":3},{"format":"invalid"},{"style":"unknown"},{"seed":-1},{"seed":2147483648}):
            assert req.post("/api/images",data={**data,**invalid}).status == 400
        assert req.get("/api/me").json()["credits"] == 0
        if os.getenv("NEXUS_TEST_NO_MODEL") == "1":
            assert req.post("/api/images",data=data).status == 503
            assert req.get("/api/me").json()["credits"] == 0
            assert not req.get("/api/chats/"+data["chatId"]).json()["chat"]["messages"]
            print("OK modelo ausente sem cobrança nem mensagens")
            browser.close()
            raise SystemExit(0)
        page.goto("/")
        button = page.get_by_role("button",name="Criar imagem",exact=True)
        button.click(timeout=30000)
        expect(page.get_by_role("button",name="Pesquisar na web")).to_have_count(0)
        field = page.get_by_label("Pergunta",exact=True)
        expect(page.get_by_text("Seu saldo")).to_have_count(0)
        page.get_by_label("Formato").select_option("landscape")
        page.get_by_label("Estilo").select_option("gouache")
        page.get_by_label("Semente").fill("801")
        field.fill("A tiny red lighthouse on a rocky island, deep blue sea at sunset, gouache illustration")
        print("Renderizando",flush=True)
        with page.expect_response(lambda r:r.url.endswith("/api/images"),timeout=330000) as result:
            page.get_by_label("Gerar imagem",exact=True).click()
        response = result.value
        assert response.ok, response.text()
        payload = response.request.post_data_json
        output = response.json()
        assert output["credits"] == 0
        assert "Semente 801" in output["message"]["content"] and "4 passos" in output["message"]["content"]
        url = "/api/images?id="+output["message"]["id"]
        link = page.get_by_role("link",name="Baixar PNG")
        expect(link).to_be_visible(timeout=20000)
        assert req.post("/api/images",data=payload).status == 409
        assert req.get("/api/me").json()["credits"] == 0
        with page.expect_download() as download:
            link.click()
        raw = req.get(url).body()
        assert raw == Path(download.value.path()).read_bytes()
        image = Image.open(io.BytesIO(raw))
        assert image.format == "PNG" and image.size == (640,384)
        assert sum(count > 0 for count in image.convert("L").histogram()) > 50
        if os.environ.get("NEXUS_TEST_OUTPUT"):
            Path(os.environ["NEXUS_TEST_OUTPUT"]).write_bytes(raw)
        print("PNG",len(raw),image.size,flush=True)
        page.reload()
        page.get_by_text("A tiny red lighthouse",exact=False).first.click(timeout=20000)
        expect(link).to_be_visible(timeout=20000)
        other = browser.new_context(base_url=base).request
        assert other.get(url).status == 401
        account["email"] = f"{uuid.uuid4()}@local.test"
        assert other.post("/api/register",data=account).ok
        csrf = other.get("/api/auth/csrf").json()["csrfToken"]
        other.post("/api/auth/callback/credentials",form={**account,"csrfToken":csrf,"json":"true"})
        assert other.get(url).status == 404
        assert other.post("/api/images",data=payload).status == 404
        if os.getenv("NEXUS_TEST_PORTRAIT"):
            variant = {**payload,"requestId":str(uuid.uuid4()),"format":"portrait","steps":2,"style":"natural"}
            extra = req.post("/api/images",data=variant,timeout=330000)
            assert extra.ok, extra.text()
            extra_raw = req.get("/api/images?id="+extra.json()["message"]["id"]).body()
            assert Image.open(io.BytesIO(extra_raw)).size == (384,640)
            assert req.get("/api/me").json()["credits"] == 0
            print("OK retrato e dois passos",flush=True)
        assert req.delete("/api/chats/"+payload["chatId"]).ok
        assert req.get(url).status == 404
        print("OK geração local, download, histórico, saldo zero, isolamento e exclusão")
        browser.close()
finally:
    server.terminate()
    server.wait(timeout=15)
    for suffix in ("","-journal","-wal","-shm"):
        Path("prisma",db+suffix).unlink(missing_ok=True)
