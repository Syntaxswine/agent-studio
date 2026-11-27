import {readFileSync,writeFileSync} from 'node:fs';
const certificates=JSON.parse(readFileSync(new URL('./reflection-height-bounds.json',import.meta.url))).records;
const pairs=JSON.parse(readFileSync(new URL('./symmetry-pairs.json',import.meta.url))).records;
const palette=['#9a8355','#658476','#ad6347'],paper='#f2eedf',ink='#304844',tilt=.55,R=247;
const project=p=>({x:420+R*p[0],y:411-R*(p[1]*Math.sin(tilt)+p[2]*Math.cos(tilt)),depth:-p[1]*Math.cos(tilt)+p[2]*Math.sin(tilt)});
const path=points=>points.map((p,i)=>`${i?'L':'M'}${p.x.toFixed(3)},${p.y.toFixed(3)}`).join('');
const svg=[`<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="900" viewBox="0 0 1180 900"><rect width="1180" height="900" fill="${paper}"/><g font-family="Georgia, serif" fill="${ink}">`,
'<text x="62" y="73" font-size="36">Three latitudes</text>',
'<text x="64" y="112" font-size="15">Nine shared unit directions live on three separately certified circles.</text>',
`<circle cx="420" cy="411" r="${R}" fill="none" stroke="${ink}" stroke-width="1.1" stroke-opacity=".3"/>`];
const results=[];
for(const [index,row] of certificates.entries()){
 const h=(row.heightIntervalFloat[0]+row.heightIntervalFloat[1])/2,r=Math.sqrt(1-h*h),color=palette[index];
 for(const front of [false,true]){
  let run=[];
  const flush=()=>{if(run.length>1)svg.push(`<path d="${path(run)}" fill="none" stroke="${color}" stroke-width="1.7" stroke-opacity="${front?'.9':'.2'}"/>`);run=[];};
  for(let i=0;i<=1200;i++){
   const a=i*2*Math.PI/1200,q=project([r*Math.cos(a),r*Math.sin(a),h]);
   if((q.depth>=0)===front)run.push(q);else flush();
  }
  flush();
 }
 const members=pairs.filter(p=>Math.abs(p.unitBinormal[2]-h)<1e-8);
 if(members.length!==3)throw Error('Expected three rotational copies per certified height');
 for(const pair of members){const q=project(pair.unitBinormal);svg.push(`<circle cx="${q.x}" cy="${q.y}" r="5" fill="${q.depth>=0?color:paper}" stroke="${color}" stroke-width="1.6"/>`);}
 const y=282+(2-index)*137;
 svg.push(`<text x="780" y="${y}" font-size="20" fill="${color}">Family ${['III','II','I'][index]}</text>`,
 `<text x="780" y="${y+34}" font-size="16">height ${h.toFixed(10)}</text>`,
 `<text x="780" y="${y+61}" font-size="12">interval width ${row.width.toExponential(2)}</text>`);
 results.push({family:['III','II','I'][index],height:h,certifiedWidth:row.width,members:members.length});
}
svg.push('<text x="64" y="756" font-size="15">Filled points face us; outlined points lie on the far side of the unit sphere.</text>',
'<text x="64" y="785" font-size="15">Each point is reached at two curve parameters. The certificate distinguishes their heights.</text>',
'<path d="M64 840L1116 840" fill="none" stroke="#304844" stroke-width=".8" stroke-opacity=".3"/>',
'<text x="64" y="872" font-size="12">Study 11 / orthographic sphere view / reflection-family construction / other contacts remain unclassified</text></g></svg>');
writeFileSync(new URL('./three-latitudes.svg',import.meta.url),svg.join('\n')+'\n');
writeFileSync(new URL('./three-latitudes.json',import.meta.url),JSON.stringify({cameraElevationRadians:tilt,cameraFrom:[0,-Math.cos(tilt),Math.sin(tilt)],families:results,scope:'Projection of three certified-height circles and nine constructed reflection-pair directions; no classification of arbitrary binormal coincidences.'},null,2)+'\n');
console.log(JSON.stringify({families:results.length,directions:results.reduce((s,x)=>s+x.members,0)}));
