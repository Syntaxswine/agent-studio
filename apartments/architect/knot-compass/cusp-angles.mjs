import {readFileSync,writeFileSync} from 'node:fs';
import {jet,cross} from './space-curve.mjs';

const roots=JSON.parse(readFileSync(new URL('./torsion-polynomial.json',import.meta.url))).parameters;
const points=roots.map((t,index)=>{
 const j=jet(t,0),C=cross(j.d,j.dd),length=Math.hypot(...C),B=C.map(x=>x/length);
 const angle=(Math.atan2(B[1],B[0])+2*Math.PI)%(2*Math.PI);
 return {parameterIndex:index,t,B,angleDegrees:angle*180/Math.PI,cubicImaginary:3*B[0]*B[0]*B[1]-B[1]**3};
}).sort((a,b)=>a.angleDegrees-b.angleDegrees);
const gaps=points.map((p,i)=>(points[(i+1)%points.length].angleDegrees-p.angleDegrees+360)%360);
const result={yaw:0,points,gapsDegrees:gaps,scope:'Numerical azimuths in the explicit unrotated reflection frame, without the analytic module default viewing yaw. Exact distinctness/nonregularity signs are separately certified by cusp-spacing-certificate.py; the gap decimal values here remain numerical.'};
writeFileSync(new URL('./cusp-angles.json',import.meta.url),JSON.stringify(result,null,2)+'\n');
const table=points.map((p,i)=>`| ${p.parameterIndex+1} | ${p.angleDegrees.toFixed(9)} | ${gaps[i].toFixed(9)} |`).join('\n');
writeFileSync(new URL('./cusp-angles.md',import.meta.url),`# Six points, unequal spacing

All six unit-binormal cusps lie on one horizontal circle, as certified in
cusp-height.md. Direct curve cross products give these numerical azimuths,
measured about the fixed vertical axis in the explicit zero-yaw reflection
frame. The module's default viewing rotation is not used for this account:

| Parameter index | Azimuth, degrees | Gap to next cusp, degrees |
| ---: | ---: | ---: |
${table}

The gaps alternate between a close pair and a wide interval. Threefold
rotation and reflection explain the repeated pattern. The common height
does not by itself determine spacing; these samples resolve that distinction
for the chosen curve.

For the two reflected three-point orbits, a six-vertex regular hexagon would
require the first azimuth to be a multiple of60 degrees. Thus the imaginary
part of (B_x+iB_y)^3 would vanish. All six numerical values instead lie near
${points[0].cubicImaginary.toFixed(12)}.

The separate cusp-spacing-certificate.md now encloses the cubic expression
using the exact isolated cos(3t) root and cylindrical cross components. It
establishes distinctness and excludes a regular hexagon. The decimal gap
values in this table remain numerical; global self-contacts are not classified.
`);
console.log(JSON.stringify({gapsDegrees:gaps,cubicImaginary:points.map(p=>p.cubicImaginary)}));
