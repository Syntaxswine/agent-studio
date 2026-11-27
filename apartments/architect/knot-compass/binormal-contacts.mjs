import {readFileSync,writeFileSync} from 'node:fs';
import {jet} from './space-curve.mjs';
const view=JSON.parse(readFileSync(new URL('./twist-atlas.json',import.meta.url))).viewRecords.find(v=>v.view==='binormal');
const project=p=>[p[0],p[1]*Math.cos(view.tilt)-p[2]*Math.sin(view.tilt)];
const dist=(a,b)=>Math.hypot(...a.map((v,i)=>v-b[i]));
function refine(first,second){
  let a=first,b=second;
  for(let iteration=0;iteration<25;iteration++){
    const ja=jet(a),jb=jet(b),pa=project(ja.binormal),pb=project(jb.binormal),f=pa.map((v,i)=>v-pb[i]);
    const residual=Math.hypot(...f),separation=Math.abs(Math.atan2(Math.sin(a-b),Math.cos(a-b)));
    if(residual<1e-13)return {a,b,iteration,projectedResidual:residual,spatialDistance:dist(ja.binormal,jb.binormal),parameterSeparation:separation,
      classification:separation<1e-4?'near-diagonal / unresolved':dist(ja.binormal,jb.binormal)<1e-10?'same unit direction numerically':'distinct directions sharing this projection'};
    const da=project(ja.binormalDerivative),db=project(jb.binormalDerivative),det=da[0]*(-db[1])-(-db[0])*da[1];
    if(Math.abs(det)<1e-16)return {a,b,classification:'ill-conditioned / unresolved',projectedResidual:residual};
    const stepA=(f[0]*(-db[1])+db[0]*f[1])/det,stepB=(da[0]*f[1]-f[0]*da[1])/det;
    if(Math.max(Math.abs(stepA),Math.abs(stepB))>.08)return {a,b,classification:'large step / unresolved',projectedResidual:residual};
    a-=stepA;b-=stepB;
  }
  return {a,b,classification:'iteration limit / unresolved'};
}
const records=view.crossings.map(pair=>({initial:pair,refined:refine(pair.firstParameter,pair.secondParameter)}));
const counts={};for(const row of records)counts[row.refined.classification]=(counts[row.refined.classification]||0)+1;
const report={records,counts,scope:'Refines sampled diagram contacts only. Numerical equality of unit directions is not a general intersection/completeness proof; near-diagonal or ill-conditioned results stay unresolved.'};
writeFileSync(new URL('./binormal-contacts.json',import.meta.url),JSON.stringify(report,null,2)+'\n');
console.log(JSON.stringify(counts));
