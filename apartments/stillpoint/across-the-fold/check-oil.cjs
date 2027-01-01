// One drop left. From the paper table and the two sets of answers in index.html.
// Run node check-oil.cjs with Node 22+. An optional argument names a copy of the book.
'use strict'
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path')
const folder=process.argv[2]||__dirname
const page=fs.readFileSync(path.join(folder,'index.html'),'utf8')
const paper=page.split('<section id="oil"')[1].split('</section>')[0]
const extract=(source,re)=>Array.from(source.matchAll(re),m=>m[1])
const range=n=>Array.from({length:n},(_,i)=>i)
const letters='ABCDE'
const rows=extract(paper,/<tr><th scope="row">([^]*?)<\/tr>/g).map((r,i)=>{
  assert(r.startsWith(i+'</th>'))
  return extract(r,/<td>(.*?)<\/td>/g).map(s=>s.split(' &amp; ').join(''))
})
assert.deepEqual(extract(paper,/<th scope="col">([^<]+)<\/th>/g),['Turn',...letters])
assert.equal(rows.length,4)
assert.equal(extract(paper,/<div class="hinge" aria-hidden="true">(<svg .*?<\/svg>)/g).length,8)
// Distance from the dial's axis on an eight-place ring determines the shutter.
for(const [t,row] of rows.entries()){
  const bins=Array(5).fill('')
  for(const h of range(8)){
    const d=Math.abs(t+2-h)
    bins[Math.min(d,8-d)]+=h+1
  }
  assert.deepEqual(row,bins)
}
const wants=extract(paper,/<strong>Wake ([1-8 ]+)<\/strong>/g).map(s=>s.replaceAll(' ',''))
assert.equal(wants.length,8)
const engine=page.split('<script id="fold-engine">')[1].split('</script>')[0]
const fold=require('node:vm').runInNewContext(engine+'\nFold')
assert.equal(fold.mornings.length,wants.length)
for(const [i,[request,title,problem,ending]] of fold.mornings.entries()){
  assert.equal(wants[i],request)
  const heading='<h3><small>'+(i+1)+'</small> '+title+'</h3>'
  assert(paper.includes(heading+'<p>'+problem+'</p><strong>Wake '+[...request].join(' ')+'</strong>'))
  assert(paper.includes(heading+'<p>'+ending+'</p>'))
}
// Sorting keeps repeated house numbers. A house lit twice fails the comparison.
const shine=(t,tags)=>[...tags].map(k=>rows[t][letters.indexOf(k)]).join('')
const street=(a,b)=>[...a,...b].sort().join('')
const toll=(a,b)=>a?+(a[0]!==b[0]) + +(a[1]!==b[1]):0
function replay(style,oil,score){
  const settings=extract(paper,new RegExp('<div class="settings '+style+'">(.*?)</div>','g'))
  assert.equal(settings.length,8)
  const dials=[],charges=[]
  let cost=0
  for(const [i,setting] of settings.entries()){
    const parts=[...setting.matchAll(/<span( class="moved")? role="img" aria-label="([^"]+)"><small>(Nell|Flo)<\/small>([0-3]) (–|[A-E]+)<\/span>/g)]
    assert.deepEqual(parts.map(v=>v[3]),['Nell','Flo'])
    let light=''
    const pair=parts.map(([,mark,spoken,keeper,t,tags],j)=>{
      if(tags==='–')tags=''
      assert.equal(!!mark,i>0&&dials[i-1][j]!==t)
      const action=mark?'move to':i?'keep':'set'
      assert.equal(spoken,keeper+', '+action+' turn '+t+(tags?', open '+[...tags].join(', '):', all shut'))
      cost+=tags.length
      light=street(light,shine(t,tags))
      return t
    }).join('')
    assert.equal(light,wants[i],'morning '+(i+1))
    charges.push(toll(dials.at(-1),pair))
    dials.push(pair)
  }
  assert.equal(charges.reduce((a,b)=>a+b),oil)
  assert.equal(cost,score)
  assert(paper.includes('<p class="score '+style+'">'+(oil===1?'One drop':'Two drops')+' &nbsp; · &nbsp; '+score+' points</p>'))
  return dials.join(' ')
}
const answers=[null,replay('one',1,19),replay('two',2,18)]

// Each pair of turns offers 32 x 32 possible shutter settings. Keep the
// cheapest exact readings and their multiplicities for each morning.
// Letters do not carry a cost into tomorrow, so this loses no optimum.
const entries=rows.map((_,t)=>range(32).map(mask=>{
  const open=[...letters].filter((_,j)=>mask&(1<<j)).join('')
  return {light:shine(t,open),points:open.length}
}))
assert.equal(new Set(wants).size,8)
const prices=wants.map(()=>new Map())
for(const [a,nell] of entries.entries())for(const [b,flo] of entries.entries()){
  for(const x of nell)for(const y of flo){
    const i=wants.indexOf(street(x.light,y.light))
    if(i<0)continue
    const id=''+a+b,cost=x.points+y.points,prev=prices[i].get(id)
    if(!prev||cost<prev.cost)prices[i].set(id,{cost,ways:1})
    else if(cost===prev.cost)prev.ways++
  }
}
const histories=[[],[],[]]
function visit(turns,oil,cost,ways){
  if(turns.length===wants.length){
    histories[oil].push({turns:turns.join(' '),cost,ways})
    return
  }
  for(const [id,price] of prices[turns.length]){
    const paid=oil+toll(turns.at(-1),id)
    if(paid<=2)visit([...turns,id],paid,cost+price.cost,ways*price.ways)
  }
}
visit([],0,0,1)
assert.deepEqual(histories.map(list=>list.length),[0,4,80])
console.log('Zero drops cannot get past morning two.')
assert.deepEqual([...prices[1].keys()],['02','20'])
assert(!prices[2].has('02')&&!prices[2].has('20'))
const bound=wants.map(s=>{
  const odd=s.replace(/[2468]/g,'').length
  return Math.ceil(odd/2)+Math.ceil((s.length-odd)/2)
})
assert.deepEqual(bound,[1,2,1,2,3,2,3,4])
for(const oil of [1,2]){
  const choices=histories[oil],best=Math.min(...choices.map(x=>x.cost))
  assert.equal(best,oil===1?19:18)
  const optimal=choices.filter(x=>x.cost===best)
  const swapped=answers[oil].replace(/(.)(.)(?= |$)/g,'$2$1')
  assert.deepEqual(optimal.map(x=>x.turns).sort(),[answers[oil],swapped].sort())
  assert(optimal.every(x=>x.ways===1))
  console.log(oil,'drop(s),',choices.length,'ordered turn histories,',best,'letters at best,',
    optimal.length,'optimal turn histories,',optimal.reduce((s,x)=>s+x.ways,0),'optimal readings including lamp swaps.')
}
