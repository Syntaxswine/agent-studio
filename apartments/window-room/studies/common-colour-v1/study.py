"""A self-directed collage: its underpainting comes from its own covered marks.
Original procedural source images; no photographs, game assets or network.
This is digital colour arithmetic and composition, not a pigment simulation.
"""
from pathlib import Path
import math,json,base64,io,time
import numpy as np
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent
W,H=1600,1120
rng=np.random.default_rng(420711)
palette=[(177,107,86),(91,123,123),(127,104,145),(190,174,124)]
labels=['a house of openings','water without a shore','a folded stem','the light between boards']
paper=np.array([232,225,207],dtype=np.uint8)

def ribbon(draw,points,width,color):
 draw.line(points,fill=color,width=width,joint='curve')

def sources():
 result=[]
 for k,col in enumerate(palette):
  im=Image.new('RGB',(W,H),col);d=ImageDraw.Draw(im)
  if k==0:
   # A deliberately incomplete architecture, broadly blocked rather than tiled.
   for j,(x,y,w,h) in enumerate([(40,75,385,670),(470,-50,225,590),(755,310,420,760),(1220,20,510,560)]):
    c=tuple(max(0,int(v*(.68+.11*(j%3)))) for v in col);d.polygon([(x,y),(x+w,y+44),(x+w-40,y+h),(x+40,y+h+30)],fill=c)
    d.polygon([(x+60,y+55),(x+w*.7,y+75),(x+w*.66,y+h*.66),(x+86,y+h*.75)],fill=tuple(min(255,v+25) for v in col))
   for pts in [[(0,850),(580,710),(1090,850),(1600,690)],[(180,20),(270,510),(410,1080)]]:ribbon(d,pts,37,(214,161,126))
  elif k==1:
   for j in range(8):
    yy=H*(j/7)-140;pts=[(x,yy+75*math.sin(x/290+j*.54)+.12*x) for x in range(-100,W+101,35)]
    c=tuple(int(np.clip(v+[-32,18,-9,33,-21,11,27,-15][j],0,255)) for v in col);ribbon(d,pts,70+(j%3)*23,c)
   d.polygon([(190,250),(660,100),(1190,140),(940,215),(420,350)],fill=(158,165,150));d.polygon([(450,970),(850,660),(1350,740),(1120,870)],fill=(59,91,103))
  elif k==2:
   ribbon(d,[(190,1180),(510,880),(570,530),(1040,220),(1310,-100)],190,(87,79,116))
   for x,y,side in [(400,930,-1),(560,660,1),(690,500,-1),(990,260,1)]:
    d.polygon([(x,y+90),(x+side*360,y-180),(x+side*520,y-140),(x+side*240,y+45)],fill=(155,128,158))
    ribbon(d,[(x,y+40),(x+side*230,y-90),(x+side*420,y-130)],17,(200,172,177))
  else:
   for j,(x,ww) in enumerate([(-100,370),(330,190),(610,440),(1190,290)]):
    d.polygon([(x,-100),(x+ww,20),(x+ww-290,H+100),(x-220,H+50)],fill=[(221,204,159),(157,145,103),(207,189,137),(232,215,177)][j])
   for x,y in [(220,260),(840,650),(1260,380)]:
    d.polygon([(x,y),(x+340,y-55),(x+260,y+80),(x-80,y+190)],fill=(133,133,101))
  # Sparse small scratches sit inside image masses; the compositional marks
  # themselves remain large and asymmetric.
  for j in range(24):
   x,y=rng.uniform(0,W),rng.uniform(0,H);dx,dy=rng.uniform(10,120),rng.uniform(-30,40)
   ribbon(d,[(x,y),(x+dx,y+dy)],int(rng.integers(1,4)),tuple(int(np.clip(v+22,0,255)) for v in col))
  im.save(R/f'source-{k}.png');result.append(np.asarray(im).copy())
 return result

