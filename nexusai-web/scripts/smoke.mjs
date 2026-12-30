import { createServer } from "node:http";
import { spawn, spawnSync } from "node:child_process";
import { existsSync, writeFileSync, unlinkSync } from "node:fs";
import { PrismaClient } from "@prisma/client";

const dbPath = "prisma/nexusai-smoke.db";
const model = "nexus-original-v1";
const engineToken = "nexus-smoke-secret-with-at-least-32-chars";
const env = { ...process.env, DATABASE_URL: "file:./nexusai-smoke.db", NEXUS_ENGINE_URL: "http://127.0.0.1:11435", NEXUS_ENGINE_TOKEN: engineToken, NEXTAUTH_URL: "http://127.0.0.1:3001" };
if (!existsSync(dbPath)) writeFileSync(dbPath, "");
const migration = spawnSync(process.execPath, ["node_modules/prisma/build/index.js", "migrate", "deploy"], { env, encoding: "utf8" });
if (migration.status !== 0) throw new Error(`Migração de teste falhou: ${migration.stderr} ${migration.stdout}`);

const nativeEngine = createServer((request, response) => {
  if (request.headers["x-nexus-token"] !== engineToken) { response.writeHead(403).end(); return; }
  if (request.url === "/api/tags") { response.setHeader("Content-Type", "application/json"); response.end(JSON.stringify({ models: [{ name: model }] })); return; }
  if (request.url !== "/api/chat") { response.writeHead(404).end(); return; }
  let body = ""; request.on("data", chunk => body += chunk); request.on("end", () => {
    const data = JSON.parse(body); const prompt = data.messages.at(-1).content;
    if (prompt === "erro antes") { response.writeHead(500).end("erro"); return; }
    response.setHeader("Content-Type", "application/x-ndjson");
    if (prompt === "sem texto") { response.end(JSON.stringify({ done: true }) + "\n"); return; }
    response.write(JSON.stringify({ message: { content: "Olá" }, done: false }) + "\n");
    setTimeout(() => response.end(JSON.stringify({ message: { content: " mundo" }, done: false }) + "\n" + JSON.stringify({ done: true }) + "\n"), 40);
  });
});
await new Promise(resolve => nativeEngine.listen(11435, "127.0.0.1", resolve));
const next = spawn(process.execPath, ["node_modules/next/dist/bin/next", "start", "--hostname", "127.0.0.1", "--port", "3001"], { env, stdio: "pipe" });
let serverOutput = ""; next.stdout.on("data", data => serverOutput += data); next.stderr.on("data", data => serverOutput += data);
const base = "http://127.0.0.1:3001";
let cookie = "";
const assert = (condition, message) => { if (!condition) throw new Error(message); };
const mergeCookies = response => { const set = response.headers.getSetCookie?.() || []; for (const item of set) { const pair = item.split(";")[0]; cookie = [...cookie.split("; ").filter(Boolean).filter(old => old.split("=")[0] !== pair.split("=")[0]), pair].join("; "); } };
async function api(path, options = {}) { const response = await fetch(base + path, { ...options, headers: { Cookie: cookie, ...(options.headers || {}) }, redirect: "manual" }); mergeCookies(response); return response; }
const post = (path, body) => api(path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
const wait = ms => new Promise(resolve => setTimeout(resolve, ms));
const prisma = new PrismaClient({ datasources: { db: { url: env.DATABASE_URL } } });
try {
  let ready = false;
  for (let i = 0; i < 100; i++) { if (next.exitCode !== null) break; try { const response = await fetch(base + "/login"); if (response.ok) { ready = true; break; } } catch {} await wait(200); }
  assert(ready, `Next.js não iniciou: ${serverOutput}`);
  let response = await api("/api/models"); assert(response.status === 401, "Modelos deveriam exigir login");
  const email = `smoke-${Date.now()}@local.test`;
  response = await post("/api/register", { name: "Teste", email, password: "senha-forte-123" }); assert(response.status === 201, `Cadastro: ${await response.text()}`);
  response = await api("/api/auth/csrf"); const csrf = (await response.json()).csrfToken;
  response = await api("/api/auth/callback/credentials", { method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded" }, body: new URLSearchParams({ csrfToken: csrf, email, password: "senha-forte-123", json: "true" }).toString() });
  assert(response.status < 400, `Login: ${await response.text()}`);
  response = await api("/api/me"); const me = await response.json(); assert(me.credits === 100, "Cadastro precisa dar 100 créditos");
  response = await api("/api/models"); assert((await response.json()).models[0] === model, "Modelo local não carregou");
  await prisma.chat.createMany({ data: Array.from({ length: 51 }, (_, index) => ({ title: `Histórico ${index}`, userId: me.id, model })) });
  response = await api("/api/chats"); const firstPage = await response.json(); assert(firstPage.chats.length === 50 && firstPage.nextCursor, "Primeira página de histórico inválida");
  response = await api(`/api/chats?cursor=${firstPage.nextCursor}`); assert((await response.json()).chats.length === 1, "Paginação do histórico falhou");
  response = await post("/api/chats", { model }); const chat = (await response.json()).chat; assert(response.status === 201 && chat.id, "Conversa não criada");
  const send = async content => { const result = await post("/api/chat", { chatId: chat.id, model, content, requestId: crypto.randomUUID() }); return { status: result.status, text: await result.text() }; };
  let result = await send("erro antes"); assert(result.status === 502, "Erro anterior ao streaming deveria falhar sem cobrança");
  result = await send("sem texto"); assert(result.status === 200 && result.text.includes('"generated":false'), "Stream vazio incorreto");
  response = await api("/api/me"); assert((await response.json()).credits === 100, "Houve cobrança antes do primeiro trecho");
  result = await send("Olá Noryzi"); assert(result.status === 200 && result.text.includes('"text":"Olá"') && result.text.includes('"text":" mundo"'), "Streaming de trechos falhou");
  response = await api("/api/me"); assert((await response.json()).credits === 100, "Saldo alterado pelo chat");
  response = await api(`/api/chats/${chat.id}`); const saved = (await response.json()).chat.messages; assert(saved.length === 2 && saved[1].content === "Olá mundo", "Mensagens não foram salvas");
  const rate = (id,status,criterion)=>post("/api/feedback",{messageId:id,status,criterion});
  assert((await rate(saved[0].id,"pass")).status===404,"Avaliou mensagem do usuário");
  assert((await rate(saved[1].id,"outro")).status===400,"Status inválido");
  assert((await rate(saved[1].id,"fail","Explicar a origem")).ok,"Feedback ausente");
  assert((await rate(saved[1].id,"adjust")).ok,"Atualização falhou");
  const vote=await prisma.feedback.findUniqueOrThrow({where:{messageId:saved[1].id}});
  assert(vote.status==="adjust" && vote.criterion==="Explicar a origem","Critério perdido");
  const other=await prisma.user.create({data:{name:"Outro",email:"other-"+email,password:"disabled"}});
  const foreign=await prisma.chat.create({data:{title:"Privado",model,userId:other.id}});
  const msg=await prisma.message.create({data:{chatId:foreign.id,role:"assistant",content:"Privado"}});
  assert((await rate(msg.id,"pass")).status===404,"Acesso entre contas");
  const source=await prisma.message.create({data:{chatId:chat.id,role:"user",requestId:crypto.randomUUID(),content:"Pergunta\n\n📎 Guia.txt · parte 1/1\nExemplo"}});
  const answer=await prisma.message.create({data:{chatId:chat.id,role:"assistant",replyToRequestId:source.requestId,content:"Sem referência"}});
  assert((await (await rate(answer.id,"pass")).json()).status==="adjust","Aceitou resposta sem fonte");
  await prisma.message.delete({where:{id:answer.id}});
  assert(await prisma.feedback.count()===1,"Avaliação órfã");
  await prisma.message.delete({where:{id:source.id}});
  response = await api("/admin"); assert(response.status === 307, "Painel exposto");
  response = await api("/api/admin/users"); assert(response.status === 403, "Usuário comum acessou administração");
  response = await post("/api/tasks", { goal: "Criar uma página local" }); assert(response.status === 403, "Usuário comum acessou agentes com ferramentas");
  response = await api("/api/tasks/status"); assert(response.status === 403, "Usuário comum consultou o sandbox dos agentes");
  await prisma.user.update({ where: { email }, data: { isAdmin: true } });
  response = await api("/admin"); assert(response.ok && (await response.text()).includes("Saúde da Noryzi"), "Painel indisponível");
  response = await api("/tasks"); assert(response.status === 200 && (await response.text()).includes("Equipe local"), "Página da equipe não abriu para admin");
  response = await post("/api/admin/users", { userId: me.id, amount: 5 }); assert(response.status === 405, "Recarga deveria estar desativada");
  await prisma.user.update({ where: { email }, data: { credits: 0 } });
  const [first, second] = await Promise.all([send("concorrente A"), send("concorrente B")]);
  const charged = [first, second].filter(item => item.text.includes('"type":"meta"')).length;
  response = await api("/api/me"); assert(charged === 2 && (await response.json()).credits === 0, "Concorrência cobrou mais de uma vez ou deixou saldo negativo");
  result = await send("sem créditos"); assert(result.status === 200 && result.text.includes('"generated":true'), "Saldo zero bloqueou envio");
  console.log("OK: cadastro/login, isolamento, modelos, histórico paginado, streaming, persistência, saldo preservado, recarga desativada e concorrência com saldo zero.");
} finally {
  next.kill(); nativeEngine.close(); await prisma.$disconnect();
  await wait(300); for (const suffix of ["", "-journal", "-wal", "-shm"]) { try { unlinkSync(dbPath + suffix); } catch {} }
}
