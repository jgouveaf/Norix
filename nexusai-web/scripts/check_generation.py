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
        field = page.get_by_label("Pergunta",exact=True)
        expect(field).to_be_enabled(timeout=30000)
        expect(page.get_by_role("button",name="Criar imagem",exact=True)).to_have_count(0)
        expect(page.get_by_label("Formato")).to_have_count(0)
        sonic = os.getenv("NEXUS_TEST_SONIC") == "1"
        title = "Crie a imagem do Sonic" if sonic else "Manda uma imagem horizontal em guache de um farol vermelho numa ilha rochosa ao pôr do sol"
        size = (512,512) if sonic else (640,384)
        if sonic:
            # Sementes fixas só no teste para comparar as mesmas cenas entre versões.
            seeds = iter([9701,9702])
            def fixed_seed(route):
                import json
                payload = route.request.post_data_json
                assert "seed" not in payload
                route.continue_(post_data=json.dumps({**payload,"seed":next(seeds)}))
            page.route("**/api/images", fixed_seed)
            review = page.get_by_role("button",name="Planejar e revisar",exact=True)
            review.click()
        field.fill(title)
        started = time.monotonic()
        page.on("request", lambda r: print("Envio",r.url,flush=True) if r.method=="POST" else None)
        page.on("requestfailed",lambda r: print("Falha",r.url,r.failure,flush=True))
        page.on("pageerror",lambda e: print("Erro",e,flush=True))
        print("Renderizando",flush=True)
        with page.expect_response(lambda r:r.url.endswith(("/api/images","/api/chat")),timeout=330000) as result:
            field.press("Enter")
            if os.getenv("NEXUS_TEST_QUEUE"):
                import json
                import sys
                sys.path.insert(0, str(Path.cwd()))
                from native_engine.gpu_slot import gpu_slot
                # Confirma que o renderizador já tomou a GPU antes de enviar o chat.
                for _ in range(300):
                    try:
                        with gpu_slot(timeout=0):
                            pass
                    except TimeoutError:
                        page.wait_for_timeout(4500)
                        try:
                            with gpu_slot(timeout=0):
                                pass
                        except TimeoutError:
                            break
                    page.wait_for_timeout(200)
                else:
                    raise AssertionError("Não observou uso da GPU")

                def ask(text):
                    payload = dict(chatId=chat("nexus-1.3"),model="nexus-1.3",content=text,requestId=str(uuid.uuid4()))
                    start = time.monotonic()
                    r = req.post("/api/chat", data=payload, timeout=220000)
                    assert r.ok, r.text()
                    print(text, round(time.monotonic()-start, 2), r.text()[:140], flush=True)
                    events = [json.loads(line) for line in r.text().splitlines()]
                    return "".join(e["text"] for e in events if e["type"] == "delta")

                assert "59,50" in ask("Noryzi, quanto é 17% de 350?")
                try:
                    with gpu_slot(timeout=0):
                        raise AssertionError("Render já terminou antes da pergunta")
                except TimeoutError:
                    pass
                queued = time.monotonic()
                assert "Noryzi" in ask("Qual é o seu nome? Responda só com o nome.")
                print("Resposta geral com espera:",round(time.monotonic()-queued,2),flush=True)
        response = result.value
        assert response.url.endswith("/api/images") and response.ok, response.text()
        payload = response.request.post_data_json
        output = response.json()
        assert output["credits"] == 0
        assert req.get("/api/chats/"+payload["chatId"]).json()["chat"]["model"] == "nexus-1.3"
        print(f"Tempo no chat: {time.monotonic()-started:.2f} s",flush=True)
        assert (sonic or "Guache" in output["message"]["content"]) and "2 passos" in output["message"]["content"]
        url = "/api/images?id="+output["message"]["id"]
        link = page.get_by_role("link",name="Baixar PNG")
        expect(link).to_be_visible(timeout=20000)
        assert req.post("/api/images",data=payload).status == 409
        assert req.get("/api/me").json()["credits"] == 0
        with page.expect_download() as download:
            link.click()
        raw = req.get(url).body()
        assert download.value.suggested_filename.startswith("noryzi-")
        assert raw == Path(download.value.path()).read_bytes()
        image = Image.open(io.BytesIO(raw))
        assert image.format == "PNG" and image.size == size
        assert sum(count > 0 for count in image.convert("L").histogram()) > 50
        if os.environ.get("NEXUS_TEST_OUTPUT"):
            Path(os.environ["NEXUS_TEST_OUTPUT"]).write_bytes(raw)
        print("PNG",len(raw),image.size,flush=True)
        assert response.headers["x-nexus-renderer"] == "cold"
        if sonic:
            expect(review).to_have_attribute("aria-pressed","true")
            review.click()
            web = page.get_by_role("button",name="Pesquisar na web",exact=True)
            web.click()
        second = title if sonic else "Manda uma imagem horizontal em guache de uma cabana azul na neve"
        field.fill(second)
        started = time.monotonic()
        with page.expect_response(lambda r:r.url.endswith(("/api/images","/api/chat")),timeout=360000) as result:
            field.press("Enter")
        again = result.value
        assert again.url.endswith("/api/images") and again.ok, again.text()
        if sonic:
            page.unroute("**/api/images", fixed_seed)
            expect(web).to_have_attribute("aria-pressed","false")
        assert again.headers["x-nexus-renderer"] == "warm"
        print(f"Reuso no chat: {time.monotonic()-started:.2f} s",flush=True)
        url2 = "/api/images?id="+again.json()["message"]["id"]
        raw2 = req.get(url2).body()
        assert raw2 != raw and Image.open(io.BytesIO(raw2)).size == size
        if sonic and os.environ.get("NEXUS_TEST_OUTPUT"):
            Path(os.environ["NEXUS_TEST_OUTPUT"]).with_suffix(".web.png").write_bytes(raw2)
        expect(link).to_have_count(2)
        page.reload()
        page.get_by_text(title[:26],exact=False).first.click(timeout=20000)
        expect(link).to_have_count(2,timeout=20000)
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