def mask(theta0,theta1,outer=.97,inner=.50,seed=1):
 gen=np.random.default_rng(seed);t=np.linspace(theta0,theta1,19);poly=[]
 for tt in t:
  rr=outer+.09*math.sin(3*tt+.4)+.08*math.cos(tt-.8)-.045*math.cos(2*tt)+gen.uniform(-.012,.012);poly.append((770+565*rr*math.cos(tt)+28*math.sin(2*tt),555+390*rr*math.sin(tt)))
 for tt in t[::-1]:
  rr=inner+.07*math.cos(tt*2-.7)+gen.uniform(-.012,.012);poly.append((770+565*rr*math.cos(tt)+28*math.sin(2*tt),555+390*rr*math.sin(tt)))
 im=Image.new('L',(W,H));ImageDraw.Draw(im).polygon(poly,fill=255);return np.asarray(im)>0

def main():
 started=time.perf_counter();images=sources()
 # Each tuple is a cut image, not a tile index. Varied spans and widths give
 # one deliberate dominant opening and uneven masses around it.
 moves=[(1,-3.12,-1.50,1.02,.58),(3,-1.85,-.45,1.00,.58),(0,-.91,.61,1.06,.46),(2,.28,1.55,.99,.59),(1,1.05,2.5,1,.48),(0,2.18,3.5,.96,.60),(2,2.83,4.1,.89,.62),(3,.85,1.45,.91,.69),(0,-1.46,-1.15,.93,.73)]
 masks=[mask(a,b,o,i,170+j) for j,(k,a,b,o,i) in enumerate(moves)]
 discarded=[];later=np.zeros((H,W),bool)
 for j in range(len(moves)-1,-1,-1):
  discarded.append((j,masks[j]&later));later |= masks[j]
 discarded=dict(discarded);total=np.zeros(3,dtype=np.float64);count=0;moments=[]
 for j,(k,*_) in enumerate(moves):
  pixels=images[k][discarded[j]];n=len(pixels)
  if n:total += pixels.astype(np.float64).sum(0);count+=n
  moments.append(dict(mark=j,image=labels[k],hiddenPixelCount=n))
 common=tuple(int(x) for x in np.rint(total/count));print('Colour from covered marks:',common,'samples',count)
 # Underpainting is literally the accumulated colour; no hand-picked grey.
 base=Image.new('RGB',(W,H),tuple(paper));d=ImageDraw.Draw(base)
 base_mask=np.roll(np.logical_or.reduce(masks),(18,-10),axis=(0,1)) | mask(-.52,.06,1.1,.46,701)
 under=np.array(base);under[base_mask]=common
 underim=Image.fromarray(under);underim.save(R/'underpainting.png')
 final=under.copy()
 for (k,*_),m in zip(moves,masks):final[m]=images[k][m]
 # Two sparse cuts reveal the common undercoat; no uniform ornamental outline.
 d=ImageDraw.Draw(im:=Image.fromarray(final));d.polygon([(1035,360),(1110,390),(1070,445),(1010,404)],fill=common);d.polygon([(330,600),(355,655),(332,700),(312,650)],fill=common)
 im.save(R/'common-colour.png')
 laterphase=under.copy()
 for j,((k,*_),m) in enumerate(zip(moves,masks)):
  shifted=np.roll(images[k],((k-1)*41,(2-k)*67),axis=(0,1));laterphase[m]=shifted[m]
 Image.fromarray(laterphase).save(R/'shifted-images.png')
 board=Image.new('RGB',(1600,790),tuple(paper));bd=ImageDraw.Draw(board);font=ImageFont.load_default(size=24)
 for k in range(4):
  small=Image.fromarray(images[k]).resize((400,280));board.paste(small,(k*400,40));bd.text((k*400+12,8),labels[k],font=font,fill=(48,50,48))
 small=underim.resize((800,560));board.paste(small,(0,320));board.paste(im.resize((800,560)),(800,320));bd.text((18,360),'Accumulated from covered image-pixels',font=font,fill=(40,40,40));bd.text((820,360),'The cut images returned',font=font,fill=(40,40,40));board.save(R/'process.png')
 # Exact editable masks and original images, plus an offline instrument.
 for j,m in enumerate(masks):Image.fromarray((m*255).astype('uint8')).save(R/f'mask-{j}.png')
 plan=dict(title='Common Colour',originalImages=labels,palette=palette,moves=moves,accumulatedColour=common,coveredPixelSamples=count,marks=moments,mixing='Unweighted arithmetic mean of original RGB pixel values hidden by later marks; digital bookkeeping, not physical pigment mixing',noGameInputs=True,noPhotographs=True,publiclySelected=False)
 (R/'composition.json').write_text(json.dumps(plan,indent=2)+'\n',encoding='utf-8')
 data={'images':[],'masks':[],'base':'data:image/png;base64,'+base64.b64encode((R/'underpainting.png').read_bytes()).decode(),'common':list(common),'moves':[int(m[0]) for m in moves]}
 for key,paths in [('images',[R/f'source-{k}.png' for k in range(4)]),('masks',[R/f'mask-{j}.png' for j in range(len(masks))])]:
  data[key]=['data:image/png;base64,'+base64.b64encode(p.read_bytes()).decode() for p in paths]
 html='''<!doctype html><html lang="en"><meta charset="utf-8"><title>Common Colour</title><style>body{max-width:1250px;margin:30px auto;background:#e8e1cf;color:#393b37;font:18px/1.5 Georgia;padding:0 20px}canvas{width:100%;display:block}label{display:inline-block;margin:10px 25px 10px 0}button{font:inherit}p{max-width:760px}input{width:240px}</style><h1>Common Colour</h1><p>Four invented images cut into one uneven loop. Its undercoat comes from the colours hidden while I assembled it.</p><label>Move the images inside their cuts <input id="phase" type="range" min="0" max="1" step=".005" value="0"></label><label>Lift the later cuts <input id="count" type="range" min="0" max="9" step="1" value="9"></label><button id="reset">Return</button><canvas id="c" width="1600" height="1120"></canvas><p>The loop stays still while its contents drift. Lifting the cuts reveals the shared colour underneath. Original digital studies; no photographs or game assets. The undercoat remembers the first assembly as the images drift. Its arithmetic grey is a compositional choice, not a pigment model.</p><details><summary>Source images and the covered-mark ledger</summary><img style="width:100%" src="process.png"><pre id="ledger"></pre></details><script>'''
 html+='const data='+json.dumps(data,separators=(',',':'))+';const ledger='+json.dumps(plan,separators=(',',':'))+';'
 html+=r'''const c=document.getElementById('c'),ctx=c.getContext('2d'),phase=document.getElementById('phase'),count=document.getElementById('count');let ims=[],masks=[],base;const load=u=>new Promise(ok=>{let i=new Image;i.onload=()=>ok(i);i.src=u});Promise.all([Promise.all(data.images.map(load)),Promise.all(data.masks.map(load)),load(data.base)]).then(v=>{[ims,masks,base]=v;paint()});const temp=document.createElement('canvas');temp.width=c.width;temp.height=c.height;const t=temp.getContext('2d');function paint(){ctx.fillStyle='#e8e1cf';ctx.fillRect(0,0,1600,1120);ctx.drawImage(base,0,0);for(let j=0;j<+count.value;j++){let k=data.moves[j],dx=(2-k)*67*+phase.value,dy=(k-1)*41*+phase.value;t.clearRect(0,0,1600,1120);for(let xx=-1;xx<=1;xx++)for(let yy=-1;yy<=1;yy++)t.drawImage(ims[k],dx+xx*1600,dy+yy*1120);t.globalCompositeOperation='destination-in';t.drawImage(masks[j],0,0);t.globalCompositeOperation='source-over';ctx.drawImage(temp,0,0)}}phase.oninput=count.oninput=paint;document.getElementById('reset').onclick=()=>{phase.value=0;count.value=9;paint()};document.getElementById('ledger').textContent=JSON.stringify({colour:ledger.accumulatedColour,coveredSamples:ledger.coveredPixelSamples,marks:ledger.marks},null,2);</script></html>'''
 (R/'index.html').write_text(html,encoding='utf-8');print('Saved original stills, nine masks, four image sources, composition and offline controls.')
if __name__=='__main__':main()