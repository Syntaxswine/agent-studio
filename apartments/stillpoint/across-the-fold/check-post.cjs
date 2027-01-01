'use strict'
// Read only the pressed HTML. No DOM, files from readers or network.
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm')
const here=f=>fs.readFileSync(require('node:path').join(__dirname,f),'utf8')
const raw=here('rain-press.html')
const js=raw.split('<script>')[1].split('</script>')[0]
const part=(a,b)=>{assert(js.indexOf(a)>=0&&js.indexOf(a)<js.indexOf(b));return js.slice(js.indexOf(a),js.indexOf(b))}
const app=vm.runInNewContext(
 js.slice(0,js.indexOf('const $=q=>'))+'; const light=1,dark=0;'+
 part('const contents=','function showTrail(')+
 part('function morningPost(','function tale(')+
 ';return {cup,ship,typecase,parcel,survivors,voices,morningPost,edition,digestSheet,stepBack}})()',{}, {timeout:3000})
const {stepBack,parcel,survivors,voices,morningPost,edition,digestSheet}=app
const titles=['ARE YOU UP?','ONLY JUST','TEA AT SIX?','ON MY WAY','STILL WARM']
assert.equal(parcel.length,5)
assert.equal(voices.length,8)
for(const v of voices)assert(raw.split('<noscript>')[1].split('</noscript>')[0].includes(v))
const plates=[],counts=[]
for(let k=0;k<4;k++){
  const sheet=morningPost(k)
  const {drawn,weather,lines}=sheet
  assert.equal(weather,['mist','drops','ripples','still'][k])
  assert.deepEqual([...lines],titles.slice(k,k+2))
  const {marks,svg}=edition(drawn,lines,weather)
  const verified=digestSheet(svg)
  assert.equal(verified.weather,weather)
  for(const line of titles)assert(!svg.includes(line))
  assert(!/<(script|style|image|metadata|foreignObject|a)\b|href=|data:|onload=/i.test(svg))
  assert.throws(()=>digestSheet(svg.replace('syntaxswine','somewhere-else')))
  for(let i=0;i<2;i++){
    const bits=verified.drawn[i]
    assert.equal(bits.length,405)
    assert.deepEqual([...bits],[...parcel[k+i][0]])
    if(plates[k+i])assert.deepEqual([...bits],plates[k+i])
    plates[k+i]=[...bits]
  }
  counts.push([marks.front.length,marks.back.length])
}
assert.equal(new Set(plates.map(p=>p.join(''))).size,5)
const common=plates[0].flatMap((_,i)=>plates.every(p=>p[i])?[i]:[])
assert.deepEqual(common,[...Array.from({length:18},(_,j)=>193+j),362])
assert.deepEqual(common,Array.from(survivors,r=>Array.from({length:r.length},(_,k)=>r.first+k)).flat())
assert(counts.every(([a,b])=>a===7695&&b===6885))
console.log('Before breakfast. Four reconstructed letters, five distinct pictures. Every letter keeps the 18-block stroke and a nineteenth light at L14.')

// Try the tray of letters, all four rulings and deliberately damaged sheets.
const press=app
const tray=Object.keys(press.typecase)
let seed=870
function dice(m=2){
 seed=(Math.imul(seed,1664525)+1013904223)>>>0
 return Math.floor(seed*m/2**32)
}
const text=()=>Array.from({length:dice(12)},()=>tray[dice(tray.length)]).join('').trim()
let total=0,len=0
function check(art,labels){
 for(const style of ['drops','mist','ripples','still']){
   const {svg,marks}=press.edition(art,labels,style)
   assert(svg.length<460000)
   len=Math.max(len,svg.length)
   const lifted=press.digestSheet(svg)
   assert.equal(lifted.weather,style)
   for(let j=0;j<2;j++){
     assert.equal(labels[j],lifted.lines[j])
     assert.equal(lifted.drawn[j].length,405)
     assert(lifted.drawn[j].every((v,k)=>v===art[j][k]))
     for(let y=0;y<75;y++)for(let x=0;x<81;x++){
       const f=marks.front[(y+10)*81+x],b=marks.back[(y+j*10)*81+x]
       assert.equal(+(f===b),art[j][Math.floor(y/5)*27+Math.floor(x/3)])
     }
   }
   total++
 }
}
const blank=new Uint8Array(405),sun=new Uint8Array(405).fill(1)
check([blank,blank],['',''])
check([sun,sun],['A','BBB'])
check([sun,blank],['   X   Y  '.trim(),'HI ♥'])
for(let i=0;i<tray.length;i+=11)check([press.cup,press.ship],[tray.slice(i,i+11).join('').trim(),text()])
for(let k=0;k<20;k++)check([0,1].map(()=>Uint8Array.from({length:405},()=>dice())),[text(),text()])
const {svg}=press.edition([press.cup,press.ship],['TEA AT SIX','ALL ABOARD'])
for(const bad of [svg+'!',svg.slice(0,240),svg.replace('V','-'),'',svg.replace('M0 ','M27 '),'x'.repeat(460001)]){
 assert.throws(()=>press.digestSheet(bad))
}
console.log(total,'sheets through all four rulings. Complete tray of',tray.length,'symbols. Largest proof',len,'bytes. Six invalid sheets refused.')

