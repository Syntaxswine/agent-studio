// Compare the closed height formula with the retained analytic Frenet jet.
import {writeFileSync} from 'node:fs';
import {jet} from './space-curve.mjs';
const evaluate=(poly,c)=>poly.reduceRight((value,a)=>value*c+a,0);
let heightError=0,derivativeError=0;
for(let i=0;i<=2048;i++){
  const t=2*Math.PI*i/2048,c=Math.cos(3*t),s=Math.sin(3*t);
  const r=evaluate([-17100,6498],c);
  const azimuth=evaluate([-9747,-11400,-4332],c);
  const z=evaluate([32996,32300,-3610],c);
  const d=r*r*(1-c*c)+azimuth*azimuth+z*z;
  const q=evaluate([-72675,30233,83600,-3610],c);
  const height=z/Math.sqrt(d);
  const parameterDerivative=3*s*25992*q*(13249+3800*c)/(2*d**1.5);
  const actual=jet(t);
  heightError=Math.max(heightError,Math.abs(height-actual.binormal[2]));
  derivativeError=Math.max(derivativeError,Math.abs(parameterDerivative-actual.binormalDerivative[2]));
}
if(heightError>1e-13||derivativeError>1e-12)throw Error('Shared analytic module disagreement');
const report={samples:2049,maxHeightError:heightError,maxParameterDerivativeError:derivativeError,
  scope:'Floating-point comparison against the shared analytic module. The exact polynomial identity and global sign argument are separate.'};
writeFileSync(new URL('./height-cross-check.json',import.meta.url),JSON.stringify(report,null,2)+'\n');
console.log(JSON.stringify(report));
