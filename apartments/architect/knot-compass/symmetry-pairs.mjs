import {readFileSync,writeFileSync} from 'node:fs';
import {jet,cross} from './space-curve.mjs';
// With a=19/50, the rotating-frame binormal numerator has
// Cx=18*a*sin(3t)*(a*cos(3t)-1), Cy=-27*a^2-12*a*cos(3t)-12*a^2*cos(3t)^2.
// Equality B(t)=B(-t) reduces to F=Cx*cos(2t)-Cy*sin(2t)=0.
// Substituting u=cos(t) and sin(3t)=sin(t)*(4u^2-1) yields
// F=(57/625)*sin(t)*P(u), with the integer polynomial below.
const coefficients=[-75,0,150,969,-200,-2280,0,1520];
const P=u=>coefficients.reduceRight((value,c)=>value*u+c,0);
const brackets=[[.88,.89],[.84,.85],[.45,.46]];
const tau=2*Math.PI,mod=t=>(t%tau+tau)%tau;
const distance=(a,b)=>Math.abs(Math.atan2(Math.sin(a-b),Math.cos(a-b)));
const norm=(a,b)=>Math.hypot(...a.map((v,i)=>v-b[i]));
const families=brackets.map((interval,index)=>{
  let [a,b]=interval;
  if(P(a)*P(b)>=0)throw Error('Missing selected polynomial bracket');
  for(let i=0;i<65;i++){const middle=(a+b)/2;if(P(a)*P(middle)<=0)b=middle;else a=middle;}
  const cosine=(a+b)/2,angle=Math.acos(cosine);
  return {family:index+1,bracket:interval,cosine,angle,polynomialResidual:Math.abs(P(cosine))};
});
let maximumIdentityResidual=0;
for(let i=0;i<2000;i++){
  const t=tau*i/2000,j=jet(t,0),actual=cross(j.d,j.dd)[0],expected=(57/625)*Math.sin(t)*P(Math.cos(t));
  maximumIdentityResidual=Math.max(maximumIdentityResidual,Math.abs(actual-expected));
}
const old=JSON.parse(readFileSync(new URL('./binormal-contacts.json',import.meta.url))).records
  .map(row=>row.refined).filter(row=>row.classification==='same unit direction numerically');
const records=[];
for(const family of families)for(let k=0;k<3;k++){
  const a=mod(family.angle+k*tau/3),b=mod(-family.angle+k*tau/3),pa=jet(a).binormal,pb=jet(b).binormal;
  const previousDifference=Math.min(...old.map(row=>Math.min(distance(a,row.a)+distance(b,row.b),distance(a,row.b)+distance(b,row.a))));
  const spatialDistance=norm(pa,pb);
  if(spatialDistance>1e-10||previousDifference>1e-10)throw Error('Symmetry construction disagrees with the earlier analytic-curve roots');
  records.push({family:family.family,a,b,parameterSeparation:distance(a,b),spatialDistance,unitBinormal:pa,previousParameterDifference:previousDifference});
}
const result={coefficientsIncreasing:coefficients,families,records,maximumIdentityResidual,
  construction:'Three located non-diagonal roots of a reflection-symmetry polynomial, repeated by the curve\u2019s threefold rotational symmetry.',
  scope:'Constructs these nine pairs without dependence on a chosen projection. Does not prove that all possible binormal coincidences belong to these families.'};
writeFileSync(new URL('./symmetry-pairs.json',import.meta.url),JSON.stringify(result,null,2)+'\n');
console.log(JSON.stringify({pairs:records.length,maximumIdentityResidual,maximumPairResidual:Math.max(...records.map(row=>row.spatialDistance)),maximumEarlierRootDifference:Math.max(...records.map(row=>row.previousParameterDifference))}));
