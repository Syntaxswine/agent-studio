'use strict'
// Read the twelve tiles on the uncut page. Turn the three double
// leaves by hand, check both sides against the letters, then take the
// walk round the hem. No page code is executed. Run beside both books.
const assert=require('node:assert/strict')
const fs=require('node:fs'),path=require('node:path')
const shelf=f=>fs.readFileSync(path.join(__dirname,f),'utf8').replace(/\r/g,'')
const book=shelf('tug.html'),dark=shelf('clothesline.html')
const between=(s,a,b)=>{
 const from=s.indexOf(a),to=s.indexOf(b,from+a.length)
 assert(from!==-1&&to!==-1,'Missing '+a+' or '+b)
 return s.slice(from+a.length,to)
}
for(const doc of [book,dark]){
 const ids=Array.from(doc.matchAll(/\sid="([^"]+)"/g),m=>m[1])
 assert.equal(new Set(ids).size,ids.length)
 for(const [,t]of doc.matchAll(/href="([^"]+)"/g)){
   if(t.startsWith('data:image/svg+xml,'))continue
   if(t.startsWith('#'))assert(ids.includes(t.slice(1)),t)
   else assert(['tug.html','clothesline.html','day.html'].includes(t),t)
 }
 const content=doc.replaceAll('xmlns="http://www.w3.org/2000/svg"','').replaceAll("typeof module!=='undefined'",'')
 assert(!/(undefined|NaN|http:|https:|localstorage|localhost|xmlhttprequest|<iframe|fetch\()/i.test(content))
}
assert(!book.includes('<script'))
assert(book.includes('href="clothesline.html"')&&dark.includes('href="tug.html"'))
const type=s=>Array.from(s.matchAll(/<text [^>]*>([^<]*)<\/text>/g),m=>m[1])
const sheet=between(book,'<div class="pattern">','</div>')
const printed=sheet.split(/<g transform="translate\((\d+) (\d+)\) rotate\((0|180)\) scale\(0\.5\)">(?=<g data-side=)/)
assert.equal(printed.length,1+4*12)
const sheets=[]
const wash=between(book,'<div class="washing">','<div id="move">')
for(let row=0;row<4;row++){
 const reverse=!!(row%2)
 const flap=[]
 for(let col=0;col<3;col++){
   const [x,y,a,tile]=printed.slice(1+4*(3*row+col))
   assert.equal(+x,2+60*(col+Number(reverse)))
   assert.equal(+y,9+51*(row+Number(reverse)))
   assert.equal(+a,reverse?180:0)
   const [letter,word]=type(tile)
   const [,side,j,bit]=tile.match(/data-side="(\w+)" data-place="(\d)" data-choice="(\d)"/)
   assert.equal(side,reverse?'reply':'call')
   assert.equal(+j,reverse?2-col:col)
   assert.equal(+bit,+(row===0||row===3))
   assert.equal(letter,['BP','EI','GT'][col][bit])
   assert(tile.includes(reverse?'translate(106 80) rotate(180)':'translate(14 80) rotate(0)'))
   const label=between(wash,'<label class="page p'+col+'">','</label>')
   const state=between(label,'<span class="side '+(reverse?'blue':'red')+' b'+bit+'">','</svg>')
   assert.deepEqual(type(state),[word,letter])
   const scene=s=>between(s,'data-choice="'+bit+'">','<path d="M5 70H115"')
   assert.equal(scene(tile),scene(state))
   flap.push({word,letter,scene:scene(tile)})
 }
 sheets.push(flap)
}
assert(sheet.includes('M62 9V111M122 9V111'))
const cycle=new Map()
for(let n=0;n<8;n++){
 const call=[],reply=[]
 for(let j=0;j<3;j++){
   const pair=sheets.map(row=>row[j])
   // Two pairs, blank faces touching. One can hang between us
   // and the other, or swing round behind the other.
   if(!(n>>j&1))pair.push(...pair.splice(0,2))
   call.push(pair[0])
   reply.unshift(pair.at(-1))
 }
 const spell=a=>a.map(v=>v.letter).join('')
 const say=a=>a.map(v=>v.word).join(' ')
 const name=spell(call)
 assert.equal(name,spell(reply.slice().reverse()))
 const id=name.toLowerCase()
 const letter=between(book,'<article id="'+id+'"','</article>')
 assert.equal(between(letter,'<h2 id="','"'),name)
 const body=between(letter,'<div class="slip">','<div class="foot">')
 const keepsake=between(letter,'<div class="folded">','</div>')
 const turns=Array.from(body.matchAll(/<h3>([^<]+)<\/h3>/g),m=>m[1])
 const toLine=a=>say(a).slice(0,1)+say(a).slice(1).toLowerCase()+'.'
 assert.deepEqual(turns,[toLine(call),toLine(reply)])
 assert.deepEqual(type(body),[...say(call).split(' '),...say(reply).split(' ')])
 for(const v of [...call,...reply]){
   assert(body.includes(v.scene))
   assert(keepsake.includes(v.scene))
 }
 assert(keepsake.includes('translate(184 133) rotate(180)'))
 const verse=Array.from(body.matchAll(/<span>([^<]+)<\/span>/g),m=>m[1])
 assert(verse.length===3||verse.length===4)
 const ticket=type(keepsake)
 assert.deepEqual(ticket.slice(3),[
    ...say(reply).split(' '),turns[1],...verse.slice(2),'STILLPOINT   ·   ACROSS THE FOLD',
    ...say(call).split(' '),turns[0],...verse.slice(0,2),'A LITTLE TUG   ·   '+name])
 const css=[0,1,2].map(j=>':has(#leaf'+j+(n>>j&1?':checked':':not(:checked)')+')').join('')
 const address='v'+n.toString(2).padStart(3,'0').split('').reverse().join('')
 assert(book.includes('.desk'+css+' .'+address+'{display:block}'))
 const open=between(book,'<div class="ending '+address+'">','</div>')
 assert(open.includes('href="#'+id+'"')&&turns.every(t=>open.includes('>'+t+'<')))
 const next=letter.match(/href="#([a-z]{3})">Next/)[1]
 assert.equal([...id].filter((s,i)=>s!==next[i]).length,1)
 cycle.set(id,next)
}
let place='peg'
const visit=new Set()
while(!visit.has(place)){
 visit.add(place)
 place=cycle.get(place)
 assert(place)
}
assert.equal(visit.size,8)
assert.equal(place,'peg')
console.log('A Little Tug. Twelve tiles, eight calls and replies, eight matching keepsakes. The closed walk changes one leaf at a time.')
const program=between(dark,'<script>','</script>')
assert(dark.includes("'sha256-"+require('node:crypto').createHash('sha256').update(program).digest('base64')+"'"))
const still=between(dark,'<details id="still">','</details>')
const line=between(dark,'<div class="sundry">','</div>')
const questions=[],answers=[]
for(const [i,v]of Array.from(still.matchAll(/<article ><h3>([^<]*)<\/h3>(.*?)<\/article>/gs)).entries()){
 const part=line.split('data-place="'+i+'" data-memory="'+(3-i)+'">')[1]
 const pieces=part.split('data-bank="kitchen">')
 const reverse=type(pieces[0]),face=type(pieces[1])
 assert.equal(reverse[0],v[1])
 const poem=Array.from(v[2].matchAll(/<span>([^<]+)<\/span>/g),m=>m[1])
 assert.deepEqual(reverse.slice(1,4),poem)
 questions.push(face[1])
 answers.unshift(reverse[4])
}
for(const [bank,words]of [['kitchenbank',questions],['towerbank',answers]]){
 const open=between(dark,'<div class="'+bank+'">','</p>')
 const panels=Array.from(open.matchAll(/<svg [^>]*>(.*?)<\/svg>/gs),m=>type(m[1]).at(-1))
 assert.deepEqual(panels,words)
 assert.equal(open.split('<p class="saying">')[1],words.join(' '))
}
assert.equal(questions.join(' '),'Are you still there at the other end?')
assert.equal(answers.join(' '),'Give the line a little tug. You’ll feel me laughing.')
console.log('The Other End. The four cloths carry the four verses and both readings of the line.')
