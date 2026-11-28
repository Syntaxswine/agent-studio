/** Check the exact kernel and inline explorer logic without claiming a browser render. */
import assert from 'node:assert/strict';
import { readFileSync, writeFileSync } from 'node:fs';
import { Script } from 'node:vm';
import { pitch, bin, bank, period } from './pitch-core.mjs';
const report=JSON.parse(readFileSync(new URL('./results/report.json',import.meta.url)));
for(let p=1;p<=10000;p++)assert.equal(pitch(p),Math.round(523.25/Math.cbrt(p)));
for(const [p,hz] of Object.entries(report.selected_bank))assert.equal(pitch(p),hz);
assert.deepEqual(bin(93),{first:176n,last:181n});
assert.equal(bin(0).first,1146087295n);
assert.equal(bank([180,181]).pitches,1);assert.equal(bank([180,180]).periods,1);
assert.equal(pitch('1000000000000'),0);
for(const value of ['0','-1','1e3','1.5','abc',1e20])assert.throws(()=>period(value));
const html=readFileSync(new URL('./explorer.html',import.meta.url),'utf8');
const script=html.match(/<script type="module">([\s\S]*?)<\/script>/)[1];
const kernel=readFileSync(new URL('./pitch-core.mjs',import.meta.url),'utf8').replace(/^export /gm,'');
assert.ok(script.includes(kernel));
class Node {
  value='';textContent='';children=[];className='';listeners=new Map();
  addEventListener(type,fn){this.listeners.set(type,fn);}
  replaceChildren(){this.children=[];}
  append(node){this.children.push(node);}
  fire(type){this.listeners.get(type)?.();}
}
const ids=new Map([...html.matchAll(/\bid="([^"]+)"/g)].map(([,id])=>[id,new Node()]));
ids.get('period').value=html.match(/<input id="period"[^>]*value="([^"]+)"/)[1];
ids.get('bank').value=html.match(/<textarea id="bank"[^>]*>([^<]+)<\/textarea>/)[1];
const document={getElementById:id=>ids.get(id),createElement:()=>new Node()};
new Script(script).runInNewContext({document},{timeout:1000});
const get=id=>ids.get(id);
let uiChecks=0;
assert.equal(get('result').textContent,'93 Hz');assert.ok(get('range').textContent.includes('176 through 181'));uiChecks++;
assert.equal(get('summary').textContent,'7 distinct periods use 7 pitches.');uiChecks++;
get('collide').fire('click');assert.equal(get('summary').textContent,'8 distinct periods use 7 pitches.');
assert.equal(get('groups').children.filter(node=>node.className.includes('collision')).length,1);uiChecks++;
get('previous').fire('click');assert.equal(get('period').value,'179');get('next').fire('click');assert.equal(get('period').value,'180');uiChecks++;
get('period').value='1146087295';get('period').fire('input');assert.equal(get('result').textContent,'0 Hz');assert.ok(get('range').textContent.includes('every larger period'));uiChecks++;
get('period').value='1e3';get('period').fire('input');assert.equal(get('result').textContent,'Choose a valid period');uiChecks++;
get('bank').value='180 180 181';get('bank').fire('input');assert.equal(get('summary').textContent,'2 distinct periods use 1 pitch.');uiChecks++;
get('bank').value='180';get('bank').fire('input');assert.equal(get('summary').textContent,'1 distinct period uses 1 pitch.');uiChecks++;
get('bank').value='<img src=x>';get('bank').fire('input');assert.equal(get('groups').children.length,0);assert.ok(get('summary').textContent.includes('positive period'));uiChecks++;
get('restore').fire('click');assert.equal(get('summary').textContent,'7 distinct periods use 7 pitches.');uiChecks++;
get('period').value='1000000000000';get('next').fire('click');assert.equal(get('period').value,'1000000000000');uiChecks++;
const checks={kernelFloatAgreements:10000,inlineKernelMatchesSource:true,headlessUiLogicChecks:uiChecks,
  browserInteractionReviewed:false,scope:'Exact arithmetic and inline DOM logic; no layout/input-engine claim.'};
writeFileSync(new URL('./results/ui-checks.json',import.meta.url),JSON.stringify(checks,null,2)+'\n');
console.log(JSON.stringify(checks));
