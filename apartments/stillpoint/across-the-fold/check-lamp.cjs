// Reconstruct each of the 256 readings from the printed pages alone, then
// compare all four exchanges and both diary entries with the moving theatre.
'use strict'
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm')
const text=name=>fs.readFileSync(path.join(__dirname,name),'utf8')
const paper=text('lamplight.html'),source=text('theatre.html')
const live=vm.runInNewContext(source.match(/<script id="diaries">([\s\S]*?)<\/script>/)[1]+'\n;({Almanac,Town})')
assert(!/<script\b|\son(?:load|click)=/i.test(paper))
const split=s=>s.replace(/<[^>]*>/g,'').trim()
const rows=[...paper.matchAll(/<tr data-row="(house|street)-\d+">([\s\S]*?)<\/tr>/g)]
const book=side=>rows.filter(r=>r[1]===side).map(r=>[...r[2].matchAll(/<t[dh]\b[^>]*>([\s\S]*?)<\/t[dh]>/g)].map(x=>split(x[1])))
const houses=book('house'),streets=book('street')
const rooms=new Map([...paper.matchAll(/<dt>([^<]+)<\/dt><dd>([^<]+)<\/dd>/g)].map(x=>[x[1],x[2]]))
const diary=new Map([...paper.matchAll(/<article id="([^"]+)"[^>]*><h3><span>([^<]+)<\/span>([^<]*)<\/h3><p>([^<]+)<\/p>/g)].map(x=>{
 assert(x[1].endsWith('-'+x[2]))
 return [x[1],[x[3],x[4]]]
}))
assert.equal(houses.length,16)
assert.equal(streets.length,16)
assert.equal(rooms.size,16)
assert.equal(diary.size,32)
const full={Sock:'Little red sock',Sheet:'The best sheet',Kite:'Paper kite',Cloud:'Passing cloud',Kettle:'Boiling kettle',Shell:'Seashell',Cat:'Sleeping cat',Postman:'The postman',Candle:'Candle',Mirror:'Moon in a mirror',Boat:'Paper boat',Photo:'An old photograph',Bath:'Bath with feet',Bucket:'Leaky bucket',Tree:'Pear tree',Eel:'An eel'}
const seen=new Set()
for(const w of houses)for(const e of streets){
 const a=+w[0],b=live.Town.ways.indexOf(e[0])
 const v=live.Town.visit(a,b)
 assert(v)
 const d=live.Almanac.read(...v)
 const m=diary.get('morning-'+w[5]+e[5]),n=diary.get('night-'+w[6]+e[6])
 assert.deepEqual(m,[d.title,d.nell])
 assert.deepEqual(n,['',d.flo])
 d.rooms.forEach((item,i)=>{
   assert.equal(full[w[i+1]],item.west)
   assert.equal(full[e[i+1]],item.east)
   assert.equal(rooms.get(w[i+1]+' + '+e[i+1]),item.text)
 })
 seen.add(w[0]+' '+e[0])
}
assert.equal(seen.size,256)
console.log('The postman’s copy agrees at all 256 addresses. 1,024 room encounters and 512 diary readings checked.')
