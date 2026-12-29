/**
 * DOM contract test using a mocked canvas/DOM; NOT a real browser/layout test.
 * Keeps interaction logic reproducible on machines without Chromium.
 */
import fs from 'node:fs';
import vm from 'node:vm';
import assert from 'node:assert/strict';
const html=fs.readFileSync(new URL('./neuro-lab.html',import.meta.url),'utf8');
const scripts=Array.from(html.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g),m=>m[1]);
const noop=()=>{};
const canvasContext=new Proxy({}, {get:(o,k)=>k in o?o[k]:noop});
class Element{
 constructor(){this.textContent='';this.value='';this.disabled=false;this.children=[];this.files=[]}
 replaceChildren(){this.children=[]}
 append(o){this.children.push(o)}
 getBoundingClientRect(){return {width:650,height:300,left:0,top:0}}
 getContext(){return canvasContext}
 click(){if(this.onclick)this.onclick()}
}
const elements=Object.fromEntries(Array.from(html.matchAll(/\bid="([^"]+)"/g),m=>[m[1],new Element()]));
elements.stimMode.value='group';elements.drive.value='.35';elements.speed.value='4';
const listeners={},doc={hidden:false,getElementById:id=>elements[id],createElement:()=>new Element(),
 addEventListener:(k,fn)=>listeners[k]=fn};
let nextFrame;
const ctx=vm.createContext({document:doc,window:{addEventListener:noop},devicePixelRatio:1,
 requestAnimationFrame:cb=>{nextFrame=cb;return 1},cancelAnimationFrame:()=>{nextFrame=null},
 URL:{createObjectURL:()=> 'blob:test',revokeObjectURL:noop},Blob:class{},setTimeout:noop});
for(const code of scripts)vm.runInContext(code,ctx);
assert.equal(elements.nodeCount.textContent,'96');
assert.equal(elements.edgeCount.textContent,'480');
elements.step.onclick();assert.equal(elements.simTime.textContent,'1 ms');
elements.start.onclick();assert.equal(elements.status.textContent,'Running');
for(let i=1;i<=100;i++)nextFrame(i*34);
elements.start.onclick();assert.equal(elements.status.textContent,'Paused');
assert(Number(elements.spikeCount.textContent.replaceAll(',',''))>0);
elements.target.value='8';elements.target.onchange({target:elements.target});
assert.equal(vm.runInContext("target",ctx),8);
elements.export.onclick();
const raw={schema:'turna-connectome/v1',kind:'structural-subgraph',nodes:[{id:'720575940000000001'},{id:'2'}],edges:[{source:'720575940000000001',target:'2',weight:5}],provenance:{dataset:'Synthetic smoke fixture'}};
await elements.file.onchange({target:{files:[{size:1024,text:async()=>JSON.stringify(raw)}]}});
assert.equal(elements.nodeCount.textContent,'2');
await elements.file.onchange({target:{files:[{size:10,text:async()=>'{}'}]}});
assert(elements.error.textContent);assert.equal(elements.nodeCount.textContent,'2');
elements.demo.onclick();assert.equal(elements.nodeCount.textContent,'96');
elements.start.onclick();doc.hidden=true;listeners.visibilitychange();assert.equal(elements.status.textContent,'Paused');
elements.reset.onclick();assert.equal(elements.simTime.textContent,'0 ms');
console.log('UI contract PASS: init, step, run/pause, selection, export, import, reject, reset, hidden-tab stop. Mock DOM only.');
