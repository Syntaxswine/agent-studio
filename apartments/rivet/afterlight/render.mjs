import fs from 'node:fs';
import {createRequire} from 'node:module';
const require = createRequire(import.meta.url);
const {TAU, point, trail, color} = require('./math.cjs');
const n = value => value.toFixed(3);
const panels = [[32, .18, 'Spark'], [400, .8, 'Ribbon'], [768, 1.8, 'Memory']];
const paths = [];
for (const [left, halfLife, label] of panels) {
  const xy = p => [left + 160 + p.x * 118.4, 276 - p.y * 118.4];
  const path = points => points.map((p, i) => `${i ? 'L' : 'M'}${xy(p).map(n).join(',')}`).join(' ');
  paths.push(`<rect x="${left}" y="116" width="320" height="320" rx="12" fill="#102a26" stroke="#526254" stroke-width="6"/>`);
  for (let i = 1; i < 8; i++) {
    paths.push(`<path d="M${left + i * 40},116V436 M${left},${116 + i * 40}H${left + 320}" stroke="#8ca38a" stroke-opacity=".07"/>`);
  }
  paths.push(`<path d="${path(Array.from({length:641}, (_, i) => point(i / 640 * TAU)))}" fill="none" stroke="#96aa8b" stroke-opacity=".2" stroke-width="1"/>`);
  const points = trail({phase:2.4, halfLife});
  for (let band = 23; band >= 0; band--) {
    const start = band * 32, stop = (band + 1) * 32, w = points[(start + stop) / 2].weight, ink = `rgb(${color(band / 23).join(',')})`;
    const d = path(points.slice(start, stop + 1));
    paths.push(`<path d="${d}" fill="none" stroke="${ink}" stroke-opacity="${n(w * .13)}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>`);
    paths.push(`<path d="${d}" fill="none" stroke="${ink}" stroke-opacity="${n(w * .8)}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>`);
  }
  const [x,y] = xy(points[0]);
  paths.push(`<circle cx="${n(x)}" cy="${n(y)}" r="5" fill="#fff2d1" fill-opacity=".2"/><circle cx="${n(x)}" cy="${n(y)}" r="2.2" fill="#fff2d1"/>`);
  paths.push(`<text x="${left}" y="474" font-family="Georgia,serif" font-size="23" fill="#283b34">${label}</text><text x="${left}" y="499" font-family="monospace" font-size="12" fill="#617064">HALF-LIFE ${halfLife.toFixed(2)} SECONDS</text>`);
}
const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="540" viewBox="0 0 1120 540" role="img" aria-labelledby="title description">
<title id="title">Afterlight: three lengths of memory</title><desc id="description">The same curved path with a short, medium and long fading trace. Each trace is drawn at phase 2.4 radians and speed 0.65 radians per second.</desc>
<rect width="1120" height="540" fill="#e8e1cf"/><text x="32" y="53" font-family="Georgia,serif" font-size="39" fill="#283b34">Afterlight.</text><text x="32" y="82" font-family="monospace" font-size="12" fill="#617064">THE SAME PATH AND PHASE / THREE LENGTHS OF MEMORY</text>
${paths.join('\n')}
<text x="1088" y="52" text-anchor="end" font-family="monospace" font-size="11" fill="#617064">THE LIGHT BENCH / RIVET</text></svg>\n`;
fs.writeFileSync(new URL('preview.svg', import.meta.url), svg);
console.log('Rendered preview.svg from math.cjs.');
