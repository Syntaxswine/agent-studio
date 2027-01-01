// Exhaustive checks for the letter strips, two lamps, and the four-signal menu.
// Run node check.cjs from any directory with Node 22 or later.
'use strict'
const assert=require('node:assert/strict'), {Fold:F}=require('./rules.cjs')
const range=n=>Array.from({length:n},(_,i)=>i)
const all=range(256),houses=range(8)
const pop=m=>houses.reduce((s,i)=>s+((m>>i)&1),0)
const available=new Set(),pairCost=all.map(()=>Infinity)
const physical=range(8).flatMap(turn=>range(32).map(open=>{
  // Independent construction from distance to the mirror axis.
  let m=0
  for(const h of houses){
    const d=Math.abs((turn+2)%8-h)
    m=m*2+Number(!!(open&(1<<Math.min(d,8-d))))
  }
  if(turn<4)assert.equal(m,F.lit(turn,open))
  available.add(m)
  return {m,n:pop(open)}
}))
assert.equal(available.size,108)
for(const a of physical)for(const b of physical)if(!(a.m&b.m)){
  const m=a.m|b.m
  pairCost[m]=Math.min(pairCost[m],a.n+b.n)
}
let savings=[0,0,0],two=[]
for(const m of all){
  assert.equal(F.cost(m),pairCost[m])
  const [oldA,oldB]=F.breakfast(m)
  const gap=oldA.n+oldB.n-pairCost[m]
  savings[gap]++
  if(gap===2)two.push(F.names(m).join(''))
  for(const pair of [F.breakfast(m,true),F.settingsFor(m,[oldA,oldB])]){
    const [a,b]=pair
    assert.equal(a.m&b.m,0)
    assert.equal(a.m|b.m,m)
    assert.equal(a.n+b.n,pairCost[m])
  }
}
assert.deepEqual(savings,[210,44,2])
assert.deepEqual(two,['3478','134578'])
assert.equal(new Set(F.mornings.map(t=>t[0])).size,8)

// Even if the opposite card is empty, a signal must prescribe the same
// hand-off to the far lamp for every card that can send this signal.
for(const shift of [0,4]){
  const stamp=range(16).map(s=>{
    if(!available.has(s<<shift))return 0
    return range(16).reduce((m,x)=>((x&s)===s&&available.has((x^s)<<shift))?m|(1<<x):m,0)
  })
  // An empty card requires the zero hand-off. Test every other two.
  for(const a of stamp)for(const b of stamp)assert.notEqual(stamp[0]|a|b,65535)
}
console.log('256 requests · 65,536 physical pairs · minimum of four signals each.')
console.log('The new menu saves one shutter on 44 streets and two on',two.join(' and ')+'.')
