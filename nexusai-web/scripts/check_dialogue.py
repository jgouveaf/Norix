"""Servidor isolado e teste completo com Chromium. Requer o motor iniciado."""
import os
import subprocess
import time
import uuid
from pathlib import Path
from playwright.sync_api import sync_playwright, expect


port = 3021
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
        account = dict(name="Teste Conversa", email=f"{uuid.uuid4()}@local.test", password="local-test-1234")
        assert req.post("/api/register",data=account).ok
        csrf = req.get("/api/auth/csrf").json()["csrfToken"]
        req.post("/api/auth/callback/credentials",form={**account,"csrfToken":csrf,"json":"true"})
        page.goto("/app" if os.getenv("NEXUS_HUD") else "/")
        field = page.get_by_label("Pergunta", exact=True)
        expect(field).to_be_enabled(timeout=40000)
        expect(page.locator("select[aria-label=\"Recurso NEXUS\"]")).to_have_value("nexus-0.9.8")
        if os.getenv("NEXUS_HUD"):
            assert req.get("/manifest.webmanifest").json()["start_url"]=="/app"
            expect(page.get_by_text("Pronto",exact=True)).to_be_visible()
            page.screenshot(path=str(Path(os.environ["TEMP"])/"hud098.png"))
            page.set_viewport_size({"width":390,"height":844})
            assert page.evaluate("document.body.scrollWidth <= innerWidth")
            page.get_by_role("button",name="Abrir menu").click()
            expect(page.get_by_role("button",name="Novo chat")).to_be_visible()
            page.get_by_role("button",name="Fechar menu").last.click()
            page.wait_for_function("document.querySelector('aside').getBoundingClientRect().right <= 1")
            page.screenshot(path=str(Path(os.environ["TEMP"])/"hud098-mobile.png"))
            # Teste determinístico sem microphone ou pacote de fala instalado.
            page.evaluate("() => {window.SpeechRecognition=undefined;window.webkitSpeechRecognition=undefined}")
            page.get_by_role("button",name="Falar",exact=True).click()
            expect(page.locator(".nxpanel [role=alert]")).to_be_visible(timeout=10000)
            page.get_by_role("button",name="Fechar aviso").click()
            page.set_viewport_size({"width":1280,"height":720})
        body = ("A turma registrou o crescimento das plantas. " * 80 +
                "A bióloga entregou o relatório na biblioteca. " +
                "Os alunos prepararam a apresentação. " * 46)
        for question,expected in [
            ("Me chamo Rafa", "Prazer, Rafa"),
            ("18 + 7", "25"),
            ("Não entendi", "21 + 4 = 25"),
            ("Preciso de uma função para calcular o dobro", "def dobro(n)"),
            ("E o triplo?", "def triplo(n)"),
            (body+"Onde a bióloga entregou o relatório?", "biblioteca"),
            ("Onde a bióloga entregou o relatório?", "biblioteca"),
            ("Valeu!", "De nada"),
            ("Meu orçamento é de 300 reais", "300,00"),
            ("Gastei 80 com peças", "220,00"),
            ("Meu projeto se chama Farol", "Farol"),
            ("Corrija peças para 95", "205,00"),
            ("E se eu gastar mais 50?", "155,00"),
            ("Qual o saldo?", "205,00"),
            ("Como se chama meu projeto?", "Farol"),
            ("Crie um programa em Python para notas", "def analisar_notas"),
            ("Agora para a turma inteira", "def avaliar_turma"),
            ("Inclua testes", "def testar_notas"),
            ("Na lista [4, 2, 2, 7], pegue os pares, remova duplicados e some", "resultado é **6**"),
            ("Agora em Python", "return sum(dados)"),
            ("Tenho 300 reais, comprei 3 livros de 42,90 e 2 cadernos de 15, desconto de 10%, frete de 12, em 3 parcelas. Quanto sobra?", "145,17"),
            ("E se o frete for 8 reais?", "149,17"),
            ("Agora em Python", "def compra("),
            ("Na lista [12, 15, 18, 19], filtre múltiplos de 3 e ao menos 15", "[15, 18]"),
            ("Agora em Python", "def analisar("),
        ]:
            field.fill(question)
            with page.expect_response("**/api/chat",timeout=90000) as reply:
                field.press("Enter")
            assert reply.value.ok, reply.value.status
            data = reply.value.request.post_data_json
            expect(field).to_be_enabled(timeout=90000)
            messages = req.get("/api/chats/"+data["chatId"]).json()["chat"]["messages"]
            answer = messages[-1]["content"]
            print(expected, answer[:155],flush=True)
            assert messages[-1]["role"]=="assistant" and expected in answer and "pesos próprios" in answer
            expect(page.locator("main")).to_contain_text(expected.replace("**",""))
        assert len(messages)==50 and "def avaliar_turma" in messages[-15]["content"] and "dict.fromkeys" in messages[-11]["content"] and "frete=800" in messages[-5]["content"] and "x >= 15" in answer
        if os.getenv("NEXUS_HUD"):
            expect(page.get_by_role("button",name="Ouvir",exact=True)).to_be_enabled()
            page.screenshot(path=str(Path(os.environ["TEMP"])/"hud098-answer.png"))
        print("OK conversa direta")
        browser.close()

finally:
    server.terminate()
    server.wait(timeout=15)
    for suffix in ("","-journal","-wal","-shm"):
        Path("prisma",db+suffix).unlink(missing_ok=True)
