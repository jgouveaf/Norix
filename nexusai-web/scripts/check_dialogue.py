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
        expect(page.locator("select[aria-label=\"Recurso Noryzi\"]")).to_have_value("nexus-1.3")
        if os.getenv("NEXUS_HUD"):
            manifest = req.get("/manifest.webmanifest").json()
            assert manifest["start_url"] == "/app" and manifest["name"] == "Noryzi"
            expect(page).to_have_title("Noryzi")
            expect(page.get_by_role("heading", name="Noryzi", exact=True)).to_be_visible()
            expect(page.get_by_text("Pronto",exact=True)).to_be_visible()
            page.screenshot(path=str(Path(os.environ["TEMP"])/"hud099.png"))
            page.set_viewport_size({"width":390,"height":844})
            assert page.evaluate("document.body.scrollWidth <= innerWidth")
            page.get_by_role("button",name="Abrir menu").click()
            expect(page.get_by_role("button",name="Novo chat")).to_be_visible()
            page.get_by_role("button",name="Fechar menu").last.click()
            page.wait_for_function("document.querySelector('aside').getBoundingClientRect().right <= 1")
            page.screenshot(path=str(Path(os.environ["TEMP"])/"hud099-mobile.png"))
            # Teste determinístico sem microphone ou pacote de fala instalado.
            page.evaluate("() => {window.SpeechRecognition=undefined;window.webkitSpeechRecognition=undefined}")
            page.get_by_role("button",name="Falar",exact=True).click()
            expect(page.locator(".nxpanel [role=alert]")).to_be_visible(timeout=10000)
            page.get_by_role("button",name="Fechar aviso").click()
            page.set_viewport_size({"width":1280,"height":720})
            for label,snippet in [("Revisar Python","~~~python"),("Criar imagem","Crie uma imagem"),("Resolver por etapas","separe os pares")]:
                page.get_by_role("button",name=label,exact=True).click()
                assert snippet in field.input_value()
                if label=="Revisar Python":
                    field.press_sequentially("pass")
                    assert "\npass\n~~~" in field.input_value()
                field.fill("")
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
            ("Use [1, 2, 2, 4, 7], separe os pares, tire os repetidos, dobre e some", "**12**"),
            ("Na verdade, calcule a média", "**6**"),
            ("Me manda isso em Python", "def resolver("),
            ("Revise meu código\n~~~python\ndef somar(x,y): return x+y\nsomar(1)\n~~~\n~~~python\ndef teste():\n    return 1\n    print(2)\n~~~","inalcançável"),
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
            assert messages[-1]["role"]=="assistant" and expected in answer and ("análise estática local" if expected=="inalcançável" else "pesos próprios") in answer
            expect(page.locator("main")).to_contain_text(expected.replace("**",""))
        assert len(messages)==58 and "faltam argumentos y" in answer
        messages=messages[:50]
        answer=messages[-1]["content"]
        assert len(messages)==50 and "def avaliar_turma" in messages[-15]["content"] and "dict.fromkeys" in messages[-11]["content"] and "frete=800" in messages[-5]["content"] and "x >= 15" in answer
        if os.getenv("NEXUS_HUD"):
            expect(page.locator(".nxorigin")).to_have_text("Análise local")
            expect(page.get_by_role("button",name="Ouvir",exact=True)).to_be_enabled()
            page.screenshot(path=str(Path(os.environ["TEMP"])/"hud099-answer.png"))
        source = "def combinar(x,y): return x+y\n"+"# dados\n"*510+"combinar(2)\n"
        page.locator('input[accept*=".py"]').set_input_files({"name":"inteiro.py","mimeType":"text/plain","buffer":source.encode()})
        expect(page.get_by_text("para analisar o arquivo inteiro",exact=False)).to_be_visible(timeout=20000)
        field.fill("Revise o código")
        with page.expect_response("**/api/chat",timeout=90000) as review:
            field.press("Enter")
        assert review.value.ok, review.value.status
        expect(page.locator("main")).to_contain_text("Linha 512",timeout=20000)
        expect(page.locator("main")).to_contain_text("definição da linha 1")
        expect(page.locator("main .prose-nexus").last).to_contain_text("inteiro.py · parte 1/1")
        for question, expected in [("Noryzi, aplique 12,5% de desconto em 240", "210,00"),
                                   ("E se for 20%?", "192,00"),
                                   ("Agora em Python", "calcular(240, 20)"),
                                   ("Saí às 23:40 e levei 35 minutos", "00:15 do dia seguinte"),
                                   ("Na verdade, levei 50 minutos", "00:30 do dia seguinte"),
                                   ("Como você chegou nisso?", "23:40 + 50 min")]:
            field.fill(question)
            with page.expect_response("**/api/chat", timeout=30000) as reply:
                field.press("Enter")
            assert reply.value.ok
            expect(page.locator("main")).to_contain_text(expected)
            expect(field).to_be_enabled()
        print("OK conversa direta, revisão de arquivo e porcentagens")
        for question, expected in [
            ("Meu projeto se chama Brisa.", "Brisa"),
            ("Agora ele se chama Horizonte.", "Horizonte"),
            ("qual o nome do meu porjeto msm?", "Horizonte"),
            ("Esquece esse assunto.", "histórico continua salvo"),
            ("Como se chama meu projeto?", "qual projeto")]:
            field.fill(question)
            with page.expect_response("**/api/chat",timeout=30000) as answer:
                field.press("Enter")
            assert answer.value.ok
            expect(field).to_be_enabled(timeout=30000)
            expect(page.locator("main .prose-nexus").last).to_contain_text(expected)
        print("OK 1.3 correção, digitação e mudança de assunto",flush=True)
        if os.getenv("NORYZI_EVAL"):
            with page.expect_response("**/api/feedback") as rated:
                page.get_by_role("button",name="👎 Errou").last.click()
            assert rated.value.ok
            if os.getenv("NEXUS_HUD"):
                page.get_by_role("button",name="Abrir menu",exact=True).click()
            page.get_by_role("link",name="Avaliações",exact=True).click()
            item = page.locator("article").first
            expect(item).to_contain_text("Como se chama meu projeto?")
            item.get_by_role("textbox").fill("Pedir esclarecimento")
            with page.expect_response("**/api/feedback") as saved:
                item.get_by_role("button",name="Em ajuste",exact=True).click()
            assert saved.value.ok
            page.reload()
            expect(item.get_by_role("textbox")).to_have_value("Pedir esclarecimento")
            page.get_by_text("Gabarito de linguagem",exact=False).first.click()
            expect(page.locator("details details")).to_have_count(28)
            page.set_viewport_size({"width":390,"height":844})
            assert page.evaluate("document.body.scrollWidth <= innerWidth")
            print("OK painel, feedback, persistência e gabarito",flush=True)
            page.goto("/app")
        if os.getenv("NORYZI_WEB"):
            toggle = page.get_by_role("button",name="Pesquisar na web",exact=True)
            field.fill("Pesquise nos meus arquivos")
            expect(toggle).to_have_attribute("aria-pressed","false")
            field.fill("Pesquise sobre Santos Dumont")
            expect(toggle).to_have_attribute("aria-pressed","true")
            toggle.click()
            expect(toggle).to_have_attribute("aria-pressed","false")
            toggle.click()
            for text, link in [("Pesquise sobre Santos Dumont","https://pt.wikipedia.org/wiki/"),
                               ("Últimas notícias sobre tecnologia","https://news.google.com/rss/articles/")]:
                field.fill(text)
                expect(toggle).to_have_attribute("aria-pressed","true")
                with page.expect_response("**/api/chat", timeout=160000) as response:
                    field.press("Enter")
                assert response.value.ok, response.value.text()
                assert response.value.request.post_data_json["web"] is True
                expect(field).to_be_enabled(timeout=160000)
                expect(page.locator('main a[href^="'+link+'"]').first).to_be_visible(timeout=10000)
                expect(toggle).to_have_attribute("aria-pressed","false")
                print("OK", text, link, flush=True)
            field.fill("Quanto é 18 + 7?")
            with page.expect_response("**/api/chat") as response:
                field.press("Enter")
            assert response.value.request.post_data_json["web"] is False
            expect(field).to_be_enabled()
        browser.close()

finally:
    server.terminate()
    server.wait(timeout=15)
    for suffix in ("","-journal","-wal","-shm"):
        Path("prisma",db+suffix).unlink(missing_ok=True)
