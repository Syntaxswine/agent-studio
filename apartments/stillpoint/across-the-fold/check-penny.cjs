'use strict'
// Read the final sheets rather than the generator. Use the octagon to
// reconstruct the possible beams from physical settings, independently
// of the chart or the ticket-making code.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm')
const read=file=>fs.readFileSync(path.resolve(__dirname,file),'utf8')
const printed=read('penny-paper.html')
const range=n=>Array.from({length:n},(_,i)=>i)
const all=range(256),masks=[170,85]
const houseMask=s=>[...s].reduce((m,d)=>m|(128>>(Number(d)-1)),0)
const houses=m=>range(8).filter(i=>m&(128>>i)).map(i=>i+1).join('')
const pop=m=>houses(m).length
const flip=m=>(m>>1)|((m&1)<<7)
const readRow=(name,stamp)=>[...printed.match(new RegExp('<tr data-'+name+'="'+stamp.replace('.','[.]')+'">([\\s\\S]*?)</tr>'))[1]
 .matchAll(/<t[dh][^>]*>([\s\S]*?)<\/t[dh]>/g)].map(x=>x[1].replace(/<[^>]+>/g,'').trim())
const turns=[],cost=all.map(()=>Infinity),beams=new Set()
for(let t=0;t<8;t++){
 const columns=[0,1,3,4].map(d=>range(8).reduce((m,h)=>{
  const delta=Math.abs(h-((t+2)%8))
  return Math.min(delta,8-delta)===d?m|(128>>h):m
 },0))
 turns.push(columns)
 for(let buttons=0;buttons<16;buttons++){
  const m=columns.reduce((b,a,k)=>buttons&(1<<k)?b|a:b,0)
  cost[m]=Math.min(cost[m],pop(buttons))
  beams.add(m)
 }
}
assert.equal(beams.size,59)
const splits=all.map(()=>new Set()),opt=all.map(()=>Infinity)
for(const a of beams)for(const b of beams)if(!(a&b)){
 splits[a|b].add(a)
 opt[a|b]=Math.min(opt[a|b],cost[a]+cost[b])
}
assert.equal(opt.reduce((a,b)=>a+b,0),720)
assert.equal(splits.reduce((s,q)=>s+q.size,0),995)
const sheets=range(2).map(w=>range(4).map(t=>readRow('schedule',w+'.'+t)))
assert.deepEqual(sheets[0],sheets[1])
const tickets=masks.map(()=>new Map()),groups=masks.map(()=>[])
for(const [t,row] of sheets[0].entries()){
 assert.equal(row[0],String(t))
 for(let side=0;side<2;side++){
  assert.deepEqual(readRow('shutter',side+'.'+t),[String(t),...turns[t].map(houses)])
  const trio=row[side+3].split(' → ')
  assert.equal(trio[0].length,3)
  const lists=row[side+1].split(' · ').map(x=>x==='–'?'':x)
  for(const signal of [t,t+4]){
   const help=signal>=4,turn=help?Number(trio[1]):t
   const cards=help?[trio[0]]:lists
   groups[side][signal]={help,turn,trio:help?houseMask(trio[0]):0}
   for(const card of cards){
    const m=houseMask(card)
    assert.equal(houses(m),card)
    assert.equal(m&masks[1-side],0)
    assert(!tickets[side].has(m))
    assert.equal(pop(m)===3,help)
    if(help)assert([turns[turn][0],turns[turn][3]].every(x=>(x&m)===x))
    tickets[side].set(m,signal)
   }
  }
 }
}
assert.equal((printed.match(/data-mark=/g)||[]).length,6)
for(const [who,deck] of tickets.entries()){
 assert.equal(deck.size,16)
 groups[who][8]={help:false,turn:deck.get(masks[who]),trio:0}
}
function ticket(side,m,use){return use&&m===masks[side]?8:tickets[side].get(m)}
function play(side,m,other,use){
 const my=ticket(side,m,use),i=groups[side][my],j=groups[1-side][other]
 const myTurn=my===8&&j.help?j.turn:i.turn
 const theirTurn=other===8&&i.help?i.turn:j.turn
 const first=(t,w)=>turns[t].find(shutter=>(shutter&w)===shutter)
 const take=j.help?first(myTurn,j.trio):0
 const give=i.help?first(theirTurn,i.trio):0
 assert.equal(give&m,give)
 const keep=m^give
 const t=i.help&&!j.help?tickets[side].get(keep):myTurn
 const aim=keep|take
 const active=turns[t].map((x,k)=>(x&aim)===x?k:-1).filter(k=>k>=0)
 const beam=active.reduce((b,k)=>b|turns[t][k],0)
 assert.equal(beam,aim)
 const letters=active.map(k=>'ABDE'[k]).join('')
 return {t,beam,letters,signal:my}
}
// The quiet solo book and the table game should produce the same answers.
const P=vm.runInNewContext(read('penny.html').match(/<script id="ferry-rules">([\s\S]*?)<\/script>/)[1]+'\nPenny')
const sample=(s)=>s.t+' / '+(s.letters||'–')
const answers={}
for(const mode of range(4)){
 let total=0,loss=[]
 for(const m of all){
  const orders=masks.map(b=>m&b),use=[mode&1,mode&2]
  const sent=orders.map((q,i)=>ticket(i,q,use[i]))
  const settings=orders.map((q,i)=>play(i,q,sent[i^1],use[i]))
  const [a,b]=settings
  assert.equal(a.beam&b.beam,0)
  assert.equal(a.beam|b.beam,m)
  const n=a.letters.length+b.letters.length
  total+=n
  if(n!==opt[m])loss.push(houses(m))
  for(const [side,r] of settings.entries()){
   const actual=P.land(side,houses(orders[side]),sent[side^1],use[side])
   assert.equal(actual.signal,r.signal);assert.equal(actual.turn,r.t)
   assert.equal(actual.letters,r.letters)
   assert.equal(actual.target,houses(r.beam))
  }
  answers[mode+'-'+m]=settings.map(sample)
 }
 assert.equal(total,[724,722,722,720][mode])
 assert.equal(loss.length,total-720)
 console.log('Ninth signal on '+['neither','odd','even','both'][mode]+' → '+total+' shutters. Extra light on '+(loss.join(', ')||'no crossing')+'.')
}
for(let n=1;n<=6;n++){
 const row=readRow('leg',String(n))
 const orders=masks.map((_,i)=>printed.match(new RegExp('data-slip="'+n+'-'+i+'"[^>]*>[\\s\\S]*?<b>([1-8]+)</b>'))[1])
 const m=houseMask(orders.join(''))
 assert.deepEqual(masks.map(w=>houses(w&m)),orders)
 assert.deepEqual(row.slice(1,3),answers['0-'+m])
 assert.deepEqual(row[3]==='same'?row.slice(1,3):row[3].split(' &nbsp;·&nbsp; '),answers['3-'+m])
}

