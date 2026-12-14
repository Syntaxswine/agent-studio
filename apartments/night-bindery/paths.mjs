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
// Keep the two doors in the same order at every entrance. The first complete
// walk in each direction gives the original two readings at the porter.
const subjects = {0:'porter', 2:'woman', 5:'house', 7:'rain', 8:'mother', 10:'key', 13:'mirror', 15:'voice'}
export const entrances = Object.entries(subjects).map(([index,slug]) => {
  const start = Number(index)
  const walks = [...visit([start])]
  if(start === 0) assert.equal(walks.length,52)
  const kept = walks.filter(p => pairs(p).every(([a,b]) => room(a) === room(b)))
  const corridor = kept.find(p => pairs(p).every(([a,b]) => row(a) === row(b)))
  const lift = kept.find(p => pairs(p).every(([a,b]) => col(a) === col(b)))
  assert(corridor && lift)
  const paths = [corridor, lift, ...kept.filter(p => p !== corridor && p !== lift)]
  return {slug, start, name: text[start], paths}
})
export const routes = entrances.flatMap(e => e.paths)
const key = path => path.map(i => i.toString(16)).join('')

assert.deepEqual(entrances.map(e => e.start), squares.filter(i => /^[A-Z]/.test(text[i])))
assert.deepEqual(entrances.map(e => e.paths.length), [16,7,4,7,7,4,7,16])
assert.deepEqual(routes.slice(0,2).map(key), ['0123765489abfedc','048cd95126aefb73'])
for (const {start,paths} of entrances) {
  assert(paths.every(p => p[0] === start))
  assert(!sentences(paths[0]).some(s => sentences(paths[1]).includes(s)))
}
assert.equal(new Set(routes.map(key)).size, 68)
for (const p of routes) {
  assert.deepEqual([...p].sort((a,b) => a-b), squares)
  assert(p.slice(1).every((j, k) => adjacent(p[k], j)))
  for (const [a,b] of pairs(p)) {
    assert(/^[A-Z]/.test(text[a]) && /^[a-z].*\.$/.test(text[b]))
    assert.equal(room(a), room(b))
  }
}
assert.equal(new Set(routes.map(p => sentences(p).join(' '))).size, 68)
const collections = paths => new Set(paths.map(p => sentences(p).sort().join(' ')))
assert.equal(collections(entrances[0].paths).size, 8)
assert.equal(collections(routes).size, 14)
// Any line a reader can light must also be available as an opening line.
assert.deepEqual(new Set(routes.map(p => sentences(p)[0])), new Set(routes.flatMap(sentences)))

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  console.log(entrances.length + ' entrances, ' + routes.length + ' readings.')
  for (const p of routes) console.log('\n' + key(p) + '\n' + sentences(p).join('\n'))
}
