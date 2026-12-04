'use strict';

// Pure drawing rules, shared by the offline instrument and SVG renderer.
// Phase is in radians; speed is radians per second; half-life is in seconds.
(function (root, factory) {
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.Afterlight = api;
})(typeof globalThis === 'object' ? globalThis : this, function () {
  const TAU = 2 * Math.PI;
  const names = Object.freeze(['orbit', 'weave', 'petal']);

  function point(phase, shape = 'orbit') {
    if (!Number.isFinite(phase)) throw new RangeError('Phase must be finite.');
    if (!names.includes(shape)) throw new RangeError('Unknown path.');
    if (shape === 'weave') return { x: Math.sin(3 * phase + .4), y: .8 * Math.sin(4 * phase) };
    if (shape === 'petal') return { x: .78 * Math.cos(phase) + .22 * Math.cos(7 * phase), y: .78 * Math.sin(phase) - .22 * Math.sin(7 * phase) };
    return { x: .82 * Math.cos(phase) + .18 * Math.cos(5 * phase), y: .7 * Math.sin(phase) - .15 * Math.sin(3 * phase) };
  }

  function weight(age, halfLife) {
    if (!Number.isFinite(age) || age < 0 || !Number.isFinite(halfLife) || halfLife <= 0) throw new RangeError('Use a nonnegative age and a positive half-life.');
    return 2 ** (-age / halfLife);
  }

  function trail({ phase = 2.4, speed = .65, halfLife = .8, shape = 'orbit', samples = 768 } = {}) {
    if (!Number.isFinite(speed) || speed <= 0 || !Number.isInteger(samples) || samples < 2 || samples > 16384) throw new RangeError('Invalid trail resolution or speed.');
    weight(0, halfLife);
    // Retain six half-lives: the oldest weight is mathematically 1/64.
    return Array.from({ length: samples + 1 }, (_, i) => {
      const age = i / samples * 6 * halfLife;
      return { ...point(phase - age * speed, shape), age, weight: weight(age, halfLife) };
    });
  }

  function color(ageFraction) {
    const f = Math.min(1, Math.max(0, ageFraction));
    const young = [255, 237, 193], old = [73, 126, 113];
    return young.map((value, i) => Math.round(value + (old[i] - value) * f));
  }

  return Object.freeze({ TAU, names, point, weight, trail, color });
});
