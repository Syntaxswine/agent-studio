import {readFileSync,writeFileSync} from 'node:fs';
import {jet as derivatives,cross,dot} from './space-curve.mjs';
const cusps=JSON.parse(readFileSync(new URL('./projection-cusps.json',import.meta.url))).candidates;
const numerator=t=>derivatives(t).numerator;
const zeroes=[];
for(let i=0;i<2048;i++){
  let a=2*Math.PI*i/2048,b=2*Math.PI*(i+1)/2048;
  if(numerator(a)*numerator(b)>=0)continue;
  for(let k=0;k<50;k++){const middle=(a+b)/2;if(numerator(a)*numerator(middle)<=0)b=middle;else a=middle;}
  const parameter=(a+b)/2;zeroes.push({parameter,residual:Math.abs(numerator(parameter))});
}
const distance=(a,b)=>Math.abs(Math.atan2(Math.sin(a-b),Math.cos(a-b)));
const records=cusps.map((cusp,index)=>{
  const j=derivatives(cusp.parameter),theta=cusp.tiltDegrees*Math.PI/180,n=[0,Math.sin(theta),Math.cos(theta)];
  const signedSpeed=dot(j.d,n),projectedDeterminant=dot(n,cross(j.dd,j.ddd));
  const nearest=zeroes.reduce((best,root)=>distance(root.parameter,cusp.parameter)<distance(best.parameter,cusp.parameter)?root:best);
  return {cusp:index+1,torsion:j.torsion,projectedDeterminant,signedSpeed,
    tripleProduct:j.numerator,projectionIdentityResidual:Math.abs(j.numerator-signedSpeed*projectedDeterminant),
    nearestLocatedTorsionZero:{...nearest,parameterDistance:distance(nearest.parameter,cusp.parameter)}};
});
const report={records,locatedSignChangingTorsionZeroes:zeroes,
  interpretation:'For a tangent-aligned orthographic view, the projected second/third derivative determinant equals the spatial triple product divided by signed speed. The first selected cusp is close to a located torsion zero, consistent with its larger half-span coefficient and slower approach to the leading model.',
  scope:'Sign-changing numerator roots located from a finite grid plus bisection; no assertion that non-sign-changing roots are absent.'};
writeFileSync(new URL('./cusp-geometry.json',import.meta.url),JSON.stringify(report,null,2)+'\n');
console.log(JSON.stringify(records,null,2));
