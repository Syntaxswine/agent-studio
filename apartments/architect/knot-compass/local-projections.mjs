import {readFileSync, writeFileSync} from 'node:fs';

// An original local ink study. Each before/after pair shares one affine scale.
const roots = JSON.parse(readFileSync(new URL('./projection-cusps.json', import.meta.url))).candidates;
const refined = JSON.parse(readFileSync(new URL('./refined-intersections.json', import.meta.url))).records;
const tilts = [[72.2,72.8],[79,79.3],[82.2,82.6]];
const paper = '#f3efdf', ink = '#334d49', rust = '#ae6145';
function point(t, tiltDegrees) {
  const radius = 1 + .38 * Math.cos(3 * t), angle = 2 * t + Math.PI / 4;
  const tilt = tiltDegrees * Math.PI / 180;
  return {x: radius * Math.cos(angle), y: radius * Math.sin(angle) * Math.cos(tilt) - .38 * Math.sin(3 * t) * Math.sin(tilt)};
}
const parts = [
  '<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="980" viewBox="0 0 1180 980" role="img" aria-labelledby="title description">',
  '<title id="title">Almost a loop</title>',
  '<desc id="description">Six delicate local curve drawings, arranged as three before-and-after pairs around projected tangencies.</desc>',
  `<rect width="1180" height="980" fill="${paper}"/>`,
  `<g font-family="Georgia, serif" fill="${ink}">`,
  '<text x="64" y="76" font-size="36">Almost a loop</text>',
  '<text x="66" y="108" font-size="15">A small change in the eye. A new way for the line to come back.</text>',
];
for (const [column, root] of roots.entries()) {
  const localRoot = refined.filter(row => tilts[column].includes(row.tilt)).flatMap(row => row.localRoots)
    .find(pair => Math.abs(Math.atan2(Math.sin(pair.a-root.parameter),Math.cos(pair.a-root.parameter))) < .6);
  if (!localRoot) throw Error('Missing independently refined local crossing');
  const unwrap = t => root.parameter + Math.atan2(Math.sin(t-root.parameter),Math.cos(t-root.parameter));
  const a = unwrap(localRoot.a), b = unwrap(localRoot.b), span = Math.abs(a-b);
  const start = Math.min(a,b)-span*.2, end = Math.max(a,b)+span*.2;
  const curves = tilts[column].map(tilt => {
    const origin = point(root.parameter, tilt);
    return Array.from({length: 801}, (_, i) => {
      const p = point(start + (end-start) * i / 800, tilt);
      return {x: p.x - origin.x, y: p.y - origin.y};
    });
  });
  const together = curves.flat();
  const average = {x:together.reduce((n,p)=>n+p.x,0)/together.length,y:together.reduce((n,p)=>n+p.y,0)/together.length};
  const xx=together.reduce((n,p)=>n+(p.x-average.x)**2,0),yy=together.reduce((n,p)=>n+(p.y-average.y)**2,0),xy=together.reduce((n,p)=>n+(p.x-average.x)*(p.y-average.y),0);
  const angle=.5*Math.atan2(2*xy,xx-yy);
  const rotated=curves.map(list=>list.map(p=>({x:p.x*Math.cos(angle)+p.y*Math.sin(angle),y:-p.x*Math.sin(angle)+p.y*Math.cos(angle)})));
  const all=rotated.flat();
  const xmin = Math.min(...all.map(p => p.x)), xmax = Math.max(...all.map(p => p.x));
  const ymin = Math.min(...all.map(p => p.y)), ymax = Math.max(...all.map(p => p.y));
  const scaleX = 235/(xmax-xmin), scaleY=180/(ymax-ymin);
  const middleX = (xmin + xmax) / 2, middleY = (ymin + ymax) / 2;
  const cx = 230 + 360 * column;
  for (const [row, points] of rotated.entries()) {
    const cy = 320 + 350 * row;
    const path = points.map((p, i) => `${i ? 'L' : 'M'}${(cx + (p.x - middleX) * scaleX).toFixed(3)},${(cy + (p.y - middleY) * scaleY).toFixed(3)}`).join('');
    parts.push(
      `<circle cx="${cx}" cy="${cy}" r="146" fill="none" stroke="${ink}" stroke-opacity=".12" stroke-width=".8"/>`,
      `<path d="${path}" fill="none" stroke="${row ? rust : ink}" stroke-width="1.15"/>`,
      `<text x="${cx}" y="${cy + 176}" text-anchor="middle" font-size="17">${['I','II','III'][column]} / ${row ? 'after' : 'before'}</text>`,
    );
  }
}
parts.push(
  `<path d="M66 917H1114" stroke="${ink}" stroke-opacity=".25" stroke-width=".8"/>`,
  '<text x="66" y="946" font-size="12">Study 05 / local projections / original mathematical composition</text>',
  '<text x="1114" y="946" text-anchor="end" font-size="12">each pair shares one affine enlargement</text>',
  '</g></svg>',
);
writeFileSync(new URL('./local-projections.svg', import.meta.url), `${parts.join('\n')}\n`);
console.log('Wrote local-projections.svg');
