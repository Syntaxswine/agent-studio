import {readFileSync,writeFileSync} from 'node:fs';
import {jet} from './space-curve.mjs';
const tau=2*Math.PI,zeros=JSON.parse(readFileSync(new URL('./torsion-polynomial.json',import.meta.url))).parameters;
const cuts=[0,...zeros,tau],speed=t=>Math.hypot(...jet(t).binormalDerivative),signed=t=>{const j=jet(t);return j.torsion*Math.hypot(...j.d);};
function integrate(f,a,b,tolerance){
 let evaluations=0,errorEstimate=0;
 const value=t=>{evaluations++;return f(t);};
 const recurse=(a,b,fa,fm,fb,whole,tol,depth)=>{
  const m=(a+b)/2,l=(a+m)/2,r=(m+b)/2,fl=value(l),fr=value(r);
  const left=(m-a)*(fa+4*fl+fm)/6,right=(b-m)*(fm+4*fr+fb)/6,delta=left+right-whole;
  if(Math.abs(delta)<=15*tol||depth===0){errorEstimate+=Math.abs(delta)/15;return left+right+delta/15;}
  return recurse(a,m,fa,fl,fm,left,tol/2,depth-1)+recurse(m,b,fm,fr,fb,right,tol/2,depth-1);
 };
 const fa=value(a),fm=value((a+b)/2),fb=value(b);
 return {value:recurse(a,b,fa,fm,fb,(b-a)*(fa+4*fm+fb)/6,tolerance,22),evaluations,errorEstimate};
}
const pieces=cuts.slice(1).map((b,i)=>({a:cuts[i],b,...integrate(speed,cuts[i],b,1e-12)}));
const total=pieces.reduce((s,p)=>s+p.value,0);
const frenet=cuts.slice(1).reduce((s,b,i)=>s+integrate(t=>Math.abs(signed(t)),cuts[i],b,1e-12).value,0);
const signedTotal=cuts.slice(1).reduce((s,b,i)=>s+integrate(signed,cuts[i],b,1e-12).value,0);
let maxIdentityResidual=0;
for(let i=0;i<1000;i++){const t=tau*i/1000;maxIdentityResidual=Math.max(maxIdentityResidual,Math.abs(speed(t)-Math.abs(signed(t))));}
const result={unitBinormalLengthRadians:total,equatorialCircumferencesOfDistance:total/tau,signedTorsionIntegral:signedTotal,frenetLengthComparison:frenet,integralDifference:Math.abs(total-frenet),maxIdentityResidual,pieces,
 scope:'Numerical adaptive Simpson integration split at the six located torsion zeros. Error estimates are numerical, not rigorous interval bounds. Distance divided by2pi is not a winding number.'};
writeFileSync(new URL('./binormal-distance.json',import.meta.url),JSON.stringify(result,null,2)+'\n');
const paper='#f2eedf',ink='#304844',green='#658476',bronze='#ad6347';
const samples=Array.from({length:1801},(_,i)=>({t:i*tau/1800,v:signed(i*tau/1800)}));
const max=Math.max(...samples.map(p=>Math.abs(p.v))),xy=p=>({x:64+1052*p.t/tau,y:373-139*p.v/max});
const path=points=>points.map((p,i)=>`${i?'L':'M'}${p.x.toFixed(3)},${p.y.toFixed(3)}`).join('');
const svg=[`<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="850" viewBox="0 0 1180 850"><rect width="1180" height="850" fill="${paper}"/><g fill="${ink}" font-family="Georgia, serif">`,
'<text x="62" y="73" font-size="36">How far a direction travels</text>',
'<text x="64" y="113" font-size="15">The unit binormal pauses six times, yet covers more than a full circle of distance.</text>',
'<text x="64" y="195" font-size="17">Signed torsion rate along the source parameter</text>',
`<path d="M64 373L1116 373" fill="none" stroke="${ink}" stroke-width=".8" stroke-opacity=".35"/>`,
`<path d="${path(samples.map(xy))}" fill="none" stroke="${green}" stroke-width="1.8"/>`];
for(const t of zeros){const q=xy({t,v:0});svg.push(`<circle cx="${q.x}" cy="${q.y}" r="4" fill="${paper}" stroke="${bronze}" stroke-width="1.4"/>`);}
svg.push('<text x="64" y="551" font-size="13">0</text>','<text x="1116" y="551" text-anchor="end" font-size="13">2π</text>',
 `<text x="64" y="631" font-size="25">${total.toFixed(9)} radians of spherical distance</text>`,
 `<text x="64" y="670" font-size="16">${(total/tau).toFixed(6)} equatorial circumferences of distance; this is not a winding number.</text>`,
'<text x="64" y="710" font-size="14">The absolute area under this rate equals the length of the binormal path on the unit sphere.</text>',
'<path d="M64 790L1116 790" fill="none" stroke="#304844" stroke-width=".8" stroke-opacity=".3"/>',
'<text x="64" y="823" font-size="12">Study 12 / numerical quadrature / Frenet speed identity / six located pauses / no rigorous error bound claimed</text></g></svg>');
writeFileSync(new URL('./binormal-distance.svg',import.meta.url),svg.join('\n')+'\n');
console.log(JSON.stringify({length:total,signedTotal,equatorComparisons:total/tau,identityResidual:maxIdentityResidual,integralDifference:result.integralDifference}));
