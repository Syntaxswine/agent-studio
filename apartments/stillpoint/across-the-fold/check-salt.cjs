// The Salt Post. Run node check-salt.cjs from anywhere, with Node 22 or later.
// Rebuild both lamps from an octagon. The book itself is the only input.
'use strict'
const {readFileSync}=require('node:fs'),path=require('node:path'),vm=require('node:vm')
const assert=require('node:assert/strict')
const book=readFileSync(path.join(__dirname,'salt.html'),'utf8')
const script=book.match(/<script id="salt-engine">([\s\S]*?)<\/script>/)[1]
const S=vm.runInNewContext(script+'\nPost',Object.create(null),{timeout:2000})
const range=n=>Array.from({length:n},(_,i)=>i)
const masks=range(256),cards=range(16),houses=range(8)
const sorted=x=>Array.from(x).sort((a,b)=>a-b)
const pop=m=>houses.filter(i=>m&(1<<i)).length
const oriented=[],dry=[]
// A and E are opposite. A turn advances A one place clockwise from house 3.
// Position measured by shorter distance round the octagon, zero through four.
for(const t of houses){
  const stripe=houses.map(i=>{
    const d=Math.abs(i-((t+2)%8))
    return 'ABCDE'[Math.min(d,8-d)]
  }).join('')
  if(t<4)assert.equal(S.strips[t],stripe)
  for(const q of range(32)){
    const s=[...'ABCDE'].filter((_,i)=>(1<<i)&q).join('')
    let m=0
    for(const c of stripe)m=2*m+Number(s.indexOf(c)!==-1)
    dry.push({t,s,m})
    if(!(q&4))oriented.push({t,s,m})
  }
}
assert.equal(oriented.length,128)
assert.equal(S.turns.length,64)
for(const {t,s,m} of oriented.filter(x=>x.t<4))assert(S.turns.some(x=>x.t===t&&x.s===s&&x.m===m))
assert.equal(new Set(oriented.map(x=>x.m)).size,59)
const real=masks.map(()=>new Set()),cost=masks.map(()=>Infinity)
for(const a of oriented)for(const b of oriented){
  if(a.m&b.m)continue
  const m=a.m|b.m
  real[m].add(b.m)
  cost[m]=Math.min(cost[m],a.s.length+b.s.length)
}
assert.deepEqual(sorted(S.quilt),cards)
for(const [i,v] of S.quilt.entries())assert.equal(pop(v^S.quilt[(i+1)%16]),1)
const dryCost=masks.map(()=>Infinity)
for(const a of dry)for(const b of dry)if(!(a.m&b.m)){
  dryCost[a.m|b.m]=Math.min(dryCost[a.m|b.m],a.s.length+b.s.length)
}
const extra=[0,0,0]
for(const m of masks){
  assert.deepEqual(sorted(real[m]),Array.from(S.desk[m]))
  assert(real[m].size>0,'street '+m)
  const name=houses.filter(i=>m&(128>>i)).map(i=>i+1).join('')||'off'
  assert.equal(S.digits(m),name)
  for(const f of real[m]){
    for(const l of [f,f^m]){
      const p=S.lamp[l]
      assert(oriented.some(o=>o.t===p.t&&o.s===p.s&&o.m===l))
    }
  }
  const clear=Math.ceil(pop(m&85)/2)+Math.ceil(pop(m&170)/2)
  const {fair,salt,extra:gap}=S.weather[m]
  for(const [pair,physical,expected] of [[fair,dry,dryCost[m]],[salt,oriented,cost[m]]]){
    assert.equal(pair.spent,expected)
    const {flo,nell}=pair
    assert.equal(flo.s.length+nell.s.length,expected)
    assert.equal(flo.m&nell.m,0)
    assert.equal(flo.m|nell.m,m)
    for(const {t,s,m:beam} of [flo,nell])assert(physical.some(o=>o.t===t&&o.s===s&&o.m===beam))
  }
  assert.equal(dryCost[m],clear)
  assert.equal(cost[m]-clear,gap)
  extra[gap]++
}
const count=real.reduce((n,l)=>n+l.size,0)
assert.equal(count,995)
assert.deepEqual(extra,[180,72,4])
assert.deepEqual(masks.filter(m=>S.weather[m].extra===2).map(S.digits),['3478','2367','1458','1256'])
const flip=m=>(m>>4)|((m&15)<<4)
const witnesses=(a,b,reverse=false)=>{
  const face=m=>reverse?flip(m):m
  return cards.filter(f=>{
    const x=real[face(16*a+f)],y=real[face(16*b+f)]
    return [...x].every(l=>!y.has(l))
  })
}
const need=new Set()
const keys=[13,11,14,12,7,3]
assert.deepEqual(sorted(S.letters),sorted(keys))
assert.equal(S.pairs.length,120)
assert.equal(S.rounds.length,6)
let i=0
for(const a of cards)for(const b of cards.slice(a+1)){
  assert.deepEqual(Array.from(S.pairs[i]),[a,b])
  const w=witnesses(a,b)
  assert.deepEqual(w,Array.from(S.exceptions[i++]))
  assert.deepEqual(w,witnesses(a,b,true))
  assert(w.some(f=>S.letters.includes(f)))
  if(w.length===1)need.add(w[0])
  for(const f of cards){
    const left=real[16*a+f],right=real[16*b+f]
    const common=sorted(left).filter(l=>right.has(l))
    assert.deepEqual(common,Array.from(S.shared(a,b,f)))
  }
}
// There is at least one pair for which each stamp is the sole witness,
// even if you are willing to try all sixteen cards on the other side.
assert.deepEqual(sorted(need),sorted(keys))
for(const [r,[a,b]] of S.rounds.entries()){
  assert.deepEqual(witnesses(a,b),[keys[r]])
  for(const f of S.letters){
    const lines=S.pencil(a,b,f)
    assert.equal(lines.length,2)
    for(const [side,n] of [a,b].entries()){
      const possible=real[(n<<4)|f]
      assert.equal(lines[side].length,2)
      assert.equal(new Set(lines[side]).size,2)
      assert(lines[side].every(x=>possible.has(x)))
      if(f===keys[r])assert.deepEqual(sorted(lines[side]),sorted(possible))
    }
    assert.equal(lines[0].some(x=>lines[1].includes(x)),f!==keys[r])
  }
}
console.log('The Salt Post passes. 59 beams, 995 ordered splits, 256 solvable streets.')
console.log('Both directions checked. All 120 pairs separated. Each of the six stamps is essential.')
console.log('36 pencil boxes checked. Extra shutters compared to clear weather, 0 / 1 / 2 →',extra.join(' / '))

