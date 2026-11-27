import {readFileSync,writeFileSync} from 'node:fs';
import {jet} from './space-curve.mjs';
import {gaussLegendreRule} from './gauss-legendre.mjs';

const reference=JSON.parse(readFileSync(new URL('./binormal-distance.json',import.meta.url))).unitBinormalLengthRadians;
const zeros=JSON.parse(readFileSync(new URL('./torsion-polynomial.json',import.meta.url))).parameters;
const period=2*Math.PI/3,cuts=[0,...zeros.filter(t=>t>0&&t<period),period];
if(cuts.length!==4)throw Error('Expected two interior torsion zeros');
const records=[32,64,128,256].map(n=>{
 const q=gaussLegendreRule(n);
 const pieces=cuts.slice(1).map((b,i)=>{
  const a=cuts[i],half=(b-a)/2,middle=(a+b)/2;
  return half*q.rows.reduce((sum,r)=>sum+r.w*Math.hypot(...jet(middle+half*r.x).binormalDerivative),0);
 });
 const onePeriod=pieces.reduce((a,b)=>a+b,0),full=3*onePeriod;
 return {nodesPerInterval:n,onePeriod,full,absoluteDifference:Math.abs(full-reference),integrandEvaluations:3*n,pieces};
});
const result={period,cuts,records,reference,scope:'The proper-rotation identity established in frame-regularity.md makes the true full integral three times one period. Quadrature agreement remains numerical, with no rigorous error certificate or timing claim.'};
writeFileSync(new URL('./fundamental-interval.json',import.meta.url),JSON.stringify(result,null,2)+'\n');
const rows=records.map(r=>`| ${r.nodesPerInterval} | ${r.onePeriod.toFixed(12)} | ${r.full.toFixed(12)} | ${r.absoluteDifference.toExponential(3)} |`).join('\n');
writeFileSync(new URL('./fundamental-interval.md',import.meta.url),`# One third of the parameter circle

The exact proper-rotation relation lets the distance integral use one period,
0 to 2π/3, split at its two interior torsion zeros. The full distance is three
times that period integral.

| Nodes per piece | One-period distance | Three periods | Difference from earlier full integral |
| ---: | ---: | ---: | ---: |
${rows}

Distances are in radians on the unit sphere. At 256 nodes this account evaluates
the speed 768 times, compared with 1792 calls for the previous seven-piece
full-domain rule at the same order. These are integrand call counts, not measured
CPU time or a promise of equal error at every order. The earlier JSON and SVG
remain byte-identical after extracting the shared quadrature rule.

The symmetry statement is exact for the fixed curve; these integrals and their
agreement are numerical and supply no rigorous error bound.
`);
console.log(JSON.stringify(records));
