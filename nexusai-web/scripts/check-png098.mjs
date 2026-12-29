import sharp from "sharp";
import {readFileSync} from "node:fs";
import assert from "node:assert/strict";

const raw=readFileSync(process.argv[2]);
const {data:original,info}=await sharp(raw).raw().toBuffer({resolveWithObject:true});
const input={width:info.width,height:info.height,channels:info.channels};
for (const level of [6,2]) {
  const times=[];
  let bytes;
  for(let i=0;i<11;i++){
    const start=performance.now();
    const png=await sharp(original,{raw:input}).png({compressionLevel:level}).toBuffer();
    const decoder=sharp(png);
    await decoder.metadata();
    const stored=level===6?await decoder.png().toBuffer():png;
    if(level===2) await decoder.raw().toBuffer();
    if(i)times.push(performance.now()-start);
    assert.deepEqual(await sharp(stored).raw().toBuffer(),original);
    bytes=stored.length;
  }
  times.sort((a,b)=>a-b);
  console.log(level,bytes,Math.round((times[4]+times[5])/2),"ms");
}
