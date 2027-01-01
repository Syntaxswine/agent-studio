'use strict'
// Beside long-enough.html and pull-the-sea.html, run with Node 18+.
// Add --letter to reveal Ada’s reply and show the candidates at each thread.
// No script from either page is run.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const {createHash}=require('node:crypto')
function read(name){
 const doc=fs.readFileSync(path.join(__dirname,name+'.html'),'utf8').replace(/\r/g,'')
 const [paper,code,...more]=doc.split('<script>')
 assert(code&&more.length===0)
 const script=code.split('</script>')[0]
 const signature=createHash('sha256').update(script).digest('base64')
 assert(paper.includes("script-src 'sha256-"+signature+"'"))
 assert(!/<script src=|<iframe|localStorage|fetch\(|XMLHttpRequest|sendBeacon\(/i.test(doc))
 const ids=Array.from(paper.matchAll(/\sid="([^"]+)"/g),m=>m[1])
 assert.equal(ids.length,new Set(ids).size)
 for(const ref of paper.matchAll(/(?:href="#|url\(#)([\w-]+)/g))assert(ids.includes(ref[1]),ref[1])
 return {paper,script}
}

const watch=read('long-enough'),sea=read('pull-the-sea')
assert(watch.paper.includes('href="pull-the-sea.html"'))
assert(sea.paper.includes('href="long-enough.html"'))
assert.equal((sea.paper.match(/ data-pane=/g)||[]).length,8)
const lines=process.argv.includes('--letter')

// The ship makes s beats while the island makes nine.
// Work on a circle of 81 marks, nine per ship beat and s per island beat.
// The pins are the starts x where a pair of lamps open together.
// A glimpse of b marks fits as long as x is within [b-9,s-b] of a pin.
// That interval must cover the biggest gap between consecutive pins.
const ring=x=>((x%81)+81)%81
function beat(top,lower,s){
 const pins=top.flatMap(i=>lower.map(j=>ring(s*i-9*j))).sort((x,y)=>x-y)
 const gap=Math.max(...pins.map((x,i)=>(pins[i+1]??(81+pins[0]))-x))
 return Math.max(0,Math.min(1,9/s,(s+9-gap)/(2*s)))
}
// Independent cross-check for integer speeds. Each overlap is made of
// line segments of slopes -1, 0, 1 with integer intercepts and corners.
// The worst of the longest uninterrupted overlaps occurs on a half mark.
function trial(k,a,s){
 let worst=1
 for(let h=0;h<162;h++){
    let best=0
    for(const i of k)for(const j of a){
       const phase=ring(9*j+h/2-i*s)
       for(const x of [phase,phase-81])best=Math.max(best,Math.min(s,x+9)-Math.max(0,x))
    }
    worst=Math.min(worst,best/s)
 }
 return worst
}
const possible=[]
for(let i=0;i<9;i++)for(let j=i+2;j<9;j++)for(let k=j+2;k<9&&k-i<8;k++)possible.push([i,j,k])
assert.equal(possible.length,30)
const table=new Map()
for(const k of possible)for(const a of possible){
 const values=[8,9,10].map(s=>{
    const v=beat(k,a,s)
    assert.equal(v,trial(k,a,s))
    return v
 })
 // At s=9 any duplicate leaves a gap of at least 18 and loses outright.
 // Otherwise pins are nine apart. Moving s by one shifts any two pins
 // by at most eight relative to each other. The cyclic order stands.
 // Each gap is affine in s. For each gap the bound is A + B/s,
 // monotone or constant. Check both endpoints to cover the continuum.
 const floor=Math.min(...values)
 table.set(floor,(table.get(floor)||0)+1)
 if(floor>=.25){
   assert(k[2]-k[1]===2&&k[1]-k[0]===2)
   assert(a[2]-a[1]===3&&a[1]-a[0]===3)
 }
}
assert.deepEqual([...table].sort((a,b)=>a[0]-b[0]),[[0,846],[1/8,27],[3/20,12],[3/10,15]])
console.log('All 900 pairs. Guaranteed length in island beats → number of pairs',table)

// On paper the gold runs for the whole light. The dark middle is all
// possible CENTRES of a wave. Its inset is one eighth of an island beat
// at either end, even on the boat. Read both sets of bars from the print.
const art=sea.paper.split('<div id="stock">')[1]
const boards=JSON.parse(sea.script.match(/^const boards=(.*)$/m)[1])
assert.equal(boards.length,3)
function bars(code){
 const found=art.split('<g data-lamp="'+code).slice(1)
 return found.map(group=>{
   const gold=group.match(/^(\d)"><rect x="([\d.]+)" y="0" width="([\d.]+)" height="5.8" rx="0" fill="#ffcd6d"/)
   const dark=group.split('</g>')[0].match(/<rect x="([\d.]+)" y="0" width="([\d.]+)" height="4.2" rx="0" fill="#0b2938"/)
   return {num:+gold[1],start:+gold[2],width:+gold[3],left:+dark[1],right:+dark[1]+ +dark[2]}
 })
}
function xOf(object){
 return +object.match(/^<g transform="translate\(([\d.]+) (?:0|24\.92)\) rotate\(0\) scale\(1 1\)"/)[1]
}
const answer=[]
let margin=Infinity
for(const [row,code] of [...'ABC'].entries()){
 const k=bars(code+'k'),a=bars(code+'a')
 const board=boards[row]
 const unit=k[0].width
 assert.equal(unit,[12,12,15][row])
 assert.deepEqual(k.map(v=>v.num),row?[1,3,5]:[1,4,7])
 assert.equal(a.length,6)
 for(const v of k.concat(a)){
   assert.equal(v.left-v.start,unit/8)
   assert.equal(v.start+v.width-v.right,unit/8)
 }
 const asData=({start,width,num})=>[start,width,num]
 assert.deepEqual(k.map(asData),board.shore)
 assert.deepEqual(a.map(asData),board.ship)
 assert.equal(board.pad,unit/8)
 for(const lamp of k){
   assert.equal(lamp.start,board.d+unit*(lamp.num-1))
   assert.equal(lamp.width,unit)
 }
 for(const lamp of a)assert.equal(lamp.width,13.5)
 const spike=xOf(art.split('data-eye="'+code+'">')[1])
 const cord=art.split('data-cord="'+code+'">').slice(1)
 assert.equal(cord.length,3)
 const choices=cord.map(c=>{
   const word=c.match(/<text [^>]*>([^<]+)<\/text>/)[1]
   const move=spike-xOf(c)
   assert(Math.abs(move)<=board.r)
   const lights=k.filter(v=>{
     const clear=a.map(u=>{
       const lo=v.left-u.right,hi=v.right-u.left
       margin=Math.min(margin,Math.abs(move-lo),Math.abs(move-hi))
       return lo<=move&&move<=hi
     })
     return clear.some(Boolean)
   }).map(v=>v.num)
   if(lines)console.log(code,word,'move',move,'mm →',lights)
   return {word,lights}
 })
 const fits=[]
 for(const i of choices[0].lights)for(const j of choices[1].lights)for(const h of choices[2].lights){
    const order=[i,j,h]
    if(new Set(order).size===3)fits.push(k.map(v=>choices[order.indexOf(v.num)].word))
 }
 assert.equal(fits.length,1)
 answer.push(fits[0].join(' '))
}
assert.equal(margin,2.25)
assert.equal(answer.join('<br>'),sea.paper.match(/<p class="hand">([^]*?)<\/p>/)[1])
console.log('One answer from the thread positions. Nearest change in possible lights at a word:',margin,'mm at design size.')
if(lines)console.log(answer.join('\n'))
