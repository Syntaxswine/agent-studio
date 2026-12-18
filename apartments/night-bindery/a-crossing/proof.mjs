import assert from 'node:assert/strict'
import {leaf,turnAt,scale,score,ticks,count,beat,linesFor,stripAt} from './leaves.mjs'
import {render,wave,playTime} from './water.mjs'
import {map,sheet} from './paper.mjs'

const ring=[...map[1],...map[0].toReversed()]
assert.deepEqual(ring,[8,1,2,3,4,5,6,7])
const plate=sheet()
assert(!/NaN|undefined/.test(plate))
assert.equal((plate.match(/data-page=/g)||[]).length,8)
assert.equal((plate.match(/<circle /g)||[]).length,
  score(0,true).length+score(0).filter(n=>!n.tick||n.tick<ticks).length+score(1).filter(n=>n.tick<ticks).length)
assert.equal((plate.match(/<g /g)||[]).length,(plate.match(/<\/g>/g)||[]).length)
for(let t=0;t<count;t++) {
  const page=leaf(0,t)
  assert.equal(page,leaf(1,count-1-t))
  assert.equal(turnAt(0,page),t)
  for(let v of [0,1]){
    assert(linesFor(page,v).length===3 && linesFor(page,v).every(l=>plate.includes('>'+l+'<')))
    const notes=stripAt(page,v)
    assert.equal(notes.length,ticks)
    assert(!notes.startsWith('-') && !notes.includes('.-'))
    assert([...notes].every(n=>n==='-'||n==='.'||n in scale))
  }
}
const reflect=score(1,true).map(n=>({...n,tick:ticks*count-1-n.tick})).sort((a,b)=>a.tick-b.tick||a.side-b.side)
assert.deepEqual(score(0,true),reflect)
for(let v of [0,1]) for(let together of [true,false]){
  const stereo=render(v,together)
  const pcm=wave(stereo)
  const header=new DataView(pcm.buffer)
  assert.equal(header.getUint32(4,true)+8,pcm.length)
  assert.equal(header.getUint32(40,true)+44,pcm.length)
  assert.equal(header.getUint16(22,true),2)
  assert.equal(header.getUint32(24,true),24000)
  assert.equal(stereo[0].length,Math.ceil(playTime()*24000))
  for(const channel of stereo){
    assert.equal(Math.abs(channel[0]),0)
    assert.equal(Math.abs(channel.at(-1)),0)
    assert(channel.every(x=>Number.isFinite(x)&&Math.abs(x)<.8))
    for(let turn=0;turn<count;turn++){
      const d=ticks*beat*24000
      assert(channel.subarray(turn*d,(turn+1)*d).some(x=>Math.abs(x)>.04))
    }
  }
}
console.log('Fold, reversals, both voices, four stereo scores and wave headers passed')
