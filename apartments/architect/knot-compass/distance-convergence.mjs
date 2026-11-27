import {gaussLegendreRule} from './gauss-legendre.mjs';
import {readFileSync,writeFileSync} from 'node:fs';
import {jet} from './space-curve.mjs';
const reference=JSON.parse(readFileSync(new URL('./binormal-distance.json',import.meta.url))).unitBinormalLengthRadians;
const zeros=JSON.parse(readFileSync(new URL('./torsion-polynomial.json',import.meta.url))).parameters;
const cuts=[0,...zeros,2*Math.PI];
const records=[8,16,32,64,128,256,512].map(n=>{
 const q=gaussLegendreRule(n);
 const total=cuts.slice(1).reduce((sum,b,i)=>{
  const a=cuts[i],half=(b-a)/2,middle=(a+b)/2;
  return sum+half*q.rows.reduce((s,r)=>s+r.w*Math.hypot(...jet(middle+half*r.x).binormalDerivative),0);
 },0);
 return {nodesPerInterval:n,total,absoluteDifferenceFromAdaptiveSimpson:Math.abs(total-reference),zerothMoment:q.moment0,secondMoment:q.moment2,maximumRootResidual:Math.max(...q.rows.map(r=>r.residual))};
});
const result={referenceAdaptiveSimpson:reference,intervals:cuts.length-1,records,scope:'Numerical agreement between Gauss-Legendre and the earlier adaptive Simpson integration. This is not a rigorous error certificate.'};
writeFileSync(new URL('./distance-convergence.json',import.meta.url),JSON.stringify(result,null,2)+'\n');
const ink='#304844',paper='#f2eedf',accent='#ad6347';
const svg=[`<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="1000" viewBox="0 0 1160 1000"><rect width="1160" height="1000" fill="${paper}"/><g font-family="Georgia, serif" fill="${ink}">`,
'<text x="62" y="73" font-size="34">Two quadratures, one path</text>',
'<text x="64" y="113" font-size="15">A numerical cross-check of the binormal distance, split at six located pauses.</text>',
'<text x="64" y="208" font-size="16">Nodes per interval</text><text x="370" y="208" font-size="16">Spherical distance</text><text x="770" y="208" font-size="16">Difference from Simpson</text>'];
for(const [i,row] of records.entries()){
 const y=272+75*i;
 svg.push(`<text x="64" y="${y}" font-size="21">${row.nodesPerInterval}</text><text x="370" y="${y}" font-size="21">${row.total.toFixed(12)}</text><text x="770" y="${y}" font-size="21" fill="${accent}">${row.absoluteDifferenceFromAdaptiveSimpson.toExponential(3)}</text>`);
}
svg.push('<text x="64" y="840" font-size="14">Fine decimals show numerical convergence, not certified accuracy; no rigorous global error bound is supplied.</text>',
'<text x="64" y="871" font-size="14">Node residuals, positive weights and the first even moments are checked separately.</text>',
'<path d="M64 940L1096 940" fill="none" stroke="#304844" stroke-width=".8" stroke-opacity=".3"/>',
'<text x="64" y="973" font-size="12">Study 13 / independent quadrature rule / seven smooth pieces / illustration units on the unit sphere</text></g></svg>');
writeFileSync(new URL('./distance-convergence.svg',import.meta.url),svg.join('\n')+'\n');
console.log(JSON.stringify({reference,records:records.map(r=>({n:r.nodesPerInterval,value:r.total,difference:r.absoluteDifferenceFromAdaptiveSimpson}))}));
