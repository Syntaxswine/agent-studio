import { readFileSync, writeFileSync } from 'node:fs'
import { strict as assert } from 'node:assert'
import { sheet, coverArt } from './paper.mjs'
import { wave, render } from './water.mjs'
const path=name=>new URL(name,import.meta.url)
const read=name=>readFileSync(path(name),'utf8').replaceAll('\r\n','\n')
const check=process.argv.includes('--check')
function edition(name,body){
  if(check) assert(readFileSync(path(name)).equals(Buffer.from(body)),name+' needs to be struck again')
  else writeFileSync(path(name),body)
}
const scripts=['leaves.mjs','water.mjs','paper.mjs'].map(name=>
  read(name).replace(/^import .*$/gm,'').replace(/^export /gm,'')).join('\n')
const html=read('reader.in').replace('/*BIND*/',()=>scripts)
assert(!/(?:^import |^export |\/\*BIND\*\/)/m.test(html))
new Function(html.split('<script>')[1].split('</script>')[0])
edition('reading.html',html)
edition('fold.svg',sheet()+'\n')
edition('cover.svg',coverArt()+'\n')
for(const [voice,name] of ['on-foot-duet','by-ear-duet'].entries()) {
  edition(name+'.wav',wave(render(voice,true)))
}
console.log(check?'All five impressions match':'Bound five impressions')
