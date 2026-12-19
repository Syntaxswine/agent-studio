// Through the paper. An optional third listening position between two
// projections. The two readers begin at opposite covers at the same time.
import {origin,beat} from '../../leaves.mjs'
import {timbres,wave} from '../../water.mjs'
import {readFileSync,writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const {sides,period,fps,rate}=JSON.parse(readFileSync('score.json','utf8'))
const turns=6, span=period*turns/fps, length=Math.round(span*rate)
const rail=new Map(),tau=Math.PI*2
for(const [face,side] of sides.entries()) for(const n of side.notes){
  const where=[n.side,n.tick,n.midi].join('/')
  const hit=rail.get(where)
  if(hit){
    assert.equal(hit.hold,n.hold)
    hit.shared=true
  }else rail.set(where,{...n,face,shared:false})
}
const inUnison=[...rail.values()].filter(n=>n.shared)
assert.equal(rail.size,80)
assert.deepEqual(inUnison.map(n=>[n.tick,n.side,n.midi]),[[14,0,2],[57,0,2]])
const stereo=()=>[new Float32Array(length),new Float32Array(length)]
const dry=stereo(),room=stereo()
for(const n of rail.values()){
  const at=Math.round(n.at*rate),f=origin*(n.side?1:.5)*2**(n.midi/12)
  // A surface is opaque to the edge of a tap before it is opaque to
  // the fundamental. The wall that is nearer trades places at half time.
  const far=n.shared?0:.5-.5*Math.cos(n.at*tau/span)*(n.face?-1:1)
  const gain=n.shared?.92:(.61-.18*far)*(n.tick%6===0?1:.89)
  const x=n.shared?.5:(n.side?.74:.26)+(n.face?-.048:.048)
  const left=gain*Math.cos(x*Math.PI/2), right=gain*Math.sin(x*Math.PI/2)
  const ring=(.54+n.hold*.22)*span/(72*beat)
  const count=Math.round(rate*(n.shared?5:Math.min(4,ring*2)))
  let seed=107+37*n.tick+11*n.side+101*n.midi
  for(let i=0;i<count;i++){
    const t=i/rate,a=tau*f*t,k=(at+i)%length
    let v=0
    for(const [partial,loud,tail] of timbres[n.side]){
      v+=loud*Math.sin(a*partial)*Math.exp(-4*t/(tail*ring)-.125*far*(partial-1))
    }
    seed=(Math.imul(seed,1664525)+1013904223)|0
    v+=.044*seed/2147483648*Math.exp(-149*t)*(1-.75*far)
    if(n.shared){
      // On the two shared E's the first three partials stay in the sheet
      // for a moment after the wood has gone quiet. No second attack.
      const paper=(1-Math.exp(-t*6.2))*Math.exp(-t*1.7)
      v+=paper*(.37*Math.sin(a)+.174*Math.sin(2*a)+.057*Math.sin(3*a))
    }
    v*=(1-Math.exp(-t*(535-206*far)))
    dry[0][k]+=left*v
    dry[1][k]+=right*v
  }
}
// Responses wrap over the seam and touch the opposite wall first.
for(let ch=0;ch<2;ch++) {
  const out=room[ch],src=dry[ch]
  out.set(src)
  for(const [s,g,b] of [[.039,.1,1],[.089,.065,0],[.185,.077,1],[.263,.055,0],[.512,.046,1],[.725,.025,0],[1.166,.019,1]]){
    const offset=Math.round((s+ch*.007)*rate),input=dry[ch^b]
    let p=0
    for(let i=0;i<length;i++){
      p+=.49*(input[i]-p)
      out[(i+offset)%length]+=p*g
    }
  }
  for(let i=0;i<length;i++)out[i]=.83*Math.tanh(out[i]*1.42)
  assert(out.every(v=>Number.isFinite(v)&&Math.abs(v)<.9))
}
writeFileSync('through-the-paper.wav',wave(room,rate))
console.log(rail.size,'strikes on one sheet. Unisons at',inUnison.map(n=>n.at.toFixed(3)).join(' and '))
