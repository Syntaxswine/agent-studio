// Read the actual bound theatre. Node 22+, no extra packages.
'use strict'
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),vm=require('node:vm')
const bound=fs.readFileSync(path.join(__dirname,'theatre.html'),'utf8')
const scripts=[...bound.matchAll(/<script(?: id="([-a-z]+)")?>([\s\S]*?)<\/script>/g)].map(m=>m[2])
assert.equal(scripts.length,3)
for(const src of scripts)new vm.Script(src)
const {Almanac:A,Town:D,Theatre:T}=vm.runInNewContext(scripts.slice(0,2).join('\n')+'\n;({Almanac,Town,Theatre})')
const all=Array.from({length:16},(_,i)=>i)
const stories=new Set(),letters=new Set(),roads=new Set(),upper=new Map(),lower=new Map(),actText=new Set(),prop=new Set()
const diff=(a,b)=>[0,1,2,3].filter(i=>(a^b)&(1<<i)).length
for(const w of all)for(const e of all){
 const {number,lane,name,hash}=D.address(w,e)
 const back=D.exact(hash)
 assert.deepEqual(Array.from(back),[w,e])
 assert.deepEqual(Array.from(D.visit(number,lane)),[w,e])
 const [west,east]=D.visit(number%16+1,lane)
 assert.equal(east,e)
 assert.equal(diff(w,west),1)
 const [other,flo]=D.visit(number,(lane+1)%16)
 assert.equal(other,w)
 assert.equal(diff(e,flo),1)
 roads.add(name);letters.add(hash)
 const {title,nell,flo:text,rooms}=A.read(w,e)
 assert(nell&&title&&text)
 const hi=(w&3)*4+(e&3),lo=(w>>2)*4+(e>>2)
 if(upper.has(hi))assert.equal(nell,upper.get(hi))
 if(lower.has(lo))assert.equal(text,lower.get(lo))
 upper.set(hi,nell)
 lower.set(lo,text)
 stories.add(nell+'\n'+text)
 assert.equal(rooms.length,4)
 for(const [r,room] of rooms.entries()){
   assert.equal(room.west,A.floors[r].west[(w>>r)&1])
   assert.equal(room.east,A.floors[r].east[(e>>r)&1])
   assert.equal(room.text,A.floors[r].events[((w>>r)&1)*2+((e>>r)&1)])
   actText.add(room.text)
   prop.add(room.west);prop.add(room.east)
 }
}
for(const set of [stories,letters,roads])assert.equal(set.size,256)
for(const set of [upper,lower,actText,prop])assert.equal(set.size,16)
for(const bad of ['','#0-anchor-lane','#17-anchor-lane','#04-anchor-lane','#1-anchor-lane/','#4-pear-tree','#3-unknown','#2-Anchor-lane'])assert.equal(D.exact(bad),null)
const states=new Set()
for(let i=0;i<4;i++)for(const a of [0,1])for(const b of [0,1]){
  // Either screen must give no clue about the other person's choice.
  assert(T.scene(i,a,b,0,-1)===T.scene(i,a,b^1,0,-1))
  assert(T.scene(i,a,b,0,1)===T.scene(i,a^1,b,0,1))
  assert(T.scene(i,a,b,0,-1)!==T.scene(i,a^1,b,0,-1))
  assert(T.scene(i,a,b,0,1)!==T.scene(i,a,b^1,0,1))
  for(let t=0;t<=80;t++){
    const s=T.scene(i,a,b,t/80)
    if(t===0||t===80)states.add(s)
    assert(s.startsWith('<svg')&&s.endsWith('</svg>'))
    assert(!/undefined|Infinity|NaN|<script/.test(s))
  }
}
assert.equal(states.size,32)
console.log('256 distinct addresses with 256 diary pairings. All entries round-trip and both walks change one room.')
console.log('16 encounters with 1,296 samples. Four West and East panels tested for hidden choices.')
