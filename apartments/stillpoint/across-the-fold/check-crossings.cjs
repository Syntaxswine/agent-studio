'use strict'
// Sit two people opposite one another. Each has one of the printed
// tables, a coin and a memory of just the last thing they said.
// This reads the two bound HTML files without running the games.
// Run with Node 18 or later. Pass --read to see the possible poems.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const {createHash}=require('node:crypto')
const shelf=f=>fs.readFileSync(path.join(__dirname,f),'utf8').replace(/\r/g,'')
const game=shelf('how-long.html'),twins=shelf('two-returns.html')
const texts=s=>Array.from(s.matchAll(/<text [^>]*>([^<]*)<\/text>/g),m=>m[1])
for(const doc of [game,twins]){
 const scripts=Array.from(doc.matchAll(/<script>([\s\S]+?)<\/script>/g))
 assert.equal(scripts.length,1)
 const signature=createHash('sha256').update(scripts[0][1]).digest('base64')
 assert(doc.includes("script-src 'sha256-"+signature+"'"))
 assert(!/<script src=|<iframe|localStorage|fetch\(|XMLHttpRequest|sendBeacon\(/i.test(doc))
 const ids=Array.from(doc.split('<script>')[0].matchAll(/\sid="([^"]+)"/g),m=>m[1])
 assert.equal(ids.length,new Set(ids).size)
}
const sheet=game.split('<aside id="sheet">')[1].split('</aside>')[0]
const [top,...strips]=sheet.split('<g data-strip="')
const labels=texts(top).filter(t=>/^[BP][EI][GT]$/.test(t))
const cells=Array.from(game.matchAll(/<t[hd](?: scope="row")?>([BP][EI][GT])<\/t[hd]>/g),m=>m[1])
assert.equal(labels.length,32)
assert.deepEqual(cells,labels)
const card=[new Map(),new Map()],verse=new Map()
for(let i=0;i<32;i+=4){
   const row=labels.slice(i+1,i+4),heard=labels[i]
   for(let j=0;j<3;j++){
      const changes=Array.from(heard,(c,k)=>c===row[j][k]?'':k).join('')
      assert.equal(changes,String(j))
   }
   card[Number(i>=16)].set(heard,row)
}
for(const [i,strip]of strips.entries()){
   const [word,...parts]=texts(strip)
   assert(strip.startsWith(word+'"'))
   assert(card[1-i%2].has(word))
   assert(parts.length)
   const line=parts.join(' ')
   assert(game.includes('<dt>'+word+'</dt><dd>'+line+'</dd>'))
   verse.set(word,line)
}
assert.equal(verse.size,8)
function play(first,second,kitchen,boat){
 const stay=[kitchen,boat],said=['PEG',null],coin=[null,null],trail=['PEG']
 for(let i=0;i<8;i++){
   const me=1-i%2,heard=trail.at(-1)
   const row=card[me].get(heard)
   const skip=row.indexOf(said[me])
   if(i)assert(skip>=0)
   const possible=[0,1,2].filter(t=>t!==skip&&(coin[me]===null||stay[me]===(coin[me]===t)))
   assert.equal(possible.length,i<2?3-i:1)
   coin[me]=possible[i===0?first:i===1?second:0]
   const word=said[me]=row[coin[me]]
   if(word==='PEG')return {trail,stay}
   assert(!trail.includes(word))
   trail.push(word)
 }
 throw Error('No return to the kitchen.')
}
const trips=[]
for(let i=0;i<3;i++)for(let j=0;j<2;j++)
 for(const k of [false,true])for(const b of [false,true])trips.push(play(i,j,k,b))
assert.equal(new Set(trips.map(t=>t.trail.join(' '))).size,24)
const draw=(t,who)=>new Map(t.trail.map((word,i,list)=>[word,list[(i+(i%2===who?-1:1)+list.length)%list.length]]))
const key=m=>[...m.keys()].sort().map(v=>v+m.get(v)).join(' ')
for(const size of [4,6,8]){
 const set=trips.filter(t=>t.trail.length===size)
 assert.equal(set.length,size===8?12:6)
 for(const t of set){
   const [k,b]=t.stay
   assert.equal(size,k!==b?8:k?4:6)
   // Keep the same promises and the same stitch at PEG on one side.
   const side=k&&!b?0:1
   const matches=set.filter(u=>u.stay.join()===t.stay.join()&&draw(u,side).get('PEG')===draw(t,side).get('PEG'))
   assert.equal(matches.length,2)
   const mate=matches.find(u=>u!==t)
   if(size===8)assert.equal(key(draw(t,side)),key(draw(mate,side)))
   const same=[...verse.keys()].filter(v=>draw(t,1-side).get(v)===draw(mate,1-side).get(v))
   assert.equal(same.length,size===8?0:2)
   for(const v of same)assert.equal(draw(t,1-side).has(v),size===6)
   if(process.argv.includes('--read'))console.log(t.trail.join(' ')+'\n'+t.trail.map(w=>verse.get(w)).join('\n')+'\n')
 }
}
for(const side of [0,1]){
   const seen=new Map()
   for(const t of trips){
      const s=key(draw(t,side))
      if(seen.has(s))assert.deepEqual(seen.get(s),t.stay)
      seen.set(s,t.stay)
   }
   assert.equal(seen.size,21)
}
// Follow the actual ink in the printed diptych. A place on the far
// side has the reflected horizontal coordinate of the near side.
function readInk(sheet){
 const strokes=[new Map(),new Map()]
 const port=(a,b,boat)=>{
   const x=boat?+a:180-a,y=+b
   const outer=Math.abs(x-57)>30
   assert(Math.abs(Math.abs(x-57)-(outer?45.44:20.16))<.01)
   assert(Math.abs(Math.abs(y-58.5)-(outer?36.04:15.64))<.01)
   return (outer?'P':'B')+(x<57?'E':'I')+(y<58.5?'G':'T')
 }
 for(const [,x,y,a,b,c]of sheet.matchAll(/<path d="M([\d.]+) ([\d.]+)L([\d.]+) ([\d.]+)" fill="none" stroke="(#[\da-f]+)" stroke-width="1.03"/g)){
    const boat=c==='#146473',s=strokes[+boat]
    const u=port(x,y,boat),v=port(a,b,boat)
    assert(!s.has(u)&&!s.has(v))
    s.set(u,v);s.set(v,u)
 }
 const t=['PEG']
 for(let i=0;i<8;i++)t.push(strokes[1-i%2].get(t.at(-1)))
 assert.equal(t.at(-1),'PEG')
 assert(trips.some(u=>u.trail.concat('PEG').join()===t.join()))
 assert.equal(texts(sheet).slice(-3,-1).join(' · '),t.join(' · '))
 return strokes.map(key)
}
const prints=twins.split('<div class="printout">')[1].split('</div>')[0].split('</svg>')
assert.equal(prints.length,4)
const [one,two]=prints.slice(0,2).map(readInk)
assert.equal(one[1],two[1])
assert.notEqual(one[0],two[0])
assert(!prints[2].includes('stroke-width="1.03"'))
console.log('Both sets of cards agree. All 24 crossings, 192 windows, two routes read back from the printed stitches.')
