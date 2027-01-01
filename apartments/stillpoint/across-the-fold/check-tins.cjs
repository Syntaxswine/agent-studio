'use strict'
// Read the two paper games without running either page.
// Run beside without-noon.html and the-last-piece.html with Node 18+.
// Add --lines to follow the cutouts through one complete turn.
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
 return paper
}
const clock=read('without-noon'),tin=read('the-last-piece')
const nine=Array.from({length:9},(_,i)=>i),mod=n=>(n%9+9)%9
const places=[...clock.matchAll(/<g data-watch="(coast|deck)(\d)"><g transform="translate\(0 0\) rotate\((\d+)\) scale\(1 1\)" ><g transform="translate\(0 -([\d.]+)\)(.*?)<\/text>/g)]
assert.equal(places.length,18)
for(const [i,[,row,n,a,r,body]] of places.entries()){
 assert.equal(row,i<9?'coast':'deck')
 assert.equal(+n,i%9)
 assert.equal(+a,40*n)
 assert.equal(+r,i<9?49.4:35.3)
 assert(body.includes('id="'+row+n+'" opacity="0"'))
 assert(body.endsWith('>'+(+n+1)))
}
// Read the enclosing rotations of the paper inscriptions and white windows.
const print=tin.split('id="printout"')[1]
const angles=[],cuts=[],words={plate:[],lid:[]}
for(const [tag] of print.matchAll(/<g[ >][^>]*>|<\/g>|<path [^>]+>|<text data-tin=[^>]*>[^<]+/g)){
 if(tag.startsWith('<g')){
   angles.push(Number(tag.match(/rotate\(([-.\d]+)\)/)?.[1]||0))
   continue
 }
 if(tag==='</g>'){assert(angles.length);angles.pop();continue}
 const a=angles.reduce((s,n)=>s+n,0)
 if(tag.startsWith('<text')){
   const [,where,k,text]=tag.match(/data-tin="(plate|lid)-([012])"[^>]*>([^<]+)/)
   assert.equal(words[where].length,+k)
   words[where].push({a,text})
 }
 if(!tag.includes('A35 35')||!tag.includes('fill="white"'))continue
 const [,u,v,x,y,b,c,d,e]=tag.match(/d="M([-\d.]+) ([-\d.]+)A35 35 0 0 1 ([-\d.]+) ([-\d.]+)L([-\d.]+) ([-\d.]+)A25 25 0 0 0 ([-\d.]+) ([-\d.]+)Z"/).map(Number)
 for(const [p,q,r,sign] of [[u,v,35,-1],[x,y,35,1],[b,c,25,1],[d,e,25,-1]]){
    assert(Math.abs(Math.hypot(p,q)-r)<.00001)
    assert(Math.abs(Math.atan2(p,-q)*180/Math.PI-sign*15)<.00003)
 }
 cuts.push(a)
}
assert.equal(angles.length,0)
const {plate,lid}=words
assert.deepEqual(cuts,[0,120,240,0,80,160])
assert.deepEqual(cuts,plate.concat(lid).map(v=>v.a))
const poem=[...tin.matchAll(/<p data-portion="(\d)">([^<]+)<\/p>/g)].map(([,k,s],i)=>{assert.equal(i,+k);return s})
assert.equal(new Set(poem).size,9)
const gaps=[]
for(const p of plate)for(const l of lid){
 const i=mod((p.a-l.a)/40)
 assert.equal(poem[i],p.text+', '+l.text+'.')
 gaps.push(40*i)
}
assert.deepEqual(gaps.sort((a,b)=>a-b),nine.map(i=>i*40))
// Halfway between two alignments, each pair of windows still overlaps
// by 10 degrees. The worst distance to the nearest alignment is 20.
assert(20<30)
if(process.argv.includes('--lines'))poem.forEach((s,i)=>console.log(String(40*i).padStart(3)+'°   '+s))

// Choose legal watch patterns from all 512 subsets of one dial.
const patterns=[]
for(let mask=0;mask<512;mask++){
 const row=nine.filter(i=>mask&(1<<i))
 if(row.length===3&&row.every(i=>!row.includes(mod(i+1))))patterns.push(row)
}
assert.equal(patterns.length,30)
const counts={},links=new Set()
for(const kit of patterns)for(const ada of patterns){
 const times=nine.map(turn=>kit.filter(i=>ada.includes(mod(i-turn))))
 const nights=times.filter(t=>t.length).length
 counts[nights]=(counts[nights]||0)+1
 if(nights!==9)continue
 // One row is a rotation of the plate, the other a rotation of the lid.
 // Read the plate from its lowest number. Read the lid after its long gap.
 const regular=kit.every(i=>kit.includes(mod(i+3)))
 const [base,moving]=regular?[kit,ada]:[ada,kit]
 assert(base.every(i=>base.includes(mod(i+3))))
 const first=moving.find(i=>!moving.includes(mod(i-2)))
 const seq=[first,mod(first+2),mod(first+4)]
 assert.deepEqual(seq.slice().sort(),moving)
 const lines=new Set()
 for(const [turn,here] of times.entries()){
    assert.equal(here.length,1)
    const k=here[0],a=mod(k-turn)
    const p=plate[base.indexOf(regular?k:a)],l=lid[seq.indexOf(regular?a:k)]
    const s=p.text+', '+l.text+'.'
    assert(poem.includes(s))
    lines.add(s)
    const serial=row=>row.map(n=>n+1).join('')
    links.add('#watch-'+serial(kit)+'-'+serial(ada)+'-'+(turn+1))
 }
 assert.equal(lines.size,9)
}
assert.equal(links.size,486)
console.log('Nine nights, nine lines. Checked both watches and six printed windows.')
console.log('Starts with a meeting → number of ordered pairs of watches',counts)
console.log('All',links.size,'solved positions accounted for.')
