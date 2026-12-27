import fs from 'node:fs';
import vm from 'node:vm';
import assert from 'node:assert/strict';
import crypto from 'node:crypto';
import {Worker} from 'node:worker_threads';
const html=fs.readFileSync(new URL('./index.html',import.meta.url),'utf8');
const extract=id=>html.match(new RegExp('<script id="'+id+'"[^>]*>([\\s\\S]*?)</script>'))[1];
const core=extract('core');
const ctx=vm.createContext({});vm.runInContext(core,ctx);
const native=b=>crypto.createHash('sha256').update(b).digest();
let passed=0;
for(const len of [0,1,3,55,56,63,64,65,80,128,1000]){
 const b=Buffer.from(Array.from({length:len},(_,i)=>i&255));
 assert.equal(ctx.hex(ctx.sha256(b)),native(b).toString('hex'));
 assert.equal(ctx.displayHash(b),native(native(b)).reverse().toString('hex'));passed+=2;
}
const genesis=Buffer.from('01000000'+'00'.repeat(32)+'3ba3edfd7a7b12b27ac72c3e67768f617fc81bc3888a51323a9fb8aa4b1e5e4a'+'29ab5f49ffff001d1dac2b7c','hex');
assert.equal(genesis.length,80);assert.equal(ctx.displayHash(genesis),'000000000019d6689c085ae165831e934ff763ae46a2a6c172b3f1b60a8ce26f');passed+=2;
for(const nonce of [0,1,256,4294967295]){
 const h=ctx.headerWithNonce(nonce);assert.equal(Buffer.from(h).readUInt32LE(76),nonce);passed++;
}
let s=ctx.initialNeurons(),spikes=0,gates=0;
for(let t=0;t<1000;t++){s=ctx.neuronStep(s,t);const n=s.spikes.reduce((a,b)=>a+b,0);spikes+=n;if(n>=8)gates++}
assert(spikes>0&&gates>0&&gates<1000);passed++;
const workerCode=`const {parentPort}=require('node:worker_threads'); global.postMessage=m=>parentPort.postMessage(m);global.close=()=>parentPort.close();global.onmessage=null; ${core}\n${extract('worker')}\nparentPort.on('message', data=>global.onmessage({data}));`;
async function testWorker(mode){
 const w=new Worker(workerCode,{eval:true});
 try {
 const done=await new Promise((resolve,reject)=>{const timer=setTimeout(()=>reject(new Error('worker timeout')),5000);w.on('error',e=>{clearTimeout(timer);reject(e)});w.on('message',m=>{if(m.type==='done'){clearTimeout(timer);resolve(m)}});w.postMessage({type:'start',mode,difficulty:2,duration:.5})});
 assert(done.count>0&&done.rate>0&&done.elapsed>=.5&&done.elapsed<2);
 assert.equal(done.best,ctx.displayHash(ctx.headerWithNonce(done.bestNonce)));
 assert(done.recent.every(x=>ctx.isMatch(x.hash,2)&&x.hash===ctx.displayHash(ctx.headerWithNonce(x.nonce))));
 assert.equal(done.mode,mode);assert.equal(done.count%16,0);
 if(mode==='neural') assert(done.spikeTotal>0&&done.gateTicks>0&&done.steps>done.gateTicks);
 else assert.equal(done.steps,0);
 console.log(mode,JSON.stringify({hashes:done.count,hashrate:Math.round(done.rate),matches:done.matches,spikes:done.spikeTotal}));
 passed+=6;
 }finally{await w.terminate()}
}
await testWorker('baseline');await testWorker('neural');
console.log(passed+' checks PASS');