// Why eight signals must buy four surplus lights. Select nine lists on
// one side and just TWO test lists on the other. Whenever two lists
// send the same ticket, the other lamp must have a common response to
// those two lists, separately for each test.
function proof(rotate){
 const cast=s=>rotate?flip(houseMask(s)):houseMask(s)
 const candidates=['7','5','57','35','357','157','137','135','1357'].map(cast)
 const tests=['6','468'].map(cast)
 const intersection=(x,y,t)=>[...splits[x|t]].filter(beam=>splits[y|t].has(beam))
 if(!rotate){
  const solo=read('penny.html')
  const slips=JSON.parse(solo.match(/<script id="slips" type="application\/json">([\s\S]*?)<\/script>/)[1])
  assert.equal(slips.length,6)
  const twins=[...solo.matchAll(/<p data-line="(\d+)"><span>(.*?)<\/span> <span>(.*?)<\/span><\/p>/g)]
  assert.deepEqual(twins.map(t=>[Number(t[1]),t[2],t[3]]),slips.map((v,i)=>[i,v[3],v[4]]))
  for(const [j,v] of slips.entries())for(const i of [0,1]){
   const slip=printed.split('data-slip="'+(j+1)+'-'+i+'"')[1].split('</p>')[0]
   assert(slip.includes('<b>'+v[i+1]+'</b>'))
   assert(slip.includes('<p>'+v[i+3]))
  }
  const proofRows=[...solo.matchAll(/<tr data-list="(\d+)">([\s\S]*?)<\/tr>/g)]
  assert.deepEqual(proofRows.map(m=>houseMask(m[1])),candidates)
  for(const [j,m] of proofRows.entries()){
   const replies=[...m[2].matchAll(/<td>(.*?)<\/td>/g)].map(row=>[...row[1].matchAll(/<span>([^<]*)<\/span>/g)].map(v=>v[1]==='off'?0:houseMask(v[1])).sort())
   assert.deepEqual(replies,tests.map(t=>[...splits[candidates[j]|t]].sort()))
  }
  console.log('Both voices agree in all six scenes. Every reply in the clerk’s book agrees with the lamp geometry.')
 }
 const pairs=[]
 for(const [i,x] of candidates.entries())for(const y of candidates.slice(i+1)){
  if(tests.every(t=>intersection(x,y,t).length))pairs.push([x,y])
 }
 assert.deepEqual(pairs,[['57','1357'].map(cast),['35','1357'].map(cast)])
 // The first eight candidates must all be different. With only eight
 // tickets, the ninth must share with one of the two indicated cards.
 // In either case, two triples force one whole extra open shutter.
 const expensive=new Set()
 for(const [i,[x,y]] of pairs.entries()){
  for(const t of (i?['268','246']:['468','248']).map(cast)){
   const mandatory=cast(i?'26':'48')
   assert.deepEqual(intersection(x,y,t),[mandatory])
   const v=y|t
   assert.equal(cost[mandatory]+cost[v^mandatory],opt[v]+1)
   expensive.add(v)
  }
 }
 return expensive
}
const west=proof(false),east=proof(true)
assert([...west].every(v=>!east.has(v)))
console.log('Both pairs of unavoidable losses are distinct. All eight tickets and the ninth fare suffice at their respective bounds.')
