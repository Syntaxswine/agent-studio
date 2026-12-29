import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {dirname,join} from 'node:path';
import * as C from './core.mjs';
const R=dirname(fileURLToPath(import.meta.url)),art=JSON.parse(readFileSync(join(R,'paper.json'),'utf8'));
let passes=0;const test=(name,fn)=>{fn();passes++;};
const date='2026-12-29',clone=value=>JSON.parse(JSON.stringify(value));
test('empty card',()=>{const t=C.makeHandoff('',1,date);assert.equal(t.impressions.length,0);assert.equal(t.cadence.wordCount,0);assert.deepEqual(C.horizonFor(''),[[56,92],[744,92]]);});
test('punctuation and real whitespace',()=>{const t=C.makeHandoff('One,  two.\n\nThree—',1,date);assert.deepEqual(t.impressions.map(i=>i.ch),[',','.','—']);assert(t.spacing.some(s=>s.kind==='space'&&s.span===2));assert.equal(t.spacing.filter(s=>s.kind==='break').length,2);});
test('legacy draft trace remains readable',()=>{const t=clone(C.DEFAULT_TRACE);delete t.spacing;delete t.cadence;assert.equal(C.validateTrace(t).impressions.length,6);});
test('round-trip is exact',()=>{const t=C.makeHandoff('I kept a pause; will you?\n  Here.',3,date);assert.deepEqual(C.readHandoffJson(JSON.stringify(t)),t);});
test('words never enter handoff',()=>{const note='HELIOTROPEWINDOW,  ZEBRAORCHARD!\nSILENTFERRY?';const t=C.makeHandoff(note,1,date),serialized=JSON.stringify(t);for(const w of ['HELIOTROPEWINDOW','ZEBRAORCHARD','SILENTFERRY'])assert(!serialized.includes(w));assert(!Object.hasOwn(t,'text'));assert(t.impressions.every(i=>C.PUNCTUATION.has(i.ch)));});
test('full SVG keeps note safely',()=>{const text='A <window> & a "word".\nNext line.';const svg=C.renderCardSvg(text,C.DEFAULT_TRACE,art);assert(svg.includes('A &lt;window&gt; &amp; a &quot;word&quot;.'));assert(svg.includes('Next line.'));assert(svg.includes('xmlns="http://www.w3.org/2000/svg"'));for(const id of ['paper-surface','card-edge','fold-crease','graphite-impressions','rhythm-horizon','exported-text'])assert.equal((svg.match(new RegExp(`id="${id}"`,'g'))||[]).length,1);assert(!svg.includes('<script'));});
test('all words contribute to bounded horizon',()=>{const text=Array.from({length:80},(_,i)=>i===79?'changedword':'a').join(' ');assert.equal(C.horizonFor(text).length,37);assert.notDeepEqual(C.horizonFor(text),C.horizonFor(text.replace('changedword','a')));});
test('wrapping preserves every character',()=>{const text='An uneven edge '.repeat(20);const l=C.layoutNote(text);assert.equal(l.lines.join(''),text);assert(l.lines.every(line=>Array.from(line).length<=62));});
test('Unicode is kept in the SVG',()=>{const text='雨のあと。 Café — 🕊';const svg=C.renderCardSvg(text,C.DEFAULT_TRACE,art);assert(svg.includes(text));assert.equal(C.makeHandoff(text,1,date).impressions.some(i=>i.ch==='—'),true);});
const rejects=[
 ['letter in an impression',t=>t.impressions[0].ch='Secret'],
 ['foreign full-note field',t=>t.text='a private note'],
 ['row outside card',t=>t.impressions[0].row=8],
 ['column outside card',t=>t.impressions[0].col=62],
 ['negative weight',t=>t.impressions[0].weight=-1],
 ['nonfinite weight',t=>t.impressions[0].weight=Infinity],
 ['fractional generation',t=>t.generation=1.5],
 ['impression array budget',t=>t.impressions=Array(421).fill(t.impressions[0])],
 ['unknown format',t=>t.format='other'],
 ['invalid date',t=>t.createdAt='2026-99-99'],
 ['out-of-card spacing',t=>t.spacing=[{kind:'space',row:0,col:61,span:2}]],
 ['unknown spacing kind',t=>t.spacing=[{kind:'word',row:0,col:1,span:1}]],
 ['foreign nested data',t=>t.impressions[0].note='hidden words'],
 ['prototype-shaped foreign key',t=>Object.defineProperty(t,'__proto__',{value:{note:'hidden'},enumerable:true})]
];
for(const [name,alter] of rejects)test(name,()=>{const t=clone(C.DEFAULT_TRACE);alter(t);assert.throws(()=>C.validateTrace(t));});
test('bad cadence refuses',()=>{const t=C.makeHandoff('One. Two.',1,date);t.cadence.sentenceLengths=[99];assert.throws(()=>C.validateTrace(t));t.cadence.vowelShare=Infinity;assert.throws(()=>C.validateTrace(t));});
test('file budget refuses before import',()=>assert.throws(()=>C.readHandoffJson(' '.repeat(65537))));
test('failed parse leaves prior data exact',()=>{const prior=clone(C.DEFAULT_TRACE),before=JSON.stringify(prior);assert.throws(()=>C.readHandoffJson('{'));assert.equal(JSON.stringify(prior),before);});
test('too many lines never silently truncate',()=>assert.throws(()=>C.renderCardSvg('\n'.repeat(9),C.DEFAULT_TRACE,art)));
test('too many characters refuse',()=>assert.throws(()=>C.makeHandoff('a'.repeat(421),1,date)));
test('invalid XML character refuses',()=>assert.throws(()=>C.renderCardSvg('bad\u0000note',C.DEFAULT_TRACE,art)));
test('420 uninterrupted characters fit and remain whole',()=>{const note='a'.repeat(420),l=C.layoutNote(note);assert.equal(l.lines.join(''),note);assert.equal(l.lines.length,7);});
console.log(JSON.stringify({result:'pass',cases:passes,scope:'Pure note layout, trace privacy shape, bounded imports and SVG generation; no browser interaction or anonymity proof'}));
