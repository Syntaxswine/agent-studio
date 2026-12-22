/* A Sea the Size of a Seed, Islet • 2026 */
'use strict'
;(()=>{
const $=s=>document.querySelector(s)
const {cos,sin,PI,hypot,abs,round,atan2,min,max}=Math
const quarter=PI/2, pages=[...$('#pages').children], verses=[...$('#poem').children]
const turn=$('#turn'), stone=$('img'), paper=$('canvas'), g=paper.getContext('2d')
const reduced=matchMedia('(prefers-reduced-motion: reduce)')
const wrap=n=>((n%4)+4)%4
const requested=pages.findIndex(e=>e.innerText===location.hash.slice(1).toUpperCase())
let page=max(0,requested), goal=page*quarter, angle=goal, spin=0, hand=null, last=0, frame=0
const dots=Array.from({length:128},(_,i)=>i*Math.PI/64)
$('#ticks').innerHTML=dots.filter((a,i)=>i%32).map(a=>{
  const big=abs(sin(8*a))<1e-4
  return '<path transform="rotate('+(a*180/PI)+')" opacity="'+(big ? .85 : .48)+'" d="M0 -507v'+(big?'13':'5')+'"/>'
}).join('')

// The liquid is at rest in the rotating frame. Integrate buoyancy and drag
// there, then project a circular bubble back inside the supporting lines.
const radius=.065
const outline=dots.map(t=>[shoreline(t)*cos(t),shoreline(t)*sin(t)])
const limits=outline.map(([x,y],i)=>{
  const [v,w]=outline[(i+1)%outline.length]
  const a=w-y,b=x-v,L=hypot(a,b)
  return [a/L,b/L,(a*x+b*y)/L-radius-.003]
})
let x=0,y=0,vx=0,vy=0
function float(dt){
  const drag=Math.exp(-dt*3.4)
  vx=(vx-dt*3.15*sin(angle))*drag
  vy=(vy-dt*3.15*cos(angle))*drag
  x+=dt*vx;y+=dt*vy
  let contact=0
  for(let j=0;j<2;j++)for(const [a,b,c] of limits){
    const excess=x*a+y*b-c
    if(excess<=0)continue
    x-=excess*a;y-=excess*b
    const out=max(0,a*vx+b*vy)
    vx-=a*out;vy-=b*out;contact+=out
  }
  if(contact>.53)chink(contact)
}
function settle(){
  let height=-1
  for(let j=0;j<limits.length;j++){
    const [a,b,c]=limits[j], [u,v,w]=limits[(j+1)%limits.length]
    const det=a*v-b*u
    if(abs(det)<1e-7)continue
    const xx=(c*v-b*w)/det, yy=(a*w-c*u)/det
    const h=-xx*sin(angle)-yy*cos(angle)
    if(h>height&&limits.every(([l,m,r])=>xx*l+yy*m<r+1e-6)){
      x=xx;y=yy;height=h
    }
  }
  if(height===-1){
    x=y=0
    for(let j=0;j<460;j++)float(1/120)
  }
  vx=vy=0
}

// Etchings in the liquid stay upright, like a ship in a compass.
function path(s,fill=false){
  const p=new Path2D(s)
  if(fill)g.fill(p)
  else g.stroke(p)
}
function star(x,y,r){
  g.beginPath();g.moveTo(x-r,y);g.quadraticCurveTo(x,y-.32*r,x,y-r*1.55)
  g.quadraticCurveTo(x,y-.32*r,x+r,y);g.quadraticCurveTo(x,y+.32*r,x,y+1.55*r)
  g.quadraticCurveTo(x,y+.32*r,x-r,y);g.fill()
}
function engraving(){
  g.save();g.scale(.001,.001)
  g.lineWidth=3.1;g.strokeStyle=g.fillStyle='#f8d49c';g.lineCap='round';g.lineJoin='round'
  g.shadowBlur=6;g.shadowColor='#ea9b424a'
  if(page===0){
    // One gold sail and the hull below it.
    path('M-82 22 Q-15 37 89 18 L64 46 Q1 55 -59 45Z')
    path('M-9 26V-102 M-7 -98 Q20 -111 40 -96 Q16 -99 -7 -86',true)
    path('M-9 26V-102 M-20 -74 Q-35 -21 -76 10 Q-43 2 -20 15Z')
    path('M1 -79 Q59 -31 64 9 Q26 4 1 17 Q21 -25 1 -79Z',true)
    path('M-124 62 Q-76 58 -30 63 T56 61 L118 58 M-70 77H-12 M7 83L77 77 M-29 95H20')
    star(101,-42,9);star(-95,-22,4.8)
  }else if(page===1){
    for(let i=0;i<6;i++){
      g.rotate(PI/3)
      path('M0 -99V0 M-23 -80L0 -59 23 -80 M-33 -60L0 -34 33 -60 M0 -34L14 -24 0 -14 -14 -24Z')
    }
    star(0,0,11);star(105,53,6);star(-95,-63,5)
  }else if(page===2){
    path('M-148 -44 Q-53 -57 -10 5 Q28 -32 149 -5 Q58 -10 5 26 L-23 19 Q-58 -24 -148 -44Z',true)
    path('M-17 9 Q-4 26 19 12 L42 18 -3 36 -53 36 -24 23')
    path('M-104 72Q-68 68 -28 72T47 70 M-48 86H21 M64 70H99')
    star(5,-75,8)
  }else{
    path('M-144 52L-79 0 -19 51 M-61 51L14 -16 87 51 M47 24V-6 H62V36 M68 39L106 7 141 37 M-119 48V85 H121 V40')
    path('M-88 45H-72V64H-88Z M-2 34H20V56H-2Z M92 45H104V62H92Z',true)
    for(let i=0;i<11;i++){
      const h=(i-5)*.20
      g.beginPath();g.arc(137*sin(h),49-145*cos(h),i===7?0:2.9,0,PI*2);g.fill()
    }
    star(137*sin(.4),49-145*cos(.4),8)
  }
  g.restore()
}
function bead(){
  g.save()
  g.translate(x,y);g.rotate(-angle);g.scale(radius,radius)
  const ring=g.createRadialGradient(.13,.06,.19,0,0,1)
  ;[[0,'#10273972'],[.5,'#2d576753'],[.76,'#70c7d17a'],[.847,'#d2f4ebc2'],[.90,'#ecf9eb'],[.946,'#62a9b8'],[1,'#031920']].forEach(([p,c])=>ring.addColorStop(p,c))
  g.shadowColor='#010d1e';g.shadowBlur=9;g.shadowOffsetY=4
  g.beginPath();g.arc(0,0,1,0,2*PI);g.fillStyle=ring;g.fill()
  g.shadowBlur=g.shadowOffsetY=0
  g.lineCap='round';g.lineWidth=.056;g.strokeStyle='#faf3cfba';g.stroke()
  function glow(a,b,r,w,color){
    g.lineWidth=w;g.strokeStyle=color;g.beginPath();g.arc(0,0,r,a,b);g.stroke()
  }
  glow(3.6,4.54,.73,.14,'#fffce6')
  glow(.27,1.47,.79,.08,'#c1fbfe')
  glow(1.24,2.42,.91,.058,'#efb769')
  g.beginPath();g.ellipse(-.31,-.43,.195,.102,-.68,0,PI*2);g.fillStyle='#fff9d8';g.fill()
  g.restore()
}
function draw(){
  const unit=paper.width/2
  g.setTransform(unit,0,0,unit,unit,unit);g.clearRect(-1,-1,2,2)
  stone.style.transform='rotate('+angle+'rad)'
  g.save();g.rotate(angle);g.translate(-.029,.023)
  g.save();g.rotate(-angle);engraving();g.restore()
  bead()
  g.restore()
}
function resize(){
  const side=round(turn.clientWidth*min(3,window.devicePixelRatio||1))
  paper.width=paper.height=max(side,1);draw()
}
function show(n){
  page=wrap(n)
  verses.forEach((v,i)=>{
    v.hidden=i!==page
    if(i===page)pages[i].setAttribute('aria-current','step')
    else pages[i].removeAttribute('aria-current')
  })
}
let quiet=0
function step(now){
  frame=0
  const startX=x,startY=y
  const elapsed=max(.001,min(.06,(now-last)/1000))
  last=now
  if(reduced.matches){
    angle=goal;spin=0;settle()
  }else{
    for(let t=0;t<elapsed;t+=1/120){
      const dt=min(1/120,elapsed-t)
      if(hand===null){
        spin+=((goal-angle)*92-18*spin)*dt
        angle+=spin*dt
      }
      float(dt)
    }
  }
  // Two adjacent edges can keep cancelling tiny velocities at a corner.
  // Sleep once the visible position has been still for a fraction of a second.
  const atRest=abs(goal-angle)<.00025&&abs(spin)<.001&&hypot(x-startX,y-startY)<.016*elapsed
  quiet=atRest?quiet+elapsed:0
  if(!reduced.matches&&quiet<.13)frame=requestAnimationFrame(step)
  else if(!hand){angle=goal;spin=vx=vy=0}
  draw()
}
function wake(){
  quiet=0
  if(!frame){last=performance.now();frame=requestAnimationFrame(step)}
}
function move(n){
  goal=n*quarter
  if(wrap(n)!==page){show(n);play()}
  wake()
}
function advance(dir){move(round(goal/quarter)+dir)}
$('#prev').onclick=()=>advance(-1)
$('#next').onclick=()=>advance(1)
pages.forEach((b,i)=>b.onclick=()=>advance(wrap(i-page+1)-1))
document.addEventListener('keydown',e=>{
  if(e.ctrlKey||e.metaKey||e.altKey||hand)return
  if(e.key==='ArrowRight'||e.key==='ArrowLeft'){
    e.preventDefault()
    advance(e.key==='ArrowRight'?1:-1)
  }
})
function bearing(e){
  const box=turn.getBoundingClientRect()
  const x=e.clientX-box.x-box.width/2,y=e.clientY-box.y-box.height/2
  return hypot(x,y)<box.width*.072?null:atan2(y,x)
}
turn.onpointerdown=e=>{
  if(!e.isPrimary||e.button!==0||hand)return
  turn.setPointerCapture(e.pointerId)
  hand={id:e.pointerId,b:bearing(e),travel:0,original:goal}
  spin=0
}
turn.onpointermove=e=>{
  if(e.pointerId!==hand?.id)return
  const a=bearing(e),b=hand.b
  hand.b=a
  if(a===null||b===null)return
  const delta=atan2(sin(a-b),cos(a-b))
  hand.travel+=abs(delta)
  angle+=delta;goal=angle
  wake()
}
function release(e){
  if(e.pointerId!==hand?.id)return
  const tap=hand.travel<.09
  const original=hand.original
  hand=null
  if(e.type==='pointerup'&&tap)move(round(original/quarter)+1)
  else move(round(angle/quarter))
}
turn.onpointerup=turn.onpointercancel=turn.onlostpointercapture=release
turn.onclick=e=>{if(e.detail===0&&!e.pointerType)advance(1)}

// A little bowed glass. Every mode decays to silence and releases its oscillator.
let audio,bus,enabled=false,hit=-1
let struck=-1
const notes=[[50,57,64,69],[47,54,62,66],[43,55,62,71],[45,52,62,69]]
function bell(hz,at,gain,decay){
  for(const [ratio,w] of [[1,.8],[2.006,.17],[3.97,.045],[5.43,.024]]){
    const o=audio.createOscillator(), env=audio.createGain()
    o.frequency.value=hz*ratio
    const t=decay/Math.sqrt(ratio)
    env.gain.setValueAtTime(0,at)
    env.gain.linearRampToValueAtTime(gain*w,at+.045)
    env.gain.exponentialRampToValueAtTime(.00001,at+t)
    o.connect(env);env.connect(bus)
    o.start(at);o.stop(at+t+.02)
    o.onended=()=>{o.disconnect();env.disconnect()}
  }
}
function play(){
  if(!enabled||audio.currentTime-struck<.16)return
  struck=audio.currentTime
  notes[page].forEach((n,i)=>bell(440*pow2((n-69)/12),audio.currentTime+.03+[0,.33,.82,1.05][i],.107-.013*i,6.1))
}
const pow2=n=>Math.pow(2,n)
function chink(speed){
  if(!enabled||audio.currentTime-hit<.42)return
  hit=audio.currentTime
  bell(880*pow2((notes[page][2]-69)/12),hit,min(.05,speed*.028),2)
}
function mute(){
  if(!enabled)return
  enabled=false
  const old=audio
  bus.gain.setTargetAtTime(0,old.currentTime,.012)
  setTimeout(()=>old.close().catch(()=>{}),110)
  $('#sound').setAttribute('aria-pressed','false')
  $('#sound span').textContent='Sound off'
}
$('#sound').onclick=async()=>{
  if(enabled)return mute()
  try{
    audio=new AudioContext()
    hit=struck=-1
    bus=audio.createGain();bus.gain.value=.65;bus.connect(audio.destination)
    enabled=true
    $('#sound').setAttribute('aria-pressed','true')
    $('#sound span').textContent='Sound on'
    const active=audio
    await audio.resume()
    if(active===audio)play()
  }catch{
    mute();$('#sound span').textContent='Sound unavailable'
  }
}
document.addEventListener('visibilitychange',()=>{if(document.hidden)mute()})
window.addEventListener('pagehide',mute)
show(page);settle();resize()
new ResizeObserver(resize).observe(turn)
})()
