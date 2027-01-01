'use strict'
// A reading of The Wire Between Us and The Small Hours with a ruler.
// No game script is executed. Run with Node 18+ beside the two pages.
// Add --bends for an ordered list of vertices and distances.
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
 const wires=JSON.parse(script.match(/^const (?:wires|lengths)=(\[[0-9.,\[\]-]+\])/)[1])
 assert.deepEqual(wires.map(w=>w.length),[17,18])
 for(const wire of wires)for(const p of wire)assert(p.length===3&&p.every(Number.isFinite))
 return {paper,wires}
}
const {paper,wires}=read('the-wire'),night=read('small-hours')
assert.deepEqual(wires,night.wires)
const loop=w=>w.map((p,i)=>[p,w[(i+1)%w.length]])
const norm=p=>Math.hypot(...p)
const dot=(p,q)=>p.reduce((d,u,i)=>d+u*q[i],0)
const sub=(p,q)=>p.map((u,i)=>u-q[i])
const plus=(p,q,t)=>p.map((u,i)=>u+t*q[i])
const cross=([x,y],[u,v])=>x*v-y*u
const close=(a,b,t=1e-7)=>assert(Math.abs(a-b)<t,[a,b].join(' / '))
const labels=['as sent','as returned']
const r=1.67
for(const [index,w]of wires.entries()){
 let total=0
 for(const [i,[p,q]]of loop(w).entries()){
    const length=norm(sub(q,p))
    assert(length>0)
    if(process.argv.includes('--bends'))console.log(labels[index],i+1,'at',...p.map(k=>k.toFixed(4)),'then',length.toFixed(4))
    total+=length
 }
 console.log(labels[index],w.length,'bends, closed length',total.toFixed(2))
}
// An entire projected stroke can be hidden by several shorter ones,
// or traverse an earlier stroke backwards. Exchange the two pictures
// and repeat. The same round pen traces both sets of centre lines.
function distance(p,[a,b]){
 const d=sub(b,a),v=sub(p,a)
 const t=dot(d,d)?Math.max(0,Math.min(1,dot(d,v)/dot(d,d))):0
 return norm(plus(v,d,-t))
}
function covers(strokes,[u,v]){
 const d=sub(v,u),l=norm(d)
 if(l<1e-9)return strokes.some(e=>distance(u,e)<1e-8)
 const intervals=[]
 for(const [a,b]of strokes){
    const s=sub(a,u),t=sub(b,u)
    if(Math.max(Math.abs(cross(s,d)),Math.abs(cross(t,d)))>l*1e-8)continue
    intervals.push([dot(s,d)/l,dot(t,d)/l].sort((x,y)=>x-y))
 }
 let edge=0
 for(const [a,b]of intervals.sort(([x],[y])=>x-y)){
   if(a>edge+1e-8)break
   edge=Math.max(edge,b)
 }
 return edge>=l-1e-8
}
const sheet=paper.split('id="cut-out"')[1]
const ink=Array.from(sheet.matchAll(/<path d="M([-0-9.L ]+)Z"[^>]*stroke-width="3.34"/g),m=>m[1].split('L').map(p=>p.split(' ').map(Number)))
assert.equal(ink.length,4)
const fits=(ps,index)=>{
 assert.equal(ps.length,ink[index].length)
 ps.forEach((p,i)=>close(norm(sub(p,ink[index][i])),0,.00001))
}
for(const i of [0,1]){
 const drawings=wires.map(w=>w.map(p=>[p[1-i],47-p[2]]))
 for(const j of [0,1])assert(loop(drawings[j]).every(e=>covers(loop(drawings[1-j]),e)))
 fits(drawings[1],i)
 fits(wires[i].map(([x,y])=>[y,x]),i+2)
}
console.log('Two complete wall outlines agree. Four printed paths checked.')
// Work backwards from the twelve rings printed on the two floors.
// The 86 mm width corresponds to 276 units in the theatre.
const rings=Array.from(sheet.matchAll(/<circle cx="([\d.]+)" cy="([\d.]+)" r="1.55"/g),m=>[+m[1],+m[2]])
assert.equal(rings.length,12)
const k=86/276
const names='ABCDEF',changed=[]
for(let i=0;i<6;i++){
 const answer=wires.map((w,j)=>{
    const [u,v]=rings[i+j*6]
    const point=[(v-58)/k-211,(u-49-86*j)/k]
    const clearance=Math.min(...loop(w.map(([x,y])=>[x,y])).map(edge=>distance(point,edge)))-r
    assert(Math.abs(clearance)>.68)
    return clearance>0?'light':'dark'
 })
 const spoken=Array.from(paper.matchAll(new RegExp(names[i]+' was (light|dark)','g')),m=>m[1])
 assert.deepEqual(answer,spoken)
 console.log(names[i],...answer)
 if(answer[0]!==answer[1])changed.push(names[i])
}
assert.deepEqual(changed,['A','B','D'])
// Ask a ray about the wire instead of tracing a shadow. Remove
// components parallel to the ray and measure to the nearest segment.
// Here the entire wire lies strictly between the source and the screen,
// and all the closest points along these rays are in front of the flame.
function blocked(w,d,z){
 const ray=[0,d+138,z-24]
 const points=w.map(p=>{
    const v=sub(p,[0,-d,24]),t=dot(v,ray)/dot(ray,ray)
    assert(t>0&&t<1)
    return plus(v,ray,-t)
 })
 return loop(points).some(edge=>distance([0,0,0],edge)<r)
}
function boundary(w,d,sign){
 let lo=0,hi=5
 assert(blocked(w,d,24)&&!blocked(w,d,24+hi*sign))
 for(let n=0;n<36;n++){
    const mid=(lo+hi)/2
    if(blocked(w,d,24+sign*mid))lo=mid
    else hi=mid
 }
 return (lo+hi)/2
}
let last=Infinity
for(let d=276;d<=1380;d+=12){
 const widths=wires.map(w=>boundary(w,d,1)+boundary(w,d,-1))
 const [a,b]=widths
 close(a,2*r*(d+138)/Math.sqrt((d-55)**2-r*r))
 close(b,2*r*(d+138)/Math.sqrt((d-5)**2-26*r*r))
 assert(a>b&&a-b<last)
 last=a-b
 if(d===276||d===1380)console.log('Flame at height 24, distance',d,'· widths',...widths.map(n=>n.toFixed(3)))
}
// The two lamp drawings use local coordinates. Read the translation,
// scale and actual perforations in each half of the printed sheet.
const halves=night.paper.split(/<svg viewBox="0 0 1800 1240" aria-hidden="true" class="side (?:face|back)"/).slice(1)
assert.equal(halves.length,2)
const holes=halves.map(h=>{
 const face=h.split('</svg>')[0]
 const [,dx,dy,scale]=face.match(/translate\((\d+) (\d+)\) rotate\(0\) scale\((\d+) \3\)" *><defs>/).map(Number)
 const out=Array.from(face.matchAll(/translate\(([-\d]+) (\d+)\) rotate\(0\) scale\(1 1\)" *><circle cx="0" cy="0" r="5.9"/g),m=>[dx+m[1]*scale,dy+m[2]*scale])
 assert.equal(out.length,2)
 return out
})
assert.deepEqual(holes[0],[[382,719],[628,476]])
assert.deepEqual(holes[0].map(([x,y])=>[x,1240-y]),holes[1])
console.log('Two pinholes serve four lights. Registration checked in the artwork, before printing.')
