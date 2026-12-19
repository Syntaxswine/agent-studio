import {beat,origin,scale,score,ticks,count} from './leaves.mjs'

// Two imaginary instruments. A strip of wood against the rail and a
// chipped enamel cup. Two slightly separated partials let the rim beat.
export const timbres=[
  [[1,.66,1.0],[1.995,.16,.32],[3.01,.08,.44],[5.12,.055,.19],[7.32,.03,.13]],
  [[1,.41,1.1],[1.008,.18,1.06],[2.64,.12,.46],[4.25,.057,.34],[6.1,.015,.13]],
]
export function playTime(tempo=beat) {
  return count*ticks*tempo+2.25
}

function strike(out,at,voice,note,rate,tempo,paired) {
  const other=note.side!==voice
  const set=timbres[note.side]
  const bass=note.side===0 ? 0.5:1
  const f0=origin*bass*2**(scale[note.pitch]/12)
  const length=(.54+note.hold*.22)*tempo/beat
  const weight=(note.tick%6===0?1:.8)*(other?.76:1)
  const position=(paired?(other?.74:.29):.5)+(note.page-4.5)*.018
  const left=Math.cos(position*Math.PI/2),right=Math.sin(position*Math.PI/2)
  let random=1003+note.tick*101+note.side
  const frames=Math.min(out[0].length-at,Math.ceil(3*length*rate))
  for(let k=0;k<frames;k++) {
    const time=k/rate,x=2*Math.PI*f0*time
    let value=0
    for(const [p,g,d] of set) {
      value+=g*Math.sin(x*p)*Math.exp(-time*4/(d*length))
    }
    random=Math.imul(random,1664525)+1013904223|0
    const wood=random/2147483648*.046*Math.exp(-time*125)
    value=weight*(value+wood)*(1-Math.exp(-time*490))
    out[0][at+k]+=value*left
    out[1][at+k]+=value*right
  }
}

function reflection(channel,from,delay,strength,rate) {
  const offset=Math.round(delay*rate)
  let low=0
  for(let i=0;i<channel.length-offset;i++) {
    low+=.49*(from[i]-low)
    channel[i+offset]+=low*strength
  }
}

export function render(voice,paired,rate=24000,tempo=beat) {
  const length=Math.ceil(rate*playTime(tempo))
  const dry=[new Float32Array(length),new Float32Array(length)]
  for(const note of score(voice,paired)){
    strike(dry,Math.round(rate*note.tick*tempo),voice,note,rate,tempo,paired)
  }
  const out=dry.map(side=>side.slice())
  for(let ear=0;ear<2;ear++) {
    for(const [lag,gain,mirror] of [[.045,.119,1],[.112,.086,0],[.277,.076,1],
      [.348,.042,0],[.610,.049,1],[.829,.031,0],[1.294,.018,1]]){
      reflection(out[ear],dry[ear^mirror],lag+(ear?.008:0),gain,rate)
    }
    for(let i=0;i<length;i++){
      const edge=Math.min(1,(length-1-i)/(.24*rate))
      out[ear][i]=.8*edge*Math.tanh(1.18*out[ear][i])
    }
  }
  return out
}

export function wave(stereo,rate=24000) {
  const frames=stereo[0].length,data=new Uint8Array(44+frames*4)
  const view=new DataView(data.buffer)
  const text=(i,str)=>data.set(new TextEncoder().encode(str),i)
  const word=(i,n)=>view.setUint16(i,n,true)
  const long=(i,n)=>view.setUint32(i,n,true)
  text(0,'RIFF')
  long(4,data.length-8)
  text(8,'WAVEfmt ')
  long(16,16)
  word(20,1)
  word(22,2)
  long(24,rate)
  long(28,rate*4)
  word(32,4)
  word(34,16)
  text(36,'data')
  long(40,frames*4)
  for(let i=0;i<frames;i++) for(let k=0;k<2;k++) {
    view.setInt16(44+4*i+2*k,Math.round(32767*stereo[k][i]),true)
  }
  return data
}
