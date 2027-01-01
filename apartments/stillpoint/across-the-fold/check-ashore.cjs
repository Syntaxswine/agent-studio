'use strict'
// Read the loose contents leaf with Node 22 or newer. No installed packages.
// This checks the marks in the book, not the folding of a physical sheet.
const assert=require('node:assert/strict')
const fs=require('node:fs'),path=require('node:path')
const dir=process.argv[2]||__dirname
const index='come-ashore.html'
const html=fs.readFileSync(path.join(dir,index),'utf8')
const pages=fs.readdirSync(dir).filter(s=>s.endsWith('.html')&&s!==index)
assert.doesNotMatch(html,/<script\b/i)
const urls=s=>Array.from(s.matchAll(/<a [^>]*?href="([^"]+)"/g),m=>m[1])
const pencil='index.html#oil'
assert.deepEqual(urls(html).sort(),[...pages,pencil].sort())
assert(fs.readFileSync(path.join(dir,'day.html'),'utf8').includes('href="'+pencil+'"'))
assert(fs.readFileSync(path.join(dir,'index.html'),'utf8').includes('<section id="oil"'))
const chapters=[
 ['index','breakfast','challenge','quiet','salt'],
 ['theatre','lamplight'],
 ['penny','penny-paper'],
 ['map','apron'],
 ['rain-press','next-boat','night-post','borrowed-star'],
 ['without-noon','the-last-piece','long-enough','pull-the-sea'],
 ['tug','clothesline'],
 ['how-long','two-returns','the-wire','small-hours']
]
const windows=html.match(/<section [\s\S]*?<\/section>/g)
assert.equal(windows.length,8)
const figures=s=>s.match(/<svg [\s\S]*?<\/svg>/g)
const four=html.match(/<details class="couple">[\s\S]*?<\/details>/g)
assert.equal(four.length,4)
const pairs=four.flatMap(f=>{const [a,b,...etc]=figures(f);assert(b&&!etc.length);return [a,b]})
for(const [i,w] of windows.entries()){
 assert(w.includes('id="window-'+(i+1)+'"'))
 assert.deepEqual(urls(w),[...(i===0?[pencil]:[]),...chapters[i].map(p=>p+'.html')])
 const places=Array.from(w.matchAll(/<span class="number">(\d+)<\/span>/g),m=>Number(m[1]))
 assert.deepEqual(places,chapters[i].map((_,j)=>j+1))
 const [scene,ink,...extra]=figures(w)
 assert(!extra.length&&scene.includes('url(#room-'+i+')'))
 assert.equal(ink,pairs[i],'Different print and screen pictures at window '+(i+1))
 assert(ink.includes('viewBox="0 0 200 200"'))
 assert.equal(ink.includes('translate(200 0) rotate(0) scale(-1 1)'),i%2===1)
}
assert(windows[5].includes('<b>The cat</b>'))
assert(windows[5].includes('<a href="pull-the-sea.html"><span class="number">4</span> Pull the Sea</a>'))
// Read the type by its outlines. The two capitals on the back are symmetric.
// The reversal changes the order of the letters on that side.
const strokes=new Map([
 ['M3 1H13M8 1V21M3 21H13','I'],
 ['M6 8Q12 4 9 0L7 1','’'],
 ['M2 1V21H15','L'],
 ['M2 1V21H9Q15 21 15 16Q15 11 8 11H2M2 1H8Q14 1 14 6Q14 11 8 11','B'],
 ['M14 1H2V21H15M2 11H12','E'],
 ['M1 1V21M15 1V21M1 11H15','H'],
 ['M8 1Q1 1 1 11Q1 21 8 21Q15 21 15 11Q15 1 8 1Z','O'],
 ['M1 21V1L8 13L15 1V21','M'],
 ['M0 1H16M8 1V21','T'],
 ['M1 21V1L15 21V1','N'],
 ['M14 5Q12 1 8 1Q1 1 1 11Q1 21 8 21Q12 21 15 18V12H10','G'],
 ['M6 20V21','.']
])
function scan(strip){
 return Array.from(strip.matchAll(/translate\((\d+) 13\) rotate\(0\) scale\(1 1\)" ><path d="([^"]+)"/g),([,x,path])=>{
   const ch=strokes.get(path)
   assert(ch,'Unknown sort at '+x)
   return {ch,x:+x}
 })
}
const telegram=figures(html.match(/<details class="answer">[\s\S]*?<\/details>/)[0])
assert.equal(telegram.length,2)
assert.deepEqual(telegram,figures(html.match(/<footer [\s\S]*?<\/footer>/)[0]))
const flipped='translate(605 0) rotate(0) scale(-1 1)'
assert(!telegram[0].includes(flipped)&&telegram[1].includes(flipped))
const [front,back]=telegram.map(scan)
function read(letters){
 const parts=letters.slice().sort((a,b)=>a.x-b.x)
 let text='',last
 for(const {x,ch} of parts){
   if(last!==undefined){
     const step=x-last
     assert(step>=18,'Type collided')
     if(step>37)text+=' '
   }
   text+=ch
   last=x
 }
 return text
}
const alone=read(front),answer=read(back.map(({ch,x})=>({ch,x:605-x})))
const folded=read(front.concat(back))
assert.equal(alone,'I’LL BE ME TONIGHT.')
assert.equal(answer,'OH')
assert.equal(folded,'I’LL BE HOME TONIGHT.')
assert(html.toUpperCase().includes(folded))
console.log(pages.length+' destinations in eight windows and the cover link. Four pairs of matching prints.')
console.log(alone,'+',answer,'→',folded)
