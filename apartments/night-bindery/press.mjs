// Run with Node 22+ to print the sheet and the self-contained reader.
import {readFileSync, writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import {plate} from './plate.mjs'
import {routes, sentences} from './paths.mjs'

const local = filename => new URL(filename, import.meta.url)
const read = file => readFileSync(local(file), 'utf8')
const proof = process.argv.includes('--check')
const svg = plate()
const readings = routes.map(path => ({path, lines: sentences(path)}))
const controls = routes.map((path,i) => {
  const label = ['By corridor','By lift'][i] || 'Walk ' + String(i + 1).padStart(2,'0')
  return '<option value="' + i + '">' + label + '</option>'
}).join('')

const book = read('reader.html.in')
  .replace('<!--PLATE-->', () => svg)
  .replace('<!--OPTIONS-->', () => controls)
  .replace('/*READINGS*/', () => JSON.stringify(readings))

for (const [name,content] of [['two-ways-in.svg',svg],['two-ways-in.html',book]]) {
  if (proof) assert.equal(read(name),content,'Stale print. Run node press.mjs to update '+name)
  else writeFileSync(local(name),content)
}
if (proof) {
  const copy=read('README.md')
  for (const {lines} of readings.slice(0,2)) {
    assert(copy.includes(lines.slice(0,4).join('\\\n')+'\n\n'+lines.slice(4).join('\\\n')))
  }
  for (const [,name] of copy.matchAll(/\]\(([^)]+)\)/g)) assert(read(name).length>0)
  assert.equal((svg.match(/id="pane-/g)||[]).length,16)
  assert(!/(href|src)="(?:https?:|file:|\/)/i.test(book))
}
console.log(proof?'Proof checked.':'Printed.','Two Ways In, '+routes.length+' readings.')
