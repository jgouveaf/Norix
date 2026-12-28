import assert from "node:assert/strict";
import { setTimeout as sleep } from "node:timers/promises";
import { ImageWorker } from "../src/lib/image-worker";

const fake = [
  "require('readline').createInterface({input:process.stdin}).on('line', line=>{",
  "if(line==='stop')process.exit(42); if(line==='hang')return;",
  "const data=Buffer.from(line); const header=Buffer.alloc(4);",
  "header.writeUInt32BE(line==='bad'?2000000:data.length);",
  "process.stdout.write(header.subarray(0,2));",
  "setTimeout(()=>process.stdout.write(Buffer.concat([header.subarray(2),data])),10);})"
].join("");
async function main(){
  const worker = new ImageWorker(200, 5000, () => ["-e",fake]);
  const run = (input:string, signal=new AbortController().signal) =>
    worker.run(process.execPath,"",input,signal);
  try {
    const first = run("um");
    await assert.rejects(run("concurrent"),/BUSY/);
    assert.deepEqual(await first,{raw:Buffer.from("um"),reused:false});
    assert.deepEqual(await run("dois"),{raw:Buffer.from("dois"),reused:true});
    await sleep(400);
    assert.equal((await run("novo")).reused,false);
    await assert.rejects(run("bad"),/RENDER/);
    await assert.rejects(run("stop"),/VRAM/);
    const controller = new AbortController();
    const pending = run("hang",controller.signal);
    controller.abort();
    await assert.rejects(pending,/RENDER/);
    assert.equal((await run("recuperado")).reused,false);
    const timed = new ImageWorker(200,100,()=>["-e",fake]);
    await assert.rejects(timed.run(process.execPath,"","hang",new AbortController().signal),/RENDER/);
    console.log("OK reuso, concorrência, inatividade, falha, cancelamento, reinício e timeout");
  } finally { worker.stop(); }
}
main().catch(error=>{console.error(error);process.exitCode=1;});
