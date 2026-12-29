"""Original private paper/light study, unrelated to the game asset delivery."""
from pathlib import Path
import base64,hashlib,json,math,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont

def main():
 root=Path(sys.argv[1]).resolve();root.mkdir(parents=True,exist_ok=True);(root/'sheets').mkdir(exist_ok=True)
 w=h=1200;yy,xx=np.mgrid[0:h,0:w];u=xx/w;v=yy/h
 palette=[(155,112,78),(92,123,128),(135,109,136)];names=['umber-paper','blue-paper','violet-paper']
 shapes=[[(176,263),(406,154),(646,204),(792,351),(995,438),(1037,693),(904,948),(658,1060),(410,978),(216,743)],[(249,387),(381,278),(579,244),(769,304),(918,482),(962,746),(793,918),(570,955),(343,858),(210,669)],[(197,629),(302,485),(525,416),(734,498),(926,647),(935,840),(771,1046),(530,1087),(314,931)]]
 cuts=[[(346,362),(526,286),(697,340),(807,502),(832,738),(686,890),(512,930),(372,798),(314,607)],[(321,459),(535,329),(725,414),(848,597),(810,798),(630,893),(432,811)],[(358,649),(551,526),(731,598),(820,754),(699,940),(478,921),(350,802)]]
 sheets=[];masks=[];resources=[]
 for i,(name,color) in enumerate(zip(names,palette)):
  # Each colour gets its own authored image rather than a tint on one shared noise.
  field=.78+.17*np.sin((u*(1.1+i*.23)+v*(.39-i*.12))*2*math.pi+i*.7)
  field+=.055*np.cos((u*.6-v*1.4)*2*math.pi+i*1.9)
  fibres=.012*np.sin(xx*.83+yy*.07+i)+.009*np.cos(xx*.02+yy*.61+i*3)
  data=np.clip(np.array(color)[None,None,:]*(field+fibres)[:,:,None]+22,0,255).astype('uint8')
  image=Image.fromarray(data,'RGB');draw=ImageDraw.Draw(image)
  # A few decisive, unequal source marks survive the crop; the field stays quiet.
  if i==0:draw.polygon([(86,510),(607,422),(931,501),(597,550),(240,581)],fill=(181,137,90))
  if i==1:draw.polygon([(188,236),(352,294),(654,820),(498,1054),(445,788)],fill=(80,119,132))
  if i==2:draw.polygon([(701,128),(934,405),(876,917),(672,1093),(758,636)],fill=(130,103,142))
  image.save(root/'sheets'/(name+'.png'));sheets.append(image)
  mask=Image.new('L',(w,h));d=ImageDraw.Draw(mask);d.polygon(shapes[i],fill=255);d.polygon(cuts[i],fill=0)
  # Break the edge with a few large asymmetric bites, not a repeated fringe.
  if i==0:d.polygon([(197,688),(372,627),(384,701),(236,773)],fill=0)
  if i==1:d.polygon([(740,268),(820,389),(731,447),(690,358)],fill=0)
  if i==2:d.polygon([(805,941),(760,844),(690,865),(683,998)],fill=0)
  mask.save(root/'sheets'/(name+'-mask.png'));masks.append(mask)
  resources.append(dict(id=name,rgb=color,maskPixels=int(np.count_nonzero(np.asarray(mask))),sourceImage=name+'.png',mask=name+'-mask.png'))
 states=[]
 for phase in [0,1/3,2/3]:
  out=Image.new('RGB',(w,h),(220,211,193))
  alphas=[]
  for i,(image,mask) in enumerate(zip(sheets,masks)):
   alpha=.48+.35*(.5+.5*math.sin(2*math.pi*(phase+i/3)));alphas.append(alpha)
   out=Image.composite(image,out,mask.point(lambda p:round(p*alpha)))
  name='phase-'+str(len(states))+'.png';out.save(root/name);states.append(dict(phase=phase,alphas=alphas,path=name))
 poster=Image.new('RGB',(1800,674),(220,211,193));d=ImageDraw.Draw(poster);font=ImageFont.load_default(size=24);d.text((24,20),'PAPER CURRENT  /  three different sheets, one slowly changing exposure',font=font,fill=(47,52,51))
 for i,row in enumerate(states):poster.paste(Image.open(root/row['path']).resize((570,570)),(15+i*600,80))
 poster.save(root/'contact.png')
 patterns=[]
 for i,name in enumerate(names):
  im=base64.b64encode((root/'sheets'/(name+'.png')).read_bytes()).decode();mask=base64.b64encode((root/'sheets'/(name+'-mask.png')).read_bytes()).decode()
  patterns.append(f'<mask id="mask{i}" maskUnits="userSpaceOnUse" x="0" y="0" width="1200" height="1200" style="mask-type:luminance"><image width="1200" height="1200" href="data:image/png;base64,{mask}"/></mask><g mask="url(#mask{i})"><image id="paper{i}" width="1200" height="1200" href="data:image/png;base64,{im}"/></g>')
 svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 1200" aria-label="Three irregular overlapping windows of coloured paper"><rect width="1200" height="1200" fill="#dcd3c1"/>'+''.join(patterns)+'</svg>'
 html='''<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Paper current / private study</title><style>body{margin:30px auto;max-width:850px;background:#dcd3c1;color:#303835;font:19px/1.6 Georgia,serif}svg{display:block;width:100%;height:auto}header,section{padding:0 20px}button,input{font:inherit;accent-color:#586e71}label{display:block;margin-top:12px}</style><header><h1>Paper current</h1><p>Three separate images. The cut stays still; their exposure slowly changes.</p><button id="pause">Pause</button><label>Rate <input id="rate" type="range" min="0" max="0.3" step="0.01" value="0.06"> <output id="hz">0.06</output> cycles/s</label><label>Phase <input id="phase" type="range" min="0" max="1" step="0.001" value="0"></label></header>'''+svg+'''<section><p>I wanted the light to seem to come from the paper's own unequal histories. Each colour has a different image under the same kind of cut; its broad marks wander into and out of view as the exposures exchange weight.</p><p>This is digital opacity, not a physical pigment or projection model. The sources, masks and three still phases are original and included. No game inputs or outside-image pixels are used. Private exploratory work; no publication selected.</p></section><script>let t=0,last=performance.now(),run=true;const rate=document.querySelector('#rate'),phase=document.querySelector('#phase');document.querySelector('#pause').onclick=()=>{run=!run;document.querySelector('#pause').textContent=run?'Pause':'Play'};phase.oninput=()=>{t=+phase.value;run=false;document.querySelector('#pause').textContent='Play'};function frame(now){if(run)t=(t+(now-last)/1000*+rate.value)%1;last=now;phase.value=t;document.querySelector('#hz').textContent=(+rate.value).toFixed(2);for(let i=0;i<3;i++)document.querySelector('#paper'+i).style.opacity=.48+.35*(.5+.5*Math.sin(2*Math.PI*(t+i/3)));requestAnimationFrame(frame)}requestAnimationFrame(frame);</script>'''
 (root/'index.html').write_text(html,encoding='utf-8',newline='\n')
 (root/'study.svg').write_text(svg,encoding='utf-8',newline='\n')
 (root/'study.json').write_text(json.dumps(dict(title='Paper current',status='Private original study',sources=resources,stillStates=states,method='Independent procedural source image per broad asymmetric mask; slow phase only changes digital opacity',physicalLightModel=False,gameInputsUsed=False,publicSelection=False),indent=2)+'\n',encoding='utf-8',newline='\n')
 (root/'requirements.txt').write_text('numpy==2.3.5\nPillow==13.0.0\n',encoding='utf-8')
 print(json.dumps(dict(result='built-private-study',sourceImages=3,masks=3,states=3,publicSelection=False)))
if __name__=='__main__':main()
