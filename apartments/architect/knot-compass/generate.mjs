import { writeFileSync } from 'node:fs';

// Original pen study of a sampled 2:3 torus curve under three projections.
// All coordinates are illustration units. No renderer, server or dependencies.
const sampleOption = process.argv.find(value => value.startsWith('--samples='));
const samples = sampleOption ? Number(sampleOption.split('=')[1]) : 1021;
if (!Number.isSafeInteger(samples) || samples < 16 || samples > 4096) throw Error('Choose 16–4096 samples.');
const sweep = process.argv.includes('--sweep');
const tiltOption = process.argv.find(value => value.startsWith('--tilts='));
const localTilts = tiltOption?.split('=')[1].split(',').map(Number);
if (localTilts && (!localTilts.length || localTilts.some(value => !Number.isFinite(value) || value <= 0 || value >= 90))) throw Error('Choose viewing tilts between 0 and 90 degrees.');
const metricsOnly = process.argv.includes('--metrics-only') || sweep || Boolean(localTilts);
const paper = '#f3efdf';
const ink = '#334d49';
const rust = '#ae6145';
const cameras = localTilts ? localTilts.map(tilt => ({yaw: 45, tilt, caption: ''})) : sweep ? Array.from({length: 179}, (_, i) => ({yaw: 45, tilt: (i + 1) / 2, caption: ''})) : [
  { yaw: 10, tilt: 15, caption: 'a certain beginning' },
  { yaw: 45, tilt: 55, caption: 'another way through' },
  { yaw: 120, tilt: 80, caption: 'a little less certain' },
];
const curve = Array.from({ length: samples + 1 }, (_, i) => {
  const t = i * 2 * Math.PI / samples;
  const radius = 1 + .38 * Math.cos(3 * t);
  return { x: radius * Math.cos(2 * t), y: radius * Math.sin(2 * t), z: .38 * Math.sin(3 * t) };
});

function project(point, camera) {
  const yaw = camera.yaw * Math.PI / 180;
  const tilt = camera.tilt * Math.PI / 180;
  const x = point.x * Math.cos(yaw) - point.y * Math.sin(yaw);
  const y = point.x * Math.sin(yaw) + point.y * Math.cos(yaw);
  return { x, y: y * Math.cos(tilt) - point.z * Math.sin(tilt), depth: y * Math.sin(tilt) + point.z * Math.cos(tilt) };
}

function crossingSamples(points) {
  const crossings = [];
  for (let i = 0; i < samples; i += 1) {
    const a = points[i], b = points[i + 1];
    const rx = b.x - a.x, ry = b.y - a.y;
    for (let j = i + 2; j < samples; j += 1) {
      if (i === 0 && j === samples - 1) continue;
      const c = points[j], d = points[j + 1];
      const sx = d.x - c.x, sy = d.y - c.y;
      const determinant = rx * sy - ry * sx;
      if (Math.abs(determinant) < 1e-12) continue;
      const qx = c.x - a.x, qy = c.y - a.y;
      const u = (qx * sy - qy * sx) / determinant;
      const v = (qx * ry - qy * rx) / determinant;
      if (u <= 1e-8 || u >= 1 - 1e-8 || v <= 1e-8 || v >= 1 - 1e-8) continue;
      const firstDepth = a.depth + u * (b.depth - a.depth);
      const secondDepth = c.depth + v * (d.depth - c.depth);
      crossings.push({
        x: a.x + u * rx,
        y: a.y + u * ry,
        depthGap: Math.abs(firstDepth - secondDepth),
        overIndex: firstDepth > secondDepth ? i + u : j + v,
        overDepth: Math.max(firstDepth, secondDepth),
        parameterA: (i + u) * 2 * Math.PI / samples,
        parameterB: (j + v) * 2 * Math.PI / samples,
      });
    }
  }
  return crossings;
}

const parts = [
  '<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="720" viewBox="0 0 1180 720" role="img" aria-labelledby="title description">',
  '<title id="title">One knot, three shadows</title>',
  '<desc id="description">The same closed three-dimensional curve seen from three angles. Depth-ordered ink and pale gaps show which strand passes above another.</desc>',
  `<rect width="1180" height="720" fill="${paper}"/>`,
  `<g font-family="Georgia, serif" fill="${ink}">`,
  '<text x="64" y="76" font-size="36">One knot, three shadows</text>',
  '<text x="66" y="108" font-size="15">The line stays whole. The view keeps changing its mind.</text>',
];
const records = [];

for (const [index, camera] of cameras.entries()) {
  const cx = 230 + 360 * index, cy = 360, scale = 109;
  const points = curve.map(point => project(point, camera));
  const crossings = crossingSamples(points);
  records.push({ ...camera, sampledCrossings: crossings.length, crossingDepthGaps: crossings.map(x => x.depthGap), crossingParameters: crossings.map(({parameterA,parameterB}) => [parameterA,parameterB]) });
  if (metricsOnly) continue;
  parts.push(`<circle cx="${cx}" cy="${cy}" r="159" fill="none" stroke="${ink}" stroke-opacity=".14" stroke-width=".8"/>`);
  const drawingPath = list => list.map((point, i) => `${i ? 'L' : 'M'}${(cx + point.x * scale).toFixed(2)},${(cy + point.y * scale).toFixed(2)}`).join('');
  parts.push(`<path d="${drawingPath(points)}" fill="none" stroke="${ink}" stroke-opacity=".9" stroke-width="1.25"/>`);
  for (const crossing of crossings.sort((a, b) => a.overDepth - b.overDepth)) {
    const center = Math.floor(crossing.overIndex);
    const section = radius => Array.from({ length: 2 * radius + 1 }, (_, i) => points[(center + i - radius + samples) % samples]);
    // A longer ink section reconnects the halo to the unbroken base stroke.
    parts.push(`<path d="${drawingPath(section(9))}" fill="none" stroke="${paper}" stroke-width="4.3"/>`);
    parts.push(`<path d="${drawingPath(section(13))}" fill="none" stroke="${rust}" stroke-width="1.25"/>`);
  }
  parts.push(
    `<text x="${cx}" y="568" text-anchor="middle" font-size="22">${camera.yaw} / ${camera.tilt} degrees</text>`,
    `<text x="${cx}" y="598" text-anchor="middle" font-size="13">${camera.caption}</text>`,
  );
}

parts.push(
  `<path d="M66 651H1114" stroke="${ink}" stroke-opacity=".25" stroke-width=".8"/>`,
  '<text x="66" y="680" font-size="12">Study 04 / depth and projection / original mathematical composition</text>',
  '<text x="1114" y="680" text-anchor="end" font-size="12">one sampled curve, three cameras</text>',
  '</g></svg>',
);
if (!metricsOnly) writeFileSync(new URL('./knot-notes.svg', import.meta.url), `${parts.join('\n')}\n`);
const recordName = metricsOnly ? `./sampling-${samples}${localTilts ? '-local' : sweep ? '-sweep' : ''}.json` : './projection-record.json';
writeFileSync(new URL(recordName, import.meta.url), `${JSON.stringify({ samples, p: 2, q: 3, records, note: 'Counts describe the sampled polygon projections, not a general knot classifier.' }, null, 2)}\n`);
console.log(JSON.stringify(sweep
  ? {samples, views: records.length, counts: records.reduce((out, row) => {out[row.sampledCrossings] = (out[row.sampledCrossings] || 0) + 1; return out;}, {})}
  : records.map(({ yaw, tilt, sampledCrossings }) => ({ yaw, tilt, sampledCrossings })), null, 2));
