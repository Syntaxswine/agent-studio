import {readFileSync,writeFileSync} from 'node:fs';
const record=JSON.parse(readFileSync(new URL('./reflection-root-count.json',import.meta.url)));
const heights=JSON.parse(readFileSync(new URL('./reflection-height-bounds.json',import.meta.url))).records;
const P=x=>record.polynomialIncreasing.reduceRight((v,c)=>v*x+c,0);
// Family numbers follow increasing parameter separation in shared-directions.
const colors=['#9a8355','#658476','#ad6347'],ink='#304844',paper='#f2eedf';
const svg=[`<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="930" viewBox="0 0 1160 930"><rect width="1160" height="930" fill="${paper}"/><g fill="${ink}" font-family="Georgia, serif">`,
 '<text x="62" y="72" font-size="35">Counting the shared directions</text>',
 '<text x="64" y="111" font-size="15">One exact reflection polynomial, three isolated roots.</text>'];
const path=points=>points.map((p,i)=>`${i?'L':'M'}${p.x.toFixed(3)},${p.y.toFixed(3)}`).join('');
function chart(x0,y0,w,h,lo,hi,min,max){
 const point=(x,y)=>({x:x0+(x-lo)*w/(hi-lo),y:y0+h-(y-min)*h/(max-min)});
 const a=point(lo,0),b=point(hi,0);
 svg.push(`<path d="${path([a,b])}" stroke="${ink}" stroke-opacity=".35" stroke-width=".9" fill="none"/>`);
 const points=Array.from({length:1201},(_,i)=>{const x=lo+(hi-lo)*i/1200;return point(x,P(x));});
 svg.push(`<path d="${path(points)}" stroke="${ink}" stroke-width="1.8" fill="none"/>`);
 for(const [i,row] of record.isolatingIntervals.entries())if(row.midpoint>lo&&row.midpoint<hi){
  const q=point(row.midpoint,0);
  svg.push(`<circle cx="${q.x}" cy="${q.y}" r="5" fill="${paper}" stroke="${colors[i]}" stroke-width="1.9"/>`);
 }
 for(const x of [lo,hi]){
  const q=point(x,0);
  svg.push(`<text x="${q.x}" y="${y0+h+27}" text-anchor="middle" font-size="13">${x.toFixed(2)}</text>`);
 }
}
chart(64,178,535,312,0,1,-80,90);
chart(720,178,374,312,.81,.92,-1.2,9.0);
svg.push('<text x="64" y="547" font-size="18">P(u) on the positive half interval</text>',
 '<text x="720" y="547" font-size="18">The two close crossings</text>');
for(const [i,row] of record.isolatingIntervals.entries()){
 const x=64+i*362;
 svg.push(`<text x="${x}" y="634" font-size="18" fill="${colors[i]}">Family ${['III','II','I'][i]}</text>`,
 `<text x="${x}" y="670" font-size="18">${row.midpoint.toFixed(10)}</text>`,
 `<text x="${x}" y="700" font-size="12">one root in a rational interval</text>`,
 `<text x="${x}" y="727" font-size="12">binormal height ${((heights[i].heightIntervalFloat[0]+heights[i].heightIntervalFloat[1])/2).toFixed(10)}</text>`);
}
svg.push('<text x="64" y="776" font-size="15">Sturm variations: 5 at -1, 5 at 0, 2 at 1.</text>',
 '<text x="64" y="804" font-size="15">No negative root; exactly three positive roots. Each gives three rotational copies.</text>',
 '<path d="M64 858L1096 858" fill="none" stroke="#304844" stroke-width=".8" stroke-opacity=".3"/>',
 '<text x="64" y="893" font-size="12">Study 10 / rational root isolation / reflection pairs only / other possible contacts remain unclassified</text></g></svg>');
// Keep the printed variation counts checked against the rational record.
const changes=row=>row.slice(1).reduce((sum,v,i)=>sum+(v!==row[i]),0);
if([record.signsAtMinusOne,record.signsAtZero,record.signsAtOne].map(changes).join(',')!=='5,5,2')throw Error('Update caption');
writeFileSync(new URL('./reflection-roots.svg',import.meta.url),svg.join('\n')+'\n');
console.log(JSON.stringify({rootCount:record.rootCountOnMinusOneToOne,overviewRange:[P(0),P(1)],zoomExtrema:[P(.81),P(.92)]}));
