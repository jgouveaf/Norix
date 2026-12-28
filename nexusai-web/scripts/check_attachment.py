"""Execute com a instância temporária de test:real ativa na porta 3002."""
import io
import uuid
from playwright.sync_api import sync_playwright, expect
from reportlab.pdfgen.canvas import Canvas

stream = io.BytesIO()
pdf = Canvas(stream)
pdf.drawString(40, 720, "Codigo Aurora 81273")
pdf.save()
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(base_url="http://127.0.0.1:3002")
    req = page.request
    account = dict(name="Teste PDF", email=f"{uuid.uuid4()}@local.test", password="local-test-1234")
    assert req.post("/api/documents?ext=pdf", data=stream.getvalue()).status == 401
    assert req.post("/api/register", data=account).ok
    token = req.get("/api/auth/csrf").json()["csrfToken"]
    req.post("/api/auth/callback/credentials", form={**account, "csrfToken":token,"json":"true"})
    page.goto("/")
    page.locator("input[type=file][accept*='.pdf']").set_input_files(dict(name="teste.pdf",mimeType="application/pdf",buffer=stream.getvalue()),timeout=20000)
    expect(page.get_by_text("Codigo Aurora 81273",exact=False).first).to_be_visible(timeout=16000)
    page.get_by_label("Remover anexo").click()
    expect(page.get_by_text("Anexar arquivo")).to_be_visible()
    assert req.get("/api/me").json()["credits"] == 100
    search = page.get_by_role("button", name="Pesquisar na web")
    search.click()
    expect(search).to_have_attribute("aria-pressed","true")
    expect(page.locator("input[type=file][accept*='.pdf']")).to_have_count(0)
    page.get_by_label("Pergunta", exact=True).fill("?")
    page.get_by_label("Enviar pergunta").click()
    expect(page.get_by_role("alert").filter(has_text="Nenhuma página")).to_contain_text("Nenhuma página",timeout=20000)
    assert req.get("/api/me").json()["credits"] == 100
    search.click()
    expect(page.locator("input[type=file][accept*='.pdf']")).to_have_count(1)
    search.click()
    page.get_by_label("Pergunta", exact=True).fill("Quem foi Santos Dumont?")
    page.get_by_label("Enviar pergunta").click()
    expect(page.get_by_text("Fontes consultadas", exact=False).first).to_be_visible(timeout=90000)
    links = page.locator(".prose-nexus a[href^='https://']").evaluate_all("(links) => links.map(a => a.href)")
    print(links)
    assert any(link.startswith(("https://pt.wikipedia.org/wiki/", "https://pt.wikinews.org/wiki/")) for link in links)
    expect(search).to_have_attribute("aria-pressed", "false")
    assert req.get("/api/me").json()["credits"] == 100
    browser.close()
    print("OK PDF, prévia, remoção, pesquisa vazia e saldo")
