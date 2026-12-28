"""Servidor isolado e teste completo com Chromium. Requer o motor iniciado."""
import base64
import os
import subprocess
import time
import uuid
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from matplotlib import get_data_path

port = 3017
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
        account = dict(name="Teste visão", email=f"{uuid.uuid4()}@local.test", password="local-test-1234")
        assert req.post("/api/register",data=account).ok
        csrf = req.get("/api/auth/csrf").json()["csrfToken"]
        req.post("/api/auth/callback/credentials",form={**account,"csrfToken":csrf,"json":"true"})
        assert "nexus-0.7.1" in req.get("/api/models").json()["models"]
        def invalid(model="nexus-0.7.1", **extra):
            chat = req.post("/api/chats", data=dict(model=model)).json()["chat"]
            data = dict(chatId=chat["id"], model=model, content="Teste", requestId=str(uuid.uuid4()),image="data:image/png;base64,YWJj",**extra)
            assert req.post("/api/chat",data=data).status == 400
        invalid()
        invalid(web=True)
        invalid(attachment="texto")
        invalid("nexus-0.6")
        assert req.get("/api/me").json()["credits"] == 100
        screen = browser.new_page(viewport={"width":740,"height":240})
        screen.set_content('<body style="background:#202330;color:white;font:32px monospace;padding:24px">NEXUS • Terminal<br><br>Erro de compilação<br>Código: VTX-4832</body>')
        capture = screen.screenshot()
        screen.close()
        page.goto("/")
        print("Conta pronta",flush=True)
        picker = page.get_by_label("Anexar imagem")
        photo = Path(get_data_path(),"sample_data","grace_hopper.jpg").read_bytes()
        picker.set_input_files(dict(name="foto.jpg",mimeType="image/jpeg",buffer=photo))
        expect(page.get_by_alt_text("Prévia da imagem")).to_be_visible()
        page.get_by_label("Remover imagem").click()
        field = page.get_by_label("Pergunta", exact=True)
        field.evaluate("""(el,b64) => {
          const dt = new DataTransfer();
          dt.items.add(new File([Uint8Array.from(atob(b64), c => c.charCodeAt(0))],"tela.png",{type:"image/png"}));
          el.dispatchEvent(new ClipboardEvent("paste",{clipboardData:dt,bubbles:true,cancelable:true}));
        }""",base64.b64encode(capture).decode())
        def ask(question):
            expect(page.get_by_alt_text("Prévia da imagem")).to_be_visible()
            expect(page.get_by_role("button",name="Pesquisar na web")).to_have_count(0)
            field.fill(question)
            with page.expect_response(lambda r: r.url.endswith("/api/chat"),timeout=125000) as result:
                page.get_by_label("Enviar pergunta").click()
            response = result.value
            assert response.ok, response.text()
            expect(field).to_be_enabled(timeout=125000)
            chats = req.get("/api/chats").json()["chats"]
            active = next(c for c in chats if c["title"].startswith(question[:30]) or c["title"].startswith("Leia somente"))
            saved = req.get("/api/chats/"+active["id"]).json()["chat"]["messages"]
            assert "data:image" not in str(saved) and "não armazenada" in saved[-2]["content"]
            answer = saved[-1]["content"]
            print(answer[:300],flush=True)
            assert "[Resposta interrompida]" not in answer
            return answer.lower()
        assert "4832" in ask("Leia somente o código de erro da captura.")
        picker.set_input_files(dict(name="foto.jpg",mimeType="image/jpeg",buffer=photo))
        answer = ask("O que aparece nesta foto? Descreva a roupa em uma frase sem identificar a pessoa.")
        assert any(word in answer for word in ("uniforme","militar","farda","marinha","naval","insígnia"))
        assert req.get("/api/me").json()["credits"] == 100
        assert req.get("/api/memories").json() == []
        print("OK visão, histórico, isolamento, créditos e validações")
        browser.close()
finally:
    server.terminate()
    server.wait(timeout=15)
    for suffix in ("","-journal","-wal","-shm"):
        Path("prisma",db+suffix).unlink(missing_ok=True)
