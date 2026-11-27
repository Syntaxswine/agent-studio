import {readFileSync,writeFileSync} from 'node:fs';
import {jet} from './space-curve.mjs';
const refined=JSON.parse(readFileSync(new URL('./symmetry-pairs.json',import.meta.url))).records;
const families=[];
for(const pair of refined){
  if(!families.some(value=>Math.abs(value-pair.parameterSeparation)<1e-8))families.push(pair.parameterSeparation);
}
families.sort((a,b)=>a-b);
const paper='#f3efdf',ink='#334d49',colors=['#ae6145','#638477','#9c8653'];
const tau=2*Math.PI,tilt=.35;
const project=p=>({x:310+p[0]*187,y:400-(p[1]*Math.cos(tilt)-p[2]*Math.sin(tilt))*187});
const circle=t=>({x:870+210*Math.cos(t-Math.PI/2),y:400+210*Math.sin(t-Math.PI/2)});
const path=points=>points.map((p,i)=>`${i?'L':'M'}${p.x.toFixed(3)},${p.y.toFixed(3)}`).join('');
const svg=[`<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="960" viewBox="0 0 1180 960"><rect width="1180" height="960" fill="${paper}"/><g font-family="Georgia, serif" fill="${ink}">`,
 '<text x="64" y="73" font-size="36">A direction, twice</text>',
 '<text x="66" y="109" font-size="15">Different points on one curve can share the same unit binormal.</text>',
 `<circle cx="310" cy="400" r="223" fill="none" stroke="${ink}" stroke-width=".8" stroke-opacity=".12"/>`,
 `<circle cx="870" cy="400" r="210" fill="none" stroke="${ink}" stroke-width=".8" stroke-opacity=".35"/>`];
const points=Array.from({length:2401},(_,i)=>project(jet(i*tau/2400).binormal));
svg.push(`<path d="${path(points)}" fill="none" stroke="${ink}" stroke-width="1.1" stroke-opacity=".65"/>`);
const records=[];
for(const pair of refined){
  const family=families.findIndex(value=>Math.abs(value-pair.parameterSeparation)<1e-8);
  const p=project(jet(pair.a).binormal),a=circle(pair.a),b=circle(pair.b),color=colors[family];
  svg.push(`<path d="${path([a,b])}" fill="none" stroke="${color}" stroke-width="1.35" stroke-opacity=".85"/>`);
  for(const q of [p,a,b])svg.push(`<circle cx="${q.x}" cy="${q.y}" r="4.0" fill="${paper}" stroke="${color}" stroke-width="1.5"/>`);
  records.push({family:family+1,a:pair.a,b:pair.b,unitBinormal:jet(pair.a).binormal,spatialDistance:pair.spatialDistance});
}
svg.push('<text x="310" y="679" text-anchor="middle" font-size="19">Shared unit directions</text>',
 '<text x="870" y="679" text-anchor="middle" font-size="19">Their pairs on a full circuit</text>');
for(const [index,separation]of families.entries()){
  const x=66+360*index,members=records.filter(row=>row.family===index+1),height=members.reduce((sum,row)=>sum+row.unitBinormal[2],0)/members.length;
  svg.push(`<text x="${x}" y="754" font-size="17" fill="${colors[index]}">Family ${['I','II','III'][index]}</text>`,
   `<text x="${x}" y="787" font-size="14">parameter separation ${separation.toFixed(6)} rad</text>`,
   `<text x="${x}" y="814" font-size="14">binormal height ${height.toFixed(6)}</text>`);
}
svg.push('<path d="M64 895H1116" fill="none" stroke="#334d49" stroke-width=".8" stroke-opacity=".25"/>',
 '<text x="64" y="926" font-size="12">Study 09 / three reflection families / nine constructed pairs / other contacts remain unclassified</text></g></svg>');
writeFileSync(new URL('./shared-directions.svg',import.meta.url),svg.join('\n')+'\n');
const distinct=[];
for(const row of records)if(!distinct.some(p=>Math.hypot(...p.map((v,i)=>v-row.unitBinormal[i]))<1e-9))distinct.push(row.unitBinormal);
writeFileSync(new URL('./shared-directions.json',import.meta.url),JSON.stringify({records,families,parameterUnit:'radians',directionGroupsAtTolerance1eMinus9:distinct.length,provenance:'symmetry-pairs.json; analytic reflection polynomial with independently matched numerical roots',
  interpretation:'Each chord joins two source parameters whose analytic unit binormals agree numerically. The corresponding shared direction is marked in the left projection.',
  scope:'Reflection families constructed analytically; reflection-root-count.json certifies three roots and reflection-height-bounds.json encloses their heights. Arbitrary non-reflection coincidences remain unclassified.'},null,2)+'\n');
console.log(JSON.stringify({pairs:records.length,families:families.length,maximumPairResidual:Math.max(...records.map(row=>row.spatialDistance))}));
