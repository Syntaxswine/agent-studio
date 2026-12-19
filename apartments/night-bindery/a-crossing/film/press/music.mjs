// One ripple for each leaf, with attacks centred in the twelve pulse slots.
// Synthesize again at the film tempo. Let the release wrap around the splice.
import {score,leaf,scale,linesFor} from '../../leaves.mjs'
import {render,wave} from '../../water.mjs'
import {writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const fps=24,period=122,rate=48000,steps=6
const n=rate*steps*period/fps,dt=period/(fps*12)
const paths=['on-foot','by-ear']
const sides=paths.map((name,side)=>{
  const screens=Array.from({length:6},(_,t)=>{
    const id=leaf(side,t)
    return [linesFor(id,side),linesFor(id,1-side)]
  })
  const notes=score(side,true).map(a=>({...a,midi:scale[a.pitch],
    track:a.side===side?0:1,at:(a.tick+.5)*dt}))
  const music=render(side,true,rate,dt).map(src=>{
    const dst=new Float32Array(n)
    const delay=Math.round(.5*rate*dt)
    for(let k=0;k<src.length;k++)dst[(k+delay)%n]+=src[k]
    assert(dst.every(x=>Number.isFinite(x) && Math.abs(x)<0.95))
    return dst
  })
  writeFileSync(name+'.wav',wave(music,rate))
  return {name,screens,notes}
})
for(const a of sides[0].notes){
  const b=sides[1].notes.find(b=>b.tick===71-a.tick&&b.side===a.side)
  assert(b && b.pitch===a.pitch && b.track!==a.track)
}
for(let t=0;t<6;t++) assert.deepEqual(sides[0].screens[t],sides[1].screens[5-t].toReversed())
writeFileSync('score.json',JSON.stringify({fps,period,rate,sides},null,2))
console.log('Both scores:',n/rate,'seconds,',sides[0].notes.length,'attacks, all mirrored')