// Read the pencil copy independently of the moving game. A printed 56
// means two houses. The spoken text must say so for both alternatives.
const table=book.split('<table class="sorting">')[1].split('</table>')[0]
const heading=Array.from(table.matchAll(/<th scope="col" aria-label="([^"]+)">(.*?)<\/th>/gs))
const paperRows=Array.from(table.matchAll(/<tr class="letterrow">([^]*?)<\/tr>/g))
assert.equal(heading.length,6)
assert.equal(paperRows.length,6)
const say=digits=>digits==='off'||digits==='blank'?digits:[...digits].join(' and ')
for(const [j,[,label,cell]] of heading.entries()){
 const marks=S.digits(S.letters[j])
 const name=cell.match(/<text [^>]+>([A-Z]+)<\/text>/)[1]
 assert(cell.endsWith('</svg>'+marks))
 assert.equal(label.toUpperCase(),(name+', Flo wants '+say(marks)).toUpperCase())
}
for(const [r,[,row]] of paperRows.entries()){
 const [a,b]=S.rounds[r]
 const [first,second]=[a,b].map(m=>m?S.digits(m<<4):'blank')
 const title='Delivery '+(r+1)+', Nell. Card one, '+say(first)+'. Card two, '+say(second)+'.'
 assert(row.includes('<th scope="row" aria-label="'+title+'"><b>'+(r+1)+'</b><span>I &nbsp; '+first+'</span><span>II &nbsp; '+second+'</span></th>'))
 const squares=Array.from(row.matchAll(/<td aria-label="([^"]+)"><span>([^<]+)<\/span><span>([^<]+)<\/span><\/td>/g))
 assert.equal(squares.length,6)
 for(const [j,[,sound,x,y]] of squares.entries()){
   const letters=Array.from(S.pencil(a,b,S.letters[j]),line=>Array.from(line,S.digits))
   assert.deepEqual([x,y],letters.map(pair=>pair.join(' / ')))
   const [one,two]=letters.map(pair=>pair.map(say).join(' or '))
   assert.equal(sound,'Card one, '+one+'. Card two, '+two+'.')
 }
}
console.log('By candlelight agrees on 6 stamps, 6 deliveries and 36 boxes, in print and in the labels.')
