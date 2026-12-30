import { spawn, spawnSync } from "node:child_process";
import { existsSync, unlinkSync, writeFileSync } from "node:fs";
import { PrismaClient } from "@prisma/client";

const engineUrl = process.env.NEXUS_ENGINE_URL || "http://127.0.0.1:8002";
const engineToken = process.env.NEXUS_ENGINE_TOKEN;
const openEnabled = process.env.NEXUS_ENABLE_OPEN_MODEL === "1";
if (!engineToken) throw new Error("Execute com node --env-file=.env scripts/real-smoke.mjs");
const health = await fetch(new URL("/api/health", engineUrl), { headers: { "X-Nexus-Token": engineToken } });
if (!health.ok || (await health.json()).model !== "nexus-original-v1") throw new Error("Motor real não está pronto.");
if (!openEnabled) {
  const blocked = await fetch(new URL("/api/chat", engineUrl), {
    method: "POST", headers: { "Content-Type": "application/json", "X-Nexus-Token": engineToken },
    body: JSON.stringify({ model: "nexus-0.4", messages: [{ role: "user", content: "teste" }] }),
  });
  if (blocked.status !== 403) throw new Error("O motor externo deve ser rejeitado no modo de pesos próprios.");
}

const dbPath = "prisma/nexusai-real-smoke.db";
const env = { ...process.env, DATABASE_URL: "file:./nexusai-real-smoke.db", NEXTAUTH_URL: "http://127.0.0.1:3002" };
if (!existsSync(dbPath)) writeFileSync(dbPath, "");
const migration = spawnSync(process.execPath, ["node_modules/prisma/build/index.js", "migrate", "deploy"], { env, encoding: "utf8" });
if (migration.status !== 0) throw new Error(`Migração isolada falhou: ${migration.stderr}`);
const next = spawn(process.execPath, ["node_modules/next/dist/bin/next", "start", "--hostname", "127.0.0.1", "--port", "3002"], { env, stdio: "pipe" });
let output = ""; next.stdout.on("data", data => output += data); next.stderr.on("data", data => output += data);
const base = "http://127.0.0.1:3002";
const wait = ms => new Promise(resolve => setTimeout(resolve, ms));
const assert = (condition, message) => { if (!condition) throw new Error(message); };
let cookie = "";
async function api(path, options = {}) {
  const response = await fetch(base + path, { ...options, headers: { Cookie: cookie, ...(options.headers || {}) }, redirect: "manual" });
  for (const header of response.headers.getSetCookie?.() || []) {
    const pair = header.split(";")[0];
    cookie = [...cookie.split("; ").filter(Boolean).filter(old => old.split("=")[0] !== pair.split("=")[0]), pair].join("; ");
  }
  return response;
}
const post = (path, body) => api(path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
const prisma = new PrismaClient({ datasources: { db: { url: env.DATABASE_URL } } });
try {
  let ready = false;
  for (let i = 0; i < 400; i++) { if (next.exitCode !== null) break; try { if ((await fetch(base + "/login")).ok) { ready = true; break; } } catch {} await wait(200); }
  assert(ready, `Next.js não iniciou: ${output}`);
  const email = `real-smoke-${Date.now()}@local.test`;
  let response = await post("/api/register", { name: "Teste Real", email, password: "senha-forte-123" }); assert(response.status === 201, "Cadastro real falhou");
  response = await api("/api/auth/csrf"); const csrf = (await response.json()).csrfToken;
  response = await api("/api/auth/callback/credentials", { method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded" }, body: new URLSearchParams({ csrfToken: csrf, email, password: "senha-forte-123", json: "true" }).toString() });
  assert(response.status < 400, "Login real falhou");
  response = await api("/api/models"); const models = (await response.json()).models;
  assert(models.includes("nexus-original-v1") && models.includes("nexus-code-static-v1"), "Recursos próprios não apareceram no app");
  assert(models.includes("nexus-open-qwen3.5-4b") === openEnabled, "Política de pesos de terceiros incorreta");
  response = await post("/api/chats", { model: "nexus-original-v1" }); const chat = (await response.json()).chat; assert(chat?.id, "Chat real não foi criado");
  response = await post("/api/chat", { chatId: chat.id, model: "nexus-original-v1", content: "A cidade estava silenciosa.", requestId: crypto.randomUUID() });
  assert(response.ok, `Motor real recusou a geração: ${response.status}`);
  const events = (await response.text()).trim().split("\n").map(line => JSON.parse(line));
  const text = events.filter(event => event.type === "delta").map(event => event.text).join("");
  assert(text.length > 0 && events.some(event => event.type === "meta" && event.credits === 100) && events.some(event => event.type === "done"), "Streaming real ou cobrança falhou");
  response = await api(`/api/chats/${chat.id}`); const saved = (await response.json()).chat.messages;
  assert(saved.length === 2 && saved[1].content === text, "Continuação real não foi salva");
  response = await post("/api/chats", { model: "nexus-code-static-v1" }); const codeChat = (await response.json()).chat;
  response = await post("/api/chat", { chatId: codeChat.id, model: "nexus-code-static-v1", content: "def soma(a, b)\n    return a + b", requestId: crypto.randomUUID() });
  assert(response.ok, "Analisador Python recusou o código");
  const codeEvents = (await response.text()).trim().split("\n").map(line => JSON.parse(line));
  const report = codeEvents.filter(event => event.type === "delta").map(event => event.text).join("");
  assert(report.includes("Erro de sintaxe") && report.includes("Linha 1") && codeEvents.some(event => event.type === "meta" && event.credits === 100), "Diagnóstico Python ou cobrança falhou");
  assert(models.includes("nexus-0.2") === openEnabled, "Política da 0.2 incorreta");
  assert(models.includes("nexus-0.3") === openEnabled, "Política da 0.3 incorreta");
  if (openEnabled) for (const model of ["nexus-open-qwen3.5-4b", "nexus-0.2", "nexus-0.3"]) {
    response = await post("/api/chats", { model }); const openChat = (await response.json()).chat;
    assert(openChat?.id, "Chat do modelo aberto não foi criado");
    const content = model === "nexus-0.3" ? "Corrija a função.\n```python\ndef soma(a, b)\n    return a + b\n```" : "Em Python, o que faz len([1, 2, 3])? Responda em uma frase.";
    response = await post("/api/chat", { chatId: openChat.id, model, content, requestId: crypto.randomUUID() });
    assert(response.ok, `Modelo aberto recusou a geração: ${response.status}`);
    const openEvents = (await response.text()).trim().split("\n").map(line => JSON.parse(line));
    const openAnswer = openEvents.filter(event => event.type === "delta").map(event => event.text).join("");
    assert(openAnswer.length > 0 && openEvents.some(event => event.type === "meta" && event.credits === 100) && openEvents.some(event => event.type === "done"), "Streaming do modelo aberto ou cobrança falhou");
    response = await api(`/api/chats/${openChat.id}`); const reopened = (await response.json()).chat;
    assert(reopened.model === model, "Versão da conversa mudou");
    const openSaved = reopened.messages;
    if (model === "nexus-0.3") assert(openSaved[0].content === content && openAnswer.includes("Linha 1") && openAnswer.includes("\n\n---\n\n"), "Diagnóstico ou pedido da 0.3 incorreto");
    assert(openSaved.length === 2 && openSaved[1].content === openAnswer, "Resposta do modelo aberto não foi salva");
    console.log(`Amostra de ${model}: ${JSON.stringify(openAnswer.slice(0, 300))}`);
  }
  assert(models.includes("nexus-0.4.1") === openEnabled, "Política da 0.4.1 incorreta");
  assert(models.includes("nexus-0.4") === openEnabled, "Política da 0.4 incorreta");
  assert(models.includes("nexus-0.8.1") === models.includes("nexus-0.8"), "Catálogo 0.8.1 incorreto");
  assert(models.includes("nexus-0.8") === models.includes("nexus-0.7.1"), "Catálogo 0.8 incorreto");
  assert(models.includes("nexus-0.7.1") === models.includes("nexus-0.7"), "Versões visuais inconsistentes");
  assert(models.includes("nexus-0.6") === openEnabled, "Política da 0.6 incorreta");
  assert(models.includes("nexus-0.5") === openEnabled, "Política da 0.5 incorreta");
  if (openEnabled) {
    const ask = async (content, model = "nexus-0.6", attachment, web = false, review = false) => {
      const { chat } = await (await post("/api/chats", { model })).json();
      const reply = await post("/api/chat", { chatId: chat.id, content, model, attachment, web, review, requestId: crypto.randomUUID() });
      const raw = await reply.text();
      assert(reply.ok, raw);
      const lines = raw.trim().split("\n").map(line => JSON.parse(line));
      assert(lines.at(-1).type === "done" && lines.at(-1).generated, raw);
      if (review) assert(lines.some(e => e.type === "meta" && e.passes === 2), raw);
      const answer = lines.filter(e => e.type === "delta").map(e => e.text).join("");
      const saved = (await (await api("/api/chats/" + chat.id)).json()).chat;
      assert(saved.messages[0].content === (attachment ? content + "\n\n📎 " + attachment : content) && saved.messages[1].content === answer, "Histórico contaminado");
      console.log(model, answer.slice(0, 110));
      return answer;
    };
    const testPhoto = models.includes("nexus-0.7") && process.env.NEXUS_TEST_PHOTO === "1";
    if (testPhoto) {
      const { execFileSync } = await import("node:child_process");
      const jpeg = execFileSync("py", ["-3.12","-c","from pathlib import Path;from matplotlib import get_data_path;import sys;sys.stdout.buffer.write(Path(get_data_path(),'sample_data','grace_hopper.jpg').read_bytes())"]);
      const model = "nexus-0.7.1";
      const {chat} = await (await post("/api/chats",{model})).json();
      const reply = await post("/api/chat",{model,chatId:chat.id,content:"Descreva a roupa da pessoa na foto em uma frase.",image:"data:image/jpeg;base64,"+jpeg.toString("base64"),requestId:crypto.randomUUID()});
      const raw = await reply.text();
      const saved = (await (await api("/api/chats/"+chat.id)).json()).chat.messages;
      console.log("Foto:",saved[1]?.content);
      assert(reply.ok && /uniforme|farda|militar|marinha|naval/i.test(saved[1]?.content) && !JSON.stringify(saved).includes("data:image") && raw.includes('"type":"done"'),raw.slice(-350));
    }

    const list = async () => (await api("/api/memories")).json();
    const remove = id => api("/api/memories?id=" + id, { method: "DELETE" });
    const question = "Qual o nome do meu projeto? Responda só o nome ou desconhecido.";
    await ask("Lembre que meu projeto se chama Neblina37.");
    const first = await list();
    assert(first.length === 1 && first[0].content.includes("Neblina37"), "Não salvou");
    assert((await ask(question)).includes("Neblina37"), "Falha de recordação");
    await ask("Lembre que meu projeto se chama Tulipa83.");
    assert((await list()).length === 1 && (await ask(question)).includes("Tulipa83"), "Correção falhou");
    assert(!(await ask(question, "nexus-0.3")).includes("Tulipa83"), "Versão anterior recebeu memória");
    const owner = cookie;
    cookie = "";
    assert((await api("/api/memories")).status === 401, "Sem autenticação");
    const second = "second-" + email;
    await post("/api/register", { name: "Outra conta", email: second, password: "senha-forte-123" });
    const csrfToken = (await (await api("/api/auth/csrf")).json()).csrfToken;
    await api("/api/auth/callback/credentials", { method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded" }, body: new URLSearchParams({ csrfToken, email: second, password: "senha-forte-123", json: "true" }).toString() });
    assert((await list()).length === 0 && (await remove(first[0].id)).status === 404, "Memória acessível por outra conta");
    assert(!(await ask(question)).includes("Tulipa83"), "Vazou entre usuários");
    cookie = owner;
    assert((await remove(first[0].id)).status === 204 && !(await list()).length, "Não apagou");
    assert(!(await ask(question)).includes("Tulipa83"), "Ainda lembra após exclusão");
    assert((await (await api("/api/me")).json()).credits === 100, "Cobrança incorreta");
    const upload = (ext, body) => api("/api/documents?ext=" + ext, {method: "POST", body});
    assert((await upload("pdf", "invalido")).status === 422, "PDF inválido aceito");
    const csv = await upload("csv", "cidade,codigo\nRecife,72391\nNatal,41852");
    assert(csv.ok, "Leitor indisponível");
    const excerpt = (await csv.json()).text;
    const answer = await ask("Qual o código de Natal? Responda só o número.", "nexus-0.5", "dados.csv\n" + excerpt);
    assert(answer.includes("41852") && !answer.includes("72391"), "Leitura incorreta do CSV");
    assert(!(await list()).length, "Anexo virou memória");
    assert((await (await api("/api/me")).json()).credits === 100, "Custo do anexo incorreto");
    const model = "nexus-0.6";
    const {chat} = await (await post("/api/chats", {model})).json();
    const search = extra => post("/api/chat", {chatId:chat.id,model,web:true,content:"?",requestId:crypto.randomUUID(),...extra});
    assert((await search({attachment:"dados pessoais"})).status === 400, "Pesquisa aceitou anexo");
    assert((await search({model:"nexus-0.5"})).status === 400, "Pesquisa em versão antiga");
    assert((await search({})).status === 422, "Busca vazia deveria falhar");
    assert((await (await api("/api/me")).json()).credits === 100, "Cobrou sem fontes");
    assert((await search({review:true, web:false})).status === 400, "Revisão em versão antiga");
    assert((await search({review:true, model:"nexus-0.9"})).status === 400, "Revisão com web");
    assert(models.includes("nexus-0.9") && models.includes("nexus-0.9.1") && models.includes("nexus-0.9.2") && models.includes("nexus-0.9.3") && models.includes("nexus-0.9.4") && models.includes("nexus-0.9.5") && models.includes("nexus-0.9.6") && models.includes("nexus-0.9.7") && models.includes("nexus-0.9.8") && models.includes("nexus-0.9.9") && models.includes("nexus-1.0") && models.includes("nexus-1.1"), "Catálogo 0.9 incompleto");
    const night = await ask("Trabalhei das 21h às 2h com uma pausa de 25 minutos", "nexus-1.1");
    assert(night.includes("pesos próprios") && night.includes("4h35"), "Duração noturna incorreta");
    const ownAnswer = await ask("Tenho 325 reais para gastar", "nexus-0.9.9");
    assert(ownAnswer.includes("pesos próprios") && ownAnswer.includes("325,00"), "Falha no contexto nativo 0.9.9");
    const revised = await ask("No Windows PowerShell, como copiar um arquivo para uma pasta vazia e comparar o conteúdo por SHA256 sem alterar o original?", "nexus-0.9.9", undefined, false, true);
    console.log(revised);
    if (/Copy-Item/i.test(revised) && /-Force\b/i.test(revised))
      assert(revised.includes("não impede sobrescrita"), "Faltou o aviso de sobrescrita");
    assert(/verifica|confer|compar/i.test(revised) && /Copy-Item/i.test(revised) && /Get-FileHash/i.test(revised) && /SHA-?256/i.test(revised) && !/Remove-Item|rsync/i.test(revised), "Plano sem verificação");
    const webAnswer = await ask("Quem foi Santos Dumont?",model,undefined,true);
    console.log(webAnswer);
    assert(webAnswer.includes("Fontes consultadas") && webAnswer.includes("https://pt.wikipedia.org/wiki/") && /aviador|aviação|inventor|aeron[aá]utica/i.test(webAnswer.split("Fontes consultadas")[0]), "Resposta web sem evidência");
    assert((await (await api("/api/me")).json()).credits === 100, "Custo web incorreto");

  }
  console.log("OK: geração, histórico, créditos e política de versões.");
  console.log(`Amostra experimental: ${JSON.stringify(text.slice(0, 120))}`);
} finally {
  next.kill(); await prisma.$disconnect(); await wait(300);
  for (const suffix of ["", "-journal", "-wal", "-shm"]) { try { unlinkSync(dbPath + suffix); } catch {} }
}
