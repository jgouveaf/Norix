import {readFileSync,appendFileSync,existsSync} from "node:fs";
let group;
const cases=[];
for(const line of readFileSync("scripts/cases150.txt","utf8").trim().split(/\r?\n/)){
  if(line.startsWith("# ")) {group=line.slice(2);continue}
  const [q,criterion]=line.split("|");
  if(!criterion) throw Error(line);
  cases.push({group,turns:q.split(">"),criterion});
}
if(cases.length!==100 || new Set(cases.map(c=>c.turns.join(">"))).size!==100)throw Error("Casos inválidos");
const run=process.env.EVAL_RUN || "";
if(!/^[a-zA-Z0-9_-]*$/.test(run))throw Error("Nome inválido");
const model=process.argv[2],file="scripts/v150-"+(run?run+"-":"")+model+"-100.jsonl";
if(!/^nexus-1\.[45]$/.test(model))throw Error("Versão inválida");
const done=existsSync(file)?readFileSync(file,"utf8").trim().split("\n").length:0;
for(const [i,c] of cases.entries()){
 if(i<done)continue;
 const trace=[],recent=[],messages=[];
 for(const content of c.turns){
  messages.push({role:"user",content});
  const start=performance.now(); const r=await fetch("http://127.0.0.1:"+(process.env.EVAL_PORT||8002)+"/api/chat",{method:"POST",headers:{"X-Nexus-Token":process.env.NEXUS_ENGINE_TOKEN,"Content-Type":"application/json"},body:JSON.stringify({model,plain:true,recent,messages,stream:true,options:{num_predict:512}}),signal:AbortSignal.timeout(180000)});
  if(!r.ok)throw Error(r.status+" "+await r.text());
  const events=(await r.text()).trim().split("\n").map(JSON.parse);
  if(!events.at(-1).done||events.some(e=>e.error))throw Error(JSON.stringify(events.at(-1)));
  const answer=events.map(e=>e.message?.content||"").join("");
  trace.push({answer,ms:Math.round(performance.now()-start),origin:r.headers.get("x-nexus-source")});
  messages.push({role:"assistant",content:answer});recent.push(content);
 }
 appendFileSync(file,JSON.stringify({id:i+1,...c,trace})+"\n");
 console.log(i+1,trace.at(-1).origin);
}