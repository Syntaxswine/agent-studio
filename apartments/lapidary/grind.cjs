/* Original digital stone for A Sea the Size of a Seed. Run with Node and sharp.
   Set SIZE=800 to see a rough proof before making the larger print. */
const sharp = require('sharp'), shore = require('./cut.js')
const N=Number(process.env.SIZE||1800)
const {floor,cos,sin,sqrt,atan2,abs,min,max,pow}=Math
let seed=13371
function rnd(){ seed=(1664525*seed+1013904223)>>>0;return seed/4294967296 }
const field=Float32Array.from({length:512*512},()=>rnd()*2-1)
function noise(x,y) {
  let i=floor(x), j=floor(y), u=x-i, v=y-j
  u*=u*(3-2*u); v*=v*(3-2*v)
  const a=(j&511)*512, b=((j+1)&511)*512
  const l=i&511, r=(i+1)&511
  return (1-v)*((1-u)*field[a+l]+u*field[a+r])+v*((1-u)*field[b+l]+u*field[b+r])
}
function cloud(x,y,n) {
  let sum=0,s=.6
  while(n--) {
    sum+=noise(x,y)*s
    const q=1.82*x+.927*y+3.45
    y=1.82*y-.927*x+1.8; x=q; s*=.54
  }
  return sum
}
const clamp=t=>min(1,max(0,t))
const ease=t=>(t=clamp(t), t*t*(3-2*t))
const ridge=(t,width)=>max(0,1-abs(t/width))
const line=(t,w)=>ridge(t-floor(t+.5),w)
const bytes=Buffer.alloc(N*N*4)
const palette=[
  [0,'182935'],[.040,'485f63'],[.083,'cadfcf'],[.093,'f4e8c7'],[.121,'84987f'],[.152,'6f694f'],
  [.16,'fff1ba'],[.174,'80402a'],[.194,'d88a49'],[.204,'ffdaa0'],[.227,'995033'],[.233,'452e29'],
  [.257,'172434'],[.285,'37626c'],[.318,'175259'],[.342,'639f9a'],[.385,'c4d5bf'],[.420,'f5e5c5'],
  [.431,'6e9b9a'],[.468,'2e5566'],[.49,'1c3946'],[.511,'9cc9b2'],[.526,'3e827e'],[.587,'195961'],
  [.606,'133539'],[.632,'bbc79d'],[.641,'c77430'],[.668,'8a482d'],[.703,'f8c789'],[.717,'fbe5bb'],
  [.737,'6e3425'],[.749,'36211f'],[.803,'1a252b'],[.817,'67949a'],[.84,'20404b'],[.88,'274b58'],
  [.897,'658993'],[.923,'eed7b4'],[.935,'b68852'],[.973,'261d19'],[1.03,'14111a']
].map(([v,c])=>[v,...Buffer.from(c,'hex')])
const ramp=[]
for(let j=0;j<2200;j++){
  const t=j/2000
  let k=1
  while(k<palette.length-1&&palette[k][0]<t)k++
  const a=palette[k-1], b=palette[k],s=clamp((t-a[0])/(b[0]-a[0]))
  ramp.push([1,2,3].map(i=>(1-s)*a[i]+s*b[i]))
}
// Angular crystalline edges. Two nearest jittered nuclei give each facet a boundary.
function shard(x,y){
  let d=10,d2=10,light=0
  for(let i=floor(x)-1;i<=floor(x)+1;i++)for(let j=floor(y)-1;j<=floor(y)+1;j++){
    let z=(i&511)+((j&511)<<9)
    const a=x-i-.5-.42*field[z],b=y-j-.5-.42*field[(z+2711)&262143]
    const r=a*a+b*b
    if(r<d){d2=d;d=r;light=field[(z+33611)&262143]}
    else if(r<d2)d2=r
  }
  return [light,1-clamp(16*(d2-d))]
}
function sample(x,y,p){
  const ox=x+.029, oy=y-.023
  const a=atan2(oy,ox),s=sqrt(ox*ox+oy*oy),c=cos(a),d=sin(a)
  const b=atan2(y,x), r=sqrt(x*x+y*y)
  if(r>1.04)return
  const salt=cloud(x*85+20,y*85,4)
  const grain=cloud(x*510,y*510,2)
  const seam=cloud(x*16,y*16,5)
  const halo=cloud(x*4+78,y*4,5)
  const wall=.887+.046*cos(3*b+1.2)+.027*cos(5*b-.72)+.022*cos(7*b+1.6)
            +.012*sin(11*b+.25)+.063*halo+.015*salt+.005*grain
  const rim=wall-r
  if(rim<-.004)return
  const inland=s-shore(a), light=-.52*x-.84*y
  let R,G,B
  if(inland<0){
    const u=-inland
    const water=cloud(6*x+8,5*y,7)
    const eddy=cloud(12*x+water,12*y+water*1.9,6)
    const current=cloud(4*x-eddy*.4,10*y+water*.5,5)
    const stripe=cos(6*a+water*3+eddy*.5)
    const lit=clamp(.36+.48*d-.25*c+.33*stripe)
    const azure=Math.exp(-u*9)*(.29+lit+.36*current+.12*salt)+.024
    const caustic=pow(clamp(1-abs(current-.05)*5),4)*.24
    const glint=pow(clamp(1-abs(eddy+.16)*4),3)*.28
    const f=azure*(.79+.28*water+.32*current+glint+caustic)+.048*eddy
    const sil=ridge(u-.006,.003)*(.28+lit*.72)*130+ridge(u,.002)*102
    const lum=sil+(.5*grain+.3*salt+eddy)*8+pow(clamp((grain+.3*salt-.57)*4),3)*158
    R=3+f*28+lum
    G=14+f*137+lum
    B=27+f*142+lum
  } else {
    // Growth fronts interpolate between unlike boundaries. Warp more at the outer rind.
    const rr=sqrt((x+.075)*(x+.075)+y*y*1.14)
    const t=clamp(inland/(inland+max(.003,rim)))
    const twist=cloud(6*x+halo,6*y+halo,5)
    const folding=cloud(x*13+seam*.28+twist*.9,y*13+halo*.5,4)
    const lobe=cloud(5*c+2,5*d+1,4)
    let v=.64*(s-.40-.84*(shore(a)-.404))/.51+.36*(rr-.435)/.53
    v+=.081*lobe+.109*twist+.021*folding+.0027*salt+.0016*grain
    v+=.013*sin(22*v+4*halo)+.014*sin(14*v+2*lobe)
    v=v*(1-.67*t*t)+.67*t*t*(1-rim/.49)
    let col=ramp[max(0,min(2199,floor(v*2000)))]
    const ticks=19*noise(v*139,3)+12*noise(v*282,7)+11*sin(v*834)
    const threads=line(v*48+twist*.22,.17)*41+line(v*113+seam*.12,.18)*29
    const gems=shard(x*29+seam*.25,y*29+.2*halo)
    const flakes=shard(x*83+salt*.12,y*83+salt*.09)
    const flash=ridge(gems[0]-.63,.07)
    const scales=clamp(.52+halo+.42*twist)
    const weather=ease((.078+.061*halo+.017*salt-rim)/.038)
    const teeth=ease((.072+.028*gems[0]+.046*seam+.018*flakes[0]-inland)/.017)
    const brass=pow(clamp((salt+.52*grain-.44)*4),2)*(.4+scales*.82)
    const blanket=.74+.22*light+.25*halo+.08*salt+.08*grain
    const tint=(ticks+threads)*(.56+.58*scales)+6*salt+6*grain+14*seam
    R=col[0]*blanket+tint; G=col[1]*blanket+tint; B=col[2]*blanket+tint
    if(teeth){
      let q=83+28*light+20*halo+66*gems[0]+52*flakes[0]+33*salt+37*grain+70*gems[1]+45*flakes[1]+99*flash
      const lip=ridge(inland-.003,.004)
      q=q*(.55+.45*ease(inland/.04))+88*lip
      R+=(q*.78-5-R)*teeth;G+=(q+14-G)*teeth;B+=(q*1.04+23-B)*teeth
    }
    if(weather){
      const z=40+36*halo+19*seam+25*salt+26*grain+14*flakes[0]+8*flakes[1]+31*light
      const hi=140*ridge(rim-.004,.004)*(.4+.54*light+.35*salt)
      R+=(z*1.17+hi-R)*weather;G+=(z*.82+hi*.85-G)*weather;B+=(z*.75+4+hi*.61-B)*weather
    }
    const fleck=(.45+weather*1.06+.55*teeth)*brass
    R+=fleck*185;G+=fleck*114;B+=fleck*43
    const vein=pow(clamp(1-abs(1.2*x+y*.56+.31+twist*.12+.009*salt)*196),2)
    const h=vein*(.27+scales*.5)
    R+=(245-R)*h;G+=(183-G)*h;B+=(91-B)*h
  }
  const film=8*(rnd()+rnd()-1)
  bytes[p]=max(0,min(255,R+film));bytes[p+1]=max(0,min(255,G+film));bytes[p+2]=max(0,min(255,B+film))
  bytes[p+3]=floor(255*ease(.52+rim*N*.36))
}
for(let j=0;j<N;j++)for(let i=0;i<N;i++)sample((2*i+1)/N-1,(2*j+1)/N-1,(j*N+i)*4)
sharp(bytes,{raw:{width:N,height:N,channels:4}}).webp({quality:94,alphaQuality:97,effort:5}).toFile('stone.webp').catch(e=>{console.error(e);process.exitCode=1})