// For every stop of the slider, compare the window at a distance
// against the two individual half-width stripes in the folded paper.
const light=new Uint8Array(1020*81)
let n=0
const context={
 fillRect(x,y,w,h){
  if(this.fillStyle===0){
    if(x||y||w!==1620||h!==1020)throw Error('Partial clear')
    light.fill(0);return
  }
  if(this.fillStyle!==1||w!==20||x%20||x<0||x>=1620||y<0||y+h>1020)throw Error('Out of bounds')
  for(let py=y;py<y+h;py++)light[py*81+x/20]++
 }
}
for(let k=0;k<4;k++){
 const {drawn,lines,weather}=morningPost(k)
 const {marks}=edition(drawn,lines,weather)
 for(let pos=0;pos<=120;pos++){
   stepBack(context,marks,120-pos)
   for(let y=0;y<1020;y++){
     const a=Math.floor((y+120-pos)/12)*81,b=Math.floor(y/12)*81
     for(let x=0;x<81;x++){
       const front=marks.front[a+x],back=marks.back[b+x]
       const left=front===1&&back===1,right=front===0&&back===0
       if(light[y*81+x]!==Number(left)+Number(right))throw Error([k,pos,x,y].join('/'))
       n++
     }
   }
 }
}
assert.equal(n,39988080)
console.log('Folded light at all 121 positions in all four sheets.',n,'stripe slices compared.')

// The four sheets in the paper book have a number instead of an
// addressable file name. Remove only that label and restore the IDs.
// All the actual ink, including the words, must survive intact.
const book=here('next-boat.html')
const paper=book.split('<section id="copies"')[1].split('</section>')[0]
const copies=Array.from(paper.matchAll(/<div data-copy="([^"]+)">(<svg[\s\S]*?<\/svg>)<\/div>/g),m=>[m[1],m[2]])
assert.deepEqual(copies.map(v=>v[0]),['cards','1','2','3','4','reply'])
for(let k=1;k<=4;k++){
 const impression=copies[k][1]
 assert(impression.includes('LETTER  '+k+'     /     '))
 const plain=impression.replace(/<text x="92" y="133\.12" [^>]+>LETTER  [1234]     \/     [A-Z ]+<\/text>/,'')
   .replace('id="letter-'+k+'-front"','id="paper-front"')
   .replace('id="letter-'+k+'-back"','id="paper-back"')
 const sheet=digestSheet(plain)
 const source=morningPost(k-1)
 assert.equal(sheet.weather,source.weather)
 assert.deepEqual(sheet.lines,source.lines)
 assert.deepEqual(sheet.drawn,source.drawn)
}
const captions=[...copies[0][1].matchAll(/<g class="slip" data-side="(I|II)">([\s\S]*?)<\/g>(?=<g class="slip"|<path d="M0 |<\/svg>)/g)]
const miniatures=[...book.matchAll(/<svg class="little" [^>]*><path [^>]* d="([^"]+)"\/><\/svg>/g)]
assert.equal(captions.length,8)
assert.equal(miniatures.length,8)
for(let i=0;i<8;i++){
 const picture=(i+1)>>1
 const rows=[...captions[i][2].matchAll(/font-size="4\.48" [^>]*>([^<]+)<\/text>/g)]
 assert.equal(rows.map(m=>m[1]).join(' '),voices[i])
 assert(captions[i][2].includes('>'+titles[picture]+'</text>'))
 const tiles=plates[picture].map((v,k)=>v?'M'+k%27+' '+Math.floor(k/27)+'h1v1h-1Z':'').join('')
 assert.equal(tiles,miniatures[i][1])
}
const drawing=copies[5][1]
for(const top of [26,137]){
 assert(drawing.includes('M11 '+top+'h162v90H11Z'))
 for(let x=1;x<27;x++)assert(drawing.includes('M'+(11+x*6)+' '+top+'v90'))
 for(let y=1;y<15;y++)assert(drawing.includes('M11 '+(top+y*6)+'h162'))
}
for(const y of [42,96])for(const x of [5.5,178.5]){
 assert(drawing.includes('class="target" transform="translate('+x+' '+y+')"'))
}
console.log('Four identical impressions, eight spoken passages, eight miniatures and both pencil grids agree.')
