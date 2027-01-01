// Check the paper puzzles in the jacket against the lamp engine in The Salt Post.
// No installed packages. Run with Node 22 or newer.
'use strict'
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),vm=require('node:vm')
const read=name=>fs.readFileSync(path.join(__dirname,name+'.html'),'utf8')
const day=read('day'),salt=read('salt')
const S=vm.runInNewContext(salt.match(/<script id="salt-engine">([\s\S]*?)<\/script>/)[1]+'\nPost')
const names=[...salt.matchAll(/\{name:'([a-zA-Z]+)',color:/g)].map(m=>m[1])
assert.equal(names.length,S.letters.length)
const tables=[...day.matchAll(/<table\b[^>]*>([\s\S]*?)<\/table>/g)].map(m=>m[1])
assert.equal(tables.length,4)
assert.deepEqual(tables.slice(0,2),tables.slice(2))
const rows=t=>[...t.matchAll(/<tr>([\s\S]*?)<\/tr>/g)].map(m=>[...m[1].matchAll(/<t[dh]>([^<]*)<\/t[dh]>/g)].map(cell=>cell[1]))
const [key,...street]=rows(tables[0])
assert.deepEqual(key,['Turn','1','2','3','4','5','6','7','8'])
assert.deepEqual(street.map(([i,...cells])=>[i,cells.join('')]),Array.from(S.strips,(s,t)=>[String(t),s]))
const beams=street.flatMap(([i,...cells])=>[...'ABCDE'].map(c=>({
 id:i+c,houses:cells.flatMap((x,j)=>x===c?[String(j+1)]:[])
})))
const solutions=[]
for(const [i,a] of beams.entries())for(const b of beams.slice(i+1)){
 if(a.houses.concat(b.houses).sort().join('')==='3478')solutions.push([a.id,b.id])
}
assert.deepEqual(solutions,[['2C','3C']])
assert.match(day,/Open C on turn 2 for 3 and 7, and C on turn 3 for 4 and 8/)
const [heading,...post]=rows(tables[1])
assert.deepEqual(heading,['Letter','Blank','House 4'])
const carried={}
for(const [name,a,b] of post){
 const f=S.letters[names.indexOf(name)]
 assert.ok(f)
 const left=a.split(' / '),right=b.split(' / ')
 for(const [n,actual] of [left,right].entries()){
  assert.deepEqual(actual.slice().sort(),Array.from(S.options(n,f),S.digits).sort())
 }
 carried[name]=left.filter(x=>right.includes(x))
}
assert.deepEqual(carried,{Ferry:['5'],Wren:[],Tower:['57']})
assert.match(day,/Wren has no match. Ferry shares 5 and Tower shares 57/)
console.log('Pocket games agree with the lamps and the letters. One pair of shutters, one missing reply.')
