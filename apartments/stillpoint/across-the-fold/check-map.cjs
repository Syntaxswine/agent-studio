'use strict'
// Run with Node. Rebuild both pictures from the printer's stroke lists,
// compare with the two screen plates, then rotate the lines of the poem.
const fs=require('node:fs'),assert=require('node:assert/strict'),path=require('node:path')
const read=name=>fs.readFileSync(path.join(__dirname,name),'utf8')
const map=read('map.html'),poem=read('apron.html')
const {w,h,n,front,back}=JSON.parse(map.split('<script id="metal" type="application/json">')[1].split('</script>')[0])
assert.deepEqual([w,h,n],[135,90,10])
const cuts=[...map.matchAll(/<path d="([^"]+)" data-plate="(face|back)"/g)]
assert.equal(cuts.length,2)
const print=cuts.map(([,shape,side],i)=>{
 const source=Buffer.from(i?back:front,'base64')
 assert.equal(source.length,w*(h+(2-i)*n))
 assert.equal(side,i?'back':'face')
 const paper=Buffer.alloc(source.length,2)
 const bar=/M(\d+(?:\.5)?) (\d+)h\.5V(\d+)h-\.5Z/g
 for(const [,x,y,z] of shape.matchAll(bar)){
   assert(+x<w&&+y<+z&&+z<=source.length/w)
   for(let row=+y;row<+z;row++){
     const j=w*row+Math.floor(x)
     assert.equal(paper[j],2)
     paper[j]=(+x%1)*2
   }
 }
 assert.equal(shape.replace(bar,''),'')
 assert(!paper.includes(2))
 assert(paper.equals(source))
 return paper
})
const targets=['948f0ecbec276319aa9817f0925bebfdbdfcdcb7d8d3187e512bbcb5976af645','167e8b9be349066d9ea424b971647d25aa4b20d0f86de8364d4cf5a3ccb97077']
for(let i=0;i<2;i++){
 const reveal=Buffer.from(print[1].map((p,j)=>+(p===print[0][j+w*n*(1-i)])))
 assert.equal(require('node:crypto').createHash('sha256').update(reveal).digest('hex'),targets[i])
}
// What if the book has no scripting? Read each printed half-stroke
// back from the two static impressions. These are one-bit PNGs with
// unfiltered rows, black on the left for bit 0 and on the right for 1.
const still=[...map.matchAll(/<img [^>]*src="data:image\/png;base64,([^"]+)"/g)]
assert.equal(still.length,2)
const zlib=require('node:zlib')
for(const [i,image] of still.entries()){
 const png=Buffer.from(image[1],'base64')
 assert.equal(png.subarray(0,8).toString('hex'),'89504e470d0a1a0a')
 const W=w*12,H=(h+n)*10
 const pitch=1+Math.ceil(W/8)
 const idat=[]
 for(let off=8;off<png.length;){
   const end=off+8+png.readUInt32BE(off)
   const kind=png.toString('ascii',off+4,off+8),data=png.subarray(off+8,end)
   if(kind==='IHDR'){
     assert.equal(data.readUInt32BE(0),W)
     assert.equal(data.readUInt32BE(4),H)
     assert.deepEqual([...data.slice(8)],[1,3,0,0,0])
   }
   if(kind==='PLTE')assert.deepEqual([...data],[15,50,64,255,242,211])
   if(kind==='IDAT')idat.push(data)
   off=end+4
 }
 const pixels=zlib.inflateSync(Buffer.concat(idat),{maxOutputLength:H*pitch})
 assert.equal(pixels.length,H*pitch)
 for(let y=0;y<H;y++){
   const row=y*pitch
   assert.equal(pixels[row],0)
   for(let x=0;x<W;x++){
     const cell=(y/10|0)*w+(x/12|0),half=+(x%12>=6)
     const light=+(print[0][cell+w*n*(1-i)]!==half&&print[1][cell]!==half)
     assert.equal((pixels[row+1+(x>>3)]>>(7-(x&7)))&1,light)
   }
 }
}
// The little glass shows an actual 21 x 25 patch, enlarged over the
// centre of the moon. Its back has ten more rows to make the change.
const lens=map.split('<div class="lens">')[1].split('</div>')[0]
const patch=[...lens.matchAll(/<g class="(fixed|drifter)"><path d="([^"]+)"/g)]
assert.equal(patch.length,2)
for(const [i,[,role,d]] of patch.entries()){
 const rows=25+10*i
 assert.equal(role,i?'drifter':'fixed')
 const observed=Buffer.alloc(21*rows,2)
 for(const [,x,y,z] of d.matchAll(/M(\d+(?:\.5)?) (\d+)h\.5V(\d+)h-\.5Z/g)){
   assert(+x<21&&+y<+z&&+z<=rows)
   for(let k=+y;k<+z;k++){
     const j=21*k+Math.floor(x)
     assert.equal(observed[j],2)
     observed[j]=(+x%1)*2
   }
 }
 for(let j=0;j<rows*21;j++)
   assert.equal(observed[j],print[i][w*(15+n*(1-i)+Math.floor(j/21))+23+j%21])
}
assert.deepEqual([print[0][37*w+33],print[1][27*w+33],print[1][37*w+33]],[0,0,1])
// A column is ten interleaved threads. On each thread the first rear
// stroke is free. The low drawing then forces a front stroke, the high
// drawing forces the next rear stroke, and so on. Flipping a thread
// throughout preserves both drawings. Try all possible starting choices.
// This count excludes the extra lettering on the front.
const drawings=[print[0].subarray(w*n,w*(h+n)),print[1]]
let total=0
for(let x=0;x<w;x++){
 let selected,best=Infinity
 for(let choice=0;choice<1<<n;choice++){
   let ends=0
   for(const page of drawings){
     let previous=page[x]^(choice&1)
     for(let i=x+w,row=1;i<page.length;i+=w,row++){
       const mark=page[i]^((choice>>(row%n))&1)
       ends+=+(previous!==mark)
       previous=mark
     }
   }
   if(!choice)selected=ends
   best=Math.min(best,ends)
 }
 assert.equal(selected,best)
 total+=best
}
assert.equal(total,6138)
console.log('Both static impressions and the eye in the glass agree with the print. The drawings have '+total+' vertical breaks, the fewest for this ruling.')
const paired=[...poem.matchAll(/<g data-row="\d+"><text [^>]+>([^<]+)<\/text><text [^>]+>([^<]+)<\/text>/g)]
assert.equal(paired.length,9)
const first=paired.map(m=>m[1]),last=paired.map(m=>m[2])
const starts=[...poem.matchAll(/<span class="start">([^<]+)<\/span>/g)].map(m=>m[1])
const ends=[...poem.matchAll(/data-verse="\d"><span>([^<]+)<\/span>/g)].map(m=>m[1])
assert.deepEqual(starts,[...first,...first])
assert.deepEqual(ends,[...last,...last.slice(1),last[0]])
assert.equal(first[8]+' '+last[0],'A gull on the quay waved her white apron.')
console.log('Each of the two folds reproduces 13,500 cells, including the words in the margin. All eighteen lines agree with the cut sheet.')
