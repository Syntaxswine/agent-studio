import {test} from 'node:test';
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
const require = createRequire(import.meta.url);
const {TAU, names, point, weight, trail} = require('./math.cjs');

test('one and two half-lives retain half and a quarter, and history cuts at six', () => {
  for (const h of [.15, .8, 2.5]) {
    assert.equal(weight(0, h), 1); assert.equal(weight(h, h), .5); assert.equal(weight(2 * h, h), .25);
    const samples = trail({halfLife:h});
    assert.ok(Math.abs(samples.at(-1).weight - 1 / 64) < 1e-16);
    assert.ok(samples.every((p, i) => !i || p.weight <= samples[i-1].weight));
  }
});

test('the authored paths close after a full turn and stay within the plate', () => {
  for (const shape of names) for (let i = 0; i < 200; i++) {
    const phase = i / 200 * TAU, a = point(phase, shape), b = point(phase + TAU, shape);
    assert.ok(Math.hypot(a.x - b.x, a.y - b.y) < 2e-14);
    assert.ok(Math.abs(a.x) <= 1.001 && Math.abs(a.y) <= 1.001);
  }
});

test('a held phase is reproducible and changing sample density preserves matching ages', () => {
  const settings = {phase:2.4, halfLife:.8, speed:.65, shape:'weave'};
  assert.deepEqual(trail(settings), trail(settings));
  const fine = trail({...settings, samples:768}), coarse = trail({...settings, samples:384});
  for (let i = 0; i < coarse.length; i++) assert.deepEqual(coarse[i], fine[i*2]);
  assert.throws(() => weight(1, 0), RangeError); assert.throws(() => point(0, 'missing'), RangeError);
});
