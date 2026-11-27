import {readFileSync,writeFileSync} from 'node:fs';
const source = JSON.parse(readFileSync(new URL('./sampling-4093-local.json',import.meta.url)));
function point(t,camera) {
  const yaw=camera.yaw*Math.PI/180, tilt=camera.tilt*Math.PI/180;
  const r=1+.38*Math.cos(3*t), dr=-3*.38*Math.sin(3*t), a=2*t+yaw;
  return {x:r*Math.cos(a), y:r*Math.sin(a)*Math.cos(tilt)-.38*Math.sin(3*t)*Math.sin(tilt),
    dx:dr*Math.cos(a)-2*r*Math.sin(a),
    dy:(dr*Math.sin(a)+2*r*Math.cos(a))*Math.cos(tilt)-3*.38*Math.cos(3*t)*Math.sin(tilt)};
}
function refine(pair,camera) {
  let [a,b]=pair;
  for(let iteration=0;iteration<20;iteration++) {
    const p=point(a,camera),q=point(b,camera),fx=p.x-q.x,fy=p.y-q.y;
    const residual=Math.hypot(fx,fy);
    if(residual<1e-12) return Math.abs(Math.atan2(Math.sin(a-b),Math.cos(a-b)))>1e-5 ? {a,b,residual,iterations:iteration}:null;
    const a11=p.dx,a12=-q.dx,a21=p.dy,a22=-q.dy,det=a11*a22-a12*a21;
    if(Math.abs(det)<1e-18) return null;
    const da=(fx*a22-a12*fy)/det,db=(a11*fy-fx*a21)/det;
    if(Math.abs(da)>.1 || Math.abs(db)>.1) return null;
    a-=da;b-=db;
  }
  return null;
}
const cuspParameters=JSON.parse(readFileSync(new URL('./projection-cusps.json',import.meta.url))).candidates.map(root=>root.parameter);
const records=source.records.map(camera=>{
  const roots=camera.crossingParameters.map(pair=>refine(pair,camera)).filter(Boolean);
  const distance=(a,b)=>Math.abs(Math.atan2(Math.sin(a-b),Math.cos(a-b)));
  const localRoots=roots.filter(root=>cuspParameters.some(t=>distance(root.a,t)<.6 && distance(root.b,t)<.6));
  return {yaw:camera.yaw,tilt:camera.tilt,polygonCrossings:camera.sampledCrossings,refinedRootCount:roots.length,maxResidual:Math.max(0,...roots.map(root=>root.residual)),localRoots};
});
const result={records,scope:'Newton refinement of roots already located in a sampled polygon. This confirms these roots, not completeness or knot type.'};
writeFileSync(new URL('./refined-intersections.json',import.meta.url),JSON.stringify(result,null,2)+'\n');
console.log(JSON.stringify(result,null,2));
