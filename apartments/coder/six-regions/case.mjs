// Original single-case certificate and drawing. Node built-ins only.
import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {resolve} from 'node:path';
import {factorWave} from '../quiet-plates/factors.mjs';
const poly=terms=>new Map(terms.map(([c,x=0,y=0])=>[`${x},${y}`,c]).filter(([,c])=>c));
const terms=p=>[...p].map(([k,c])=>[c,...k.split(',').map(Number)]);
function add(a,b,scale=1){const out=new Map(a);for(const [k,c] of b){const v=(out.get(k)||0)+scale*c;assert.ok(Number.isSafeInteger(v));if(v)out.set(k,v);else out.delete(k);}return out;}
function mul(a,b){let out=new Map();for(const [ca,xa,ya] of terms(a))for(const [cb,xb,yb] of terms(b))out=add(out,poly([[ca*cb,xa+xb,ya+yb]]));return out;}
const scale=(p,n)=>mul(p,poly([[n]])),square=p=>mul(p,p);
const dx=p=>poly(terms(p).filter(([,x])=>x).map(([c,x,y])=>[c*x,x-1,y]));
const dy=p=>poly(terms(p).filter(([,,y])=>y).map(([c,x,y])=>[c*y,x,y-1]));
function collapse(p,substitution){let out=new Map();for(const [c,x,y] of terms(p)){const [v,power]=substitution(c,x,y);out=add(out,poly([[v,power]]));}return out;}
const evaluate=(p,x,y=0)=>terms(p).reduce((s,[c,i,j])=>s+c*x**i*y**j,0);
export function study(){
  const checks=[];const identity=(name,a,b)=>{assert.equal(add(a,b,-1).size,0,name);checks.push(name);};
  const R=poly([[-3],[4,2],[4,0,2],[-2,1,1],[-8,2,2]]),line=poly([[1,1],[-1,0,1]]);
  const t2x=poly([[2,2],[-1]]),t3x=poly([[4,3],[-3,1]]),t2y=poly([[2,0,2],[-1]]),t3y=poly([[4,0,3],[-3,0,1]]);
  identity('Original Chebyshev product equals (X-Y)R',add(mul(t2x,t3y),mul(t3x,t2y),-1),mul(line,R));
  const recovered=factorWave(2,3);assert.equal(recovered.scale,1);assert.deepEqual(recovered.factors,['X-Y']);
  let recoveredR=new Map();recovered.matrix.forEach((row,x)=>row.forEach((c,y)=>{recoveredR=add(recoveredR,poly([[c,x,y]]));}));
  identity('Independent factor helper returns this exact R',recoveredR,R);
  const A=poly([[4],[-8,2]]),D=poly([[32,4],[-39,2],[12]]);
  identity('R_y squared minus discriminant equals 4AR',add(square(dy(R)),scale(D,4),-1),scale(mul(A,R),4));
  identity('128D is a square plus 15',scale(D,128),add(square(poly([[64,2],[-39]])),poly([[15]])));
  const diagonal=collapse(R,(c,x,y)=>[c,x+y]);
  identity('-8R(t,t) is a square plus 15',scale(diagonal,-8),add(square(poly([[8,2],[-3]])),poly([[15]])));
  const edges={top:collapse(R,(c,x)=>[c,x]),bottom:collapse(R,(c,x,y)=>[c*(-1)**y,x]),left:collapse(R,(c,x,y)=>[c*(-1)**x,y]),right:collapse(R,(c,_x,y)=>[c,y])};
  for(const [edge,q] of Object.entries(edges))identity(edge+' boundary derivative squared is 20 at roots',add(square(dx(q)),poly([[20]]),-1),scale(q,-16));
  const rt=Math.sqrt(5),a=(-1-rt)/4,b=(-1+rt)/4,c=(1-rt)/4,d=(1+rt)/4;
  const discriminant=x=>32*x**4-39*x*x+12;
  const arcA=x=>{const aa=4-8*x*x,bb=-2*x;return (-bb-Math.sqrt(4*discriminant(x)))/(2*aa);};
  const arcB=x=>{const bb=-2*x,cc=4*x*x-3;return -2*cc/(bb+Math.sqrt(4*discriminant(x)));};
  const sample=(lo,hi,f)=>Array.from({length:513},(_,i)=>{const x=lo+(hi-lo)*i/512;return {x,y:f(x)};});
  const arcs=[sample(-1,a,arcA),sample(-1,b,arcB),sample(-b,1,x=>-arcB(-x)),sample(-a,1,x=>-arcA(-x))];
  let residual=0;for(const arc of arcs)for(const p of arc){assert.ok(Math.abs(p.x)<=1+1e-12&&Math.abs(p.y)<=1+1e-12);residual=Math.max(residual,Math.abs(evaluate(R,p.x,p.y)));}
  assert.ok(residual<1e-12);
  let trigError=0;for(let i=0;i<=24;i++)for(let j=0;j<=24;j++){const x=i/24,y=j/24,X=Math.cos(Math.PI*x),Y=Math.cos(Math.PI*y),original=Math.cos(2*Math.PI*x)*Math.cos(3*Math.PI*y)-Math.cos(3*Math.PI*x)*Math.cos(2*Math.PI*y);trigError=Math.max(trigError,Math.abs(original-(X-Y)*evaluate(R,X,Y)));}
  assert.ok(trigError<1e-12);
  const [outer,inner]=arcs;
  const upper=[
    [{x:-1,y:1},...outer],
    [inner[0],outer[0],...outer.slice(1),...inner.toReversed()],
    [{x:-1,y:-1},...inner,{x:1,y:1}]
  ];
  const regions=[...upper,...upper.map(points=>points.map(p=>({x:-p.x,y:-p.y})))];
  const signs=[1,-1,1,-1,1,-1],labels=[{x:-.94,y:.94},{x:-.5,y:.94},{x:-.15,y:.3},{x:.94,y:-.94},{x:.5,y:-.94},{x:.15,y:-.3}];
  labels.forEach((p,i)=>assert.equal(Math.sign((p.x-p.y)*evaluate(R,p.x,p.y)),signs[i]));
  const drawing={width:900,height:610,background:'#071b23',polygons:[],lines:[],text:[]};
  const text=(x,y,size,value,color='#9ab8b1')=>drawing.text.push({x,y,size,value,color});
  text(54,56,32,'Six regions, a small certificate','#ecdbb1');
  text(54,87,16,'One cosine pair: (2,3). Exact factors and transverse boundary crossings.');
  for(const [panel,ox] of [[0,54],[1,504]]){
    const map=p=>panel?{x:ox+340*Math.acos(Math.max(-1,Math.min(1,p.x)))/Math.PI,y:140+340*Math.acos(Math.max(-1,Math.min(1,p.y)))/Math.PI}:{x:ox+170*(p.x+1),y:140+170*(1-p.y)};
    text(ox,120,18,panel?'Cosine square (x,y)':'Polynomial square (X,Y)','#c9dfbe');
    regions.forEach((points,i)=>drawing.polygons.push({points:points.map(map),fill:signs[i]>0?'#244d4f':'#123239'}));
    for(const arc of arcs)drawing.lines.push({points:arc.map(map),stroke:'#c9dfbe',width:1.5});
    drawing.lines.push({points:[{x:-1,y:-1},{x:1,y:1}].map(map),stroke:'#e5c991',width:1.8});
    drawing.lines.push({points:[{x:-1,y:1},{x:1,y:1},{x:1,y:-1},{x:-1,y:-1},{x:-1,y:1}].map(map),stroke:'#9ab8b1',width:1});
    labels.forEach((p,i)=>{const q=map(p);text(q.x-5,q.y+5,18,signs[i]>0?'+':'−','#ecdbb1');});
  }
  text(54,520,19,'Three positive regions. Three negative regions.','#ecdbb1');
  text(54,551,15,'Gold: X=Y. Green: R=0. The separation argument is written beside the drawing.');
  text(54,579,14,'This single case is settled here; the curves in the illustration remain floating-point samples.');
  const certificate={schemaVersion:1,mode:[2,3],kind:'Single-case algebraic certificate plus a written topological argument',checks,
    identities:{factor:'F=(X-Y)R',R:'4X²+4Y²−2XY−8X²Y²−3',discriminant:'D=32X⁴−39X²+12; 128D=(64X²−39)²+15',onCurve:'On R=0, R_y²=4D>0',diagonal:'−8R(t,t)=(8t²−3)²+15>0'},
    boundary:{topAndRightRoots:['(-1-sqrt(5))/4','(-1+sqrt(5))/4'],bottomAndLeftRoots:['(1-sqrt(5))/4','(1+sqrt(5))/4'],transverseCrossings:8,derivativeSquaredAtRoots:20},
    separationArgument:{remainderArcs:4,closedRemainderLoops:0,diagonalIntersections:0,additionalDiagonalArc:1,nodalDomains:6,positive:3,negative:3},
    floatingPointOnly:{curveSamples:4*513,maxPolynomialResidual:residual,trigSamples:625,maxTrigComparisonError:trigError},
    limits:['The finite code checks algebraic identities. The README supplies the compactness/separation argument.','Sampled paths are illustrations, not the topology certificate.','No general adjacent-mode or physical-plate theorem is claimed.']};
  return {certificate,drawing};
}
function svg(d){
  const points=list=>list.map((p,i)=>`${i?'L':'M'}${p.x.toFixed(3)},${p.y.toFixed(3)}`).join('');
  const escape=s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;');
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${d.width}" height="${d.height}" viewBox="0 0 ${d.width} ${d.height}"><rect width="100%" height="100%" fill="${d.background}"/>`+
    d.polygons.map(p=>`<path d="${points(p.points)}Z" fill="${p.fill}"/>`).join('')+
    d.lines.map(p=>`<path d="${points(p.points)}" fill="none" stroke="${p.stroke}" stroke-width="${p.width}"/>`).join('')+
    '<g font-family="Georgia,serif">'+d.text.map(t=>`<text x="${t.x}" y="${t.y}" fill="${t.color}" font-size="${t.size}">${escape(t.value)}</text>`).join('')+'</g></svg>\n';
}
if(process.argv[1]&&resolve(process.argv[1])===fileURLToPath(import.meta.url)){
  const {certificate,drawing}=study();
  if(process.argv.includes('--drawing-json'))process.stdout.write(JSON.stringify(drawing));
  else {writeFileSync(new URL('./certificate.json',import.meta.url),JSON.stringify(certificate,null,2)+'\n');writeFileSync(new URL('./six-regions.svg',import.meta.url),svg(drawing));console.log(JSON.stringify({exactIdentityChecks:certificate.checks.length,...certificate.floatingPointOnly,nodalDomainsByWrittenArgument:6},null,2));}
}
