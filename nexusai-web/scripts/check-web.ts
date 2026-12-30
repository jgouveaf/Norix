import assert from "node:assert/strict";
import { webIntent } from "../src/lib/web-intent";
import { parseHeadlines } from "../src/lib/research";

for (const [input,expected] of [
  ["Noryzi, pesquise na internet sobre Marte", "Marte"],
  ["Pode pesquisar pra mim sobre Santos Dumont?", "Santos Dumont"],
  ["/web: JavaScript", "JavaScript"],
  ["Últimas notícias sobre ciência", "ciência"],
  ["Quais são as notícias de hoje sobre tecnologia?", "tecnologia"],
]) {
  assert.equal(webIntent(input).auto,true,input);
  assert.equal(webIntent(input).query,expected,input);
}
for (const q of ["oi","não pesquise nada","procure no meu computador","pesquise meus arquivos",
  "pesquise por senha","pesquise minha conversa","Crie uma imagem de notícias","quem foi Santos Dumont?",
  "pesquise x@y.com","procure na memória","pesquise offline","pesquise no documento"]) {
  assert.equal(webIntent(q).auto,false,q);
}
const now = Date.parse("2026-01-10T15:00:00Z");
const item = (id:string,hours:number,host="news.google.com") => "<item><title>Teste "+id+"</title><source>Jornal</source><link>https://"+host+"/rss/articles/"+id+"?oc=5</link><pubDate>"+new Date(now-hours*3600000).toUTCString()+"</pubDate></item>";
const xml = "<rss><channel>"+item("a",15)+item("b",2)+item("b",2)+item("c",200)+item("d",-5)+item("e",1,"evil.example")+"</channel></rss>";
assert.deepEqual(parseHeadlines(xml,true,now).map(r=>r.title),["Teste b"]);
assert.deepEqual(parseHeadlines(xml,false,now).map(r=>r.title),["Teste b","Teste a"]);
console.log("OK intenções, privacidade, filtros de data, domínios e duplicatas");
