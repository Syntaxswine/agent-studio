import {writeFileSync} from 'node:fs';

// A separate question from counting crossings: at which viewing tilts can
// the projected tangent vanish? Solve from the analytic curve derivative.
const yaw = Math.PI / 4;
function derivative(t) {
  const radius = 1 + .38 * Math.cos(3 * t);
  const dr = -3 * .38 * Math.sin(3 * t);
  return {
    horizontal: dr * Math.cos(2 * t + yaw) - 2 * radius * Math.sin(2 * t + yaw),
    upright: dr * Math.sin(2 * t + yaw) + 2 * radius * Math.cos(2 * t + yaw),
    height: 3 * .38 * Math.cos(3 * t),
  };
}
const roots = [];
for (let i = 0; i < 4096; i += 1) {
  let a = i * 2 * Math.PI / 4096, b = (i + 1) * 2 * Math.PI / 4096;
  if (derivative(a).horizontal * derivative(b).horizontal >= 0) continue;
  for (let step = 0; step < 48; step += 1) {
    const middle = (a + b) / 2;
    if (derivative(a).horizontal * derivative(middle).horizontal <= 0) b = middle;
    else a = middle;
  }
  const t = (a + b) / 2, d = derivative(t);
  let tilt = Math.atan2(d.upright, d.height);
  if (tilt < 0) tilt += Math.PI;
  if (tilt >= Math.PI / 2) continue;
  roots.push({parameter: t, tiltDegrees: tilt * 180 / Math.PI,
    projectedDerivativeResidual: Math.hypot(d.horizontal, d.upright * Math.cos(tilt) - d.height * Math.sin(tilt))});
}
roots.sort((a, b) => a.tiltDegrees - b.tiltDegrees);
const record = {yawDegrees: 45, candidates: roots, scope: 'Projected tangent zeros only; not a complete classification of diagram transitions or knot type.'};
writeFileSync(new URL('./projection-cusps.json', import.meta.url), `${JSON.stringify(record, null, 2)}\n`);
console.log(JSON.stringify(record, null, 2));
