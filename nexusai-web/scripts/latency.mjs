// node --env-file=.env scripts/latency.mjs
import { performance } from "node:perf_hooks";
const headers={"X-Nexus-Token":process.env.NEXUS_ENGINE_TOKEN,"Content-Type":"application/json"};
const url="http://127.0.0.1:8002/api/chat";
const model=process.argv[2] || "nexus-1.0";
const tasks=["Quanto é 17% de 350?", "Aplique 12,5% de desconto em 240", "Aumente 480 em 15%", "De 80 para 108, qual a variação percentual?", "42 representa quantos por cento de 140?", "Oi", "Quanto é 18 + 7?", "Explique em uma frase por que o céu é azul."];
for(const prompt of process.argv.includes("--compare") ? tasks : ["Explique em uma frase por que o céu é azul.","Explique em uma frase por que a neve é branca.","Oi","Quanto é 18 + 7?", "Quanto é 18 + 7?"]){
  const start=performance.now();
  const res=await fetch(url,{method:"POST",headers,body:JSON.stringify({model,plain:true,recent:[],messages:[{role:"user",content:prompt}],stream:true,options:{num_predict:process.argv.includes("--compare") ? 512 : 96}})});
  if(!res.ok)throw Error("HTTP "+res.status);
  let first,buffer="",answer="";
  for await(const chunk of res.body.pipeThrough(new TextDecoderStream())){
    buffer+=chunk;
    while(buffer.includes("\n")){
      const i=buffer.indexOf("\n");
      const event=JSON.parse(buffer.slice(0,i));buffer=buffer.slice(i+1);
      if(event.error)throw Error(event.error);
      if(event.message?.content){first??=performance.now();answer+=event.message.content;}
    }
  }
  if(!answer)throw Error("Sem resposta");
  console.log(prompt,res.headers.get("x-nexus-source"),Math.round(first-start),Math.round(performance.now()-start),answer.slice(0,120));
}
