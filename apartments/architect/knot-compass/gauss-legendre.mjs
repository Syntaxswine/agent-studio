function legendre(n,x){let a=1,b=x;for(let k=2;k<=n;k++){const c=((2*k-1)*x*b-(k-1)*a)/k;a=b;b=c;}return {p:b,dp:n*(x*b-a)/(x*x-1)};}
export function gaussLegendreRule(n){
 const rows=[];
 for(let i=0;i<n;i++){
  let x=Math.cos(Math.PI*(i+.75)/(n+.5));
  for(let j=0;j<40;j++){const {p,dp}=legendre(n,x),next=x-p/dp;if(Math.abs(next-x)<2e-16){x=next;break;}x=next;}
  const {p,dp}=legendre(n,x),w=2/((1-x*x)*dp*dp);
  if(!(x>-1&&x<1&&w>0&&Math.abs(p)<1e-10))throw Error('Invalid quadrature node');
  rows.push({x,w,residual:Math.abs(p)});
 }
 rows.sort((a,b)=>a.x-b.x);
 for(let i=1;i<rows.length;i++)if(rows[i].x-rows[i-1].x<1e-12)throw Error('Duplicate quadrature root');
 const moment0=rows.reduce((s,r)=>s+r.w,0),moment2=rows.reduce((s,r)=>s+r.w*r.x*r.x,0);
 if(Math.abs(moment0-2)>1e-12||Math.abs(moment2-2/3)>1e-12)throw Error('Quadrature moments disagree');
 return {rows,moment0,moment2};
}
