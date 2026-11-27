import {readFileSync,writeFileSync} from 'node:fs';
import {jet,cross,dot} from './space-curve.mjs';

const cusp=JSON.parse(readFileSync(new URL('./binormal-cusps.json',import.meta.url))).records[0];
const normalize=v=>{const length=Math.hypot(...v);return v.map(x=>x/length);};
const B=t=>{const j=jet(t);return normalize(cross(j.d,j.dd));};
const j=jet(cusp.t),v=Math.hypot(...j.d),T=normalize(j.d),B0=B(cusp.t),N=cross(B0,T);
const predicted={normal:cusp.quadraticN*v*v,tangent:cusp.cubicT*v*v*v};
const records=[.08,.04,.02,.01,.005,.0025].map(delta=>{
 const plus=B(cusp.t+delta),minus=B(cusp.t-delta);
 const even=plus.map((x,i)=>(x+minus[i]-2*B0[i])/2);
 const odd=plus.map((x,i)=>(x-minus[i])/2);
 const normal=dot(even,N)/(delta*delta),tangent=dot(odd,T)/(delta**3);
 return {delta,normal,tangent,normalAbsError:Math.abs(normal-predicted.normal),tangentAbsError:Math.abs(tangent-predicted.tangent)};
});
const result={parameter:cusp.t,predicted,records,scope:'Direct binormal vectors from the physical curve are compared with the earlier Frenet expansion. Symmetric pairs isolate even quadratic and odd cubic coordinates. These floating-point samples illustrate local convergence; the exact nondegeneracy argument is in binormal-cusps.md.'};
writeFileSync(new URL('./cusp-local-coordinates.json',import.meta.url),JSON.stringify(result,null,2)+'\n');
const rows=records.map(r=>`| ${r.delta} | ${r.normal.toFixed(9)} | ${r.tangent.toFixed(9)} | ${r.normalAbsError.toExponential(3)} | ${r.tangentAbsError.toExponential(3)} |`).join('\n');
writeFileSync(new URL('./cusp-local-coordinates.md',import.meta.url),`# The two sides of a pause

At the first unit-binormal cusp, compare the actual curve at t0±δ with its
Frenet expansion. Project into the fixed N0/T0 tangent plane. The symmetric
average isolates the quadratic N coordinate; the antisymmetric difference
isolates the cubic T coordinate. Divide by δ² and δ³ respectively.

Predicted limits in parameter-t coordinates are ${predicted.normal.toFixed(12)}
and ${predicted.tangent.toFixed(12)}. The earlier arc-length coefficients are
multiplied by speed squared and speed cubed. Actual vectors here come directly
from normalized gamma-prime cross gamma-double-prime.

| δ | Even N / δ² | Odd T / δ³ | Normal error | Tangent error |
| ---: | ---: | ---: | ---: | ---: |
${rows}

Both branches open in the same N0 direction while the cubic T0 coordinate
changes sign between them. Symmetric sampling cancels the
next odd/even contamination, exposing the local cusp relation. These numerical
samples illustrate convergence; the exact derivative argument, rather than
this table, establishes the ordinary-cusp condition. Very small δ would
eventually amplify subtraction roundoff.
`);
console.log(JSON.stringify({predicted,records}));
