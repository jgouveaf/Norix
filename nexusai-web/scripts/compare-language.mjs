// Conversas sintéticas. Não consulta nem altera o banco do app.
import {writeFileSync} from "node:fs";
const cases = [
  ["Apelido",["Pode me chamar de Mirela.","Na real, me chama de Mel.","Como vc vai me chamar?"], "Mel"],
  ["Negação",["Meu projeto se chama Arco.","Não troca pra Jasmim, deixa como tá.","Qual o nome do projeto?"],"Arco"],
  ["Correção",["Meu projeto se chama Coral.","Mudei de ideia, agora ele se chama Garoa.","Como se chama meu projeto?"],"Garoa"],
  ["Abreviação",["Meu orçamento é de 470 reais","gastei 83 com material","qnt sobrou msm?"],"387"],
  ["Hipótese",["Tenho 590 reais","Gastei 62 com trilhos","E se eu gastasse mais 140?","Qual o saldo?"],"528"],
  ["Referência ausente",["Dá pra deixar isso melhor pra mim?"],"?"],
  ["Retomada",["Me chamo Iara.","Meu projeto se chama Prisma.","E o meu nome, lembra?"],"Iara"],
  ["Contraste",["Meu projeto se chama Estrela.","O projeto do meu irmão se chama Bambu.","Como se chama meu projeto?"],"Estrela"],
  ["Reformulação",["Quanto é 47 + 26?","n entendi, explica dnv pfvr"],"73"],
  ["Erro de digitação",["Meu projeto se chama Marfim.","qual o nome do meu porjeto msm?"],"Marfim"],
  ["Mudança",["Meu projeto se chama Fruta.","Esquece esse assunto.","Qual é o nome do meu projeto?"],"?"],
  ["Controle",["Das 19h25 às 21h40, quanto tempo passou?"],"2h15"],
];
const extra = [
  ["Outro projeto",["Meu projeto se chama Andorinha.","Agora ele vai se chamar Ipê.","Qual o nome do projeto?"],"Ipê"],
  ["Duas correções",["Meu projeto se chama Areia.","Agora ele se chama Onda.","Na verdade, o projeto se chama Vento.","Como se chama meu projeto?"],"Vento"],
  ["Pedido incompleto",["Consegue corrigir isso?"],"pedir o material"],
  ["Nome informal",["Me chamo Letícia.","Pode me chamar de Lê.","qual meu apelido msm?"],"Lê"],
  ["Orçamento",["Tenho 812 reais","Paguei 137 por cabos","qto ainda posso gastar?"],"675"],
  ["Negação",["Meu projeto se chama Lume.","Não quero mudar de assunto.","Qual o nome do projeto?"],"Lume"],
  ["Reinício",["Meu projeto se chama Fagulha.","Deixa esse assunto pra lá.","Como se chama meu projeto?"],"pedir contexto"],
  ["Fora do domínio",["Me dá um exemplo de uma fruta amarela."],"fruta amarela"]
];
const final = [
  ["Correção direta",["Meu projeto se chama Nascente.","Na real, meu projeto se chama Lago.","Como se chama meu projeto?"],"Lago"],
  ["Mudança de assunto",["Meu projeto se chama Linho.","Vamos recomeçar.","Qual o nome do projeto?"],"pedir contexto"],
  ["Apelido e assunto",["Meu nome é Daniel.","Me chama de Dani.","Meu projeto se chama Topázio.","Qual o meu apelido?"],"Dani"],
  ["Nome de terceiro",["Me chamo Valéria.","Minha amiga se chama Clara.","Qual meu nome?"],"Valéria"],
  ["Alternativa descartada",["Meu projeto se chama Rosa.","Pensei em chamar de Lilás, mas desisti.","Qual o nome do projeto?"],"Rosa"],
  ["Correção coloquial",["Meu projeto se chama Órbita.","Troquei o nome dele pra Eclipse.","Como se chama meu projeto?"],"Eclipse"],
  ["Nome interrogativo",["Meu projeto se chama Turmalina.","Meu projeto se chama Cedro?","Como se chama meu projeto?"],"Turmalina"],
  ["Fora de contexto",["Você pode traduzir isso pra mim?"],"pedir texto"]
];
const holdout=process.argv.includes("--final");
const blind=process.argv.includes("--extra");
const model=process.argv[2], out=[];
if(!/^nexus-1\.[23]$/.test(model)) throw Error("Use nexus-1.2 ou nexus-1.3");
for(const [label,turns,target] of holdout ? final : blind ? extra : cases){
  const recent=[],messages=[],trace=[];
  for(const content of turns){
    messages.push({role:"user",content});
    const res=await fetch("http://127.0.0.1:8002/api/chat",{method:"POST",headers:{"Content-Type":"application/json","X-Nexus-Token":process.env.NEXUS_ENGINE_TOKEN},body:JSON.stringify({model,plain:true,recent,messages:messages.slice(-9),stream:true,options:{num_predict:512}}),signal:AbortSignal.timeout(180000)});
    if(!res.ok)throw Error("HTTP "+res.status);
    const events=(await res.text()).trim().split("\n").map(s=>JSON.parse(s));
    if(!events.at(-1).done || events.some(e=>e.error)) throw Error("Geração incompleta");
    const answer=events.map(e=>e.message?.content||"").join("");
    trace.push({content,answer,origin:res.headers.get("x-nexus-source")});
    recent.push(content);messages.push({role:"assistant",content:answer});
  }
  out.push({label,target,trace});
  console.log(label,trace.map(t=>t.origin).join("/"),trace.at(-1).answer.slice(0,180));
  writeFileSync("scripts/"+model+(holdout?"-final":blind?"-extra":"-language")+".json",JSON.stringify(out,null,2)+"\n");
}
