import {readFileSync,writeFileSync} from 'node:fs';

// Original numerical study: local loop growth near the three projected cusps.
// An ordinary cusp suggests parameter span ~ e^(1/2), area ~ e^(5/2).
const cusps=JSON.parse(readFileSync(new URL('./projection-cusps.json',import.meta.url))).candidates;
const offsets=[.0001,.0002,.0004,.0008,.01,.02,.04,.08,.16,.32,.64];
const cross=(a,b)=>a.x*b.y-a.y*b.x;
function jet(t,theta){
  const r=1+.38*Math.cos(3*t),r1=-1.14*Math.sin(3*t),r2=-3.42*Math.cos(3*t),r3=10.26*Math.sin(3*t);
  const a=2*t+Math.PI/4,c=Math.cos(a),s=Math.sin(a),ct=Math.cos(theta),st=Math.sin(theta);
  const u=r*s,u1=r1*s+2*r*c,u2=(r2-4*r)*s+4*r1*c,u3=(r3-12*r1)*s+(6*r2-8*r)*c;
  const z=.38*Math.sin(3*t),z1=1.14*Math.cos(3*t),z2=-3.42*Math.sin(3*t),z3=-10.26*Math.cos(3*t);
  return {p:{x:r*c,y:u*ct-z*st},d:{x:r1*c-2*r*s,y:u1*ct-z1*st},
    dd:{x:(r2-4*r)*c-4*r1*s,y:u2*ct-z2*st},
    ddd:{x:(r3-12*r1)*c+(8*r-6*r2)*s,y:u3*ct-z3*st},
    dtheta:{x:0,y:-u1*st-z1*ct}};
}
function crossing(t,theta,halfSpan){
  let a=t-halfSpan,b=t+halfSpan;
  for(let i=0;i<30;i++){
    const p=jet(a,theta),q=jet(b,theta),f={x:p.p.x-q.p.x,y:p.p.y-q.p.y};
    if(Math.hypot(f.x,f.y)<2e-14&&Math.abs(a-b)>1e-5)return {a,b,residual:Math.hypot(f.x,f.y)};
    const determinant=cross(p.d,q.d);
    if(Math.abs(determinant)<1e-18)throw Error('Singular local root');
    const da=cross(f,q.d)/determinant,db=cross(f,p.d)/determinant;
    a-=da;b-=db;
  }
  throw Error('Local root did not converge');
}
function polygon(t1,t2,theta,n){
  const origin=jet((t1+t2)/2,theta).p;
  return Array.from({length:n+1},(_,i)=>{const p=jet(t1+(t2-t1)*i/n,theta).p;return {x:p.x-origin.x,y:p.y-origin.y};});
}
const area=points=>Math.abs(points.reduce((sum,p,i)=>sum+cross(p,points[(i+1)%points.length]),0))/2;
function slope(rows,key){
  const x=rows.map(r=>Math.log(r.offsetDegrees)),y=rows.map(r=>Math.log(r[key]));
  const mx=x.reduce((a,b)=>a+b)/x.length,my=y.reduce((a,b)=>a+b)/y.length;
  return x.reduce((sum,v,i)=>sum+(v-mx)*(y[i]-my),0)/x.reduce((sum,v)=>sum+(v-mx)**2,0);
}
const records=cusps.map((cusp,index)=>{
  const theta=cusp.tiltDegrees*Math.PI/180,j=jet(cusp.parameter,theta);
  const coefficient=-6*cross(j.dd,j.dtheta)/cross(j.dd,j.ddd),side=Math.sign(coefficient);
  // At leading order, in the transverse frame:
  // P(s) = A*s^2/2 + B*(s^3-d^2*s)/6; d^2 = coefficient*epsilon.
  // 1/2 integral cross(P,P') ds, from -d to d, is 2*cross(A,B)*d^5/45.
  const areaCoefficient=2*Math.abs(cross(j.dd,j.ddd))/45;
  const rows=offsets.map(offsetDegrees=>{
    const epsilon=side*offsetDegrees*Math.PI/180,angle=theta+epsilon;
    const root=crossing(cusp.parameter,angle,Math.sqrt(coefficient*epsilon));
    const points=polygon(root.a,root.b,angle,4096),loopArea=area(points),coarseArea=area(polygon(root.a,root.b,angle,2048));
    const leadingArea=areaCoefficient*(coefficient*epsilon)**2.5;
    return {offsetDegrees,tiltDegrees:angle*180/Math.PI,...root,parameterSpan:Math.abs(root.b-root.a),loopArea,
      leadingArea,measuredToLeadingArea:loopArea/leadingArea,
      relativeAreaSamplingDifference:Math.abs(loopArea-coarseArea)/loopArea};
  });
  return {index:index+1,cusp,loopSide:side,halfSpanSquaredPerRadian:coefficient,areaCoefficient,
    displayedOffsetFit:{offsetDegrees:[.01,.08],spanExponent:slope(rows.slice(4,8),'parameterSpan'),areaExponent:slope(rows.slice(4,8),'loopArea')},
    nearCuspFit:{offsetDegrees:[.0001,.0008],spanExponent:slope(rows.slice(0,4),'parameterSpan'),areaExponent:slope(rows.slice(0,4),'loopArea')},rows};
});
const report={title:'Growing a loop',records,
  leadingModel:{expansion:'P(s)=A*s^2/2+B*(s^3-d^2*s)/6 in a locally shifted frame',halfSpanSquared:'d^2=-6*det(A,C)*epsilon/det(A,B)',area:'abs(2*det(A,B)*d^5/45)',definitions:'A=P_tt, B=P_ttt, C=P_t_theta at the projected tangent zero; epsilon is signed tilt change in radians.',scope:'Leading local expansion only, with higher-order terms omitted. The exact curve supplies the measured roots and areas.'},
  scope:'Numerical local roots and polygon-area estimates. Fits and leading-model ratios support local scaling; they are not a proof or a complete crossing classification.'};
