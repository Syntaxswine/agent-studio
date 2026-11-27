import {readFileSync,writeFileSync} from 'node:fs';
import {jet} from './space-curve.mjs';
const roots=JSON.parse(readFileSync(new URL('./cusp-geometry.json',import.meta.url))).locatedSignChangingTorsionZeroes;
const paper='#f3efdf',ink='#334d49',green='#638477',rust='#ae6145';
const count=1800,tau=2*Math.PI;
const data=Array.from({length:count+1},(_,i)=>({t:i*tau/count,...jet(i*tau/count)}));
const boundaries=[0,...roots.map(root=>root.parameter),tau];
function project(p,tilt){const c=Math.cos(tilt),s=Math.sin(tilt);return {x:p[0],y:p[1]*c-p[2]*s,depth:p[1]*s+p[2]*c};}
function crossings(points){
  const found=[];
  for(let i=0;i<count;i++)for(let k=i+2;k<count;k++){
    if(i===0&&k===count-1)continue;
    const a=points[i],b=points[i+1],c=points[k],d=points[k+1];
    if(Math.max(a.x,b.x)<Math.min(c.x,d.x)||Math.max(c.x,d.x)<Math.min(a.x,b.x)||Math.max(a.y,b.y)<Math.min(c.y,d.y)||Math.max(c.y,d.y)<Math.min(a.y,b.y))continue;
    const rx=b.x-a.x,ry=b.y-a.y,sx=d.x-c.x,sy=d.y-c.y,det=rx*sy-ry*sx;
    if(Math.abs(det)<1e-12)continue;
    const qx=c.x-a.x,qy=c.y-a.y,u=(qx*sy-qy*sx)/det,v=(qx*ry-qy*rx)/det;
    if(u<=0||u>=1||v<=0||v>=1)continue;
    const first=a.depth+(b.depth-a.depth)*u,second=c.depth+(d.depth-c.depth)*v;
    found.push({firstParameter:(i+u)*tau/count,secondParameter:(k+v)*tau/count,upperParameter:(first>second?i+u:k+v)*tau/count,depthDifference:Math.abs(first-second)});
  }
  return found;
}
const viewRecords=[];
const svg=[`<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="960" viewBox="0 0 1180 960"><rect width="1180" height="960" fill="${paper}"/><g font-family="Georgia, serif" fill="${ink}">`,
  '<text x="64" y="73" font-size="36">Where the twist pauses</text>',
  '<text x="66" y="109" font-size="15">One closed curve, and the changing direction of its osculating plane.</text>'];
const views=[{key:'position',cx:310,cy:400,scale:165,tilt:1.02,title:'The line in space'},
 {key:'binormal',cx:870,cy:400,scale:187,tilt:.35,title:'The unit binormal'}];
for(const view of views){
  const point=j=>{const p=project(j[view.key],view.tilt);return {x:view.cx+p.x*view.scale,y:view.cy-p.y*view.scale,depth:p.depth};};
  svg.push(`<circle cx="${view.cx}" cy="${view.cy}" r="223" fill="none" stroke="${ink}" stroke-width=".8" stroke-opacity=".12"/>`);
  const line=points=>points.map((p,i)=>`${i?'L':'M'}${p.x.toFixed(3)},${p.y.toFixed(3)}`).join('');
  for(let i=0;i<boundaries.length-1;i++){
    const a=boundaries[i],b=boundaries[i+1],n=Math.max(4,Math.ceil(count*(b-a)/tau));
    const path=line(Array.from({length:n+1},(_,k)=>point(jet(a+(b-a)*k/n))));
    svg.push(`<path d="${path}" fill="none" stroke="${jet((a+b)/2).torsion>0?rust:green}" stroke-width="1.25"/>`);
  }
  const found=crossings(data.map(point));
  for(const crossing of found){
    if(crossing.depthDifference<1e-7)continue; // No invented over/under at unresolved coincident-depth contacts.
    const center=crossing.upperParameter;
    const path=line(Array.from({length:31},(_,i)=>point(jet(center+.036*(i/30-.5)))));
    svg.push(`<path d="${path}" fill="none" stroke="${paper}" stroke-width="4.5"/>`,
      `<path d="${path}" fill="none" stroke="${jet(center).torsion>0?rust:green}" stroke-width="1.25"/>`);
  }
  viewRecords.push({view:view.key,tilt:view.tilt,sampledCrossings:found.length,ambiguousDepthContacts:found.filter(v=>v.depthDifference<1e-7).length,minimumCrossingDepthDifference:Math.min(...found.map(v=>v.depthDifference)),crossings:found});
  for(const root of roots){const p=point(jet(root.parameter));svg.push(`<circle cx="${p.x}" cy="${p.y}" r="4.1" fill="${paper}" stroke="${ink}" stroke-width="1.1"/>`);}
  svg.push(`<text x="${view.cx}" y="679" text-anchor="middle" font-size="19">${view.title}</text>`);
}
svg.push('<text x="64" y="752" font-size="14">A full circuit / the same parameter runs from left to right</text>');
for(let i=0;i<boundaries.length-1;i++){
  const a=boundaries[i],b=boundaries[i+1];
  svg.push(`<rect x="${64+a*1052/tau}" y="778" width="${(b-a)*1052/tau+.04}" height="12" fill="${jet((a+b)/2).torsion>0?rust:green}"/>`);
}
for(const [i,root]of roots.entries()){
  const x=64+root.parameter/tau*1052;
  svg.push(`<path d="M${x},770L${x},798" fill="none" stroke="${ink}" stroke-width="1"/>`,
    `<text x="${x}" y="822" text-anchor="middle" font-size="13">${i+1}</text>`);
}
svg.push(`<text x="64" y="861" font-size="13">${roots.length} located zero-torsion points / open dots in both views / colors indicate opposite signs of torsion</text>`,
  '<path d="M64 895H1116" fill="none" stroke="#334d49" stroke-width=".8" stroke-opacity=".25"/>',
  '<text x="64" y="926" font-size="12">Study 08 / analytic derivatives, sampled paths / original mathematical composition</text></g></svg>');
writeFileSync(new URL('./twist-atlas.svg',import.meta.url),svg.join('\n')+'\n');
const maximumFrameResidual=Math.max(...data.map(j=>Math.abs(Math.hypot(...j.binormal)-1)));
writeFileSync(new URL('./twist-atlas.json',import.meta.url),JSON.stringify({samples:count,locatedZeroes:roots,maximumFrameResidual,viewRecords,
  construction:'A 2:3 torus curve and its unit binormal, each orthographically projected. Same torsion-sign colors and located zero markers in both views.',
  scope:'Art study using a finite set of sign-changing roots; no completeness or knot-classification claim.'},null,2)+'\n');
console.log(JSON.stringify({samples:count,zeroes:roots.length,maximumFrameResidual,viewRecords}));
