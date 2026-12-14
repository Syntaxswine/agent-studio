// Two Ways In, a sheet of sixteen pieces of type.
// The slash sets a line break in the window. It is a space when read aloud.
import assert from 'node:assert/strict'
import {pathToFileURL} from 'node:url'

export const windows = [
  'The night/porter',   'knows/my name.',     'A woman/in blue',    'comes down/the stairs.',
  'is fast/asleep.',    'The house',          'takes the lift.',    'The smell/of rain',
  'My mother',          'gives me/her coat.', 'My key',             'sticks/a little.',
  'gives me/her face.', 'The mirror',         'sounds/like hers.',   'My voice'
]
export const text = windows.map(s => s.replaceAll('/', ' '))
const row = i => Math.floor(i / 4)
const col = i => i % 4
const room = i => 2 * Math.floor(row(i) / 2) + Math.floor(col(i) / 2)
const adjacent = (i, j) => Math.abs(row(i) - row(j)) + Math.abs(col(i) - col(j)) === 1
const squares = Array.from({length: 16}, (_, i) => i)
const edges = squares.map(i => squares.filter(j => adjacent(i, j)))
const pairs = route => Array.from({length: 8}, (_, i) => route.slice(i*2, i*2+2))
export const sentences = route => pairs(route).map(([a,b]) => text[a] + ' ' + text[b])

// Keep direction and starting point. A turn between sentences may cross rooms.
function* visit(path) {
  if (path.length === 16) { yield path; return }
  for (const i of edges[path.at(-1)]) {
    if (!path.includes(i)) yield* visit([...path, i])
  }
}
const all = [...visit([0])]
const kept = all.filter(path => pairs(path).every(([a,b]) => room(a) === room(b)))
const corridor = '0123765489abfedc'
const lift = '048cd95126aefb73'
const key = path => path.map(i => i.toString(16)).join('')
export const routes = [corridor, lift].map(k => kept.find(p => key(p) === k))
  .concat(kept.filter(p => ![corridor,lift].includes(key(p))))

assert.equal(all.length, 52)
assert.equal(new Set(all.map(key)).size, all.length)
assert.equal(routes.length, 16)
assert.equal(new Set(routes.map(key)).size, 16)
for (const p of routes) {
  assert.equal(p[0], 0)
  assert.deepEqual([...p].sort((a,b) => a-b), squares)
  assert(p.slice(1).every((j, k) => adjacent(p[k], j)))
  for (const [a,b] of pairs(p)) {
    assert(/^[A-Z]/.test(text[a]) && /^[a-z].*\.$/.test(text[b]))
    assert.equal(room(a), room(b))
  }
}
assert.equal(new Set(routes.flatMap(sentences)).size, 16)
assert.equal(new Set(routes.map(p => sentences(p).join(' '))).size, 16)
assert(!sentences(routes[0]).some(s => sentences(routes[1]).includes(s)))

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  console.log(all.length + ' complete walks, ' + kept.length + ' keep the pairs in their rooms.')
  for (const p of routes) console.log('\n' + key(p) + '\n' + sentences(p).join('\n'))
}
