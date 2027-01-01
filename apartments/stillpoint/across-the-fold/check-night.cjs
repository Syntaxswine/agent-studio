'use strict'
// Stillpoint, The Night Post. Run beside night-post.html and
// borrowed-star.html with Node. An optional first argument is another
// saved night letter. This reads the ink as text without running the book.
const assert=require('node:assert/strict')
const fs=require('node:fs'),path=require('node:path')
const {createHash}=require('node:crypto')
const read=file=>fs.readFileSync(file,'utf8').replace(/\r/g,'')
const shelf=file=>read(path.join(__dirname,file))
const chart=shelf('borrowed-star.html')
const letter=process.argv[2]?read(process.argv[2]):shelf('night-post.html')
const [page,tail]=letter.split('<script>')
const program=tail.split('</script>')[0]
assert(page.includes("'sha256-"+createHash('sha256').update(program).digest('base64')+"'"))
const blocks=program.split('const blocks={')[1].split('\n }')[0]
const sorts=new Map()
for(const row of blocks.trim().split('\n')){
 const [,k,g]=row.trim().match(/^(.+):'([.#/]+)',?$/)
 const v=g.split('/')
 assert.equal(v.length,4)
 assert(v.every(r=>r.length===v[0].length))
 sorts.set(k.length===1?k:k.slice(1,-1),v)
}
assert.equal(sorts.size,44)
const letters=Array.from(page.matchAll(/class="message" aria-hidden="true">([^<]*)<\/span>/g),m=>m[1])
assert.equal(letters.length,2)
assert.equal(letters[0],letters[1])
const marks=letters[0].replaceAll('&#39;',"'").replaceAll('&amp;','&')
function type(phrase){
 const dots=Array(540).fill(0)
 for(let y=0;y<4;y++){
   const row=Array.from(phrase,c=>sorts.get(c)[y]).join('.')
   assert(row.length<=131)
   const start=y*135+Math.floor((135-row.length)/2)
   Array.from(row,(c,x)=>{dots[start+x]=+(c==='#')})
 }
 return dots
}
function fullPlate(key,rows){
 const attr=page.match(new RegExp('data-plate="'+key+'" transform="([^"]+)" d="([^"]+)"'))
 assert.equal(attr[1],key===1?'translate(11 14) scale(1.2 1.2)':'translate(11 244) scale(1.2 -1.2)')
 const a=Array(135*rows).fill(-1)
 const rest=attr[2].replace(/M(\d+(?:\.5)?) (\d+)h\.5V(\d+)h-\.5Z/g,(_,x,y,end)=>{
    assert(+x<135&&+y<+end&&+end<=rows)
    for(let j=+y;j<+end;j++){
      const slot=Math.floor(x)+135*j
      assert.equal(a[slot],-1)
      a[slot]=+x%1===0?0:1
    }
    return ''
 })
 assert.equal(rest,'')
 assert(!a.includes(-1))
 return a
}
const near=fullPlate(1,75),far=fullPlate(2,83)
const seek=(near,far,step)=>[0,1,2].map(k=>near.map((bit,j)=>+(bit===far[j+step*k])))
const images=seek(near,far,540)
for(const [i,y]of [129,126.6,124.2].entries()){
 assert(page.includes('M7 '+y+'H177'))
 assert(Math.abs((244+14-2*y)/1.2-4*i)<1e-6)
}
const [A,B,C]=images
// Walk across the middle picture, down one jump in the first,
// then across the middle again. The last four rows have no such walk.
for(let j=0;j<9585;j++)assert.equal(C[j],B[j]^A[j+540]^B[j+540])
assert.deepEqual(C.slice(-540),type(marks))
const readings=page.split('<details data-poem').slice(1)
assert.equal(readings.length,3)
for(const [i,leaf] of readings.entries()){
 const cells=Array(10125).fill(0)
 for(const [,d]of leaf.split('</details>')[0].matchAll(/<path fill="#[a-f0-9]+" d="([^"]*)"/g)){
  assert.equal(d.replace(/M(\d+) (\d+)H(\d+)v1H(\d+)Z/g,(_,a,y,b,x)=>{
    assert(a===x&&+b>+a&&+b<=135&&+y<75)
    cells.fill(1,135*y+(+a),135*y+(+b))
    return ''
  }),'')
 }
 assert.deepEqual(cells,images[i])
}
console.log('All 30,375 folded cells agree with the three still readings, including the line below the hull.')
const sheet=chart.split('<aside aria-hidden="true">')[1]
for(const y of [126,122,118])assert(sheet.includes('M8 '+y+'H176'))
function crop(k,dir){
 const n=dir===1?26:34,field=Array(n*20).fill(-1)
 const d=sheet.match(new RegExp('<path d="([^"]+)" [^>]*data-reed="'+k+'-'+dir+'"'))[1]
 const top=dir===1?41:211
 const rest=d.replace(/M(\d+) (\d+)h1V(\d+)h-1Z/g,(_,x,t,b)=>{
   const u=x-6-44*k
   const a=(t-top)*dir/2,c=(b-top)*dir/2
   assert(0<=u&&u<40&&Number.isInteger(a)&&Number.isInteger(c)&&0<=a&&a<c&&c<=n)
   for(let y=a;y<c;y++){
    const j=20*y+Math.floor(u/2)
    assert.equal(field[j],-1)
    field[j]=u%2
   }
   return ''
 })
 assert.equal(rest,'')
 assert(!field.includes(-1))
 return field
}
function view(k,eye){
 const field=Array(24*24).fill(0)
 const d=chart.match(new RegExp('<path d="([^"]+)" [^>]*data-picture="'+k+'-'+eye+'"'))[1]
 assert.equal(d.replace(/M(\d+) (\d+)h(\d+)v12H(\d+)Z/g,(_,a,y,n,x)=>{
   const start=(y-36)*2+(x-36)/12
   assert(x===a&&n%12===0&&Number.isInteger(start)&&start>=0&&start+n/12<=576)
   field.fill(1,start,start+n/12)
   return ''
 }),'')
 return field
}
function expected(k,i,x,y){
 const extra=[0,35,39,43][k]
 const plus=r=>+(Math.abs(x-36)+Math.abs(y-r)===1||(x===36&&y===r))
 if(i===1)return B[y*135+x]
 const delta=i===2?4:0
 const base=images[i][y*135+x]
 return base^plus(39-delta)^(extra?plus(extra-delta):0)
}
for(let k=0;k<4;k++){
 const windows=seek(crop(k,1),crop(k,-1),80)
 for(let i=0;i<3;i++){
   windows[i].forEach((v,j)=>assert.equal(v,expected(k,i,28+j%20,24+Math.floor(j/20))))
   if(i===1)continue
   view(k,i/2).forEach((v,j)=>assert.equal(v,expected(k,i,26+j%24,25+Math.floor(j/24))))
 }
}
console.log('Four skies, one middle whale. The 6,240 folded openings and 4,608 magnified squares agree.')
