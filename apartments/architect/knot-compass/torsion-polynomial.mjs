import {readFileSync,writeFileSync} from 'node:fs';
import {jet} from './space-curve.mjs';

// For R=1, a=19/50, p(t)=((R+a cos3t)cos2t,(R+a cos3t)sin2t,a sin3t).
// Rotate the derivative vectors by -2t at the chosen t (determinant unchanged):
// p'   = (r', 2r, z')
// p''  = (r''-4r, 4r', z'')
// p''' = (r'''-12r', 6r''-8r, z''').
// Expanding their scalar triple product and substituting s^2=1-c^2 gives:
// det(p',p'',p''') = (57/31250) Q(c), c=cos(3t).
const coefficients=[-72675,30233,83600,-3610]; // increasing powers of c
const Q=c=>((coefficients[3]*c+coefficients[2])*c+coefficients[1])*c+coefficients[0];
const dQ=c=>30233+167200*c-10830*c*c;
const minSecondDerivative=167200-21660;
if(!(minSecondDerivative>0&&dQ(-1)<0&&dQ(1)>0&&Q(-1)<0&&Q(1)>0))throw Error('Unique-root argument conditions failed');

// Q' increases strictly on [-1,1], with one zero. Q first decreases from a
// negative value, then increases through zero exactly once before c=1.
let a=-1,b=1;
for(let i=0;i<70;i++){const midpoint=(a+b)/2;if(Q(midpoint)<0)a=midpoint;else b=midpoint;}
const cosineRoot=(a+b)/2,angle=Math.acos(cosineRoot),tau=2*Math.PI;
const roots=[];
for(let k=0;k<3;k++)for(const sign of [-1,1])roots.push(((sign*angle+tau*k)/3+tau)%tau);
roots.sort((x,y)=>x-y);
const old=JSON.parse(readFileSync(new URL('./cusp-geometry.json',import.meta.url))).locatedSignChangingTorsionZeroes;
const distance=(x,y)=>Math.abs(Math.atan2(Math.sin(x-y),Math.cos(x-y)));
const maximumLocatedRootDifference=Math.max(...roots.map(t=>Math.min(...old.map(root=>distance(t,root.parameter)))));
let maximumIdentityResidual=0;
for(let i=0;i<3000;i++){
  const t=tau*i/3000;
  maximumIdentityResidual=Math.max(maximumIdentityResidual,Math.abs(jet(t).numerator-(57/31250)*Q(Math.cos(3*t))));
}
if(maximumIdentityResidual>1e-9||maximumLocatedRootDifference>1e-10)throw Error('Analytic expansion and previous curve data disagree');
const report={
  curve:{majorRadius:1,minorRadius:'19/50',winding:[2,3]},
  polynomial:{coefficientsIncreasing:coefficients,variable:'cos(3t)',tripleProductFactor:'57/31250'},
  rootCountArgument:{minimumQSecondDerivative:minSecondDerivative,QPrimeAtMinusOne:dQ(-1),QPrimeAtOne:dQ(1),QAtMinusOne:Q(-1),QAtOne:Q(1),
    argument:'Strict convexity makes Q decrease to one minimum, then increase. It starts negative and ends positive, hence exactly one root in [-1,1]. Cos(3t) takes that interior value twice per cycle over three cycles: six parameters in [0,2pi).'},
  regularityArgument:'r>=31/50>0 ensures nonzero velocity. In the rotating frame, (p\u2032 cross p\u2033)_x=18*a*sin(3t)*(a*cos(3t)-1), which can vanish only when sin(3t)=0. At cos(3t)=+1 or -1 the y component -39*a^2-12*a*cos(3t) is nonzero for a=19/50. Curvature denominator never vanishes.',
  cosineRoot,parameters:roots,maximumIdentityResidual,maximumLocatedRootDifference,
  scope:'Algebraic zero-count argument for this fixed rational curve only. Decimal root locations and residual checks are numerical; no general singularity or knot classification.'
};
writeFileSync(new URL('./torsion-polynomial.json',import.meta.url),JSON.stringify(report,null,2)+'\n');
console.log(JSON.stringify({cosineRoot,zeroCount:roots.length,maximumIdentityResidual,maximumLocatedRootDifference}));