writeFileSync(new URL('./loop-growth.json',import.meta.url),JSON.stringify(report,null,2)+'\n');
const ink='#334d49',paper='#f3efdf',colors=['#ad6048','#638477','#9c8653'];
const svg=[`<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="950" viewBox="0 0 1180 950"><rect width="1180" height="950" fill="${paper}"/><g font-family="Georgia, serif" fill="${ink}">`,
  '<text x="65" y="72" font-size="35">Growing a loop</text><text x="65" y="106" font-size="15">Tiny changes of view, measured at the edge of a crossing.</text>'];
for(const record of records){
  const top=174+(record.index-1)*230,selected=[.04,.16,.64].map(offset=>record.rows.find(row=>row.offsetDegrees===offset));
  const paths=selected.map(row=>polygon(row.a,row.b,row.tiltDegrees*Math.PI/180,500));
  const all=paths.flat(),xx=all.reduce((s,p)=>s+p.x*p.x,0),yy=all.reduce((s,p)=>s+p.y*p.y,0),xy=all.reduce((s,p)=>s+p.x*p.y,0),angle=.5*Math.atan2(2*xy,xx-yy);
  const rotated=paths.map(list=>list.map(p=>({x:p.x*Math.cos(angle)+p.y*Math.sin(angle),y:-p.x*Math.sin(angle)+p.y*Math.cos(angle)})));
  const points=rotated.flat(),spanX=Math.max(...points.map(p=>Math.abs(p.x))),spanY=Math.max(...points.map(p=>Math.abs(p.y)));
  const sx=110/spanX,sy=61/spanY;
  svg.push(`<text x="65" y="${top}" font-size="18">${['I','II','III'][record.index-1]}</text>`,
    `<text x="65" y="${top+26}" font-size="12">area ${record.displayedOffsetFit.areaExponent.toFixed(3)} / ${record.nearCuspFit.areaExponent.toFixed(3)}</text>`);
  for(const [i,list]of rotated.entries()){
    const cx=370+i*300,cy=top+59,path=list.map((p,k)=>`${k?'L':'M'}${(cx+p.x*sx).toFixed(3)},${(cy+p.y*sy).toFixed(3)}`).join('');
    svg.push(`<path d="${path}Z" fill="none" stroke="${colors[record.index-1]}" stroke-width="1.1"/>`,
      `<text x="${cx}" y="${top+146}" font-size="14" text-anchor="middle">${selected[i].offsetDegrees.toFixed(2)} degrees</text>`);
  }
}
svg.push('<path d="M65 873H1115" stroke="#334d49" stroke-opacity=".25" stroke-width=".8"/>',
 '<text x="65" y="904" font-size="12">Study 06 / affine enlargement per row / area fits: 0.01-0.08 degrees, then 0.0001-0.0008 degrees</text>',
 '</g></svg>');
writeFileSync(new URL('./loop-growth.svg',import.meta.url),svg.join('\n')+'\n');
const chart=[`<svg xmlns="http://www.w3.org/2000/svg" width="980" height="660" viewBox="0 0 980 660"><rect width="980" height="660" fill="${paper}"/><g font-family="Georgia, serif" fill="${ink}">`,
  '<text x="64" y="70" font-size="34">How close is close?</text>',
  '<text x="64" y="104" font-size="15">Measured loop area, divided by its leading local prediction.</text>'];
const chartX=offset=>110+(Math.log10(offset)+4)/4*780,chartY=ratio=>500-ratio*315;
for(const value of [0,.25,.5,.75,1])chart.push(`<path d="M110 ${chartY(value)}H890" stroke="${ink}" stroke-opacity=".12" stroke-width=".8"/>`,
  `<text x="92" y="${chartY(value)+5}" text-anchor="end" font-size="13">${value.toFixed(2)}</text>`);
for(const value of [.0001,.001,.01,.1,1])chart.push(`<text x="${chartX(value)}" y="530" text-anchor="middle" font-size="13">${value}</text>`);
chart.push('<text x="500" y="562" text-anchor="middle" font-size="14">view change in degrees / logarithmic spacing</text>');
for(const record of records){
  const path=record.rows.map((row,i)=>`${i?'L':'M'}${chartX(row.offsetDegrees).toFixed(3)},${chartY(row.measuredToLeadingArea).toFixed(3)}`).join('');
  chart.push(`<path d="${path}" fill="none" stroke="${colors[record.index-1]}" stroke-width="1.8"/>`);
  for(const row of record.rows)chart.push(`<circle cx="${chartX(row.offsetDegrees)}" cy="${chartY(row.measuredToLeadingArea)}" r="2.6" fill="${colors[record.index-1]}"/>`);
  chart.push(`<text x="${110+(record.index-1)*260}" y="145" font-size="15" fill="${colors[record.index-1]}">${['I','II','III'][record.index-1]} / coefficient ${record.halfSpanSquaredPerRadian.toFixed(3)}</text>`);
}
chart.push('<text x="64" y="615" font-size="12">Study 07 / exact-curve roots, sampled areas / approaching a local model is not a complete classification</text></g></svg>');
writeFileSync(new URL('./cusp-scaling.svg',import.meta.url),chart.join('\n')+'\n');
console.log(JSON.stringify(records.map(r=>({cusp:r.index,side:r.loopSide,displayedOffsetFit:r.displayedOffsetFit,nearCuspFit:r.nearCuspFit,maxAreaSamplingDifference:Math.max(...r.rows.map(v=>v.relativeAreaSamplingDifference))})),null,2));
