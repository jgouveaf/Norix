import { strict as assert } from "node:assert";
import { test } from "node:test";
import { research, references } from "../src/lib/research";

test("Falha de rede e páginas sem texto não viram fontes", async t => {
  t.mock.method(globalThis, "fetch", async (url: string, options: RequestInit) => {
    assert.equal(options.redirect, "error");
    if (!url.startsWith("https://pt.wikipedia.org/")) throw new Error("offline");
    if (url.includes("/w/api.php")) return Response.json({query:{search:[{title:"Teste"}]}});
    return new Response("<script>Teste com texto invisível muito comprido escondido aqui</script>",{headers:{"Content-Type":"text/html"}});
  });
  assert.deepEqual(await research("Teste",new AbortController().signal),[]);
});

test("Apenas uma página válida, com link do provedor e aviso", async t => {
  t.mock.method(globalThis,"fetch",async (url: string) => {
    if (!url.startsWith("https://developer.mozilla.org/")) return new Response("",{status:500});
    if (url.includes("/api/")) return Response.json({documents:[
      {title:"Malicioso",mdn_url:"https://example.org"},
      {title:"Fetch",mdn_url:"/pt-BR/docs/fetch"}]});
    return new Response("<main><p>Fetch retorna uma promessa com a resposta da requisição.</p></main>",{headers:{"Content-Type":"text/html"}});
  });
  const results = await research("fetch",new AbortController().signal);
  assert.equal(results.length,1);
  assert.equal(results[0].url,"https://developer.mozilla.org/pt-BR/docs/fetch");
  assert.match(references(results),/Sem confirmação independente/);
});
