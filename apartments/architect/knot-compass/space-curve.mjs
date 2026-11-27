// Shared analytic curve for the independent drawing studies; illustration units.
export const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
export const dot=(a,b)=>a.reduce((sum,v,i)=>sum+v*b[i],0);
export const unit=a=>{const length=Math.hypot(...a);if(length<1e-14)throw Error('Undefined drawing frame');return a.map(v=>v/length);};
export function jet(t,yaw=Math.PI/4){
  const a=2*t+yaw,c=Math.cos(a),s=Math.sin(a),r=1+.38*Math.cos(3*t);
  const r1=-1.14*Math.sin(3*t),r2=-3.42*Math.cos(3*t),r3=10.26*Math.sin(3*t);
  const position=[r*c,r*s,.38*Math.sin(3*t)];
  const d=[r1*c-2*r*s,r1*s+2*r*c,1.14*Math.cos(3*t)];
  const dd=[(r2-4*r)*c-4*r1*s,(r2-4*r)*s+4*r1*c,-3.42*Math.sin(3*t)];
  const ddd=[(r3-12*r1)*c+(8*r-6*r2)*s,(r3-12*r1)*s+(6*r2-8*r)*c,-10.26*Math.cos(3*t)];
  const normal=cross(d,dd),numerator=dot(d,cross(dd,ddd));
  const length=Math.hypot(...normal),binormal=unit(normal),normalDerivative=cross(d,ddd);
  const along=dot(binormal,normalDerivative);
  const binormalDerivative=normalDerivative.map((v,i)=>(v-binormal[i]*along)/length);
  return {position,d,dd,ddd,numerator,torsion:numerator/dot(normal,normal),binormal,binormalDerivative};
}
